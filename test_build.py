import unittest
from build import region, ROOT
from liverpool import network, project


class AtlasTests(unittest.TestCase):
    def test_electric_day(self):
        from replay import journeys
        runs = journeys()
        self.assertEqual(len(runs), 230)
        self.assertLess(min(r['start'] for r in runs), 320)
        self.assertTrue(1440 < max(r['finish'] for r in runs) <= 1450)
        for r in runs:
            self.assertLess(r['start'], r['finish'])
            if r['hall']:
                self.assertTrue(r['start'] < r['hall'] < r['finish'])

    def test_profiles(self):
        from station_changes import CHANGES
        import tempfile
        from pathlib import Path
        import station_pages
        folder = ROOT / "regions" / "liverpool"
        _, sites, routes = region(folder)
        with tempfile.TemporaryDirectory() as tmp:
            station_pages.build(folder, Path(tmp), sites, routes)
            profiles = Path(tmp) / "stations"
            directory = (profiles / "index.html").read_text()
            self.assertTrue(CHANGES.keys() <= sites.keys())
            for key in sites:
                self.assertIn(f'href="{key}.html"', directory)
                page = (profiles / (key + ".html")).read_text()
                if key in CHANGES:
                    self.assertEqual(page.count('data-site='), len(CHANGES[key]))
                if key == 'blundellsands-crosby':
                    self.assertEqual(page.count('data-site="3"'), 2)
                self.assertIn(f'station={key}"', page)
                self.assertIn('class="line"', page)
                self.assertIn('class="enlarge"', page)
                self.assertIn('class="ledger"', page)
                self.assertIn('id="ref-2"', page)
                self.assertEqual('class="schedule"' in page,
                                 sites[key]['properties']['status'] == 'open')
                self.assertIn('https://commons.wikimedia.org/wiki/File:', page)

    def test_projection(self):
        x, y = project((-2.911926, 53.428724))
        self.assertAlmostEqual(x, 367.2, places=2)
        self.assertAlmostEqual(y, 785.1, places=2)
        with self.assertRaises(ValueError):
            project((53.43, -2.91))

    def test_stations(self):
        tracks = network(*region(ROOT / "regions" / "liverpool")[1:])
        stops = [[p[2] for p in row if len(p) > 2] for row in tracks]
        self.assertEqual(len(set(sum(stops, []))), 52)
        self.assertEqual(len(set(sum(stops[1:5], []))), 37)
        self.assertEqual(stops[-1], ['Liverpool Exchange', 'Sandhills'])
        self.assertEqual(stops[1][-3:], ['Liverpool Central', 'Moorfields', 'Sandhills'])
        for row in stops[2:5]:
            self.assertEqual(row[0], 'Sandhills')


class ExpansionTests(unittest.TestCase):
    def test_region_discovery(self):
        import json
        import tempfile
        from pathlib import Path
        from build import build
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'web').mkdir()
            for slug in ('example-one', 'example-two'):
                folder = root / 'regions' / slug
                folder.mkdir(parents=True)
                (folder / 'region.json').write_text(json.dumps({'name': slug}))
                def feature(kind, key, coords, **props):
                    return dict(type='Feature', properties=dict(id=key, name='Central', **props),
                                geometry=dict(type=kind, coordinates=coords))
                a, b = [13.4, 52.5], [13.5, 52.51]
                stations = [feature('Point', 'a', a, status='open'),
                            feature('Point', 'b', b, status='unknown')]
                routes = [feature('LineString', 'local', [a,b], stops=['a','b'], period='current')]
                for name, rows in [('stations', stations), ('routes', routes)]:
                    (folder / (name+'.geojson')).write_text(json.dumps(dict(type='FeatureCollection', features=rows)))
            self.assertEqual(len(build(root)), 2)
            self.assertTrue((root / '_site/regions/example-two/routes.geojson').exists())
            (folder / 'stations.geojson').write_text(json.dumps(dict(type='FeatureCollection', features=stations[:1])))
            with self.assertRaisesRegex(ValueError, 'station references'):
                build(root)


class CorridorTests(unittest.TestCase):
    def test_anglo_scottish(self):
        import gzip
        import base64
        import json
        folder = ROOT / 'regions' / 'anglo-scottish'
        meta, sites, tracks = region(folder)
        self.assertEqual(meta['type'], 'corridor')
        self.assertEqual(len(meta['sections']), 7)
        self.assertEqual(len([s for s in sites.values() if s['properties']['time']]), 12)
        for route in tracks.values():
            path = route['geometry']['coordinates']
            indices = []
            for key in route['properties']['stops']:
                point = sites[key]
                index = point['properties']['index'] if key != 'preston' or route['properties']['id']=='bolton' else 0
                indices.append(index)
                x,y = point['geometry']['coordinates']
                u,v = path[index]
                self.assertLess(abs(x-u)+abs(y-v), 0.0001)
            self.assertEqual(indices, sorted(set(indices)))
        data = json.loads(gzip.decompress(base64.b64decode((folder/'land.b64').read_bytes())))
        self.assertTrue(data['ocean'] and data['motorway'])

    def test_lancashire_archive(self):
        import re
        folder = ROOT / 'regions' / 'anglo-scottish' / 'story'
        chapter = (folder / 'preston.html').read_text()
        photos = set(re.findall(r'src="media/([^"]+.webp)"',chapter)) - {'Coppull.webp'}
        self.assertEqual(len(photos),4)
        for name in photos | {s+'.webp' for s in ('Coppull','Golborne','Standish','Lostock','Agecroft','Pendleton','Bolton','Wigan')}:
            data = (folder/'media'/name).read_bytes()
            self.assertEqual(data[8:12],b'WEBP')

    def test_shared_directory(self):
        import directory
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            datasets = [region(ROOT/'regions'/k) for k in ('liverpool','anglo-scottish')]
            directory.build(out, datasets, ROOT)
            rows = json.loads((out/'directory.json').read_text())['records']
            self.assertEqual(sum(r['region']=='liverpool' for r in rows), 52)
            corridor = {r['name']:r for r in rows if r['region']=='anglo-scottish'}
            self.assertNotIn('Shap Summit', corridor)
            self.assertEqual(set(corridor['Preston']['routes']), {'bolton','wigan'})
            self.assertEqual(corridor['Eccles']['routes'], ['wigan'])
            self.assertEqual(corridor['Chorley']['routes'], ['bolton'])
            for record in corridor.values():
                self.assertTrue(record['link'].startswith('regions/anglo-scottish/stations/'))
                self.assertTrue(record['image'] and record['os'])
            self.assertEqual(len(rows), 99)
            self.assertEqual(len(corridor), 47)
            self.assertEqual(sum(r['state']!='open' for r in corridor.values()), 6)
            self.assertEqual(corridor['Patricroft']['routes'], ['wigan'])
            self.assertEqual(corridor['Slateford']['crs'], 'SLA')
            self.assertEqual(corridor['Deansgate']['routes'], ['bolton','wigan'])
            self.assertEqual(len({r['link'] for r in rows}), len(rows))
            for row in rows:
                self.assertTrue(row['routes'])
                if row['state']=='open':
                    self.assertRegex(row['crs'], r'^[A-Z]{3}$')
