"""Build static, shareable station profiles from the Liverpool atlas."""
from html import escape
from urllib.parse import quote
from guide import chapters
from plates import records

STATUS = {'open':'Open', 'remains':'Closed · remains recorded',
          'demolished':'Closed · demolished', 'unknown':'Closed · remains unconfirmed'}
ARTICLES = {'liverpool-central-high-level':'Liverpool_Central', 'garston':'Garston',
            'seaforth-litherland':'Seaforth_&_Litherland',
            'blundellsands-crosby':'Blundellsands_&_Crosby'}
PHOTOS = {'liverpool-exchange':0, 'moorfields':2, 'headbolt-lane':3}


def source(key, name):
    title = ARTICLES.get(key, name.replace(' & ', ' and ').replace(' ', '_'))
    suffix = '_(Merseyside)' if key in ('waterloo','walton','garston') else ''
    return 'https://en.wikipedia.org/wiki/' + quote(title) + '_railway_station' + suffix


def page(title, body):
    return f'''<!doctype html><html lang="en-GB"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Railway Atlas</title><link rel="stylesheet" href="../../../stations.css">
<header><a href="../../../?region=liverpool">← Railway Atlas</a><a href="../">History</a></header>
<main>{body}</main></html>'''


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
        cards.append(f'''<a href="{key}.html" data-state="{status}" data-lines="{' '.join(ids)}">
        <small>{year} · {STATUS[status]}</small>{name(key)}</a>''')
        chapter = (3 if key in ('kirkby','headbolt-lane','maghull-north','liverpool-south-parkway','garston')
                   else 2 if key in ('moorfields','liverpool-central','sandhills','hunts-cross')
                   else 1 if status != 'open' and key not in ('southport-lord-street','liverpool-central-high-level')
                   else 0)
        slug, _, _, title = chapters[chapter][:4]
        picture = ''
        if key in PHOTOS:
            index = PHOTOS[key]
            file, author, date, label = records[index][:4]
            picture = f'''<figure><img src="../archive/photo{index+1}.webp" alt="{label}">
            <figcaption>{label} · {date} · <a href="https://commons.wikimedia.org/wiki/File:{file}">{author}</a> ·
            <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a> · WebP copy</figcaption></figure>'''
        note = f'<p>{escape(p["note"])}</p>' if p['note'] else ''
        body = f'''<a href="./">← All stations</a><article><small>{STATUS[status]} · Key year {year}</small>
        <h1>{name(key)}</h1><p>{escape(story)}</p>{note}
        <a class="map" href="../../../?region=liverpool&amp;station={key}">Locate on the atlas ↗</a>
        {picture}<h2>Follow the railway</h2>
        <div>Adjacent sites in the atlas · selected stops across different years</div>
        {''.join(lines)}<footer><a href="../{slug}.html">{title} →</a>
        <a href="{source(key,p['name'])}">Station history ↗</a></footer></article>'''
        (out / (key+'.html')).write_text(page(p['name'], body), encoding='utf8')
    options = ''.join(f'<option value="{k}">{escape(r["properties"]["name"])}</option>' for k,r in routes.items())
    directory = f'''<small>Liverpool &amp; Merseyside</small><h1>Station stories</h1>
    <p>Explore the stations that shaped the railway. Each year marks an event in the station’s story.</p>
    <form onsubmit="return false"><input type="search" aria-label="Find a station" placeholder="Find a station">
    <select aria-label="Route"><option value="">All routes</option>{options}</select>
    <select aria-label="Status"><option value="">All stations</option><option value="open">Open</option>
    <option value="closed">Closed</option><option value="remains">Remains recorded</option>
    <option value="demolished">Demolished</option><option value="unknown">Remains unconfirmed</option></select>
    <button type="reset">Reset</button></form><output>{len(cards)} stations</output>
    <div class="cards">{''.join(cards)}</div>
    <script>
    const form=document.querySelector('form'),[search,route,statusField]=form.elements;
    const normal=s=>s.toLowerCase().replace(/&|\\band\\b|[^a-z0-9]/g,'');
    function update(){{
      let count=0;
      for(const a of document.querySelectorAll('.cards a')){{
        const state=a.dataset.state, filter=statusField.value;
        a.hidden=!(normal(a.textContent).includes(normal(search.value)) &&
          (!route.value||a.dataset.lines.split(' ').includes(route.value)) &&
          (!filter||filter===state||(filter==='closed'&&state!=='open')));
        if(!a.hidden)count++;
      }}
      document.querySelector('output').textContent=count?count+(count===1?' station':' stations'):'No matches. Try another name or reset the filters.';
    }}
    form.oninput=update;form.onreset=()=>setTimeout(update);window.onpageshow=update;
    </script>'''
    (out / 'index.html').write_text(page('Station stories',directory), encoding='utf8')
