"""Build the shared index from the same station records used by each map."""
import json
import histories
from portraits import media
from catalogue import pictures as photo_rows


def build(out, db):
    records = []
    alias = {k:v[0] for k,v in histories.fares().items()}
    alias.update({'lor-canning':'Custom House', 'bury-lane':'Glazebury and Bury Lane', 'weaste':'Gortons Buildings', 'warrington-junction-earlestown':'Viaduct Newton Junction'})
    pics = {**media(), **json.loads((histories.DATA/'images.json').read_text())}
    collections = {}
    for region, c in db.collections.items():
        meta, sites, routes = c.meta, c.sites, c.routes
        names = {k: r['properties']['name'] for k, r in routes.items()}
        names.update(c.config.get('labels', {}))
        collections[region] = dict(name=meta['name'], category=meta['category'], subtitle=meta.get('subtitle',''), routes=names,
                                   views={i: meta['sections'][i][0] for i in meta.get('overview', []) if i})
        reader = meta.get('reader', region)
        stories = dict(histories.records(reader)) if reader in histories.LINES else {}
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
            if key in stories:
                link=f'regions/{reader}/stations/{key}.html'
                image=pics[stories[key][1][0]][0]
                pictures=[]
            records.append(dict(id=key, story=key in stories, alias=alias.get(key,''), name=p['name'], state=p['status'], region=region,
                                routes=lines, link=link, time=p.get('time',''),
                                crs=p.get('crs',''), period=p.get('period',''),
                                os=bool(profile) or bool(p.get('archive')), image=image,
                                years=[pic[0] for pic in pictures]))
    (out/'directory.json').write_text(json.dumps(dict(records=records, collections=collections)))
