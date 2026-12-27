"""Station essays and dated working examples. All timetable times are local."""
from html import escape
import re
from guide import sources

DK = 'https://lyrs.org.uk/new/wp-content/uploads/2022/04/Document_1911_Dick_Kerr_Lpool_SPort_Electrification_Booklet.pdf'
SHED = 'https://8dassociation.org/8d/downloads/On_Shed_Vol_8_No2_June_2018.pdf'
BOOK = 'https://www.merseyrail.org/media/dsoltun1/northern-line-booklet-17may26-compressed.pdf'
REFS = {
    'highphoto': ('Alan Murray-Rust · 46520 at Central, 1967','https://commons.wikimedia.org/wiki/File:46520_at_Liverpool_Central_Station_%E2%80%93_1967_%E2%80%93_3_-_geograph.org.uk_-_6746612.jpg'),
    'lydiate': ('Historic England · Lydiate Station, Great Altcar, archive BF003736','https://historicengland.org.uk/images-books/photos/volume/BF003736'),
    'garston': ('Historic England · Garston Station, record 499704','https://historicengland.org.uk/listing/heritage-gateway/results/record/0d636742-8028-4a8c-8b7c-e1f9aaf2d338/499704'),
    'cress': ('Historic England · Cressington Station, Images of England','https://historicengland.org.uk/images-books/photos/item/IOE01/06043/15'),
    'sefton': ('National Museums Liverpool · Sefton Historic Settlement study','https://images.liverpoolmuseums.org.uk/2020-01/Sefton-Part-6.pdf#page=78'),
    'clc': ('8D Association · Cheshire Lines stations', sources['8D Association · Cheshire Lines stations']),
    'north': ('8D Association · North Liverpool Extension, maps and dated photographs', 'https://8dassociation.org/clc-north-liverpool-extension/'),
    'tunnel': ('Rail Engineer · Eighth wonder, the reconstruction of Central Tunnel', 'https://www.railengineer.co.uk/eighth-wonder/'),
    'child': ('Disused Stations · Childwall and December 1895 timetable', 'https://www.disused-stations.org.uk/c/childwall/index.shtml'),
    'gate': ('Disused Stations · Gateacre, signal boxes and closure', 'https://www.disused-stations.org.uk/g/gateacre/index.shtml'),
    'exchange': ('Disused Stations · Liverpool Exchange, timetables and final trains', 'https://www.disused-stations.org.uk/l/liverpool_exchange/index.shtml'),
    'heritage': ('Historic England · Sefton Lane site record MME18176', 'https://historicengland.org.uk/listing/heritage-gateway/results/record/129c3508-8b05-492e-815b-a72f42082f07/MME18176'),
    'link': ('National Railway Museum · Rail reinvention in Liverpool', 'https://blog.railwaymuseum.org.uk/rail-reinvention-in-liverpool-part-1-merseyrail-electrics/'),
    'park': ('Department for Transport · Station usage and demand forecasts, South Parkway case study', 'https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/3932/demand-forecasting-report.pdf#page=145'),
    'moor': ('Network Rail · Final platform upgrade at Moorfields', 'https://www.networkrailmediacentre.co.uk/news/final-platform-upgrade-at-moorfields-station-to-be-completed-this-weekend'),
    'coast': ('Class 507 Preservation Society · Liverpool to Southport electrification', 'https://www.class507.org.uk/railway200/liverpool-to-southport-electrification/'),
    'orm': ('Community Rail Lancashire · Ormskirk station history and historic photographs', 'https://communityraillancashire.co.uk/wp-content/uploads/2020/01/Ormskirk-History-Poster.pdf'),
    'knowsley': ('Knowsley Archives · History of Kirkby', 'https://archives.knowsley.gov.uk/kirkby/history-of-kirkby/'),
    'rollout': ('Liverpool Chamber · January 2023 Kirkby fleet and timetable notice', 'https://www.liverpoolchamber.org.uk/news/2023/01/kirkby-timetable-changes-as-class-777-roll-out-continues/'),
    'magbuild': ('Merseytravel · Building Maghull North, bridge and lifts', 'https://www.merseytravel.gov.uk/news/new-maghull-north-station-starts-to-take-shape-following-recent-milestone/'),
    'mag': ('Merseytravel · Maghull North opening announcement', sources['Merseytravel · Maghull North']),
    'head': ('Liverpool City Region · Battery trains at Headbolt Lane', sources['Liverpool City Region · Battery trains']),
}
for key, page, subject in [
    ('steam',10,'steam operation'), ('dk',11,'passenger services'), ('express',28,'train performance'),
    ('power',29,'Formby power house'), ('battery',32,'batteries and Aintree supply'),
    ('plant',39,'rotary converters'), ('national',48,'Grand National trains')
]:
    REFS[key] = (f'Dick, Kerr & Co. · Electric Traction on a Main Line Railway (1911), {subject}', DK+f'#page={page}')
for key, page, title in [('dixon',12,'Rod Dixon · Working the Liverpool–Garston line'),
                         ('south',16,'The return of electric services'),
                         ('peden',22,'Jim Peden · Aintree local, summer 1959')]:
    REFS[key] = (title + ' · On Shed, June 2018', SHED+f'#page={page}')

# Individual columns in the Monday–Saturday tables effective 18 May 2026.
RUNS = [
    (3, 'liverpool-central moorfields sandhills bank-hall bootle-oriel-road bootle-new-strand seaforth-litherland waterloo blundellsands-crosby hall-road hightown formby freshfield ainsdale hillside birkdale southport',
     '0602 0605 0609 0611 0613 0614 0616 0619 0622 0624 0627 0631 0633 0637 0640 0643 0649'),
    (11,'liverpool-central moorfields sandhills kirkdale rice-lane fazakerley kirkby headbolt-lane',
     '0605 0607 0612 0615 0617 0619 0623 0626'),
    (11,'liverpool-central moorfields sandhills kirkdale walton orrell-park aintree old-roan maghull maghull-north town-green aughton-park ormskirk',
     '0610 0613 0618 0621 0623 0625 0628 0630 0633 0636 0639 0642 0645'),
    (11,'hunts-cross liverpool-south-parkway cressington aigburth st-michaels brunswick liverpool-central moorfields sandhills kirkdale walton orrell-park aintree old-roan maghull maghull-north town-green aughton-park ormskirk',
     '0606 0610 0612 0614 0617 0619 0625 0628 0633 0636 0638 0640 0643 0645 0648 0651 0654 0657 0700')
]


def schedule(key, sites):
    for page, route, column in RUNS:
        stops, times = route.split(), column.split()
        if key not in stops:
            continue
        assert len(stops) == len(times)
        i = stops.index(key)
        # Include the endpoints and the immediate neighbours, with gaps marked.
        entries = []
        previous = -1
        for j in sorted({0, max(0,i-1), i, min(i+1,len(stops)-1), len(stops)-1}):
            if j-previous>1:
                entries.append('<li class="skip">Intermediate calls omitted</li>')
            t = times[j]
            label = escape(sites[stops[j]]['properties']['name'])
            entries.append(f'<li class="{"here" if j==i else "call"}"><time>{t[:2]}:{t[2:]}</time>{label}</li>')
            previous = j
        return f'''<details class="schedule"><summary>Compare a scheduled train · May 2026</summary>
        <ol>{''.join(entries)}</ol><div>Selected calls from one Monday–Saturday working.
        Published times, not a record of actual running.
        <a href="{BOOK}#page={page}">Merseyrail Northern Line timetable · PDF page {page}</a></div></details>'''
    if sites[key]['properties']['status'] == 'open':
        raise ValueError(f'No example service for {key}')
    return ''


def read_chapters(folder, sites):
    essays = {}
    for row in (folder/'chronicles.txt').read_text(encoding='utf8').splitlines():
        key, title, a, b, label, item = row.split('|')
        if key in essays or not all('[' in s for s in (a,b,item)):
            raise ValueError(key)
        essays[key] = title,a,b,label,item
    if essays.keys() != sites.keys():
        raise ValueError(essays.keys() ^ sites.keys())
    return essays


def history(key, sites, photos, essay, source):
    title, a, b, label, item = essay
    refs = dict(REFS)
    for tag, station in dict(station=key, extension='lydiate', lord='southport-lord-street',
                             beach='ainsdale-beach', race='aintree-central', strand='bootle-new-strand',
                             rice='rice-lane', faz='fazakerley', kirk='kirkby', walton='walton', aintree='aintree').items():
        name = sites[station]['properties']['name']
        refs[tag] = (f'Wikipedia · {name} station chronology', source(station, name))
    used = []

    def cite(tags):
        citations = []
        for tag in tags.split():
            records = [(f'{person} · {caption} ({year}), Wikimedia Commons', url)
                       for year,_,caption,person,_,url in photos] if tag=='photo' else [refs[tag]]
            for record in records:
                if record not in used:
                    used.append(record)
                n = used.index(record)+1
                citations.append(f'<a href="#ref-{n}" aria-label="Source {n}">[{n}]</a>')
        return '<sup>'+ ' '.join(citations)+'</sup>'

    def paragraph(s):
        return re.sub(r'\[([a-z ]+)\]',lambda match: cite(match[1]),escape(s))
    # Keep the local station chronology available for the opening summary.
    lead = cite('station')
    counterpart = {'kirkdale': 'old-roan', 'old-roan': 'kirkdale'}.get(key)
    related = ''
    if counterpart:
        other = escape(sites[counterpart]['properties']['name'])
        related = f'<a href="{counterpart}.html#record">See 508141 at {other} →</a>'
    story = f'''<h2>{escape(title)}</h2><p>{paragraph(a)}</p><p>{paragraph(b)}</p>
    <aside id="record" class="ledger"><small>From the records</small><h3>{escape(label)}</h3>
    <p>{paragraph(item)}</p>{related}</aside>{schedule(key,sites)}'''
    links = ''.join(f'<li id="ref-{i}"><a href="{escape(url)}">{escape(name)}</a></li>'
                    for i,(name,url) in enumerate(used,1))
    return lead, story, f'<h2 id="sources">Sources and records</h2><ol class="sources">{links}</ol>'
