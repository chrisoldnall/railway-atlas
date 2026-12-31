"""Build the atlas in staging before replacing the last successful site."""
import base64
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from catalogue import Catalogue, ROOT, read
import directory
import database
import railway_guides
import portraits
import navigator
import histories


def mersey(c, target):
    import guide
    import liverpool
    import replay
    import station_pages

    with ZipFile(c.folder / 'survey-tiles.zip') as archive:
        for _, _, name in read(target / 'assets/tiles.json'):
            if not re.fullmatch(r'[0-9]+-[0-9]+[.]webp', name):
                raise ValueError(f'Invalid survey tile: {name}')
            (target / 'assets' / name).write_bytes(archive.read(name))
    (target / 'network.json').write_text(json.dumps(liverpool.network(c.sites, c.routes)))
    (target / 'index.html').rename(target / 'explorer.html')
    guide.build(target)
    station_pages.build(c, target)
    replay.build(target, c.sites, c.routes, c.timetables['mersey-1911'])


def corridor(c, target):
    import corridor_pages
    corridor_pages.build(c, target)


RENDERERS = {'mersey': mersey, 'corridor': corridor}


def publish_collection(c, target):
    target.mkdir(parents=True)
    for layer in ('stations', 'routes'):
        (target / (layer + '.geojson')).write_text(
            json.dumps(c.layer(layer), ensure_ascii=False, separators=(',', ':')) + '\n',
            encoding='utf8')
    land = c.folder / 'land.b64'
    if land.exists():
        (target / 'land.bin').write_bytes(base64.b64decode(land.read_bytes()))
    if c.meta.get('story'):
        shutil.copytree(c.folder / 'story', target, dirs_exist_ok=True)
    if c.renderer in RENDERERS:
        RENDERERS[c.renderer](c, target)
    railway_guides.build(target.name, target)


def build(root=ROOT):
    db = Catalogue(root)
    metadata = []
    for c in db.collections.values():
        meta = c.meta.copy()
        if meta.get('type') == 'historic' or (meta.get('type') == 'highland' and c.timetables):
            (meta['replay'],) = c.timetables.values()
        metadata.append(meta)
    out = root / '_site'
    with TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp) / 'site'
        snapshot = Path(tmp) / 'atlas.sqlite'
        database.export(db, snapshot)
        shutil.copytree(root / 'web', stage)
        for key, c in db.collections.items():
            publish_collection(c, stage / 'regions' / key)
        template = stage / 'index.html'
        if template.exists():
            for category in ('lines', 'regions', 'routes', 'companies', 'trains'):
                (stage / (category + '.html')).write_text(template.read_text()
                    .replace('<title>Railway Atlas', '<title>' + category.title() + ' · Railway Atlas')
                    .replace('<html lang="en-GB">', f'<html lang="en-GB" data-page="{category}">'))
        if (root / 'data' / 'portraits').is_dir():
            portraits.build(stage, db)
            (stage / 'guides.json').write_text(json.dumps(portraits.catalogue(), ensure_ascii=False))
        if (root / 'data/histories').is_dir():
            histories.build(stage, db)
        directory.build(stage, db)
        navigator.build(stage)
        (stage / 'regions.json').write_text(json.dumps(metadata, indent=2))
        if out.exists():
            shutil.rmtree(out)
        stage.rename(out)
        snapshot.replace(root / 'atlas.sqlite')
    print(f'Built {len(metadata)} region(s) in {out}')
    return metadata


if __name__ == '__main__':
    build()
