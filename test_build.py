import unittest
from catalogue import Catalogue, ROOT

DB = Catalogue(ROOT)
from liverpool import network, project


class AtlasTests(unittest.TestCase):
    def test_electric_day(self):
        from replay import journeys
        runs = journeys(DB.timetables['mersey-1911'])
        self.assertEqual(len(runs), 230)
        self.assertLess(min(r['start'] for r in runs), 320)
        self.assertTrue(1440 < max(r['finish'] for r in runs) <= 1450)
        for r in runs:
            self.assertLess(r['start'], r['finish'])
            if r['hall']:
                self.assertTrue(r['start'] < r['hall'] < r['finish'])

    def test_profiles(self):
        CHANGES = DB.collections["liverpool"].events
        import tempfile
        from pathlib import Path
        import station_pages
        c = DB.collections['liverpool']
        sites = c.sites
        with tempfile.TemporaryDirectory() as tmp:
            station_pages.build(c, Path(tmp))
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
        c = DB.collections['liverpool']
        tracks = network(c.sites, c.routes)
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
            data = root / 'data'
            (data / 'routes').mkdir(parents=True)
            def feature(kind, key, coords, **props):
                return dict(type='Feature', properties=dict(id=key, name='Central', **props),
                            geometry=dict(type=kind, coordinates=coords))
            a, b = [13.4, 52.5], [13.5, 52.51]
            stations = [feature('Point', 'a', a, status='open'),
                        feature('Point', 'b', b, status='unknown')]
            (data/'places.geojson').write_text(json.dumps(dict(type='FeatureCollection', features=stations)))
            route = feature('LineString', 'local', [a,b], stops=['a','b'], period='current')
            (data/'routes/local.geojson').write_text(json.dumps(route))
            for slug in ('example-one', 'example-two'):
                folder = root / 'regions' / slug
                folder.mkdir(parents=True)
                (folder/'region.json').write_text(json.dumps({'name': slug}))
                config = dict(schema=1, routes=['local'], places=[dict(id='a'), dict(id='b')])
                (folder/'collection.json').write_text(json.dumps(config))
            self.assertEqual(len(build(root)), 2)
            self.assertTrue((root / '_site/regions/example-two/routes.geojson').exists())
            stations[0]['properties']['name'] = 'Revised'
            (data/'places.geojson').write_text(json.dumps(dict(type='FeatureCollection', features=stations)))
            build(root)
            for path in (root/'_site/regions').glob('*/stations.geojson'):
                self.assertIn('Revised', path.read_text())
            config['places'].pop()
            (folder/'collection.json').write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, 'station references'):
                build(root)


class CorridorTests(unittest.TestCase):
    def test_anglo_scottish(self):
        import gzip
        import base64
        import json
        folder = ROOT / 'regions' / 'anglo-scottish'
        c = DB.collections['anglo-scottish']
        meta, sites, tracks = c.meta, c.sites, c.routes
        self.assertEqual(meta['type'], 'corridor')
        whole, north, south, trunk = [meta['sections'][i][1:] for i in meta['overview']]
        self.assertEqual(whole, [north[0], south[1]])
        self.assertEqual(north[1], south[0])
        self.assertEqual(list(sites)[north[1]], 'preston')
        self.assertEqual([list(sites)[i] for i in trunk], ['carstairs-junction', 'euxton-junction'])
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

    def test_highlands(self):
        import math
        region, service = (DB.collections[k] for k in ('lochaber', 'jacobite'))
        self.assertEqual(list(region.sites)[4:], list(service.sites))
        self.assertEqual(len(region.sites), 15)
        line = service.routes['mallaig']
        self.assertEqual(line, region.routes['mallaig'])
        self.assertEqual(line['properties']['stops'], list(service.sites))
        pts = line['geometry']['coordinates']
        self.assertEqual(pts[0], region.routes['lochaber-east']['geometry']['coordinates'][-1])
        def metres(a,b):
            return math.hypot((a[0]-b[0])*60800,(a[1]-b[1])*111200)
        self.assertLess(min(metres(p,[-5.431914,56.876285]) for p in pts), 30)
        self.assertAlmostEqual(sum(metres(a,b) for a,b in zip(pts,pts[1:])), 67000, delta=1000)
        trips = service.timetables['jacobite-2027']['services']
        self.assertEqual([s['times'] for s in trips], [[615,745,850,963],[770,906,1020,1132]])

    def test_network(self):
        groups = {category: {key for key,c in DB.collections.items() if c.meta['category'] == category}
                  for category in ('lines','regions','routes')}
        self.assertEqual(groups, dict(lines={'east-coast','west-coast','liverpool-manchester','overhead'},
                         regions={'liverpool','preston-manchester','lochaber'}, routes={'anglo-scottish','jacobite'}))
        west = DB.collections['west-coast']
        self.assertEqual(list(west.sites), west.routes['wcml']['properties']['stops'])
        self.assertEqual(list(west.sites)[::47], ['london-euston','glasgow-central'])
        track = west.routes['wcml']['geometry']['coordinates']
        trunk = DB.routes['bolton']['geometry']['coordinates'][170:1371][::-1]
        i = track.index(trunk[0])
        self.assertEqual(track[i:i+len(trunk)], trunk)
        local = DB.collections['preston-manchester']
        self.assertTrue(local.sites.keys() < DB.collections['anglo-scottish'].sites.keys())
        self.assertNotIn('edinburgh-waverley',local.sites)
        for line in local.routes.values():
            self.assertEqual(line['properties']['stops'][-1], 'manchester-airport')

    def test_east_coast(self):
        from math import dist
        c = DB.collections["east-coast"]
        track = c.routes["ecml"]
        self.assertEqual(list(c.sites), track["properties"]["stops"])
        self.assertEqual(len(c.sites), 53)
        self.assertEqual(list(c.sites)[-1], "london-kings-cross")
        self.assertEqual(c.sites["edinburgh-waverley"]["properties"]["profileCollection"], "anglo-scottish")
        points = track["geometry"]["coordinates"]
        self.assertGreater(len(points), 900)
        indices = [min(range(len(points)), key=lambda i: dist(points[i], f["geometry"]["coordinates"]))
                   for f in c.sites.values()]
        self.assertEqual(indices, sorted(set(indices)))

    def test_historical_readers(self):
        import histories, tempfile, json
        from pathlib import Path
        images = json.loads((histories.DATA/'images.json').read_text())
        for src,caption,url,author,licence in images.values():
            self.assertTrue((ROOT/'web'/src).is_file())
            self.assertTrue(caption and author and licence and url.startswith('https://commons.wikimedia.org/'))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            histories.build(out, DB)
            contents = ''
            for region in histories.LINES:
                folder = out/'regions'/region
                guide = (folder/'history.html').read_text()
                contents += guide
                for key in DB.collections[region].sites:
                    self.assertIn(f'stations/{key}.html',guide)
                    page = (folder/'stations'/(key+'.html')).read_text()
                    self.assertIn('Sources for this account',page)
                    self.assertIn('figcaption',page)
                    contents += page
            for path,*_ in images.values():
                self.assertIn(path,contents)
        fares = histories.fares()
        self.assertEqual(len(fares),16)
        self.assertEqual(fares['huyton'],('Huyton Lane Gate',12,36))
        self.assertEqual(set(fares)-DB.collections['liverpool-manchester'].sites.keys(),set())

    def test_heritage_services(self):
        for key in ('overhead', 'liverpool-manchester'):
            c = DB.collections[key]
            self.assertEqual(list(c.sites), c.routes[key]['properties']['stops'])
            self.assertEqual(set(c.sites), set(c.meta['stationSources']))
            self.assertEqual(len(c.timetables), 1)
        dates = DB.collections['overhead'].meta['years']
        self.assertEqual([sum(a <= y <= b for a,b in dates.values())
                          for y in (1893, 1902, 1910, 1956)], [13, 17, 16, 16])
        self.assertEqual(DB.timetables['dock-runs']['duration'], {'1902':22, '1910':28})
        table = DB.timetables['march-1831']
        self.assertEqual(table['weekday'][1][-1], 17*60+30)
        self.assertEqual(table['marketManchester'][1][-1], 18*60)
        self.assertEqual(table['sunday'], [[480,1020],[420,1080]])

    def test_guide_directories(self):
        import portraits
        rows = portraits.catalogue()
        for topic in ('companies', 'trains'):
            guides = [r for r in rows if r['kind'] == topic]
            self.assertEqual({k for r in guides for k in r['maps']}, set(DB.collections))
            self.assertEqual(len({r['href'] for r in guides}), len(guides))
            for row in guides:
                self.assertNotIn('../', row['illustration'])
                if row['illustration']:
                    self.assertIn('figcaption', row['illustration'])

    def test_individual_histories(self):
        import portraits, tempfile
        from pathlib import Path
        records = portraits.records()
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            portraits.build(stage, DB)
            self.assertEqual(len(records), 71)
            for key, row in records.items():
                html = (stage / row['href']).read_text()
                self.assertIn('id="coverageMap"', html)
                self.assertEqual(html.split('id="identity"')[0].count('<figure>'),len(row['photos']))
                self.assertEqual(len(row['events']),3)
                self.assertTrue(row['colours'])
                self.assertTrue(set(row['related']) <= records.keys())
                for leg in row['legs']:
                    self.assertGreater(len(portraits.route(DB,leg)['points']),1)
                for image in row['photos']:
                    path = portraits.media()[image][0]
                    if not path.startswith('regions/'):
                        self.assertTrue((ROOT / 'web' / path).is_file())

    def test_atlas_navigator(self):
        import directory, navigator, railway_guides, json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            stage = Path(folder)
            directory.build(stage, DB)
            for key in DB.collections:
                target = stage / 'regions' / key
                target.mkdir(parents=True)
                railway_guides.build(key, target)
            navigator.build(stage)
            names, entries = json.loads((stage / 'navigator.json').read_text())
            self.assertEqual(set(names), set(DB.collections))
            self.assertEqual(sum(row[1] == 'Station' and bool(row[3]) for row in entries), 244)
            sections = [row[2].split('#') for row in entries if '#' in row[2]]
            self.assertTrue(sections)
            for path, anchor in sections:
                html = (stage / path).read_text()
                self.assertIn('id="' + anchor + '"', html)
                self.assertEqual(html.count('../../navigator.js'), 1)

    def test_shared_directory(self):
        import directory
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            directory.build(out, DB)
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
            self.assertEqual(len(rows), 302)
            self.assertEqual(len(corridor), 47)
            self.assertEqual(sum(r['state']!='open' for r in corridor.values()), 6)
            self.assertEqual(corridor['Patricroft']['routes'], ['wigan'])
            self.assertEqual(corridor['Slateford']['crs'], 'SLA')
            self.assertEqual(corridor['Deansgate']['routes'], ['bolton','wigan'])
            self.assertEqual(len({r["id"] for r in rows}), 244)
            for row in rows:
                self.assertTrue(row['routes'])
                if row['state']=='open':
                    self.assertRegex(row['crs'], r'^[A-Z]{3}$')


class MigrationTests(unittest.TestCase):
    def test_database_and_published_assets(self):
        from build import publish_collection
        from contextlib import closing
        from pathlib import Path
        import database
        import json
        import sqlite3
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            database.export(DB, root / 'atlas.sqlite')
            with closing(sqlite3.connect(root / 'atlas.sqlite')) as conn:
                self.assertEqual(conn.execute('PRAGMA foreign_key_check').fetchall(), [])
                for table, count in [('places', 250), ('profiles', 99), ('routes', 16),
                                     ('events', sum(len(v) for v in DB.events.values())), ('photos', 261)]:
                    self.assertEqual(conn.execute(f'SELECT count(*) FROM {table}').fetchone()[0], count)
            for name, c in DB.collections.items():
                dest = root / name
                publish_collection(c, dest)
                for layer in ('stations', 'routes'):
                    self.assertEqual(json.loads((dest / f'{layer}.geojson').read_text()), c.layer(layer))
                for key, p in c.profiles.items():
                    if p['collection'] != name:
                        continue
                    page = (dest / 'stations' / f'{key}.html').read_text()
                    events = c.events[key]
                    self.assertGreaterEqual(len(events), 2)
                    self.assertEqual(page.count('data-site='), len(events))
                    self.assertIn('id="timeline"', page)
                    self.assertIn('id="sources"', page)
                    self.assertIn('class="diagram"', page)
                    self.assertIn('id="photos"', page)
                    for photo in p['photos']:
                        self.assertTrue((dest / photo['path']).is_file())
                        self.assertIn(photo['path'], page)
                    self.assertIn('Historic map coverage', page)
                    self.assertTrue((dest / 'modern' / f'{key}.svg').is_file())
                    self.assertIn('id="archive"', page)
                    self.assertIn('Stations.pdf#page=', page)
                    self.assertEqual(page.count('class="enlarge"'),len(p['photos']))
            runs = json.loads((root / 'liverpool/electric.json').read_text())['runs']
            self.assertEqual(len(runs), 230)

    def test_timeline_evidence(self):
        from station_changes import diagram
        self.assertEqual(DB.events.keys(), DB.profiles.keys())
        self.assertEqual(len(DB.events['blundellsands-crosby']), 4)
        self.assertIsNone(DB.events['birkdale'][0]['latlon'])
        self.assertEqual([event['layout'] for event in DB.events['manchester-airport']],
                         ['2', '3', '3', '4'])
        for events in DB.events.values():
            for event in events:
                if 'layout' in event:
                    self.assertIn('<svg', diagram(event['layout']))

    def test_reuse_profile_from_another_map(self):
        from pathlib import Path
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'example'
            folder.mkdir()
            (folder/'region.json').write_text('{"name":"Example"}')
            stops = DB.routes['exchange']['properties']['stops']
            config = dict(schema=1, routes=['exchange'], places=[dict(id=k) for k in stops])
            path = folder / 'collection.json'
            path.write_text(json.dumps(config))
            c = DB.resolve(folder)
            self.assertIs(c.profiles['sandhills'], DB.profiles['sandhills'])
            self.assertEqual(c.sites['sandhills']['properties']['profileCollection'], 'liverpool')
            self.assertNotIn('profileCollection', DB.places['sandhills']['properties'])
            config['places'][0]['name'] = 'Accidental override'
            path.write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, 'override'):
                DB.resolve(folder)
