"""Export regional track ways from an OSM XML extract for review in QGIS."""
import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen, Request

from catalogue import ROOT, read, valid_id


def tracks(path, refs):
    root = ET.parse(path)
    nodes = {n.get('id'): [float(n.get('lon')), float(n.get('lat'))]
             for n in root.findall('node')}
    for way in root.findall('way'):
        tags = {t.get('k'): t.get('v') for t in way.findall('tag')}
        if tags.get('railway') != 'rail' or (refs and tags.get('ref') not in refs):
            continue
        points = [nodes[nd.get('ref')] for nd in way.findall('nd')]
        yield dict(type='Feature', properties=dict(tags, osm_id=way.get('id'),
                   version=way.get('version'), timestamp=way.get('timestamp')),
                   geometry=dict(type='LineString', coordinates=points))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('extract', type=Path, nargs='?')
    parser.add_argument('--region', default='liverpool')
    args = parser.parse_args()
    if not valid_id(args.region):
        parser.error('Invalid region identifier')
    config = read(ROOT / 'regions' / args.region / 'region.json').get('osm', {})
    if not args.extract and 'bbox' not in config:
        parser.error('Supply an OSM XML extract or set osm.bbox in region.json')
    folder = ROOT / 'raw' / args.region
    folder.mkdir(parents=True, exist_ok=True)
    path = args.extract or folder / 'extract.osm'
    if args.extract is None and not path.exists():
        bounds = ','.join(map(str, config['bbox']))
        url = 'https://api.openstreetmap.org/api/0.6/map?bbox=' + bounds
        with urlopen(Request(url, headers={'User-Agent': 'RailwayAtlas/0.2'}), timeout=60) as response:
            path.write_bytes(response.read())
    rows = list(tracks(path, config.get('refs')))
    if not rows:
        raise SystemExit('No matching rail ways. Check the extract bounds and route codes.')
    output = folder / 'tracks.geojson'
    output.write_text(json.dumps(dict(type='FeatureCollection', features=rows), indent=2))
    print(f'{len(rows)} OSM ways in {output}')
