from station_changes import timeline
"""Build static, shareable station profiles from the Liverpool atlas."""
from html import escape
from urllib.parse import quote
from guide import chapters
import json
from gallery import render
from chronicle import read_chapters, history

STATUS = {'open':'Open', 'remains':'Closed · remains recorded',
          'demolished':'Closed · demolished', 'unknown':'Closed · remains unconfirmed'}
ARTICLES = {'liverpool-central-high-level':'Liverpool_Central', 'garston':'Garston',
            'seaforth-litherland':'Seaforth_&_Litherland',
            'blundellsands-crosby':'Blundellsands_&_Crosby'}
def source(key, name):
    title = ARTICLES.get(key, name.replace(' & ', ' and ').replace(' ', '_'))
    suffix = '_(Merseyside)' if key in ('waterloo','walton','garston') else ''
    return 'https://en.wikipedia.org/wiki/' + quote(title) + '_railway_station' + suffix


def page(title, body):
    assets = ''
    if 'id="timeline"' in body:
        assets = """<link rel="stylesheet" href="../../../vendor/leaflet.css">
        <script defer src="../../../vendor/leaflet.js"></script>
        <script defer src="../../../atlas.js?v=9"></script>
        <script defer src="../../../changes.js"></script>"""
    return f'''<!doctype html><html lang="en-GB"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{assets}<title>{escape(title)} · Railway Atlas</title><link rel="stylesheet" href="../../../stations.css?v=9">
<header><a href="../../../?region=liverpool">← Railway Atlas</a><a href="../">History</a></header>
<main>{body}</main>
<dialog><button autofocus>Close ×</button><img alt=""><div></div></dialog>
<script>
const viewer=document.querySelector('dialog');
viewer.querySelector('button').onclick=()=>viewer.close();
for(const link of document.querySelectorAll('.enlarge')) link.onclick=event=>{{
 if(!viewer.showModal || event.ctrlKey || event.metaKey)return;
 event.preventDefault();
 const image=viewer.querySelector('img');
 image.src=link.href;image.alt=link.querySelector('img').alt;
 viewer.querySelector('div').textContent=link.closest('figure').querySelector('small').textContent+' · '+image.alt;
 viewer.showModal();
}};
</script></html>'''


def build(folder, target, sites, routes):
    out = target / 'stations'
    out.mkdir()
    stories = {}
    for row in (folder / 'history.txt').read_text(encoding='utf8').splitlines():
        key, year, story = row.split('|')
        if key in stories or not year.isdigit() or not story.strip():
            raise ValueError(row)
        stories[key] = year, story
    if stories.keys() != sites.keys():
        raise ValueError(stories.keys() ^ sites.keys())

    def name(k):
        return escape(sites[k]['properties']['name'])

    def neighbour(k):
        return f'<a href="{k}.html">{name(k)}</a>'

    archive = json.loads((folder / "photos.json").read_text(encoding="utf8"))
    if archive.keys() != sites.keys():
        raise ValueError("Station and photo IDs differ")
    essays = read_chapters(folder, sites)
    cards = []
    for key in sorted(sites, key=name):
        p = sites[key]['properties']
        status = p['status']
        year, story = stories[key]
        lines = []
        ids = []
        for route, feature in routes.items():
            r = feature['properties']
            stops = r['stops']
            if key not in stops:
                continue
            ids.append(route)
            j = stops.index(key)
            left = neighbour(stops[j-1]) if j else ''
            right = neighbour(stops[j+1]) if j+1 < len(stops) else ''
            lines.append(f'''<section class="{r['period']}"><b>{escape(r['name'])}</b>
            <div class="line"><span>{left}</span><strong>{name(key)}</strong><span>{right}</span></div></section>''')
        pictures = archive[key]
        count = len(pictures)
        years = ' → '.join(str(pic[0]) for pic in pictures)
        preview = pictures[-1][1]
        cards.append(f'''<a href="{key}.html" data-state="{status}" data-count="{count}" data-earliest="{pictures[0][0]}" data-lines="{' '.join(ids)}">
        <img loading="lazy" src="../{preview}" alt=""><small>{STATUS[status]}</small>{name(key)}
        <small class="years">{'Compare' if count==2 else 'Photograph'} · {years}</small></a>''')
        chapter = (3 if key in ('kirkby','headbolt-lane','maghull-north','liverpool-south-parkway','garston')
                   else 2 if key in ('moorfields','liverpool-central','sandhills','hunts-cross')
                   else 1 if status != 'open' and key not in ('southport-lord-street','liverpool-central-high-level')
                   else 0)
        slug, _, _, title = chapters[chapter][:4]
        lead, narrative, bibliography = history(key, sites, pictures, essays[key], source)
        picture = render(folder, key, pictures)
        note = f'<p>{escape(p["note"])}</p>' if p['note'] else ''
        body = f'''<a href="./">← All stations</a><article><small>{STATUS[status]} · Key year {year}</small>
        <h1>{name(key)}</h1><p>{escape(story)} {lead}</p>
        <a class="map" href="../../../?region=liverpool&amp;station={key}">Locate on the atlas ↗</a>
        {timeline(key, sites[key], source(key,p['name']))}
        {narrative}{picture}{note}<h2>Follow the railway</h2>
        <div>Adjacent sites in the atlas · selected stops across different years</div>
        {''.join(lines)}{bibliography}<footer><a href="../{slug}.html">{title} →</a>
        <a href="#">Back to top ↑</a></footer></article>'''
        (out / (key+'.html')).write_text(page(p['name'], body), encoding='utf8')
    options = ''.join(f'<option value="{k}">{escape(r["properties"]["name"])}</option>' for k,r in routes.items())
    directory = f'''<small>Liverpool &amp; Merseyside</small><h1>Station stories</h1>
    <p>Explore the stations that shaped the railway. Select a station to enlarge the photographs, read its history and locate it on the map. Dates refer to the photographs.</p>
    <a href="../1911.html">Watch the 1911 trains</a> · <a href="blundellsands-crosby.html#timeline">Trace Crosby’s three sites</a>
    <form onsubmit="return false"><input type="search" aria-label="Find a station" placeholder="Find a station">
    <select aria-label="Route"><option value="">All routes</option>{options}</select>
    <select aria-label="Status"><option value="">All stations</option><option value="open">Open</option>
    <option value="closed">Closed</option><option value="remains">Remains recorded</option>
    <option value="demolished">Demolished</option><option value="unknown">Remains unconfirmed</option></select>
    <select aria-label="Photographs"><option value="">All photographs</option><option value="2">Compare two dates</option><option value="archive">Compare with pre-1990</option><option value="1">Single views</option></select>
    <button type="reset">Reset</button></form><output>{len(cards)} stations</output>
    <div class="cards">{''.join(cards)}</div>
    <script>
    const form=document.querySelector('form'),[search,route,statusField,photos]=form.elements;
    const normal=s=>s.toLowerCase().replace(/&|\\band\\b|[^a-z0-9]/g,'');
    function update(){{
      let count=0;
      for(const a of document.querySelectorAll('.cards a')){{
        const state=a.dataset.state, filter=statusField.value;
        a.hidden=!((!photos.value||photos.value===a.dataset.count||(photos.value==="archive"&&a.dataset.count==="2"&&Number(a.dataset.earliest)<1990)) && normal(a.textContent).includes(normal(search.value)) &&
          (!route.value||a.dataset.lines.split(' ').includes(route.value)) &&
          (!filter||filter===state||(filter==='closed'&&state!=='open')));
        if(!a.hidden)count++;
      }}
      document.querySelector('output').textContent=count?count+(count===1?' station':' stations'):'No matches. Try another name or reset the filters.';
    }}
    const initial=new URLSearchParams(location.search).get('photos');
    if(['archive','1','2'].includes(initial))photos.value=initial;
    form.oninput=update;form.onreset=()=>setTimeout(update);window.onpageshow=update;
    </script>'''
    (out / 'index.html').write_text(page('Station stories',directory), encoding='utf8')
