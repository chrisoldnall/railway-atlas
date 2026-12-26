"""Illustrated Liverpool plates. SVG coordinates are diagram units only."""

records = [
    ('Liverpool_Exchange_Station_2057102_9e8419a0.jpg', 'Ben Brooksbank', '12 April 1954',
     'An express for Blackpool under the roof at Exchange',
     'Look along the platform towards the buffer stops. This later photograph records the rebuilt station, decades after the original Tithebarn Street terminus opened.',
     'Central and Lime Street', 'Find the dark footprint of Central below Lime Street. Follow its narrowing end to the south-east, where the tracks funnelled into the approach through the city.', '53.405/-2.979'),
    ('Liverpool_Exchange_railway_station.jpg', 'RuthAS', '4 May 1968',
     'Steam at the departure end of Exchange',
     'The train shed still covered the platforms nine years before closure. The surviving northern railway would soon need a different way into the centre.',
     'The Exchange approach', 'Start at Exchange Station and follow the tracks north as the platform roads converge. Trains bound for the underground had to leave this approach before it reached the terminus.', '53.410/-2.991'),
    ('Moorfields_railway_station_in_1977.jpg', 'Peter Whatley', '1977',
     'A Rock Ferry train enters the new deep platform at Moorfields',
     'The curve of the tunnel is visible above the train. This is the single Wirral platform on the Loop. The two Northern Line tracks pass through the station on a different level.',
     'Above Central Tunnel', 'Look for Duke Street running diagonally across the street grid. Beneath this area the separate approaches from Central meet the older two-track tunnel. This survey records the streets above the works, decades before the Link.', '53.400/-2.979'),
    ('777140_at_Headbolt_Lane_190324_%2853598633955%29.jpg', 'Foulger Rail Photos', '19 March 2024',
     'Class 777 unit 777140 at Headbolt Lane',
     'The red buffer stops mark the limits of the two electric platform tracks. Passengers continuing towards Wigan change trains here.',
     'Garston before South Parkway', 'Follow the diagonal railway across the older east–west corridor. The tracks approach each other at an angle. Today a passenger walkway brings the two sets of platforms into one interchange.', '53.358/-2.891')
]


def archive(i):
    file, author, date, title, note, location, clue, centre = records[i]
    licence = ('Public domain' if i == 1 else
               '<a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>')
    return f'''<section class="records" aria-label="Photograph and historical map">
    <div><a href="archive/photo{i+1}.webp"><img loading="lazy" src="archive/photo{i+1}.webp" alt="{title}"></a>
    <small>Photograph · {date}</small><h3>{title}</h3><p>{note}</p>
    <small><a href="https://commons.wikimedia.org/wiki/File:{file}">{author} · Wikimedia Commons</a> · {licence} · WebP copy</small></div>
    <div><a href="archive/survey{i+1}.webp"><img loading="lazy" src="archive/survey{i+1}.webp" alt="Historic OS map of {location}"></a>
    <small>Ordnance Survey · Six inches to one mile</small><h3>{location}</h3><p>{clue}</p>
    <small>Reproduced with the permission of the <a href="https://maps.nls.uk/geo/explore/#zoom=16&amp;lat={centre.split('/')[0]}&amp;lon={centre.split('/')[1]}&amp;layers=6&amp;b=1">National Library of Scotland</a> ·
    <a href="https://maps.nls.uk/copyright.html">Cropped mosaic</a> · Sheet dates vary</small></div></section>'''


def label(x,y,name):
    return f'<text x="{x}" y="{y}">{name}</text>'


def path(d, colour='#75e1cb', extra=''):
    return f'<path d="{d}" stroke="{colour}" {extra}/>'


def plate(title, drawing, caption):
    return f'''<section class="plate"><small>Engineering sketch · schematic · no scale</small>
    <h3>{title}</h3><svg viewBox="0 0 360 196" role="img" aria-label="{title}">
    <title>{title}</title>{drawing}</svg><p>{caption}</p></section>'''


gold = '#ffbc7c'
stone = '#93abb2'
white = '#fff'


def engineering(i):
    if i == 0:
        return plate('Central · two stations on one site',
            path('M15 86H345 M65 84V58Q180 -21 295 58V84', stone)
            + path('M108 83H253M108 78v5m145 -5v5',gold)
            + label(180,64,'1874 · High Level')
            + path('M81 165V138Q180 55 279 138V165Z',stone)
            + path('M99 155H261') + label(180,140,'1892 · Low Level')
            + label(180,188,'Mersey Railway'),
            'The Cheshire Lines tracks ended under a train shed. The Mersey Railway reached a separate terminus below. A passenger could change levels here, but a train could not run straight from the lower platforms onto the southern approach.')
    if i == 1:
        return plate('Where the northern approach split',
            label(75,23,'From Sandhills') + label(283,23,'Exchange')
            + path('M17 53H309 M309 43V63',gold)
            + path('M87 53Q122 53 153 93T224 133H345')
            + path('M24 86H135 M178 86H338',stone,'stroke-dasharray="3 5"')
            + label(263,79,'Street level') + label(110,127,'New descent')
            + path('M221 143H314',white) + label(266,166,'Moorfields')
            + label(271,186,'then Central →'),
            'Read left to right. The former elevated route in orange finished above street level. The new alignment descended into the Link tunnel. The lines show successive routes, not a working junction between two services.')
    if i == 2:
        return plate('Central · connecting the platforms',
            label(83,20,'Northern Line') + label(262,20,'Concrete boxes')
            + path('M210 37H315V65H210Z M210 93H315V121H210Z',stone)
            + path('M12 51H345 M12 107H345')
            + path('M31 79H173',white,'style="stroke-width:28"')
            + '<text x="102" y="84" style="fill:#103138">Platforms 1 &amp; 2</text>'
            + label(269,84,'South end →')
            + path('M12 173H345',gold)
            + label(175,160,'Deeper level · Wirral platform 3'),
            'At the south end of the Northern Line platforms, each track enters its own short concrete box. Builders could open a trench from above, construct its walls and roof, then cover it again. These cut-and-cover sections connect the station to the two different tunnels. The deeper Wirral track is shown separately. Passengers change levels on foot.') + plate('South of Central · changing the tunnel floor',
            path('M25 149V68C25 5 203 5 203 68V149Z',stone)
            + path('M25 86H203',gold,'stroke-dasharray="5 5"')
            + label(114,72,'Old track level')
            + path('M45 139H100 M126 139H181 M239 149V93A47 47 0 0 1 333 93V149Z',stone)
            + path('M46 139H99 M259 139H313')
            + label(72,125,'Down') + label(154,125,'Siding') + label(285,125,'Up')
            + label(114,175,'Lowered original tunnel') + label(286,175,'New bore'),
            'Engineers retained the brick arch and cut down into the sandstone beneath it. Lowering the tunnel floor, or invert, over the northernmost 325 yards let the Down line reach the low platforms. A reversing siding shared the enlarged space. The two sections are shown side by side for comparison.') + plate(
            'How the tracks came together at Duke Street',
            label(65,23,'Central') + label(213,23,'Duke Street')
            + path('M213 32V158',stone,'stroke-dasharray="3 6"')
            + path('M15 57H124Q153 57 177 76T227 95H345')
            + path('M15 123H345') + path('M50 147H151M151 141V153',gold)
            + label(83,47,'New Up bore') + label(79,111,'Down line')
            + label(101,171,'Reverse siding') + label(286,72,'Old tunnel')
            + label(287,156,'To Garston →'),
            'Follow the upper track out of Central. The new single-track bore carried it to Duke Street. There the two running lines continued together in the remaining 662 yards of original tunnel towards Parliament Street. The orange siding ended short. Up and Down are railway direction names. The drawing omits points and signals.') + '''
            <p class="reference">Engineering source and photographs inside the tunnel · <a href="https://www.railengineer.co.uk/eighth-wonder/">Rail Engineer, <em>Eighth wonder</em></a></p>'''
    return plate('Headbolt Lane · three platform faces',
        label(79,23,'From Liverpool') + label(292,23,'To Wigan')
        + path('M13 60H170 M13 60H38L93 121H170 M170 51V69 M170 112V130')
        + path('M230 100H347 M230 91V109',gold)
        + path('M95 45H170 M95 136H170 M230 115H342',stone,'style="stroke-width:9"')
        + label(132,84,'1') + label(132,111,'2') + label(285,88,'3')
        + label(181,173,'Change here on foot'),
        'Two Merseyrail tracks end at buffers. Northern trains use a separate platform beyond them. The short bars mark the stopping points. The platform numbers identify the services, without implying a surveyed track layout.') + '''
        <p class="reference"><a href="https://en.wikipedia.org/wiki/Headbolt_Lane_railway_station#Facilities">Headbolt Lane platform allocation</a></p>'''
