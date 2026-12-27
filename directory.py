"""Build the shared index from the same station records used by each map."""
import json


def build(out, datasets, root):
    records = []
    collections = {}
    for meta, sites, routes in datasets:
        region = meta['id']
        source = root / 'regions' / region / 'photos.json'
        photos = json.loads(source.read_text()) if source.exists() else {}
        names = {k: r['properties']['name'] for k, r in routes.items()}
        if region == 'anglo-scottish':
            names = {'bolton': 'Via Bolton', 'wigan': 'Via Wigan'}
        collections[region] = dict(name=meta['name'], routes=names)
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
            pictures = photos.get(key, [])
            folder = f'regions/{region}/'
            link = f'./?region={region}&station={key}'
            image = folder + pictures[-1][1] if pictures else ''
            if region == 'liverpool':
                link = folder + f'stations/{key}.html'
            if p.get('archive'):
                image = folder + 'media/' + p['archive'] + '.webp'
                if p['kind'] == 'former':
                    link = folder + 'preston.html#' + p['archive']
            records.append(dict(name=p['name'], state=p['status'], region=region,
                                routes=lines, link=link, time=p.get('time',''),
                                crs=p.get('crs',''), period=p.get('period',''),
                                os=bool(p.get('archive')), image=image,
                                years=[pic[0] for pic in pictures]))
    (out/'directory.json').write_text(json.dumps(dict(records=records, collections=collections)))
