"""Build one searchable station index across atlas collections."""
import json


def build(out, datasets, root):
    records = []
    collections = {}
    for meta, sites, routes in datasets:
        region = meta['id']
        source = root / 'regions' / region / 'photos.json'
        photos = json.loads(source.read_text()) if source.exists() else {}
        corridor = meta.get('type') == 'corridor'
        names = {k: r['properties']['name'] for k, r in routes.items()}
        if corridor:
            names = {'bolton': 'Via Bolton', 'wigan': 'Via Wigan'}
        collections[region] = dict(name=meta['name'], routes=names)
        for key, site in sites.items():
            p = site['properties']
            if p.get('kind') == 'landmark':
                continue
            lines = [k for k,r in routes.items() if key in r['properties']['stops']]
            if corridor and p.get('shared'):
                lines = list(names)
            pictures = photos.get(key, [])
            profile = f'regions/{region}/stations/{key}.html'
            link = profile if region == 'liverpool' else f'./?region={region}&station={key}'
            records.append(dict(name=p['name'], state=p['status'], region=region,
                                routes=lines, link=link, time=p.get('time',''),
                                image=f'regions/{region}/{pictures[-1][1]}' if pictures else '',
                                years=[pic[0] for pic in pictures]))
    (out/'directory.json').write_text(json.dumps(dict(records=records, collections=collections)))
