"""Illustrated line readers, station chapters and the printed short fares."""
from pathlib import Path
from html import escape as esc
import csv
import json
from portraits import media, figure

DATA = Path(__file__).parent/'data/histories'
LINES = {'lochaber':'west-highland', 'liverpool-manchester':'liverpool-and-manchester', 'overhead':'liverpool-overhead'}
SOURCES = {
    'wh': ('West Highland Railway · construction history and bibliography','https://en.wikipedia.org/wiki/West_Highland_Railway'),
    'fw': ('Friends of the West Highland Lines · Fort William','https://westhighlandline.org.uk/fort-william/2/'),
    'nr': ('Network Rail · Glenfinnan Viaduct and the horse in the pier','https://www.networkrail.co.uk/stories/film-the-magic-of-the-glenfinnan-viaduct'),
    'bridge': ('Glenfinnan Viaduct · structure and engineering references','https://en.wikipedia.org/wiki/Glenfinnan_Viaduct'),
    'jac': ('West Coast Railways · the journey','https://westcoastrailways.co.uk/jacobite/steam-train-trip'),
    'steam': ('The Jacobite · service history and references','https://en.wikipedia.org/wiki/The_Jacobite_(steam_train)'),
    'times': ('West Coast Railways · published timetable','https://westcoastrailways.co.uk/jacobite/timetables'),
    'bill': ('Liverpool & Manchester Railway · March 1831 passenger notice', 'https://commons.wikimedia.org/wiki/File:Liverpool_and_Manchester_Railway_1831_billboard.jpg'),
    'points': ('Rainhill Railway & Heritage Society · engineering and landmarks','https://www.rainhilltrials.org/lm-points-of-interest.html'),
    'trials': ('Rainhill Railway & Heritage Society · station chronology','https://www.rainhilltrials.org/lm-stations.html'),
    'museum': ('Science and Industry Museum · Liverpool Road, p. 14','https://www.scienceandindustrymuseum.org.uk/sites/default/files/2023-07/2703_REV_MAN_Move-LPG_DIGITAL_AW-compressed.pdf#page=14'),
    'george': ('Network Rail · George Stephenson','https://www.networkrail.co.uk/who-we-are/our-history/eminent-engineers/george-stephenson-1781-1848/'),
    'lm': ('Wikipedia · Liverpool & Manchester Railway and bibliography','https://en.wikipedia.org/wiki/Liverpool_and_Manchester_Railway'),
    'opening': ('Wikipedia · opening procession and contemporary accounts','https://en.wikipedia.org/wiki/Opening_of_the_Liverpool_and_Manchester_Railway'),
    'sub': ('Nick Catford and Paul Bolger · Subterranea Britannica, 1999','https://www.subbrit.org.uk/sites/liverpool-overhead-railway/'),
    'soc': ('Class 507 Preservation Society · The Overhead','https://www.class507.org.uk/railway200/liverpool-overhead-railway/'),
    'trust': ('National Transport Trust · Liverpool Overhead Railway','https://www.nationaltransporttrust.org.uk/heritage-sites/heritage-detail/liverpool-overhead-railway'),
    'lor': ('Wikipedia · Liverpool Overhead Railway and bibliography','https://en.wikipedia.org/wiki/Liverpool_Overhead_Railway'),
}


def records(name):
    for block in (DATA/(name+'.txt')).read_text().strip().split('\n\n'):
        header, *rows = block.splitlines()
        key, title, pictures, refs = header.split('|')
        yield key, (title, pictures.split(), refs.split(), rows)


def fares():
    with (DATA/'fares.csv').open() as stream:
        rows = csv.reader(stream)
        next(rows)
        return {key:(name,int(west),int(east)) for key,name,west,east in rows}


def money(pence):
    return f'{pence//12}s' + (' 6d' if pence%12 else '')


def lookup(table):
    fields = ''.join(f'<option value="{k}" data-l="{money(l)}" data-m="{money(m)}">{esc(n)}</option>'
                     for k,(n,l,m) in table.items())
    return f'''<div class="ticket" id="fares"><small>March 1831 · second class</small>
<label>Stopping place<select id="destination">{fields}</select></label>
<output aria-live="polite">From Liverpool <b id="west">1s</b> · From Manchester <b id="east">3s 6d</b></output>
<a id="stationLink" href="stations/wavertree-lane.html">Read the station history →</a></div>
<p class="note">12 pence (d) made a shilling (s). The 16 printed rows are aligned by locality. Reid’s Farm shares a fare with Bury Lane from Liverpool and Patricroft from Manchester. The two Sutton sites are tentative identifications.</p>
<script>
const menu=document.getElementById("destination");
function quoteFare(){{
  const option=menu.selectedOptions[0];
  document.getElementById("west").textContent=option.dataset.l;
  document.getElementById("east").textContent=option.dataset.m;
  document.getElementById("stationLink").href="stations/"+option.value+".html";
}}
menu.onchange=quoteFare;
quoteFare();
</script>'''


def page(title, prefix, body):
    return f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Railway Atlas</title>
<link rel="stylesheet" href="{prefix}portrait.css"><link rel="stylesheet" href="{prefix}reader.css"></head>
<body><header><a href="{prefix}">Railway Atlas</a><a href="{prefix}lines.html">Lines</a><a href="{prefix}stations.html">Stations</a></header>
<main>{body}</main></body></html>'''


def sources(refs, record=None):
    items=[SOURCES[k] for k in refs]
    if record:
        items.insert(0, ('Station record and bibliography · Wikipedia',record))
    return '<details><summary>Sources for this account</summary>'+''.join(
        f'<a href="{esc(url)}">{esc(name)} ↗</a>' for name,url in items)+'</details>'


def build(stage, db):
    images={**media(), **json.loads((DATA/'images.json').read_text())}
    table=fares()
    chapters=list(records('lines'))
    for region, company in LINES.items():
        route=db.collections[region]
        name=route.meta['name']
        folder=stage/'regions'/region
        (folder/'stations').mkdir(parents=True, exist_ok=True)
        stories=dict(records(region))
        if list(stories)!=list(route.sites):
            raise ValueError(f'Check the running order of {region}')
        stops={k:esc(v['properties']['name']) for k,v in route.sites.items()}
        prefix='../../'
        history=f'<a href="{prefix}?region={region}" class="back">← Route map &amp; replay</a><small>Illustrated line history</small><h1>{esc(name)}</h1>'
        if region=='lochaber':
            history=history.replace('Route map &amp; replay','Lochaber map')
        history+=f'<nav><a href="#stations">{len(stops)} station stories</a><a href="../../companies/{company}.html">Company archive</a><a href="../../trains.html?collection={region}">Trains</a>'
        if region=='liverpool-manchester':
            history+='<a href="#fares">1831 fares</a>'
        cover = 'lm_0' if region=='liverpool-manchester' else 'lor_5'
        if region=='lochaber':
            cover='wh25'
            history+='<a href="../../?region=jacobite">Replay The Jacobite →</a>'
        history+='</nav><div class="cover">'+figure(images[cover],prefix).replace('loading="lazy"','loading="eager"')+'</div><ol class="chapters">'
        sections=''
        for key,(heading,pics,refs,rows) in chapters:
            if key!=region and key not in stops:
                continue
            date,subject,first=rows[0].split('|')
            history+=f'<li><a href="#{key}"><small>{date}</small>{esc(heading)}</a></li>'
            sections+=f'<section id="{key}" class="columns"><article><small>{date} · {esc(subject)}</small><h2>{esc(heading)}</h2>'
            sections+=''.join(f'<p>{esc(t)}</p>' for t in [first,*rows[1:]])
            if key=='newton-le-willows':
                sections+=lookup(table)
            if key in stops:
                sections+=f'<a class="next" href="stations/{key}.html">Station story · {stops[key]} →</a>'
            sections+=sources(refs)+'</article><div>'+''.join(figure(images[k],prefix) for k in pics)+'</div></section>'
        history+='</ol>'+sections+'<section id="stations"><h2>Along the line</h2><ol class="chapters">'
        prefix='../../../'
        order=list(stops)
        for i,(key,(title,pics,refs,rows)) in enumerate(stories.items()):
            history+=f'<li><a href="stations/{key}.html"><small>{stops[key]}</small>{esc(title)}</a></li>'
            x,y=route.sites[key]['geometry']['coordinates']
            body=f'''<a class="back" href="../history.html#stations">← {esc(name)}</a>
<small>Station {i+1:02} of {len(stops)} · {esc(title)}</small><h1>{stops[key]}</h1>
<nav><a href="../../../?region={region}&amp;station={key}">Locate on the line</a>
<a href="https://maps.nls.uk/geo/explore/#zoom=16&amp;lat={y}&amp;lon={x}&amp;layers=6&amp;b=1">Historic OS map ↗</a>
<a href="../history.html">Read the line history</a></nav><div class="columns stationText"><article>'''

            if region=='lochaber' and key in db.collections['jacobite'].sites:
                body=body.replace('</nav>',f'<a href="../../../?region=jacobite&amp;station={key}">The Jacobite map</a></nav>')
            for row in rows:
                when,copy=row.split('|')
                body+=f'<section><small>{esc(when)}</small><p>{esc(copy)}</p></section>'
            if key in table:
                printed,l,m=table[key]
                body+=f'<div class="ticket"><small>March 1831 · second class</small><h3>{esc(printed)}</h3>From Liverpool <b>{money(l)}</b> · From Manchester <b>{money(m)}</b><a href="../history.html#fares">Compare short fares →</a></div>'
            if key in db.profiles:
                owner=db.profiles[key]['collection']
                body+=f'<a class="next" href="../../{owner}/stations/{key}.html">Compare station photographs and timeline →</a>'
            body+=sources(refs,route.meta['stationSources'][key])+'</article><aside>'

            body+=''.join(figure(images[p],prefix) for p in pics)
            body+='</aside></div><nav aria-label="Adjacent sites">'
            if i:
                body+=f'<a href="{order[i-1]}.html">← {stops[order[i-1]]}</a>'
            if i+1<len(order):
                body+=f'<a href="{order[i+1]}.html">{stops[order[i+1]]} →</a>'
            body+='</nav>'
            (folder/'stations'/(key+'.html')).write_text(page(route.sites[key]['properties']['name'],prefix,body))
        (folder/'history.html').write_text(page(name+' · Line history','../../',history+'</ol></section>'))
