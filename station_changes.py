"""Selected milestones. Coordinates are approximate site centres in lat/lon.
None marks a known event with insufficient location evidence. Omitted positions
use the station point already in the atlas. Sources accompany each profile.
"""
from html import escape

CHANGES = {
    'blundellsands-crosby': [
        ('24 July 1848','Crosby','North of Warren House Lane, now Mersey Road.',(53.48550,-3.03803)),
        ('1 June 1852','Crosby','About 250 yards north, just south of Blundellsands Road.',(53.48722,-3.03991)),
        ('1865','Blundellsands for Crosby','Across the road to the present site.'),
        ('November 1865','Blundellsands & Crosby','The name changed again on the same site.')],
    'birkdale': [
        ('July 1848','Gilbert’s Crossing','The first stopping place is too uncertain to plot.',None),
        ('By December 1848','Old Gilbert’s','The crossing opposite today’s Dunkirk Road.',(53.6255,-3.02192)),
        ('1851–52','Birkdale','The station moved nearer to Southport.'),
        ('1854','Birkdale Park','The name advertised the growing district.'),
        ('1865','Birkdale','The shorter name returned.')],
    'sandhills': [
        ('1854','Sandhills','North of Sandhills Lane. Liverpool North Docks was another early name.',(53.43093,-2.9916)),
        ('By July 1881','Sandhills','The platforms were now south of the lane.')],
    'southport': [
        ('1848','Southport Eastbank Street','The temporary terminus between Portland and Eastbank streets.',(53.6418,-3.0031)),
        ('5 August 1851','Southport Chapel Street','The line extended further into town.'),
        ('1969','Southport','The street name disappeared from the timetable.')],
    'bootle-new-strand': [
        ('1850','Marsh Lane','The first station lay north of the road. Its exact position is omitted.',None),
        ('1886','Marsh Lane & Strand Road','Replacement platforms south of the road.'),
        ('6 March 1967','Bootle New Strand','Named for the shopping centre.')],
    'bootle-oriel-road': [('1876','Bootle'),('2 June 1924','Bootle Oriel Road')],
    'seaforth-litherland': [('1850','Seaforth'),('1886','Seaforth','Rebuilt on an embankment.'),('July 1905','Seaforth & Litherland')],
    'hightown': [('1848','Hightown'),('1850s','Hightown & Ince'),('By 1861','Hightown')],
    'formby': [('1848','Formby & Altcar'),('1866','Formby'),('1913','Formby','Station rebuilt.')],
    'kirkdale': [('1848','Bootle Lane'),('1876','Kirkdale')],
    'rice-lane': [('1848','Preston Road'),('May 1984','Rice Lane')],
    'aigburth': [('1864','Mersey Road'),('1880','Mersey Road & Aigburth'),('Today','Aigburth')],
    'knotty-ash': [('1879','Old Swan & Knotty Ash'),('1888','Knotty Ash & Stanley')],
    'aintree-central': [('1880','Aintree Racecourse'),('1950','Aintree Central')],
    'sefton-maghull': [('1884','Sefton'),('1886','Sefton & Maghull')],
    'mossbridge': [('1886','Barton & Halsall'),('1894','Mossbridge')],
    'ainsdale-beach': [('1901','Seaside'),('1912','Ainsdale Beach')],
}

EXTRA = {
    'southport': ('https://en.wikipedia.org/wiki/Southport_Eastbank_Street_railway_station','Eastbank Street'),
    'blundellsands-crosby': ('https://www.sefton.gov.uk/media/2007/blundellsands-conservation-area-appraisal-2008.pdf#page=13','Sefton conservation appraisal'),
}
for key in ('bootle-new-strand','bootle-oriel-road'):
    EXTRA[key] = ('https://www.rchs.org.uk/wp-content/uploads/2017/11/Fazakerley-Junction-North-Mersey-Branch-railway-LY-Notes.pdf#page=3','Railway & Canal Historical Society')


def timeline(key, site, url):
    if key not in CHANGES:
        return ''
    locations, rows = [], []
    for date, name, *details in CHANGES[key]:
        note = details[0] if details else ''
        point = details[1] if len(details)>1 else site['geometry']['coordinates'][::-1]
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
