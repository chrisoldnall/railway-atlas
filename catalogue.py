"""Resolve collection manifests against a single set of geographical records."""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', value)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def features(path, kind, data):
    if data['type'] != 'FeatureCollection' or not data['features']:
        raise ValueError(f'{path}: expected a non-empty FeatureCollection')
    items = {}
    for feature in data['features']:
        props = feature['properties']
        key = props['id']
        geom = feature['geometry']
        if not valid_id(key) or key in items or not props['name'].strip():
            raise ValueError(f'{path}: invalid or duplicate ID or blank name for {key}')
        if feature['type'] != 'Feature' or geom['type'] != kind:
            raise ValueError(f'{path}: expected {kind} at {key}')
        points = geom['coordinates']
        if kind == 'Point':
            points = [points]
            if props['status'] not in ('open', 'remains', 'demolished', 'unknown'):
                raise ValueError(f'{path}: unsupported status at {key}')
        elif len(points) < 2 or props['period'] not in ('historic', 'current'):
            raise ValueError(f'{path}: invalid route {key}')
        for x, y in points:
            if not (math.isfinite(x) and math.isfinite(y) and -180 <= x <= 180 and -85.05113 <= y <= 85.05113):
                raise ValueError(f'{path}: invalid map coordinates at {key}')
        items[key] = feature
    return items


PHOTO_FIELDS = ('year', 'path', 'caption', 'author', 'licence', 'url')
CONTEXT = {'id', 'time', 'index', 'kind', 'via', 'shared', 'intermediate', 'archive'}


def pictures(profile, *, detail=None):
    return [[photo[k] for k in PHOTO_FIELDS] for photo in profile['photos']
            if detail is None or (photo.get('role') == 'detail') == detail]


@dataclass
class Collection:
    folder: Path
    meta: dict
    sites: dict
    routes: dict
    config: dict
    profiles: dict
    events: dict
    timetables: dict

    @property
    def renderer(self):
        return self.config.get('renderer', 'map')

    def layer(self, name):
        items = self.sites if name == 'stations' else self.routes
        result = dict(type='FeatureCollection', features=list(items.values()))
        if name == 'stations' and 'attribution' in self.config:
            result['attribution'] = self.config['attribution']
        return result


class Catalogue:
    def __init__(self, root):
        self.root = root
        data = root / 'data'
        places = data / 'places.geojson'
        self.places = features(places, 'Point', read(places))
        lines = sorted((data / 'routes').glob('*.geojson'))
        self.routes = features(data, 'LineString', dict(
            type='FeatureCollection', features=[read(path) for path in lines]))
        if list(self.routes) != [path.stem for path in lines]:
            raise ValueError('Route filenames must match route IDs')
        # A path can combine new surveyed coordinates with sections already
        # held in the atlas. Endpoints are inclusive, including reversed legs.
        for path in sorted((data / 'paths').glob('*.json')):
            props = read(path)
            points = []
            for part in props.pop('parts'):
                if isinstance(part, list):
                    leg = part
                else:
                    line = self.routes[part['route']]['geometry']['coordinates']
                    a, b = part['start'], part['end']
                    if not (0 <= a < len(line) and 0 <= b < len(line)):
                        raise ValueError(f'{path}: section outside source route')
                    leg = line[min(a,b):max(a,b)+1]
                    if a > b:
                        leg.reverse()
                if not leg or (points and math.dist(points[-1], leg[0]) > .04):
                    raise ValueError(f'{path}: discontinuous section')
                points.extend(leg)
            if path.stem in self.routes:
                raise ValueError(f'{path}: duplicate route')
            feature = dict(type='Feature', properties=dict(props, id=path.stem),
                           geometry=dict(type='LineString', coordinates=points))
            self.routes.update(features(path, 'LineString',
                                        dict(type='FeatureCollection', features=[feature])))
        self.profiles = {}
        for path in sorted((data / 'profiles').glob('*.json')):
            p = read(path)
            if path.stem not in self.places or not valid_id(p['collection']):
                raise ValueError(f'{path}: invalid station or collection')
            if not p['heading'].strip() or not p['guide'].strip() or not all(p['history']) or not p['photos']:
                raise ValueError(f'{path}: incomplete history or gallery')
            for year, image, caption, author, licence, url in pictures(p):
                if (Path(image).is_absolute() or '..' in Path(image).parts or
                        not all((year, image, caption, author, licence, url))):
                    raise ValueError(f'{path}: invalid photo record')
            self.profiles[path.stem] = p
        self.events = read(data / 'events.json') if (data / 'events.json').exists() else {}
        if self.events.keys() - self.places.keys():
            raise ValueError('Unknown station in events')
        for key in self.profiles:
            events = self.events.get(key, [])
            if len(events) < 2:
                raise ValueError(f'{key}: provide at least two milestones')
            for event in events:
                if not all(isinstance(event.get(k), str) and event[k].strip()
                           for k in ('date', 'name', 'note')):
                    raise ValueError(f'{key}: incomplete timeline entry')
                point = event.get('latlon')
                if point is not None and not (
                    isinstance(point, list) and len(point) == 2 and
                    all(isinstance(n, (int, float)) for n in point) and
                    -85.05113 <= point[0] <= 85.05113 and -180 <= point[1] <= 180
                ):
                    raise ValueError(f'{key}: invalid historical location')
        self.timetables = {p.stem: read(p) for p in (data / 'timetables').glob('*.json')}
        self.collections = {}
        for path in sorted((root / 'regions').glob('*/region.json')):
            c = self.resolve(path.parent)
            self.collections[path.parent.name] = c
        if not self.collections:
            raise ValueError('No collections found')
        for key, profile in self.profiles.items():
            owner = self.collections.get(profile['collection'])
            if not owner or key not in owner.sites or owner.renderer == 'map':
                raise ValueError(f'{key}: no collection publishes this profile')

    def resolve(self, folder):
        meta = read(folder / 'region.json')
        if meta.setdefault("category", "regions") not in ("lines", "regions", "routes"):
            raise ValueError(f'{folder}: invalid atlas category')
        config = read(folder / 'collection.json')
        if not valid_id(folder.name) or not meta['name'].strip() or config['schema'] != 1:
            raise ValueError(f'Invalid collection {folder}')
        routes = {key: self.routes.get(key) for key in config['routes']}
        if not all(routes.values()) or not routes or len(routes) != len(config['routes']):
            raise ValueError(f'{folder}: missing or duplicate routes')
        if set(config.get('labels', {})) - routes.keys():
            raise ValueError(f'{folder}: unknown route label')
        sites = {}
        for context in config['places']:
            key = context['id']
            if key in sites or key not in self.places or context.keys() - CONTEXT:
                raise ValueError(f'{folder}: invalid place or override {key}')
            if 'via' in context and context['via'] not in routes:
                raise ValueError(f'{folder}: unknown via for {key}')
            f = self.places[key]
            props = {**f['properties'], **context}
            if key in self.profiles and self.profiles[key]['collection'] != folder.name:
                props['profileCollection'] = self.profiles[key]['collection']
            sites[key] = dict(f, properties=props)
        for key, route in routes.items():
            stops = route['properties']['stops']
            if not isinstance(stops, list) or set(stops) - sites.keys():
                raise ValueError(f'{folder}: invalid station references on {key}')
        for title, start, end in meta.get('sections', []):
            if not 0 <= start <= end < len(sites):
                raise ValueError(f'{folder}: invalid section {title}')
        profiles = {k: self.profiles[k] for k in sites if k in self.profiles}
        meta = dict(meta, id=folder.name, stations=len(sites), routes=len(routes))
        events = {k: self.events[k] for k in sites if k in self.events}
        meta["hasProfiles"] = any(p["collection"] == folder.name for p in profiles.values())
        tables = {k: self.timetables[k] for k in config.get('timetables', [])}
        c = Collection(folder, meta, sites, routes, config, profiles, events, tables)
        if c.renderer not in ('mersey', 'corridor', 'map'):
            raise ValueError(f'{folder}: unsupported renderer')
        if c.renderer != 'map':
            for key, f in sites.items():
                if f['properties'].get('kind') != 'landmark' and key not in profiles:
                    raise ValueError(f'{folder}: missing profile for {key}')
        return c
