"""Build the atlas search index and attach the shared launcher."""
import json
import re
from html import unescape

import railway_guides


def build(stage):
    directory = json.loads((stage / 'directory.json').read_text())
    entries = []

    def add(title, kind, path, region='', keywords='', image=''):
        entries.append([title, kind, path, region, keywords, image])

    add('Railway Atlas', 'Map', './', '', 'home collections')
    for page in ('lines', 'regions', 'routes'):
        add(page.title(), 'Map', page + '.html', '', 'collections network')
    for topic in ('Companies', 'Trains'):
        add(topic, topic, topic.lower() + '.html', '', 'directory history')
    add('All stations', 'Station', 'stations.html', '', 'directory')
    for key, info in directory['collections'].items():
        add(info['name'], 'Map', '?region=' + key, key, 'network route ' + info['subtitle'])
        if key == 'jacobite':
            add('Glenfinnan Viaduct', 'Map', '?region=jacobite&focus=viaduct', key,
                'Harry Potter Hogwarts Express Glenfinan steam train West Highland Line', 'highlands/wh25.webp')
        for section, title in info['views'].items():
            add(title, 'Map', f'?region={key}&section={section}', key, 'journey section')
    if (stage / "guides.json").exists():
        for row in json.loads((stage / "guides.json").read_text()):
            add(row["title"], row["kind"].title(), row["href"], row["maps"][0], row["date"]+" "+row["copy"])
    for file in sorted(stage.rglob('*.html')):
        path = file.relative_to(stage)
        html = file.read_text()
        root = '../' * (len(path.parts) - 1)
        script = f'<script defer src="{root}navigator.js"></script>'
        html = re.sub(r'(<title\b)', script + r'\1', html, count=1, flags=re.I)
        file.write_text(html)
        if len(path.parts) != 3 or path.parts[0] != 'regions':
            continue
        key = path.parts[1]
        guide = railway_guides.pages.get((key, file.stem))
        if guide:
            title, _, rows = guide
            kind = file.stem.title()
            add(title, kind, str(path), key)
            for year, heading, copy, photo, *_ in rows:
                image = ''
                if photo:
                    src = railway_guides.pictures[photo][0]
                    image = str((file.parent / src).resolve().relative_to(stage.resolve()))
                add(year + ' · ' + heading, kind, str(path) + '#y' + year[:4],
                    key, copy, image)
        else:
            title = re.search(r'<title>(.*?)</title', html, re.S | re.I)
            if title:
                label = re.split(r' [·|] Railway Atlas', unescape(title[1]))[0]
                add(label, 'History', str(path), key, {
                    '1911': 'replay timetable trains', 'explorer': 'interactive map',
                    'preston': 'Wigan Bolton', 'link': 'Moorfields Exchange',
                }.get(file.stem, ''))
    indexed = set()
    for row in directory['records']:
        if row['id'] in indexed:
            continue
        indexed.add(row['id'])
        key = row['region']
        routes = directory['collections'][key]['routes']
        tags = [row.get('alias',''), row['crs'], row['state'], *(routes.get(r, r) for r in row['routes'])]
        add(row['name'], 'Station', row['link'], key, ' '.join(filter(None, tags)), row['image'])
    names = {k: v['name'] for k, v in directory['collections'].items()}
    (stage / 'navigator.json').write_text(json.dumps([names, entries], ensure_ascii=False))
