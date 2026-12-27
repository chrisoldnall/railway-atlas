"""Illustrated station histories for the Anglo-Scottish corridor."""
from html import escape
from catalogue import pictures
from station_media import maps, unpack

import gallery
from station_pages import profile_page

REFERENCES = {
    'edinburgh-waverley': ('Network Rail · Waverley history', 'https://www.networkrail.co.uk/who-we-are/our-history/iconic-infrastructure/the-history-of-edinburgh-waverly-station/'),
    'manchester-oxford-road': ('Historic England · listing', 'https://historicengland.org.uk/listing/the-list/list-entry/1255053'),
    'golborne-south': ('Disused Stations · photographs and records', 'https://www.disused-stations.org.uk/g/golborne_south/index.shtml'),
    'patricroft': ('Historic England · monument record', 'https://historicengland.org.uk/listing/heritage-gateway/results/record/0d636742-8028-4a8c-8b7c-e1f9aaf2d338/78fc376a-3d34-47df-a2d6-f7dc4b157b52'),
}


def build(c, target):
    folder, notes, sites = c.folder, c.profiles, c.sites
    unpack(folder, target, ('survey', 'modern', 'photos', 'details'))
    pages = target / 'stations'
    pages.mkdir()
    for key, site in sites.items():
        p = site['properties']
        if p['kind'] == 'landmark':
            continue
        n = notes[key]
        name = escape(p['name'])
        section = f'<a href="../preston.html#{p["archive"]}">View in the Preston chapter</a>' if p.get('archive') else ''
        more = ''
        if key in REFERENCES:
            label, url = REFERENCES[key]
            more = f'<li><a href="{url}">{label}</a></li>'
        paragraphs = ''.join(f'<p>{escape(text)}</p>' for text in n['history'])
        url = 'https://en.wikipedia.org/wiki/' + n['source']
        survey = f"""<div id="survey"><h2>Then and now</h2>
        <p>{escape(n['guide'])}</p>{maps(site, target)}{section}</div>"""
        sources = f"""<h2 id="sources">Sources and further reading</h2><ul>
        <li><a href="{url}">{name} · station chronology and bibliography (Wikipedia)</a></li>
        {more}<li><a href="../preston.html">Preston to Manchester · route history and timetables</a></li>
        </ul><small>Each photograph links to its original record through the photographer’s credit.</small>"""
        html = profile_page(c, key, url, f'<h2>{escape(n["heading"])}</h2>{paragraphs}',
                            gallery.render(target, key, pictures(n, detail=False)), sources, survey=survey)
        (pages / f'{key}.html').write_text(html, encoding='utf8')
