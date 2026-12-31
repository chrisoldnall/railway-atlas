"""Compile company and rolling-stock profiles from the shared atlas catalogue."""
from pathlib import Path
from html import escape as esc
import json
import math
import railway_guides as g
import guide

DATA = Path(__file__).parent / 'data' / 'portraits'
MAPS = dict(J='jacobite', S='lochaber', H='liverpool-manchester', O='overhead', M='liverpool', E='east-coast', W='west-coast',
            R='anglo-scottish', L='preston-manchester')
SLUGS = dict(wh='west-highland', wcr='west-coast-railways',
    lm='liverpool-and-manchester',
    gj='grand-junction',
    lnwr='lnwr',
    gn='great-northern',
    ner='north-eastern',
    nb='north-british',
    mersey='mersey-railway',
    lor='liverpool-overhead',
    virgin='virgin-west-coast',
    gner='gner',
    nx='national-express-east-coast',
    doc='east-coast',
    vtec='virgin-east-coast',
    northern='northern-rail',
    rocket='rocket',
    a4='gresley-a4',
    duchess='princess-coronation',
    five='black-five',
    nine='standard-9f',
    scot='royal-scot',
    cars='overhead-electric-cars',
    planet='planet',
nu='north-union', bp='bolton-and-preston', lc='lancaster-and-carlisle',
    cr='caledonian', ly='lancashire-and-yorkshire', el='east-lancashire',
    clc='cheshire-lines-committee', lms='lms', lner='lner-1923', br='british-rail',
    mr='merseyrail', ft='first-transpennine', first='transpennine-express',
    tp='transpennine-trains', ne='lner', av='avanti-west-coast',
    jub='jubilee', a1='gresley-a1', a3='gresley-a3')
SLUGS.update({'1904':'southport-electrics', '4472':'flying-scotsman','350':'class-350-4'})
PHOTOS = {'wh':'wh15 wh23', 'wcr':'wh24 wh25',
    'lm':'lm_0 lm_4 lm_3 lm_8',
    'gj':'gj_0 lm_0',
    'lnwr':'lnwr_0',
    'gn':'gn_0',
    'ner':'ner_0',
    'nb':'nb_0',
    'mersey':'mersey_0',
    'lor':'lor_0 lor_3 lor_2 lor_4 lor_5 lor_8',
    'virgin':'virgin_0 3906',
    'gner':'gner_0',
    'nx':'nx_0',
    'doc':'doc_0',
    'vtec':'vtec_0',
    'northern':'northern_0 319_0',
    'rocket':'rocket_0 lm_2',
    'a4':'a4_0',
    'duchess':'duchess_0',
    'five':'five_0',
    'nine':'nine_0',
    'scot':'scot_0',
    '55':'55_0',
    '43':'43_0',
    '40':'40_0',
    '47':'47_0',
    '142':'142_0',
    '156':'156_0',
    '220':'220_0',
    '221':'221_0',
    '86':'86_0',
    '87':'87_0',
    '90':'90_0',
    '91':'91_0',
    '303':'303_0',
    '319':'319_0',
    '323':'323_0',
    '331':'331_0',
    'cars':'lor_8 lor_0 lor_5',
    'planet':'lm_5 lm_4',

    'nu':'jubilee jub2', 'bp':'bp0 bolton', 'lc':'lc0 lc5', 'cr':'cr0 cr2',
    'ly':'ly0 ly1 19040', 'el':'el2 exchange', 'clc':'clc0 clc4',
    'lms':'lms jub3 5020', 'lner':'lner0 lner1 44722', 'br':'br br1 5073',
    'mr':'mr 5076 777', 'ft':'diesel ft6 ft4', 'first':'desiro star nova', 'tp':'nova tp1',
    'ne':'ne0 ne1 8015', 'av':'3906 av1', '1904':'19040 19041', '4472':'44721 44722 44723',
    'a1':'a30 44721 44722','a3':'44723 lner0','jub':'jubilee jub2 jub3', '502':'5020',
    '507':'5073 5076 507', '508':'5083 5084 last508', '390':'3906 3900 av1',
    '185':'diesel ft4 1850', '350':'ft6 desiro star', '397':'nova 3971 tp1',
    '800':'8000 ne1', '801':'8010 8015', '777':'7773 777',
}
SOURCES = {
 'fw':('Friends of the West Highland Lines · Fort William','https://westhighlandline.org.uk/fort-william/2/'),
 'jac':('West Coast Railways · The Jacobite','https://westcoastrailways.co.uk/jacobite/steam-train-trip'),
 'museum':('Science and Industry Museum · Liverpool Road','https://www.scienceandindustrymuseum.org.uk/sites/default/files/2023-07/2703_REV_MAN_Move-LPG_DIGITAL_AW-compressed.pdf#page=14'),
 'lm':('Liverpool & Manchester · opening print','https://collection.sciencemuseumgroup.org.uk/objects/co65572'),
 'dock':('Class 507 Preservation Society · Overhead','https://www.class507.org.uk/railway200/liverpool-overhead-railway/'),
 'mallard':('National Railway Museum · Mallard','https://collection.sciencemuseumgroup.org.uk/objects/co205732'),
 'deltic':('National Railway Museum · 55002','https://collection.sciencemuseumgroup.org.uk/objects/co205815'),
 'hst':('National Railway Museum · HST prototype','https://blog.railwaymuseum.org.uk/current-turntable-star-hst-p-another-east-coast-legend/'),
 'origins':('Liverpool • the two termini','../regions/liverpool/index.html'),
 'preston':('Lancashire • maps, records and bibliography','../regions/anglo-scottish/preston.html'),
 'caley':('Network Rail • the Carstairs junction','https://www.networkrailmediacentre.co.uk/news/carstairs-station-to-reopen-following-successful-delivery-of-enhancement-programme'),
 'coast':g.coast, 'group':('The grouping • Railways Act 1921','https://www.legislation.gov.uk/ukpga/Geo5/11-12/55/enacted'),
 'brand':g.brand, 'link':g.link, '502':('Class 507 Preservation Society • LMS trains',g.society+'class-502-and-503-trains/'),
 'blue':('Class 507 Preservation Society • Blue and Grey','https://www.class507.org.uk/2023/12/blue-and-grey/'),
 'battery':('Liverpool City Region • battery trains',guide.sources['Liverpool City Region · Battery trains']),
 'transfer':('Department for Transport • change of operator','https://www.gov.uk/government/news/transpennine-express-to-be-brought-into-operator-of-last-resort'),
 'east':('LNER • First in history','https://www.lner.co.uk/globalassets/lner-firsts/lner-210823-100stories-first-in-history.pdf#page=3'),
 'scots':('National Railway Museum • Flying Scotsman','https://blog.railwaymuseum.org.uk/flying-scotsman-centenary-100-years-of-memories/'),
 'azuma':('LNER • First feats','https://www.lner.co.uk/globalassets/lner-firsts/lner-210823-100stories-innovation.pdf#page=1'),
 'dft':('Department for Transport • 2019–20 report','https://assets.publishing.service.gov.uk/media/5fb50146e90e07208d0d5e00/DfT-Annual-Report-and-Accounts-2019-20-web-accessible.pdf#page=256'),
 'avanti':('Avanti • handover','https://newsdesk.avantiwestcoast.co.uk/news/new-era-for-rail-services-on-the-west-coast-main-line'),
 'pendolino':('Avanti • fleet refurbishment','https://newsdesk.avantiwestcoast.co.uk/news/refurbished-pendolinos-return-to-the-rails-as-part-of-uks-biggest-ever-train-upgrade'),
}

def media():
    result = json.loads((DATA/'media.json').read_text())
    result.update(json.loads((DATA/'highlands.json').read_text()))
    for k,(file,caption,name,author,cc) in g.pictures.items():
        if file.startswith('../../'):
            src = file[6:]
        else:
            folder = 'anglo-scottish' if k == 'jubilee' else 'liverpool'
            src = 'regions/'+folder+'/'+file
        result[k] = [src,caption,g.commons+name,author,'CC '+cc.upper().replace('/',' ') if cc else 'Trademark']
    result['star'] = ['rail/star.webp','Star on the cab door of 350402 · crop',*result['desiro'][2:]]
    result['bolton'] = ['regions/anglo-scottish/media/Bolton_Trinit.webp','1962 · A later freight working at Bolton Trinity Street',g.commons+'Bolton_Trinity_Street_2_railway_station_geograph-2143685.jpg','Ben Brooksbank','CC BY-SA 2.0']
    result['19041'][1] = '1916 · The separate 1,200 V Manchester–Bury stock, shown for comparison'
    result['5020'][1] = 'January 1979 · A Class 502 at Sandhills, after the opening of the Link'
    result['tp1'][1] = '2025 · TransPennine Express 397002'
    result['exchange'] = ['regions/liverpool/archive/photo1.webp','A later Blackpool express at Exchange, the terminus shared by the East Lancashire',g.commons+'Liverpool_Exchange_Station_2057102_9e8419a0.jpg','Ben Brooksbank','CC BY-SA 2.0']
    result['last508'] = ['regions/liverpool/photos/maghull-north-2022.webp','2022 · 508103 at Maghull North',g.commons+'20221120_Merseyrail_508103_Maghull_North.jpg','Alex Noble','CC0']
    return result

def figure(pic, prefix):
    src,title,url,author,licence = pic
    credit = esc(licence)
    if licence == 'CC0':
        credit = '<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>'
    if licence.startswith('CC '):
        code = licence[3:].lower().replace(' ','/')
        credit = f'<a href="https://creativecommons.org/licenses/{code}/">{credit}</a>'
    return (f'<figure><a href="{prefix}{src}"><img loading="lazy" src="{prefix}{src}" alt="{esc(title)}"></a>'
            f'<figcaption>{esc(title)}<br><a href="{esc(url)}">{esc(author)}</a> · {credit}</figcaption></figure>')

def records():
    articles = {}
    for topic in ['companies','trains']:
        for block in (DATA/(topic+'.txt')).read_text().strip().split('\n\n'):
            header,*lines = block.splitlines()
            key,title,dates,scope,legs,note,related,source = header.split('|')
            events = [line.split('|') for line in lines[:3]]
            colours = [line.split('|') for line in lines[3:]]
            slug = SLUGS.get(key,'class-'+key)
            articles[key] = dict(kind=topic, title=title, date=dates, maps=[MAPS[c] for c in scope],
                href=f'{topic}/{slug}.html', events=events, colours=colours, legs=legs.split(),
                note=note, related=related.split(), source=source, photos=PHOTOS[key].split())
    return articles

def catalogue():
    pics = media()
    return [dict(kind=r['kind'], title=r['title'], date=r['date'], maps=r['maps'], href=r['href'],
                 copy=r['events'][0][2], illustration=figure(pics[r['photos'][0]],''),
                 keywords=' '.join(' '.join(ev) for ev in r['events']))
            for r in sorted(records().values(),key=lambda x:x['date'].split()[-1][:4] if x['date'].startswith('From') else x['date'][:4])]

# Route slices use the nearest vertex to a named station on the atlas centreline.
SLICES = {
 'grand':('wcml','stafford','warrington-bank-quay'),
 'euston-north':('wcml','london-euston','carlisle'),
 'euston-crewe':('wcml','london-euston','crewe'),
 'clyde':('wcml','motherwell','glasgow-central'),
 'border':('ecml','edinburgh-waverley','berwick-upon-tweed'),
 'north-east':('ecml','berwick-upon-tweed','york'),
 'great-north':('ecml','doncaster','london-kings-cross'),
 'york-edinburgh':('ecml','edinburgh-waverley','york'),
 'preston-bolton':('bolton','preston','manchester-oxford-road'),
 'airport':('bolton','manchester-piccadilly','manchester-airport'),
 'chat':('liverpool-manchester','broad-green','eccles'),
 'preston-wigan':('wcml','wigan-north-western','preston'),
 'bolton-euxton':('bolton','euxton-junction','bolton'),
 'shap':('wcml','lancaster','carlisle'), 'caledonian':('wcml','carlisle','glasgow-central'),
 'edinburgh':('bolton','edinburgh-waverley','carstairs-junction'),
 'walton':('ormskirk','walton','ormskirk'), 'kirkby-old':('kirkby','sandhills','kirkby'),
 'wigan-lancaster':('wcml','wigan-north-western','lancaster'),
}
LABELS = {'mallaig':'Fort William to Mallaig','lochaber-east':'Corrour to Fort William','liverpool-manchester':'Crown Street to Liverpool Road', 'overhead':'Seaforth Sands to Dingle', 'via-wigan':'Edinburgh via Wigan','bolton':'Edinburgh via Bolton',
 'trunk':'Hunts Cross to Sandhills','exchange':'Exchange approach','central':'Central to Lord Street',
 'kirkby':'Headbolt Lane branch','southport':'Southport branch','ormskirk':'Ormskirk branch',
 'local-bolton':'Preston to the airport','wcml':'West Coast trunk','ecml':'East Coast trunk'}

def route(db,key):
    if key=='river':
        points=[[-3.016,53.383],[-3.019,53.389],[-3.0139,53.3947],[-2.9919,53.4048],[-2.9797,53.4045]]
        return dict(title='Mersey crossing', points=points, stops=[
            [name,points[i]] for i,name in [(0,'Green Lane'),(1,'Birkenhead Central'),
            (2,'Hamilton Square'),(3,'James Street'),(4,'Liverpool Central')]])
    rid,first,last = SLICES.get(key, (key,None,None))
    if key=='via-wigan':
        rid='bolton'
    src=db.routes[rid]
    points=src['geometry']['coordinates']
    stops=src['properties']['stops']
    if key=='via-wigan':
        points=points[:1371]+db.routes['local-wigan']['geometry']['coordinates']
        stops=stops[:10]+[k for k in db.routes['local-wigan']['properties']['stops'] if db.places[k]['properties']['status']=='open']
    def pos(k):return db.places[k]['geometry']['coordinates']
    def name(k):return db.places[k]['properties']['name']
    if first:
        def vertex(k):return min(range(len(points)),key=lambda i:math.dist(points[i],pos(k)))
        a,b=vertex(first),vertex(last)
        assert a<b, key
        stops=[first,*[s for s in stops if s not in (first,last) and a<vertex(s)<b],last]
        points=points[a:b+1]
    title=LABELS.get(key) or name(first)+' to '+name(last)
    return dict(title=title,points=points,stops=[[name(s),pos(s)] for s in stops])

# Company marks are dated examples from the archive, not an assertion
# that every unit of the class wore every mark.
BADGES = {
 '1904':'ly0', 'a1':'lner0', 'a3':'lner0', '4472':'lner0', 'jub':'lms',
 '502':'lms br', '507':'br mr', '508':'br mr', '777':'mr',
 '185':'star', '350':'star', '397':'star', '800':'ne0', '801':'ne0',
 'tp':'star',
}


def build(stage,db):
    articles, pics = records(), media()
    refs = dict(line.split() for line in (DATA/'references.txt').read_text().splitlines())
    paths = {k:route(db,k) for r in articles.values() for k in r['legs']}
    for key,r in articles.items():
        target=stage/r['href']
        target.parent.mkdir(exist_ok=True)
        title=esc(r['title'])
        topic=r['kind']
        body=''
        for date,heading,copy in r['events']:
            body+=f'<section id="y{date[:4]}"><small>{esc(date)}</small><h2>{esc(heading)}</h2><p>{esc(copy)}</p></section>'
        paint=''
        for heading,copy,*colours in r['colours']:
            bars=''.join(f'<i style="background:#{c}"></i>' for c in colours[0].split()) if colours else ''
            paint+=f'<div><span class="bar">{bars}</span><b>{esc(heading)}</b><p>{esc(copy)}</p></div>'
        if any(len(x)>2 for x in r['colours']):
            paint+='<small>Illustrative colours, not paint specifications.</small>'
        badges = ''
        if key in BADGES:
            badges = '<h3>Operator marks from the archive</h3><div class="badges">' + ''.join(
                figure(pics[p],'../') for p in BADGES[key].split()) + '</div>'
        photos=''.join(figure(pics[p],'../') for p in r['photos'])
        related=''.join(f'<a href="../{articles[k]["href"]}">{esc(articles[k]["title"])} →</a>' for k in r['related'])
        maps=''.join(f'<a href="../?region={m}">{esc(db.collections[m].meta["name"])}</a>' for m in r['maps'])
        src=[(r['title']+' · reference article',g.wiki+refs[key]),SOURCES[r['source']]]
        if key in ('lm','lor','cars','planet','rocket'):
            line = 'overhead' if key in ('lor','cars') else 'liverpool-manchester'
            src.append(('Station sources and interactive replay', '../?region='+line))
        if key=='lm':
            src.append(('March 1831 · departure handbill',pics['lm_8'][2]))
        if key=='a1':src.append(('Flying Scotsman • A10 reclassification',g.wiki+refs['4472']))
        if key=='bp':src.append(('Parliamentary Archives • 1837 Act','https://archives.parliament.uk/collections/getrecord/GB61_HL_PO_PB_1_1837_7W4and1V1n243'))
        if key=='nu':src.append(('Bradshaw’s 1839 timetables','https://archive.org/details/BradshawsRailwayTimetables1839'))
        if key=='av':src.append(SOURCES['pendolino'])
        if key=='350':src.append(('ORR • Scottish route via Wigan','https://www.orr.gov.uk/sites/default/files/om/s22-ftpe-15th-sa-agreement.pdf#page=32'))
        sources=''.join(f'<a href="{esc(url)}">{esc(label)} ↗</a>' for label,url in src)
        data=json.dumps([paths[k] for k in r['legs']],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        reader = ''
        if key in ('lm','lor','cars','planet','rocket'):
            reader=f'<a href="../regions/{line}/history.html">Illustrated line history →</a>'
        target.write_text(f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Railway Atlas</title><link rel="stylesheet" href="../vendor/leaflet.css">
<link rel="stylesheet" href="../portrait.css"></head><body>
<header><a href="../">Railway Atlas</a><a href="../companies.html">Companies</a><a href="../trains.html">Trains</a></header>
<main><a class="back" href="../{topic}.html">← All {topic}</a>
<small>{esc(r['date'])}</small><h1>{title}</h1>
<nav aria-label="On this page">{reader}<a href="#history">History</a><a href="#archive">Archive</a><a href="#identity">Colours &amp; identity</a><a href="#coverage">Map</a></nav>
<div class="columns"><article id="history">{body}</article>
<aside id="archive"><h2>From the archive</h2>{photos}</aside></div>
<section id="identity"><h2>Colours &amp; identity</h2>{paint}{badges}</section>
<section id="coverage"><small>Selected routes in the atlas</small><h2>Where {'it operated' if topic=='companies' else 'it ran'}</h2>
<p>{esc(r['note'])}</p><div id="segments"></div><div id="coverageMap" aria-label="Interactive route map"></div>
<p class="note">Lines follow the atlas’s generalised track geometry. Markers are geographical references, not a list of scheduled stops.</p>
<div class="links">{maps}</div></section>
<section><h2>Related histories</h2><div class="links">{related}</div></section>
<footer><h2>Sources</h2>{sources}<p>Image credits link to the originals. Photos and illustrations are web copies. Map data © OpenStreetMap contributors via OpenFreeMap.</p></footer></main>
<script type="application/json" id="geometry">{data}</script>
<script src="../vendor/leaflet.js"></script><script src="../atlas.js?v=17"></script><script src="../collections.js?v=20"></script><script src="../portrait.js"></script></body></html>''',encoding='utf8')
