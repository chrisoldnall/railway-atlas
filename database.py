"""Generate a disposable, queryable SQLite copy of the curated atlas."""
from contextlib import closing
import json
import sqlite3

from catalogue import pictures

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE places (
    id TEXT PRIMARY KEY, name TEXT, status TEXT, crs TEXT, lon REAL, lat REAL,
    properties TEXT NOT NULL
);
CREATE TABLE collections (id TEXT PRIMARY KEY, name TEXT, renderer TEXT, category TEXT);
CREATE TABLE routes (id TEXT PRIMARY KEY, name TEXT, period TEXT, geometry TEXT);
CREATE TABLE stops (
    route TEXT REFERENCES routes, position INTEGER, place TEXT REFERENCES places,
    PRIMARY KEY (route, position)
);
CREATE TABLE collection_routes (
    collection TEXT REFERENCES collections, position INTEGER, route TEXT REFERENCES routes,
    PRIMARY KEY (collection, route)
);
CREATE TABLE memberships (
    collection TEXT REFERENCES collections, position INTEGER, place TEXT REFERENCES places,
    kind TEXT, departure_or_arrival TEXT, context TEXT,
    PRIMARY KEY (collection, place)
);
CREATE TABLE profiles (
    place TEXT PRIMARY KEY REFERENCES places, collection TEXT REFERENCES collections,
    heading TEXT, history TEXT, guide TEXT, details TEXT,
    FOREIGN KEY (collection, place) REFERENCES memberships
);
CREATE TABLE photos (
    place TEXT REFERENCES profiles, position INTEGER, year TEXT, path TEXT,
    caption TEXT, author TEXT, licence TEXT, url TEXT, PRIMARY KEY (place, position)
);
CREATE TABLE events (
    place TEXT REFERENCES places, position INTEGER, date_label TEXT, name TEXT,
    note TEXT, layout TEXT, location TEXT, PRIMARY KEY (place, position)
);
CREATE TABLE timetables (
    collection TEXT REFERENCES collections, id TEXT, observations TEXT,
    PRIMARY KEY (collection, id)
);
"""


def export(db, path):
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executescript(SCHEMA)
        for key, feature in db.places.items():
            p = feature['properties']
            conn.execute('INSERT INTO places VALUES (?,?,?,?,?,?,?)',
                         (key, p['name'], p['status'], p.get('crs'),
                          *feature['geometry']['coordinates'], json.dumps(p)))
        for key, feature in db.routes.items():
            p = feature['properties']
            conn.execute('INSERT INTO routes VALUES (?,?,?,?)',
                         (key, p['name'], p['period'], json.dumps(feature['geometry'])))
            conn.executemany('INSERT INTO stops VALUES (?,?,?)',
                             [(key, i, stop) for i, stop in enumerate(p['stops'])])
        for key, c in db.collections.items():
            conn.execute('INSERT INTO collections VALUES (?,?,?,?)', (key, c.meta['name'], c.renderer, c.meta['category']))
            conn.executemany('INSERT INTO collection_routes VALUES (?,?,?)',
                             [(key, i, rid) for i, rid in enumerate(c.routes)])
            for i, entry in enumerate(c.config['places']):
                conn.execute('INSERT INTO memberships VALUES (?,?,?,?,?,?)',
                             (key, i, entry['id'], entry.get('kind', 'station'),
                              entry.get('time') or None, json.dumps(entry)))
            for tid, table in c.timetables.items():
                conn.execute('INSERT INTO timetables VALUES (?,?,?)', (key, tid, json.dumps(table)))
        for key, p in db.profiles.items():
            extra = {k: v for k, v in p.items()
                     if k not in ('collection', 'heading', 'history', 'guide', 'photos')}
            conn.execute('INSERT INTO profiles VALUES (?,?,?,?,?,?)',
                         (key, p['collection'], p['heading'], json.dumps(p['history']),
                          p['guide'], json.dumps(extra)))
            conn.executemany('INSERT INTO photos VALUES (?,?,?,?,?,?,?,?)',
                             [(key, i, *photo) for i, photo in enumerate(pictures(p))])
        for key, events in db.events.items():
            for i, event in enumerate(events):
                conn.execute('INSERT INTO events VALUES (?,?,?,?,?,?,?)',
                             (key, i, event['date'], event['name'], event.get('note'), event.get('layout'),
                              json.dumps(event['latlon']) if 'latlon' in event else None))
