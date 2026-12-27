"""Shared local survey comparisons and licensed archive media."""
import math
import re
from zipfile import ZipFile


def unpack(folder, target, groups):
    for group in groups:
        dest = target / group
        dest.mkdir()
        for path in folder.glob(group + '-[0-9]*.zip'):
            with ZipFile(path) as z:
                for name in z.namelist():
                    if not re.fullmatch(r'[a-z0-9.-]+[.](webp|svg)', name) or (dest / name).exists():
                        raise ValueError(name)
                    (dest / name).write_bytes(z.read(name))


def maps(site, target):
    p = site['properties']
    key = p['id']
    old = 'media/' + p['archive'] if p.get('archive') else 'survey/' + key
    if not (target / (old + '.webp')).is_file() or not (target / f'modern/{key}.svg').is_file():
        raise ValueError(key)
    lon, lat = site['geometry']['coordinates']
    # Both layers use the same square of four z16 XYZ tiles.
    x = (lon + 180) * 65536 / 360
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) * 32768
    left, top = [(v - round(v) + 1) * 50 for v in (x, y)]
    return f'''<div class="survey" style="--split:50%">
      <img src="../modern/{key}.svg" alt="Modern railway and surrounding streets">
      <img class="historic" src="../{old}.webp" alt="Historic six-inch Ordnance Survey">
      <span style="left:{left:.2f}%;top:{top:.2f}%"></span></div>
    <div class="ends"><strong>Historic OS</strong><strong>Today</strong></div>
    <input aria-label="Historic map coverage" type="range" value="50"
      oninput="document.querySelector('.survey').style.setProperty('--split',this.value+'%')">
    <small>Slide to compare · Red ring marks the approximate station site. Dark lines show modern railways.</small>
    <p><a href="../{old}.webp">Full survey</a> ·
    <a href="https://maps.nls.uk/geo/explore/#zoom=16&amp;lat={lat}&amp;lon={lon}">Explore historic sheets</a> ·
    <a href="https://www.openstreetmap.org/#map=16/{lat}/{lon}">Modern street map</a></p>
    <small>OS six-inch second edition mosaic, survey dates vary. Reproduced with the permission of the
    <a href="https://maps.nls.uk/">National Library of Scotland</a>.
    Modern diagram © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>
    via <a href="https://openfreemap.org/">OpenFreeMap</a>. Minor features are simplified.</small>'''
