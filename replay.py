"""Readings from Dick, Kerr & Co., 1911, electric diagram (fig. 2, page 13).
Each time is a rounded minute offset from the 05:00 grid origin. The horizontal
scale is five minutes per small division. No claims about intermediate calls.
"""
import json
from math import dist

# Observed north/south departures, Hall Road short workings and dashed
# express traces (departure offset, elapsed minutes). All units are minutes.

def journeys(table):
    origin_minute = table["origin"]
    runs = []
    def add(origin, end, kind, start, duration, hall=None):
        runs.append(dict(origin=origin, end=end, kind=kind, start=start+origin_minute,
                         finish=start+origin_minute+duration, hall=origin_minute+start+hall if hall else None))
    for t in table['north']:
        if t in table['through']:
            peak = 710 <= t <= 790
            add('L','S','local',t,40 if peak else 37,18 if peak else 16)
        else:
            add('L','H','short',t,17)
    for t in table['south']:
        add('S','L','local',t,37,20)
    for t in table['short']:
        add('H','L','short',t,17)
    for a,b,rows in [('L','S',table['fast_n']),('S','L',table['fast_s'])]:
        for t,d in rows:
            add(a,b,'fast',t,d)
    return sorted(runs,key=lambda r:r['start'])


def build(target, sites, routes, table):
    def coords(key):
        return routes[key]['geometry']['coordinates']
    # Reject small reversals left by stitched track fragments along the
    # northbound corridor. Do not alter the atlas source geometry.
    path = coords('exchange')[:]
    for point in coords('southport')[1:]:
        if point[1] > path[-1][1]:
            path.append(point)
    names = {'bootle-oriel-road':'Bootle','liverpool-exchange':'Liverpool Exchange','bootle-new-strand':'Marsh Lane & Strand Road'}
    stops = []
    for key in ['liverpool-exchange'] + routes['southport']['properties']['stops']:
        if key=='hillside':  # opened in 1926
            continue
        site = sites[key]
        pos = site['geometry']['coordinates']
        idx = min(range(len(path)),key=lambda j:dist(path[j],pos))
        stops.append(dict(id=key,name=names.get(key,site['properties']['name']),index=idx))
    data = dict(source=table['source'], path=path, stops=stops, runs=journeys(table))
    (target/'electric.json').write_text(json.dumps(data),encoding='utf8')
