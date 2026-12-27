"""Discover regional datasets and build a static Railway Atlas."""
import json
import base64
import math
from pathlib import Path
import re
import shutil
from zipfile import ZipFile
import liverpool

ROOT = Path(__file__).resolve().parent


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', value)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def features(path, kind):
    data = read(path)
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


def region(folder):
    meta = read(folder / 'region.json')
    if not valid_id(folder.name) or not meta['name'].strip():
        raise ValueError(f'Invalid region {folder}')
    sites = features(folder / 'stations.geojson', 'Point')
    routes = features(folder / 'routes.geojson', 'LineString')
    for key, item in routes.items():
        stops = item['properties']['stops']
        if not isinstance(stops, list) or set(stops) - sites.keys():
            raise ValueError(f'{folder}: invalid station references on {key}')
    return dict(meta, id=folder.name, stations=len(sites), routes=len(routes)), sites, routes


def build(root=ROOT):
    out = root / '_site'
    catalogue = []
    datasets = [region(p.parent) for p in sorted((root / 'regions').glob('*/region.json'))]
    if not datasets:
        raise ValueError('No regions found')
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(root / 'web', out)
    for meta, sites, routes in datasets:
        folder = root / 'regions' / meta['id']
        target = out / 'regions' / meta['id']
        target.mkdir(parents=True)
        for filename in ['stations.geojson', 'routes.geojson']:
            shutil.copyfile(folder / filename, target / filename)
        if (folder / 'land.b64').exists():
            (target / 'land.bin').write_bytes(base64.b64decode((folder / 'land.b64').read_bytes()))
        if meta.get('story'):
            shutil.copytree(folder / 'story', target, dirs_exist_ok=True)
            if meta['id'] == 'anglo-scottish':
                import corridor_pages
                corridor_pages.build(folder, target, sites)
            if meta['id'] == 'liverpool':
                with ZipFile(folder / 'survey-tiles.zip') as archive:
                    for _, _, name in read(target / 'assets/tiles.json'):
                        if not re.fullmatch(r'[0-9]+-[0-9]+[.]webp', name):
                            raise ValueError(f'Invalid survey tile: {name}')
                        (target / 'assets' / name).write_bytes(archive.read(name))
                (target / 'network.json').write_text(json.dumps(liverpool.network(sites, routes)))
                import guide
                (target / "index.html").rename(target / "explorer.html")
                guide.build(target)
                import station_pages
                station_pages.build(folder, target, sites, routes)
                import replay
                replay.build(target, sites, routes)
        catalogue.append(meta)
    import directory
    directory.build(out, datasets, root)
    (out / 'regions.json').write_text(json.dumps(catalogue, indent=2))
    print(f'Built {len(catalogue)} region(s) in {out}')
    return catalogue


if __name__ == '__main__':
    build()
