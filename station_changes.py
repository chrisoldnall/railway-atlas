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


def timeline(key, site, url, events):
    if key not in events:
        return ''
    locations, rows = [], []
    for event in events[key]:
        date, name = event['date'], event['name']
        note = event.get('note', '')
        point = event.get('latlon', site['geometry']['coordinates'][::-1])
        number = 0
        if point:
            if point not in locations:
                locations.append(point)
            number = locations.index(point)+1
        rows.append(f'<button data-site="{number}"><small>{escape(date)}</small>'
                    f'<strong>{escape(name)}</strong>{escape(note)}</button>')
    links = f'<a href="{escape(url)}">Station history</a>'
    if key in EXTRA:
        href, label = EXTRA[key]
        links += f' · <a href="{href}">{escape(label)}</a>'
    return f"""<div id="timeline"><h2>Names and locations</h2>
    <small>Select a date to highlight the site. Pins show approximate locations on modern streets. A repeated number means the same site. Teal lines trace the atlas routes.</small>
    <div class="eras"><div><div id="sites" data-key="{key}" data-points="{[list(p) for p in locations]}" aria-label="Station locations"></div>
    <output aria-live="polite" id="era"></output></div><div class="dates">{''.join(rows)}</div></div>
    <small>{links}</small></div>"""
