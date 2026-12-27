"""Render photographs with individual provenance and dated comparison labels."""
from html import escape

# These photographs illustrate the alignment rather than identifiable station fabric.
CONTEXT = {
    'sefton-maghull': 'The path pictured is about 700 metres north of the station marker.',
    'woodvale': 'This view shows the route about 2.7 km north of Woodvale. The original station site is outside the photograph.',
    'mossbridge': 'The path follows the former railway close to the site. The photograph does not establish which station structures survive.',
    'gateacre': 'The trail follows the alignment close to the former station.',
    'childwall': 'This is the former railway at Well Lane, near the station site.'
}

NOTES = {
    'liverpool-central-high-level': 'The earlier view looks into the railway cutting. The later one shows the street entrance for trains that now run underground.',
    'liverpool-exchange': 'The platforms and train shed have gone. Look for the stone arches in the surviving Tithebarn Street frontage.',
    'west-derby': 'The old building is easiest to spot from the road. From the path, look for the raised platform edges on either side.',
    'st-michaels': 'Compare the height of the platforms against the railway cutting and the space once occupied by the canopy.',
    'aintree-central': 'This photograph was taken after regular services ended. The separate Aintree station on the Ormskirk line still serves the racecourse.',
    'southport-lord-street': 'Both photographs postdate closure. The clock tower identifies the original terminus in both views.',
    'kirkby': 'Both views predate the move of the interchange to Headbolt Lane in 2023.',
    'headbolt-lane': 'Compare opening day with the following spring. The buffers mark where Merseyrail trains stop.',
    'garston': 'The station closed in 2006. Liverpool South Parkway opened on a different site.',
}

def credit(licence):
    if licence == 'Public domain':
        return licence
    if licence == 'CC0':
        slug = 'publicdomain/zero/1.0'
    else:
        _, kind, version = licence.split()
        slug = f'licenses/{kind.lower()}/{version}'
    return f'<a href="https://creativecommons.org/{slug}/">{licence}</a>'


def render(folder, key, pictures):
    pair = len(pictures) == 2
    title = 'Through the years' if pair else 'Along the former line' if key in CONTEXT else 'From the archive'
    frames = []
    for i,(year, path, caption, author, licence, url) in enumerate(pictures):
        if not (folder / 'story' / path).is_file() and not (folder / path).is_file():
            raise FileNotFoundError(path)
        label = (['Earlier view · ', 'Later view · '][i] if pair else '') + str(year)
        frames.append(f'''<figure><small>{label}</small>
        <a class="enlarge" href="../{path}" aria-label="Enlarge {escape(caption)}">
        <img src="../{path}" alt="{escape(caption)}"><span aria-hidden="true">⤢</span></a>
        <figcaption>{escape(caption)}<small><a href="{escape(url)}">{escape(author)}</a> · {credit(licence)} · WebP copy</small></figcaption></figure>''')
    note = NOTES.get(key, CONTEXT.get(key, 'Photographs may show different viewpoints.' if pair else ''))
    extra = ''
    if key in ('gateacre','childwall'):
        extra = f'<a href="https://www.disused-stations.org.uk/{key[0]}/{key}/index.shtml">Explore the Disused Stations archive ↗</a>'
    if key == 'aintree-central':
        extra = '<a href="https://www.barnabyrichards.com/liverpools-forgotten-stations-aintree-central/">Aintree Central · site photographs by Barnaby Richards ↗</a>'
    if key == 'woodvale':
        extra = '<a href="https://www.flickr.com/photos/formbycivicsociety/4746514113/">Woodvale in the 1940s · Formby Civic Society ↗</a>'
    return f'''<div class="collection"><h2>{title}</h2>
    <div class="frames">{''.join(frames)}</div><div>{escape(note)}</div>{extra}</div>'''
