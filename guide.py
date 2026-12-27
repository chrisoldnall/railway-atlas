"""The four Liverpool walks through the atlas, rendered as standalone pages."""
from html import escape
from plates import archive, engineering

sources = {
    'Exchange station history': 'https://en.wikipedia.org/wiki/Liverpool_Exchange_railway_station',
    '8D Association · Cheshire Lines stations': 'https://8dassociation.org/cheshire-lines-committee-clc/clc-stations/',
    'RailScot · Southport Lord Street': 'https://www.railscot.co.uk/locations/S/Southport_Lord_Street/',
    'Disused Stations · Gateacre': 'https://www.disused-stations.org.uk/g/gateacre/index.shtml',
    'Class 507 Preservation Society · Underground': 'https://www.class507.org.uk/railway200/merseyrail-underground/',
    '8D Association · On Shed, June 2018': 'https://8dassociation.org/8d/downloads/On_Shed_Vol_8_No2_June_2018.pdf#page=16',
    'Merseytravel · Maghull North': 'https://www.merseytravel.gov.uk/news/june-opening-date-confirmed-for-new-maghull-north-station/',
    'Liverpool City Region · Battery trains': 'https://www.liverpoolcityregion-ca.gov.uk/news/rail-history-made-yet-again-as-mayor-hails-the-launch-of-the-uks-first-battery-powered-trains-in-the-liverpool-city-region'
}

chapters = [
 ('index', '1850–1884', 'Origins', 'Two ways to Southport',
  'A passenger leaving Liverpool for Southport could start by travelling south. The explanation lies in the railway companies that built their own routes into the city.',
  '1850 · A station on Tithebarn Street',
  'Stand at the end of the platforms at Liverpool Exchange and look north. The tracks ran out towards Sandhills, where trains could head for the coast or turn inland. When the terminus opened in 1850, two companies shared it, the Lancashire and Yorkshire Railway and the East Lancashire Railway. Early passengers could find it listed under different names, including Tithebarn Street.',
  ('Coastal route','Exchange|Sandhills|Formby|Southport'),
  '1874 · A second front door',
  'On 2 March 1874 the Cheshire Lines Committee opened Central on Ranelagh Street. Trains left the covered platforms and headed south through a cutting and tunnels towards the river. The name High Level only became useful when the Mersey Railway opened platforms below in 1892. For a traveller, these were two quite different places to catch a train.',
  ('Inland route','Central High Level|Hunts Cross|Aintree Central|Lord Street'),
  '1884 · The long way round',
  'The Southport and Cheshire Lines Extension Railway gave the Cheshire Lines a way into Southport at Lord Street. Follow the orange line out of Central to Hunts Cross. The great turn north takes it through the eastern suburbs and past Aintree, well inland of the coastal line. At the far end, the two companies even had separate stations in the same seaside town.',
  'Orange follows the inland route. Purple traces the coastal corridor via Exchange, using the present alignment north of Sandhills.', [0,1,2]),
 ('closures','1952–1977','Closures','The last train from Central',
  'The inland route disappeared in stages. A train could still leave Central High Level twenty years after the end of passenger services to Lord Street.',
  '1952 · Southport loses a terminus',
  'When Lord Street closed to passengers in January 1952, the loss was most obvious at the northern end. The coastal route into Southport survived. Further south, the old Cheshire Lines tracks carried other trains, including a local service from Central to Gateacre. Closing a destination and lifting a railway were separate decisions.',
  ('Before 1952','Central High Level|Hunts Cross|Gateacre|Lord Street'),
  '1972 · The Gateacre survivor',
  'By the early 1970s, the vast Central train shed served just a short suburban journey. A passenger for Gateacre still travelled out through the south of Liverpool before turning north. In April 1972 the last passenger train ran from High Level. The surface station could now be cleared, while the underground Mersey Railway station continued to serve the Wirral.',
  ('Final local service','Central High Level|Garston|Hunts Cross|Gateacre'),
  '1977 · Exchange follows',
  'Exchange handled its last trains in April 1977. This time a replacement was imminent. Engineers had built a new route taking trains down from the northern approach towards Moorfields. The tracks still led south from Sandhills, but the destination at the end of that short stretch was about to change completely.',
  'Trace the orange route to Gateacre. The grey continuation shows the lost through journey towards Southport. Purple marks the Exchange approach.', [2,3,1,0]),
 ('link','1977–1983','The Link','Under the city, then south',
  'The crucial piece of the Northern Line fits into a short walk across central Liverpool. Below the streets a new tunnel took trains past the old Exchange terminus.',
  '1977 · From Sandhills to Central',
  'Follow a southbound train from Sandhills. The old approach climbed towards the platforms at Exchange. The new alignment descended to Moorfields, then continued under the commercial centre to Central Low Level. By the end of 1977 passengers from the north could reach Central without crossing town on foot.',
  ('Northern Line · Link','Sandhills|Moorfields|Central|Towards Garston'),
  'Two tunnels, different jobs',
  'The Link carried Northern Line trains across the city. The Loop gave Wirral trains a one-way circuit after they crossed beneath the Mersey. At Moorfields and Central passengers could change between the two systems. A Wirral passenger arriving at James Street could go round the city and return to James Street without the train reversing.',
  ('Wirral Line · Loop','James Street|Moorfields|Lime Street|Central|James Street'),
  '1978–83 · Reusing the southern approach',
  'In 1978 electric trains continued through Central to Garston. A connecting tunnel brought them onto part of the old Cheshire Lines approach. On 16 May 1983 services reached Hunts Cross. Look back at the first chapter and the significance becomes clear. The opening stretch of the old journey to Lord Street had become the southern end of the Northern Line.',
  'Compare the purple Exchange approach with the blue Northern Line through Moorfields. The map shows the Link corridor. The Wirral Loop appears in the diagram below.', [4,5,0]),
 ('extensions','2006–2023','New stations','Three ways to grow a railway',
  'Liverpool South Parkway, Maghull North and Headbolt Lane each changed a different part of the journey. One brought lines together, one added a stop and one extended the line.',
  '2006 · Changing at South Parkway',
  'Garston closed in June 2006 as Liverpool South Parkway opened nearby. The new station brought the Northern Line and main-line platforms together, with a bus interchange for onward journeys including the airport. On the map, select the southern example to see the short distance between the old and new stations.',
  ('Southern corridor today','Cressington|South Parkway|Hunts Cross'),
  '2018 · A stop between stations',
  'Maghull North opened in June 2018 between Maghull and Town Green on the Ormskirk branch. This is an infill station. A passenger looking out of the window before it opened would already have travelled across the site. The new platforms gave people in north Maghull a closer place to board.',
  ('Ormskirk branch today','Maghull|Maghull North|Town Green'),
  '2023 · Beyond the third rail',
  'At Kirkby, electric trains from Liverpool used to finish where trains towards Wigan began. In October 2023 the interchange moved east to Headbolt Lane. Battery-equipped Class 777 trains charge while running on the electrified network and use stored energy beyond Kirkby. That let Merseyrail extend passenger service without laying a live third rail along the extra stretch.',
  'Blue shows the present network. Select a station below the map to inspect each change. The orange marker identifies the former Garston site.', [5,6,7])
]


def diagram(pair):
    title, route = pair
    names = route.split('|')
    if names[0] == names[-1]:
        return f'''<figure><strong>{title}</strong><svg viewBox="0 0 265 180" role="img" aria-label="James Street via Moorfields, Lime Street and Central back to James Street">
        <rect x="42" y="38" width="178" height="102" rx="32" fill="none" stroke="currentColor" stroke-width="4"/>
        <g fill="currentColor"><polygon points="124,30 140,38 124,46"/><polygon points="140,132 124,140 140,148"/></g>
        <circle cx="85" cy="38" r="6"/><circle cx="220" cy="89" r="6"/><circle cx="178" cy="140" r="6"/><circle cx="42" cy="89" r="6"/>
        <text x="43" y="20">Moorfields</text><text x="127" y="94">Lime Street</text><text x="150" y="166">Central</text><text x="54" y="80">James</text><text x="54" y="100">Street</text>
        </svg><small>City circuit · schematic</small></figure>'''
    height = 36 * len(names)
    dots = ''.join(f'<circle cx="22" cy="{19+i*36}" r="6"/><text x="44" y="{24+i*36}">{name}</text>'
                   for i,name in enumerate(names))
    return f'''<figure><strong>{title}</strong><svg viewBox="0 0 265 {height}" role="img" aria-label="{route.replace('|', ' to ')}">
    <path d="M22 19V{height-17}"/>{dots}</svg><small>Selected stops · schematic</small></figure>'''


def build(folder):
    for i, chapter in enumerate(chapters):
        slug, years, label, title, intro, h1, a, d1, h2, b, d2, h3, c, caption, refs = chapter
        nav = ''.join(f'<a href="{s}.html" {"aria-current=page" if i==j else ""}><small>0{j+1} · {y}</small>{l}</a>'
                      for j,(s,y,l,*_) in enumerate(chapters))
        links = ''.join(f'<li><a href="{url}">{escape(name)}</a></li>'
                        for j in refs for name,url in [list(sources.items())[j]])
        nxt = chapters[i+1] if i<3 else None
        forward = f'{nxt[0]}.html' if nxt else '../../?region=liverpool'
        next_title = nxt[3] if nxt else 'Explore the full atlas'
        (folder/f'{slug}.html').write_text(f'''<!doctype html>
<html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Railway Atlas</title><link rel="stylesheet" href="../../vendor/leaflet.css"><link rel="stylesheet" href="../../guide.css?v=5">
<header><a href="../../?region=liverpool">← Railway Atlas</a><a href="../../stations.html?region=liverpool">Stations</a><a href="explorer.html">Explorer ↗</a></header>
<main><nav aria-label="Chapters">{nav}</nav>
<article data-chapter="{i}"><p><a href="companies.html">Companies</a> · <a href="trains.html">Trains</a></p><aside>Liverpool &amp; Merseyside &nbsp; / &nbsp; Chapter 0{i+1}</aside>
<h1>{title}</h1><p class="intro">{intro}</p>
<section><div id="map" aria-label="Interactive route map"></div><div id="points"></div>
<p id="caption">{caption} Routes are reconstructed on a modern map.</p></section>
<h2>{h1}</h2><p>{a}</p>{archive(i)}<h2>{h2}</h2><p>{b}</p>
<div class="pair">{diagram(d1)}{diagram(d2)}</div>
<h2>{h3}</h2><p>{c}</p>{engineering(i)}
<footer>Sources and further reading<ul>{links}</ul></footer>
<a class="next" href="{forward}">{next_title} →</a></article></main>
<script src="../../vendor/leaflet.js"></script><script src="../../atlas.js?v=4"></script><script src="../../guide.js?v=6"></script></html>''', encoding='utf8')
