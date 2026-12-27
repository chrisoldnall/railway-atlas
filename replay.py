"""Readings from Dick, Kerr & Co., 1911, electric diagram (fig. 2, page 13).
Each time is a rounded minute offset from the 05:00 grid origin. The horizontal
scale is five minutes per small division. No claims about intermediate calls.
"""
import json
from math import dist

SOURCE = 'https://lyrs.org.uk/new/wp-content/uploads/2022/04/Document_1911_Dick_Kerr_Lpool_SPort_Electrification_Booklet.pdf#page=13'

# Solid traces leaving Liverpool. Follow the trace across Hall Road to
# distinguish through trains from short workings. Ranges are end-exclusive.
NORTH = [10,31,70,86,110,120,130,140,147,*range(160,221,10),223,*range(230,1100,10),1110]
THROUGH = {31,86,120,147,180,210,230,250,270,280,*range(290,710,20),
           710,730,750,770,790,810,830,850,870,890,900,910,930,960,990,1020,1050,1070,1090,1110}
# Traces descending from Southport. Several peaks sit between whole-minute
# grid divisions. Keep the observed gaps, including the thinner late service.
SOUTH = [5,60,100,120,155,172,190,195,213,230,253,273,293,316,333,353,373,
         393,415,433,453,473,493,513,533,553,573,593,613,633,654,673,693,
         712,733,753,778,793,818,833,853,872,892,932,954,984,1015,1045,1075,1095]
SHORT = [35,50,100,150,160,170,188,205,217,247,268,285,305,325,345,365,
         385,405,425,445,465,485,505,528,545,565,585,605,625,645,665,685,
         706,725,730,745,766,785,806,825,845,865,885,905,925,945,965,985,
         1005,1025,1046,1055,1075,1085,1096]
# Dashed paths, including peak extras. Pairs are (departure, elapsed minutes).
FAST_N = [(198,30),(250,25),(510,25),(690,25),(733,29),(752,29),(792,28),(810,30),(850,25)]
FAST_S = [(210,28),(225,29),(247,29),(268,25),(288,25),(308,25),
          (508,30),(688,26),(748,26),(805,30),(867,26)]


def journeys():
    runs = []
    def add(origin, end, kind, start, duration, hall=None):
        runs.append(dict(origin=origin, end=end, kind=kind, start=start+300,
                         finish=start+300+duration, hall=300+start+hall if hall else None))
    for t in NORTH:
        if t in THROUGH:
            peak = 710 <= t <= 790
            add('L','S','local',t,40 if peak else 37,18 if peak else 16)
        else:
            add('L','H','short',t,17)
    for t in SOUTH:
        add('S','L','local',t,37,20)
    for t in SHORT:
        add('H','L','short',t,17)
    for a,b,rows in [('L','S',FAST_N),('S','L',FAST_S)]:
        for t,d in rows:
            add(a,b,'fast',t,d)
    return sorted(runs,key=lambda r:r['start'])


def build(target, sites, routes):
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
    data = dict(source=SOURCE, path=path, stops=stops, runs=journeys())
    (target/'electric.json').write_text(json.dumps(data),encoding='utf8')
