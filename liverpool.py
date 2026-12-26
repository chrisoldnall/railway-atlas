"""Adapter for the archived Liverpool time slider and basemap."""
import math
SEGMENTS = ('central', 'trunk', 'southport', 'ormskirk', 'kirkby', 'exchange')
STATUS = ('open', 'remains', 'demolished', 'unknown')


def project(pt):
    """Match the archived basemap's zoom 11 Web Mercator tile origin."""
    lon, lat = pt
    if not (-3.3 < lon < -2.5 and 53.2 < lat < 53.9):
        raise ValueError(f'Outside the atlas extent: {pt}')
    x = ((lon + 180) / 360 * 2048 - 1006) * 256
    y = ((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) * 1024 - 660) * 256
    return [round(x, 4), round(y, 4)]


def network(sites, routes):
    if set(routes) != set(SEGMENTS):
        raise ValueError('Unexpected route IDs')
    result, used = [], set()
    for key in SEGMENTS:
        line = routes[key]
        path = list(map(project, line['geometry']['coordinates']))
        cursor = 0
        for name in line['properties']['stops']:
            site = sites[name]
            point = project(site['geometry']['coordinates'])
            props = site['properties']
            i = min(range(len(path)), key=lambda j: math.dist(path[j][:2], point))
            if i < cursor or math.dist(path[i][:2], point) > 1:
                raise ValueError(f'{key}: {name} out of order or over 45 m from a vertex')
            path[i].extend([props["name"], STATUS.index(props['status']), props.get('note', '')])
            used.add(name)
            cursor = i + 1
        result.append(path)
    if set(sites) != used:
        raise ValueError(f'Unreferenced sites: {set(sites) - used}')
    return result


