"""Illustrated station histories for the Anglo-Scottish corridor."""
from html import escape
import json
import math
import re
from zipfile import ZipFile

import gallery
from station_pages import page

REFERENCES = {
    'edinburgh-waverley': ('Network Rail · Waverley history', 'https://www.networkrail.co.uk/who-we-are/our-history/iconic-infrastructure/the-history-of-edinburgh-waverly-station/'),
    'manchester-oxford-road': ('Historic England · listing', 'https://historicengland.org.uk/listing/the-list/list-entry/1255053'),
    'golborne-south': ('Disused Stations · photographs and records', 'https://www.disused-stations.org.uk/g/golborne_south/index.shtml'),
    'patricroft': ('Historic England · monument record', 'https://historicengland.org.uk/listing/heritage-gateway/results/record/0d636742-8028-4a8c-8b7c-e1f9aaf2d338/78fc376a-3d34-47df-a2d6-f7dc4b157b52'),
}


def maps(site, target):
    p = site['properties']
    key = p['id']
    old = 'media/' + p['archive'] if p.get('archive') else 'survey/' + key
    if not (target / (old + '.webp')).is_file() or not (target / f'modern/{key}.svg').is_file():
        raise ValueError(key)
    lon, lat = site['geometry']['coordinates']
    # Both layers use the same square of four z16 XYZ tiles.
    x = (lon + 180) * 65536 / 360
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) * 32768
    left, top = [(v - round(v) + 1) * 50 for v in (x, y)]
    return f'''<div class="survey" style="--split:50%">
      <img src="../modern/{key}.svg" alt="Modern railway and surrounding streets">
      <img class="historic" src="../{old}.webp" alt="Historic six-inch Ordnance Survey">
      <span style="left:{left:.2f}%;top:{top:.2f}%"></span></div>
    <div class="ends"><strong>Historic OS</strong><strong>Today</strong></div>
    <input aria-label="Historic map coverage" type="range" value="50"
      oninput="document.querySelector('.survey').style.setProperty('--split',this.value+'%')">
    <small>Slide to compare · Red ring marks the approximate station site. Dark lines show modern railways.</small>
    <p><a href="../{old}.webp">Full survey</a> ·
    <a href="https://maps.nls.uk/geo/explore/#zoom=16&amp;lat={lat}&amp;lon={lon}">Explore historic sheets</a> ·
    <a href="https://www.openstreetmap.org/#map=16/{lat}/{lon}">Modern street map</a></p>
    <small>OS six-inch second edition mosaic, survey dates vary. Reproduced with the permission of the
    <a href="https://maps.nls.uk/">National Library of Scotland</a>.
    Modern diagram © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>
    via <a href="https://openfreemap.org/">OpenFreeMap</a>. Minor features are simplified.</small>'''


def build(folder, target, sites):
    photos = json.loads((folder / 'photos.json').read_text())
    notes = json.loads((folder / 'histories.json').read_text())
    for group in ('survey', 'modern', 'photos'):
        dest = target / group
        dest.mkdir()
        for path in folder.glob(group + '-*.zip'):
            with ZipFile(path) as z:
                for name in z.namelist():
                    if not re.fullmatch(r'[a-z0-9.-]+[.](webp|svg)', name) or (dest / name).exists():
                        raise ValueError(name)
                    (dest / name).write_bytes(z.read(name))
    pages = target / 'stations'
    pages.mkdir()
    for key, site in sites.items():
        p = site['properties']
        if p['kind'] == 'landmark':
            continue
        n = notes[key]
        name = escape(p['name'])
        status = ('Former station · ' + p['period'] if p['kind'] == 'former'
                  else 'Scheduled call · ' + p['time'] if p.get('time') else 'Open station · Along the route')
        section = f'<a href="../preston.html#{p["archive"]}">View in the Preston chapter</a>' if p.get('archive') else ''
        more = ''
        if key in REFERENCES:
            label, url = REFERENCES[key]
            more = f'<li><a href="{url}">{label}</a></li>'
        paragraphs = ''.join(f'<p>{escape(text)}</p>' for text in n['history'])
        body = f'''<article class="corridor"><small>Edinburgh → Manchester Airport</small>
        <h1>{name}</h1><small>{status}</small>
        <p><a class="map" href="../../../?region=anglo-scottish&amp;station={key}">Locate on the atlas ↗</a></p>
        <h2>{escape(n['heading'])}</h2>{paragraphs}
        {gallery.render(target, key, photos[key])}
        <h2>Then and now</h2><p>{escape(n['guide'])}</p>{maps(site, target)}
        {section}<h2>Sources and further reading</h2><ul>
        <li><a href="https://en.wikipedia.org/wiki/{n['source']}">{name} · station chronology and bibliography (Wikipedia)</a></li>
        {more}<li><a href="../preston.html">Preston to Manchester · route history and timetables</a></li>
        </ul><small>Each photograph links to its original record through the photographer’s credit.</small>
        </article>'''
        (pages / f'{key}.html').write_text(page(p['name'], body, 'anglo-scottish'))
