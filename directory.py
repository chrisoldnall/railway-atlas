"""Build the shared index from the same station records used by each map."""
import json
from catalogue import pictures as photo_rows


def build(out, db):
    records = []
    collections = {}
    for region, c in db.collections.items():
        meta, sites, routes = c.meta, c.sites, c.routes
        names = {k: r['properties']['name'] for k, r in routes.items()}
        names.update(c.config.get('labels', {}))
        collections[region] = dict(name=meta['name'], category=meta['category'], subtitle=meta.get('subtitle',''), routes=names,
                                   views={i: meta['sections'][i][0] for i in meta.get('overview', []) if i})
        for key, site in sites.items():
            p = site['properties']
            if p.get('kind') == 'landmark':
                continue
            lines = [k for k,r in routes.items() if key in r['properties']['stops']]
            if p.get('shared'):
                lines = list(names)
            elif p.get('via'):
                lines = [p['via']]
            if not set(lines) <= names.keys():
                raise ValueError(f'Unknown station route for {region}/{key}')
            profile = c.profiles.get(key)
            pictures = photo_rows(profile, detail=False) if profile else []
            owner = profile['collection'] if profile else region
            folder = f'regions/{owner}/'
            link = f'./?region={region}&station={key}'
            image = folder + pictures[-1][1] if pictures else ''
            if profile:
                link = folder + f'stations/{key}.html'
            records.append(dict(id=key, name=p['name'], state=p['status'], region=region,
                                routes=lines, link=link, time=p.get('time',''),
                                crs=p.get('crs',''), period=p.get('period',''),
                                os=bool(profile) or bool(p.get('archive')), image=image,
                                years=[pic[0] for pic in pictures]))
    (out/'directory.json').write_text(json.dumps(dict(records=records, collections=collections)))
