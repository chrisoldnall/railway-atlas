"""Selected milestones. Coordinates are approximate site centres in lat/lon.
None marks a known event with insufficient location evidence. Omitted positions
use the station point already in the atlas. Sources accompany each profile.
"""
from html import escape

EXTRA = {
    'southport': ('https://en.wikipedia.org/wiki/Southport_Eastbank_Street_railway_station','Eastbank Street'),
    'blundellsands-crosby': ('https://www.sefton.gov.uk/media/2007/blundellsands-conservation-area-appraisal-2008.pdf#page=13','Sefton conservation appraisal'),
}
for key in ('bootle-new-strand','bootle-oriel-road'):
    EXTRA[key] = ('https://www.rchs.org.uk/wp-content/uploads/2017/11/Fazakerley-Junction-North-Mersey-Branch-railway-LY-Notes.pdf#page=3','Railway & Canal Historical Society')


# Each line represents a passenger movement, except the explicitly numbered
# airport plans. Symbols are independent of the geographic layer.
EXTRA.update({
    'euxton-balshaw-lane': ('https://rchs.org.uk/wp-content/uploads/2023/09/Railway-Passenger-Stations.pdf#page=65', 'RCHS · opening notice'),
    'aigburth': ('https://www.railscot.co.uk/locations/A/Aigburth/', 'RAILSCOT · Aigburth'),
    'liverpool-exchange': ('https://www.disused-stations.org.uk/l/liverpool_exchange/index.shtml', 'Disused Stations · Exchange'),
    'edinburgh-waverley': ('https://www.networkrail.co.uk/who-we-are/our-history/iconic-infrastructure/the-history-of-edinburgh-waverly-station/', 'Network Rail · rebuilding'),
    'farnworth': ('https://en.wikipedia.org/wiki/Farnworth_railway_station#History', 'Farnworth · tunnel works'),
})

PLANS = {
    'three': ('Three separate stations', 'M8 38H68M69 28V48M192 38H132M131 28V48M100 2V27M90 28H110', [(54,38),(146,38),(100,15)]),
    'passing': ('Line before opening', 'M8 30H192', []),
    'race': ('Race specials only', 'M8 30H145M146 18V42', [(130,30)]),
    'through': ('Through stop', 'M8 30H192', [(100,30)]),
    'terminus': ('Terminating trains', 'M8 30H145M146 18V42', [(130,30)]),
    'mixed': ('Through and terminating trains', 'M8 17H192M8 44H126M127 34V54', [(110,17),(110,44)]),
    'junction': ('Connecting routes', 'M8 30H192M100 30Q140 30 150 8H192', [(100,30)]),
    'closed': ('No regular passenger calls', 'M8 30H192M90 20L110 40M90 40L110 20', []),
    'end-on': ('Change between terminating trains', 'M8 30H94M94 18V42M106 18V42M106 30H192', [(78,30),(122,30)]),
    'levels': ('Interchange on two levels', 'M8 14H192M8 46H192M100 14V46', [(100,14),(100,46)]),
    'crossing': ('Two routes linked by a walkway', 'M8 14H192M46 54L158 32M100 14V43', [(100,14),(100,43)]),
    'branch': ('Only one arm served', 'M8 40H192M60 40Q88 40 102 14H192', [(132,14)]),
    'bays': ('Seven through platforms · four bays', 'M8 16H192M8 43H83M83 33V53M118 43H192M118 33V53', [(100,16)]),
}
for count in (2, 3, 4):
    heights = [30 + 14 * (i - (count - 1) / 2) for i in range(count)]
    PLANS[str(count)] = (f'{count} terminal platforms',
                         ''.join(f'M8 {y}H173m0 -5v10' for y in heights), [(154,y) for y in heights])


def diagram(kind):
    if not kind:
        return ''
    if kind not in PLANS:
        raise ValueError(f'Unknown service schematic: {kind}')
    label, path, dots = PLANS[kind]
    symbols = ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff"/>' for x,y in dots)
    return f'''<span class="diagram"><svg viewBox="0 0 200 60" aria-hidden="true" fill="none"
      stroke="currentColor" stroke-width="3"><path d="{path}"/>{symbols}</svg>
      <span>{label}<small>Service schematic · not to scale</small></span></span>'''


def timeline(key, site, url, events, region):
    locations, rows = [], []
    for i, event in enumerate(events[key]):
        point = event.get('latlon', site['geometry']['coordinates'][::-1])
        number = 0
        if point:
            if point not in locations:
                locations.append(point)
            number = locations.index(point)+1
        rows.append(f'''<button data-site="{number}" aria-pressed="{str(i==0).lower()}">
          <small>{escape(event['date'])}</small><strong>{escape(event['name'])}</strong>
          <span class="event-note">{escape(event['note'])}</span>{diagram(event.get('layout'))}</button>''')
    links = f'<a href="{escape(url)}">Station chronology</a>'
    if key in EXTRA:
        href, label = EXTRA[key]
        links += f' · <a href="{escape(href)}">{escape(label)}</a>'
    return f"""<div id="timeline"><h2>Station timeline</h2>
    <small>Select a date or a numbered site. Pins mark approximate sites on a modern map. A question mark means the position is uncertain. Diagrams show how trains served the station, not exact track positions.</small>
    <div class="eras"><div class="dates">{''.join(rows)}</div><div class="focus">
    <div id="sites" data-region="{region}" data-centre="{site['geometry']['coordinates'][::-1]}" data-key="{key}" data-points="{locations or [site['geometry']['coordinates'][::-1]]}" aria-label="Station locations"></div>
    <div class="stepper"><button id="previous" aria-label="Previous milestone">←</button>
    <span id="progress"></span><button id="next" aria-label="Next milestone">→</button></div>
    <div aria-live="polite"><output id="era"></output><div id="detail"></div></div></div></div>
    <small>{links} · <a href="#sources">Sources and records</a></small></div>"""
