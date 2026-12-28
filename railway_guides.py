"""Illustrated company and fleet histories, shared by the two route guides."""
from html import escape as esc

wiki = 'https://en.wikipedia.org/wiki/'
commons = 'https://commons.wikimedia.org/wiki/File:'
society = 'https://www.class507.org.uk/railway200/'
liverpool = 'liverpool'
north = 'anglo-scottish'
names = {liverpool: 'Liverpool & Merseyside', north: 'Edinburgh to Manchester Airport'}
history = {liverpool: 'index.html', north: 'preston.html'}
# Local image, caption, Commons record, credit and licence.
pictures = {
    'lms': ('../../rail/lms.webp', 'LMS shield carved in stone at Leeds, 2007', 'LMS_shield_on_station_in_leeds.jpg', 'Redvers', 'by/3.0'),
    'br': ('../../rail/br.svg', 'British Rail • double arrow and wordmark', 'British_Rail_-_full_colour_logo.svg', 'British Rail', ''),
    'mr': ('../../rail/mr.svg', 'Merseyrail • network symbol', 'Merseyrail_logo.svg', 'Merseyrail', ''),
    'steam': ('photos/st-michaels-1967.webp', 'No. 46520 passes St Michaels, 1967', '46520_passing_St_Michael%27s_Station_%E2%80%93_1967_-_geograph.org.uk_-_6746616.jpg', 'Alan Murray-Rust', 'by-sa/2.0'),
    '507': ('photos/formby-2024.webp', '507014 at Formby, March 2024', '507014_at_Formby_190324_(53598385778).jpg', 'Foulger Rail Photos', 'by-sa/2.0'),
    '777': ('photos/fazakerley-2023.webp', 'A Class 777 at Fazakerley, 23 January 2023', 'Class_777-0049_at_Fazakerley_station_20230123.jpg', 'silver-novice ~ ne res adversae impediant', 'by/2.0'),
    'jubilee': ('media/Wigan_Springs.webp', 'A Jubilee on a Morecambe express at Wigan, April 1962', 'Wigan_Springs_Branch_Junction_geograph-2730629-by-Ben-Brooksbank.jpg', 'Ben Brooksbank', 'by-sa/2.0'),
    'diesel': ('../../rail/diesel.webp', 'Original First TransPennine colours at York, April 2006', 'First_TransPennine_Express_Class_185_in_old_livery_at_York.jpg', 'NRTurner', 'by-sa/3.0'),
    'desiro': ('../../rail/desiro.webp', '350402 in the later livery at Glasgow Central, May 2017', 'TransPennine_Express_350402_at_Glasgow_Central.jpg', 'ScottD2998', 'by-sa/4.0'),
    'nova': ('../../rail/nova.webp', '397003 on test at Wigan North Western, 26 April 2019', 'Transpennine_Express_397003_at_Wigan_North_Western_April_2019.jpg', 'Michael McNiven', 'by-sa/4.0'),
}

grouping = ('The 1923 grouping', wiki+'London,_Midland_and_Scottish_Railway')
brand = ('British Rail identity', wiki+'British_Rail_Corporate_Identity_Manual')
coast = ('Class 507 Preservation Society', society+'liverpool-to-southport-electrification/')
link = ('The underground railway', society+'merseyrail-underground/')
bolton = ('Preston to Manchester • records and maps', 'preston.html')
lms = ('1923', 'London, Midland & Scottish Railway',
       'Look at the letters cut into the stone. From 1923 passengers could see the same initials in Liverpool, Preston and Scotland. The LMS inherited the London & North Western, which had absorbed the Lancashire & Yorkshire in 1922, as well as the Caledonian Railway. Those initials survived in station buildings long after the company disappeared.', 'lms', grouping)
pages = {
(liverpool,'companies'): ('Who built the Northern Line?',
    'Today a train from Southport runs straight through central Liverpool. Follow the names on the station signs back in time and the two halves of that journey lead to different booking offices.', [
    ('1850', 'Lancashire & Yorkshire and East Lancashire', 'The Lancashire & Yorkshire and East Lancashire railways shared the terminus on Tithebarn Street. Trains for the coast and the inland towns could use the same approach through Sandhills. The East Lancashire joined the Lancashire & Yorkshire in 1859. By 1904 the latter was running electric trains to Southport.', '', coast, ('Exchange and Central','index.html')),
    ('1874', 'The Cheshire Lines Committee', 'At Central, three partners shared an entrance to Liverpool. The Great Northern, Manchester, Sheffield & Lincolnshire and Midland railways backed the Cheshire Lines Committee. Its trains left southwards through St Michaels. From 1884 passengers could even reach Southport this way, looping round the city to Lord Street.', '', ('8D Association • CLC stations','https://8dassociation.org/cheshire-lines-committee-clc/clc-stations/'), ('Two ways to Southport','index.html')),
    lms,
    ('1948–1977', 'British Railways joins the pieces', 'Nationalisation brought the former LMS and Cheshire Lines routes into British Railways. The double arrow came later, in 1965. The physical connection took longer still. In 1977 trains began diving underground before Exchange to serve Moorfields and Central. A passenger from the north could finally arrive beneath the old rival terminus.', 'br', brand, link),
    ('1978–2003', 'Merseyrail and the yellow M', 'The extension to Garston in 1978 brought electric trains back through St Michaels. The Merseyrail name helped passengers recognise a single network even as the businesses behind it changed. In 2003 local transport authority Merseytravel took charge of the concession for the Northern and Wirral lines. The M on the platform identifies the network across those changes.', 'mr', ('The Link','link.html'), ('Concession history',wiki+'Merseyrail')),
]),
(liverpool,'trains'): ('From steam to battery power',
    'For much of the twentieth century the quickest way to tell which Liverpool railway you were looking at was to look down beside the running rails. Was there a third rail to supply electricity?', [
    ('1904', 'Electric trains to the seaside', 'The Lancashire & Yorkshire electrified its Liverpool Exchange–Southport service. A steam engine arriving at a terminus had to be released from the front of its coaches. With driving cabs at both ends of an electric train, the driver could change ends and take the next service out. That mattered on a busy suburban timetable.', '', coast, ('Explore the 1911 timetable','1911.html')),
    ('1939', 'Class 502 • the LMS electrics', 'The LMS introduced the trains later known as Class 502 on the lines out of Exchange. Their sliding doors and multiple-unit controls suited closely spaced stops. Across the city the Cheshire Lines tracks still carried steam. The picture below shows just how long the two technologies coexisted.', 'steam', ('Class 502 and 503', society+'class-502-and-503-trains/'), ('St Michaels','stations/st-michaels.html')),
    ('1978', 'Classes 507 and 508', 'The first Class 507s entered service after the underground Link opened. Class 508s followed from southern England. Both ran as three-car units that could pair up to make six cars. At Formby, look for the cab door in the middle of the flat front and the two separate windscreens.', '507', ('Class 507 service history',wiki+'British_Rail_Class_507'), ('Class 508 transfers',wiki+'British_Rail_Class_508')),
    ('2023', 'Class 777 • beyond the third rail', 'The first passenger workings ran on the Kirkby line. Inside, passengers could walk between all four cars. In October a battery-equipped version took the service a station further to Headbolt Lane. It draws power from the third rail on the electrified network and uses stored energy for the final stretch. The Formby photograph above dates from the following spring, when both generations were still running.', '777', ('Liverpool City Region • battery trains','https://www.liverpoolcityregion-ca.gov.uk/news/rail-history-made-yet-again-as-mayor-hails-the-launch-of-the-uks-first-battery-powered-trains-in-the-liverpool-city-region'), ('Headbolt Lane','stations/headbolt-lane.html')),
]),
(north,'companies'): ('Who owned the way south?',
    'A single ticket from Edinburgh to Manchester Airport covers railways built by companies with quite different destinations in mind. At Euxton, two of them once fought over the price of the last few miles into Preston.', [
    ('1838–1844', 'North Union and Bolton & Preston', 'The North Union opened the line from Wigan to Preston in 1838. Five years later the Bolton & Preston reached Euxton with a shorter way from Manchester. The rival still needed five and a half miles of North Union track. The price was a shilling per passenger. The companies merged in January 1844, leaving two useful routes south.', '', bolton),
    ('1846–1848', 'Lancaster & Carlisle meets the Caledonian', 'The Lancaster & Carlisle took the railway over Shap to Carlisle in 1846. From there the Caledonian crossed Beattock summit and reached Edinburgh in 1848. Its first Edinburgh terminus was at Lothian Road. Princes Street followed, still west of the Waverley platforms used today. Look for the junction at Carstairs where the Glasgow and Edinburgh routes divide.', '', ('Lancaster & Carlisle',wiki+'Lancaster_and_Carlisle_Railway'), ('Caledonian Railway',wiki+'Caledonian_Railway')),
    lms,
    ('1948–1993', 'British Rail and the airport branch', 'British Railways inherited the Anglo-Scottish main line in 1948. The British Rail brand and double arrow followed in 1965. The last piece of the modern journey came very late in its life. In 1993 trains began leaving the Styal line for a new station at Manchester Airport. The long-distance railway now had a platform beside the terminals.', 'br', brand, ('Manchester Airport','stations/manchester-airport.html')),
    ('2007–2016', 'First TransPennine Express', 'The Manchester–Scotland services passed from Virgin CrossCountry to First TransPennine Express in December 2007. The three-car diesels wore First colours. By the time FirstGroup took on the new TransPennine Express franchise in 2016 the Scottish services had gone electric. Compare the lettering and colours on the two trains here.', 'diesel', ('First TransPennine Express',wiki+'First_TransPennine_Express'), bolton),
    ('2016–2023', 'TransPennine Express', 'The new franchise brought the star emblem and a change of colours. The next change was much less visible. On 28 May 2023 the Department for Transport took the service into public ownership. The TransPennine Express name stayed on trains and timetables, even though the company running the service had changed.', 'desiro', ('Department for Transport • transfer','https://www.gov.uk/government/news/transpennine-express-to-be-brought-into-operator-of-last-resort'), ('Operator history',wiki+'TransPennine_Express')),
]),
(north,'trains'): ('Why the trains changed course',
    'At Preston, the type of train once decided which towns you saw from the window. These are four generations on the corridor. The airport station itself only opened in 1993.', [
    ('1962', 'Jubilee • a steam express', 'In this photograph the locomotive is pulling a Morecambe train past Springs Branch. Follow the line north through Wigan and it meets the Bolton route at Euxton. Half a century later that stretch of main line would give Manchester’s Scottish trains a way round a gap in the electric wires.', 'jubilee', bolton),
    ('2007', 'Class 185 • three-car diesel', 'First TransPennine Express used Siemens Desiro diesels on the Scottish services. With engines beneath the floor, a 185 could leave the electrified main line at Euxton and run via Chorley and Bolton. For much of the journey from Edinburgh it carried its own fuel under perfectly usable overhead wires.', 'diesel', ('Class 185 fleet history',wiki+'British_Rail_Class_185'), bolton),
    ('2013–2014', 'Class 350/4 • four-car electric', 'Ten electric Desiros took over the Scottish work. Their roof-mounted pantographs needed a continuous wire. The Bolton line still had a gap, so trains stayed on the main line through Wigan and turned towards Manchester at Golborne Junction via the connection to Chat Moss. A fourth carriage came with a different view from the window.', 'desiro', ('Class 350 introduction',wiki+'British_Rail_Class_350'), ('Replay the Wigan route','../../?region=anglo-scottish&view=history&via=wigan'), bolton),
    ('2019', 'Class 397 • Nova 2', 'Electric passenger trains began running through Bolton in February. In April a photographer caught this five-car CAF unit testing at Wigan. The first Class 397 entered passenger service in November. The order matters. Wiring the Bolton route had already made it possible for electric trains to go that way before the new fleet arrived.', 'nova', ('Class 397 introduction', wiki+'British_Rail_Class_397'), bolton),
])}

east, west, lancs = 'east-coast', 'west-coast', 'preston-manchester'
names.update({east: 'East Coast Main Line', west: 'West Coast Main Line'})
pages.update({
    (east, 'companies'): ('Two eras of LNER',
        'The same four letters appeared on the East Coast in two very different periods of railway ownership.', [
        ('1923', 'London & North Eastern Railway',
         'Before the grouping, a London to Edinburgh train crossed the territories of the Great Northern, North Eastern and North British railways. In 1923 all three became part of the LNER. One company could now plan the journey from King’s Cross to Waverley and advertise it under a single name.', '',
         ('LNER • First in history', 'https://www.lner.co.uk/globalassets/lner-firsts/lner-210823-100stories-first-in-history.pdf#page=3'),
         ('Constituent railways', wiki+'London_and_North_Eastern_Railway')),
        ('2018', 'London North Eastern Railway',
         'The initials returned on 24 June 2018 when Virgin Trains East Coast handed over its services. Passengers at York once again saw LNER on the departure boards. The modern operator is publicly owned and the word “and” has disappeared from its name.', '',
         ('Department for Transport • annual report', 'https://assets.publishing.service.gov.uk/media/5fb50146e90e07208d0d5e00/DfT-Annual-Report-and-Accounts-2019-20-web-accessible.pdf#page=256')),
    ]),
    (east, 'trains'): ('From Flying Scotsman to Azuma',
        'Two trains show how the East Coast railway tackled the distance between London and Edinburgh.', [
        ('1928', 'Flying Scotsman • No. 4472',
         'The name belonged to both a locomotive and a passenger service. In 1928 the locomotive hauled the first non-stop Flying Scotsman from King’s Cross to Edinburgh. A narrow passage through the tender let a fresh crew reach the footplate without a station stop.', '',
         ('National Railway Museum • Flying Scotsman', 'https://blog.railwaymuseum.org.uk/flying-scotsman-centenary-100-years-of-memories/'),
         ('Corridor tender', wiki+'Corridor_tender')),
        ('2019', 'Azuma • Classes 800 and 801',
         'The first passenger Azuma left King’s Cross in May 2019. Both types can draw power from the wires between London and Edinburgh. The bi-mode Class 800 can also run on diesel, allowing the same train to continue beyond the wires towards Aberdeen or Inverness.', '',
         ('LNER • First feats', 'https://www.lner.co.uk/globalassets/lner-firsts/lner-210823-100stories-innovation.pdf#page=1'),
         ('Azuma fleet', wiki+'London_North_Eastern_Railway')),
    ]),
    (west, 'companies'): ('From Virgin to Avanti',
        'The change of operator at Euston was easier to spot on the signs than in the train formations.', [
        ('2019', 'Avanti West Coast',
         'In December 2019 Avanti West Coast took over the long-distance services previously run by Virgin Trains. A passenger boarding for Glasgow could still find a familiar Pendolino at the platform. The new operator would rebuild the interiors of those trains over the following years.', '',
         ('Avanti • launch announcement', 'https://newsdesk.avantiwestcoast.co.uk/news/new-era-for-rail-services-on-the-west-coast-main-line')),
    ]),
    (west, 'trains'): ('Tilting towards Glasgow',
        'A passenger looking out of a West Coast window can feel how the train responds to the curves.', [
        ('2002–2022', 'Class 390 • Pendolino',
         'The electric Pendolinos entered service in 2002. On curves the carriage leans inwards to reduce the sideways force felt by passengers. Twenty years later the first refurbished set returned to service, with new seats and a redesigned interior beneath the familiar curved roof.', '',
         ('Avanti • Pendolino refurbishment', 'https://newsdesk.avantiwestcoast.co.uk/news/refurbished-pendolinos-return-to-the-rails-as-part-of-uks-biggest-ever-train-upgrade')),
    ]),
})

# A chapter may cover several maps. Keep the original article and photo credits.
related = {
    (liverpool, 'companies', '1923'): [west, lancs, north],
    (north, 'companies', '1838'): [west, lancs],
    (north, 'companies', '1846'): [west],
    (north, 'companies', '1948'): [lancs, west],
    (north, 'companies', '2007'): [west, lancs],
    (north, 'companies', '2016'): [west, lancs],
    **{(north, 'trains', year): [west, lancs] for year in ('1962','2007','2013','2019')},
}


def catalogue():
    entries = []
    for (region, kind), (_, _, rows) in pages.items():
        for date, title, copy, photo, *_ in rows:
            year = date[:4]
            # Both illustrated guides carry the same LMS paragraph.
            if region == north and kind == 'companies' and year == '1923':
                continue
            # The St Michaels photograph illustrates a steam comparison,
            # so leave it in the full article rather than beside Class 502.
            photo = '' if photo == 'steam' else photo
            entries.append(dict(kind=kind, date=date, title=title, copy=copy,
                                illustration=figure(photo, region),
                                maps=[region, *related.get((region, kind, year), [])],
                                href=f'regions/{region}/{kind}.html#y{year}'))
    return sorted(entries, key=lambda row: row['date'])


def figure(key, region=None):
    if not key:
        return ''
    src, caption, file, credit, licence = pictures[key]
    if region:
        src = src[6:] if src.startswith('../../') else f'regions/{region}/{src}'
    link = f'<a href="{commons}{file}">{esc(credit)}</a>'
    if licence:
        name = licence.upper().replace('/', ' ')
        link += f' · <a href="https://creativecommons.org/licenses/{licence}/">CC {name}</a> · resized WebP'
    detail = ''
    if key == 'desiro' and not region:
        detail = '<a href="../../rail/star.webp"><img class="detail" src="../../rail/star.webp" alt="TransPennine star on the yellow cab door"></a>'
        link += ' · cab door detail cropped from the same photograph'
    return f'<figure>{detail}<a href="{src}"><img src="{src}" alt="{esc(caption)}"></a><figcaption>{esc(caption)}<br>{link}</figcaption></figure>'

def build(key, target):
    for (region, kind), (title, intro, rows) in pages.items():
        if key != region:
            continue
        nav = f'<a href="../../{kind}.html?collection={key}">All {kind}</a>'
        if key in history:
            nav += f'<a href="{history[key]}">Route history</a>'
        for section in ('companies','trains'):
            current = ' aria-current="page"' if section == kind else ''
            nav += f'<a href="{section}.html"{current}>{section.title()}</a>'
        jumps, body = '', ''
        for date, heading, copy, photo, *refs in rows:
            anchor = date[:4]
            jumps += f'<a href="#y{anchor}">{anchor}</a>'
            sources = ' · '.join(f'<a href="{esc(url)}">{esc(label)}</a>' for label,url in refs)
            body += f'''<section id="y{anchor}"><div><small>{date}</small><h2>{esc(heading)}</h2>
            <p>{esc(copy)}</p><footer>{sources}</footer></div>{figure(photo)}</section>'''
        (target / (kind+'.html')).write_text(f'''<!doctype html>
<html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Railway Atlas</title><link rel="stylesheet" href="../../rail/guide.css">
<header><a href="../../">Railway Atlas</a><a href="../../?region={key}">Route map</a>
<a href="../../stations.html?region={key}">Stations</a></header>
<main><nav>{nav}</nav><small>{esc(names[key])} / {kind.title()}</small>
<h1>{esc(title)}</h1><p>{esc(intro)}</p><nav aria-label="Jump to year">{jumps}</nav>
{body}<nav>{nav}</nav></main></html>''', encoding='utf8')
