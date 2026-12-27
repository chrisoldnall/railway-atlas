from station_changes import timeline
"""Build static, shareable station profiles from the Liverpool atlas."""
from html import escape
from urllib.parse import quote
from guide import chapters
from catalogue import pictures as photo_rows
from gallery import render, credit
from station_media import maps, unpack
from chronicle import history

STATUS = {'open':'Open', 'remains':'Closed · remains recorded',
          'demolished':'Closed · demolished', 'unknown':'Closed · remains unconfirmed'}
ARTICLES = {'liverpool-central-high-level':'Liverpool_Central', 'garston':'Garston',
            'seaforth-litherland':'Seaforth_&_Litherland',
            'blundellsands-crosby':'Blundellsands_&_Crosby'}
def source(key, name):
    title = ARTICLES.get(key, name.replace(' & ', ' and ').replace(' ', '_'))
    suffix = '_(Merseyside)' if key in ('waterloo','walton','garston') else ''
    return 'https://en.wikipedia.org/wiki/' + quote(title) + '_railway_station' + suffix


def page(title, body, region='liverpool'):
    history = '../' if region == 'liverpool' else '../preston.html'
    assets = ''
    if 'id="timeline"' in body:
        assets = """<link rel="stylesheet" href="../../../vendor/leaflet.css">
        <script defer src="../../../vendor/leaflet.js"></script>
        <script defer src="../../../atlas.js?v=9"></script>
        <script defer src="../../../changes.js?v=3"></script>"""
    return f'''<!doctype html><html lang="en-GB"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{assets}<title>{escape(title)} · Railway Atlas</title><link rel="stylesheet" href="../../../stations.css?v=21">
<header><a href="../../../?region={region}">← Railway Atlas</a><a href="{history}">History</a><a href="../../../stations.html?region={region}">Stations</a></header>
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


def archive_feature(profile):
    record = profile.get('feature')
    if not record:
        return ''
    figures = []
    for year, path, caption, author, licence, url in photo_rows(profile, detail=True):
        figures.append(f"""<figure class="archive-print"><small>Archive detail · {year}</small>
        <a class="enlarge" href="../{escape(path)}" aria-label="Enlarge {escape(caption)}">
        <img loading="lazy" src="../{escape(path)}" alt="{escape(caption)}"><span aria-hidden="true">⤢</span></a>
        <figcaption>{escape(caption)}<small><a href="{escape(url)}">{escape(author)}</a>
        · {credit(licence)} · WebP copy</small></figcaption></figure>""")
    a, b = record['paragraphs']
    number = record['page']
    return f"""<div class="archive-story" id="archive">
      <small>From the archives</small><h2>{escape(record['heading'])}</h2>
      <p>{escape(a)}</p>{''.join(figures)}<p>{escape(b)}</p>
      <small>Further evidence · M. E. Quick, <a href="https://rchs.org.uk/wp-content/uploads/2023/09/Railway-Passenger-Stations.pdf#page={number}">Railway Passenger Stations in Great Britain, p. {number}</a>
      · Railway &amp; Canal Historical Society, edition 5.05</small></div>"""


def profile_page(c, key, url, narrative, gallery, sources, *, extra='', footer='', survey=''):
    """One station shell, regardless of the collection that owns its assets."""
    site = c.sites[key]
    p = site['properties']
    region = c.meta['id']
    info = [STATUS[p['status']]]
    if p.get('kind') == 'former':
        info = ['Former station', p['period']]
    if p.get('crs'):
        info.append(p['crs'])
    if p.get('time'):
        info.append('Scheduled call ' + p['time'])
    if 'year' in c.profiles[key]:
        info.append('Key year ' + c.profiles[key]['year'])
    compare = '<a href="#survey">Maps</a>' if survey else ''
    body = f"""<article class="profile corridor">
      <a class="crumb" href="../../../stations.html?region={region}">← {escape(c.meta['name'])}</a>
      <h1>{escape(p['name'])}</h1><small>{escape(' · '.join(info))}</small>
      <nav class="jump"><a class="map" href="../../../?region={region}&amp;station={key}">Locate on the atlas ↗</a>
      <a href="#timeline">Timeline</a><a href="#history">History</a>
      <a href="#archive">Archive</a><a href="#photos">Photos</a>{compare}<a href="#sources">Sources</a></nav>
      {archive_feature(c.profiles[key])}
      {timeline(key, site, url, c.events, region)}
      <div id="history">{narrative}</div><div id="photos">{gallery}</div>
      {survey}{extra}{sources}<footer>{footer}<a href="#">Back to top ↑</a></footer></article>"""
    return page(p['name'], body, region)


def build(c, target):
    unpack(c.folder, target, ('survey', 'modern', 'details'))
    sites, routes = c.sites, c.routes
    out = target / 'stations'
    out.mkdir()

    def name(k):
        return escape(sites[k]['properties']['name'])

    def neighbour(k):
        return f'<a href="{k}.html">{name(k)}</a>'

    cards = []
    for key in sorted(sites, key=name):
        p = sites[key]['properties']
        status = p['status']
        profile = c.profiles[key]
        year, story = profile['year'], profile['summary']
        essay = (profile['heading'], *profile['history'], profile['label'], profile['guide'])
        if not year.isdigit() or not story.strip() or not all('[' in essay[i] for i in (1, 2, 4)):
            raise ValueError(f'{key}: incomplete Liverpool record')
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
        pictures = photo_rows(profile, detail=False)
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
        lead, narrative, bibliography = history(key, sites, pictures, essay, source)
        picture = render(c.folder, key, pictures)
        note = f'<p>{escape(p["note"])}</p>' if p['note'] else ''
        extra = f"""<h2>Follow the railway</h2>
        <div>Adjacent sites in the atlas · selected stops across different years</div>
        {''.join(lines)}"""
        html = profile_page(c, key, source(key, p['name']),
                            f'<p>{escape(story)} {lead}</p>' + narrative + note,
                            picture, bibliography, extra=extra,
                            survey=f'<div id="survey"><h2>Then and now</h2>{maps(sites[key], target)}</div>',
                            footer=f'<a href="../{slug}.html">{title} →</a>')
        (out / (key+'.html')).write_text(html, encoding='utf8')
    directory = f'''<script>
    const target=new URL("../../../stations.html",location.href);
    target.search=location.search;
    target.searchParams.set("region","liverpool");
    location.replace(target);
    </script><small>Liverpool &amp; Merseyside</small><h1>Station stories</h1>
    <p>Explore the stations that shaped the railway. Select a station to enlarge the photographs, read its history and locate it on the map. Dates refer to the photographs.</p>
    <a href="../1911.html">Watch the 1911 trains</a> · <a href="blundellsands-crosby.html#timeline">Trace Crosby’s three sites</a>
    <div class="cards">{''.join(cards)}</div>'''
    (out / 'index.html').write_text(page('Station stories',directory), encoding='utf8')
