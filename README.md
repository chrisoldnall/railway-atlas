# Railway Atlas

An interactive atlas of railway history and current networks. Liverpool and Merseyside is the first region. Its [story](regions/liverpool/story/) compares Exchange, Central High Level and the Northern Line across six eras.

## Develop

From the repository root with Python 3.11 or newer, run

```sh
python3 -m unittest
python3 build.py
python3 -m http.server 8000 --directory _site
```

Open [the atlas](http://localhost:8000/), [the Liverpool guide](http://localhost:8000/regions/liverpool/) or [the map explorer](http://localhost:8000/regions/liverpool/explorer.html). The Python build uses only the standard library. Rebuild after editing. The build replaces the ignored _site directory. The shared map uses vendored Leaflet and online OpenStreetMap tiles. The Liverpool explorer has its own cached basemap.

## Add a region

Create a folder under regions/ with a lowercase slug, for example regions/edinburgh/. Add three UTF-8 files. No new code or deployment configuration is needed for a standard region.

1. **region.json** contains a required name and optional description. For example, `{"name":"Edinburgh","description":"Historic and current routes"}`.
2. **stations.geojson** is a WGS84 FeatureCollection of Points in longitude, latitude order. Each has properties id, name, status and optionally note. Use open, remains, demolished or unknown for current conditions.
3. **routes.geojson** is a WGS84 FeatureCollection of LineStrings. Each has properties id, name, period (historic or current), stops (ordered station IDs, possibly empty) and optionally source.

IDs use lowercase letters, digits and single hyphens. They are unique within a layer and region. Display names can repeat. Edit the files in QGIS. See [the first region](regions/liverpool/) for examples. Add sources, dates and uncertainty in notes. Use the tests before publishing.

The builder discovers regions, generates regions.json and publishes their GeoJSON. Link to a region with `?region=edinburgh`. The map fits the regional extent. A custom story is optional. Set the story property to a link title and supply story/index.html with its own assets. The Liverpool adapter in liverpool.py is specific to the original archived basemap and time slider.

## Source railway data

```sh
python3 source_osm.py --region liverpool
python3 source_osm.py --region liverpool path/to/local.osm
```

The first command uses the small city-centre bounding box in [region.json](regions/liverpool/region.json). The second reads a complete OSM XML extract. Configure osm.bbox as west, south, east, north and optionally osm.refs as an array of railway references. Without a reference filter all railway=rail ways are included. For wider areas use a local extract. Remove raw/REGION/extract.osm to refresh a cached download. Review raw/REGION/tracks.geojson in QGIS before editing any curated routes. Raw data stays out of Git and the public site.

## GitHub Pages

The intended deployment is [Railway Atlas](https://chrisoldnall.github.io/railway-atlas/). Select GitHub Actions under Settings → Pages. Push main and run the Railway atlas workflow manually if Pages was enabled after the first push. Subsequent main pushes deploy automatically. Pull requests only test and build. All paths are relative so the project works under any repository name. See [GitHub Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Sources and limitations

[Leaflet 1.9.4](https://leafletjs.com/) is included with its [licence](web/vendor/leaflet-LICENSE.txt). The shared map uses [OpenStreetMap tiles](https://operations.osmfoundation.org/policies/tiles/). Review tile usage before increasing traffic. The original Liverpool alignment is an estimate, especially through junctions, closed sites and tunnels. The six segments include an Exchange approach and three northern branches. The historical view combines different years. Source snapshots do not update automatically.

- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL, via [OpenFreeMap](https://openfreemap.org/) and the OSM API.
- Historical OS six-inch mapping courtesy of the [National Library of Scotland](https://maps.nls.uk/geo/explore/). Check [reuse terms](https://maps.nls.uk/copyright.html) before publication.
- [8D Association](https://8dassociation.org/), [Class 507 Preservation Society](https://www.class507.org.uk/railway200/merseyrail-underground/) and [Merseyrail](https://www.merseyrail.org/).

Third-party materials retain their own terms. No blanket licence is applied.

## Edinburgh to Manchester Airport

[Open the journey](https://chrisoldnall.github.io/railway-atlas/?region=anglo-scottish) or [compare approaches to Manchester](https://chrisoldnall.github.io/railway-atlas/?region=anglo-scottish&view=history). This first corridor has a dedicated reader in web/collections.js. The section ranges in region.json index the ordered points in stations.geojson. Each point indexes its own route geometry. Keep those references aligned if editing. The Wigan line begins at Preston and hands back to the main route near Deansgate. The historical flag describes the Scottish service using that route, not a closed railway.

The calls and timings follow the [December 2026 weekday timetable](https://www.tpexpress.co.uk/-/media/PDFs/Dec-26-TT/Drafts/DEC-26-Anglo-Scot.pdf), 08:12 from Edinburgh. Additional landmarks have no time. The selector shows dated service examples rather than a complete history of each track.

Geometry and regional cartography are derived from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL via [OpenFreeMap](https://openfreemap.org/) snapshot 20261220_080001_pt. The railway trace follows connected rail features from zoom 12, with zoom 14 detail at Edinburgh, Carstairs, Lowton and Manchester. Short joins between nearby vertices bridge tile boundaries and parallel tracks. Generalisation and snapping introduce uncertainty, especially at junctions. The trace is for corridor interpretation, not individual running lines. The base64 file holds gzipped JSON of simplified zoom 8 paths in tile units relative to tile 126/82, extent 4096. The build decodes it to land.bin. Street detail uses online OSM tiles at zoom 12 and above.

Further sources include the [Shap summit gradient post](https://www.lakesguides.co.uk/html/lgaz/lk10326.htm), [Beattock Summit](https://www.railscot.co.uk/locations/B/Beattock_Summit/) and the linked records in the Preston to Manchester history.

### Shared station directory

The [directory](https://chrisoldnall.github.io/railway-atlas/stations.html) indexes the station features in each map. Use the collection identifier in the query string, e.g. `stations.html?region=liverpool`, to preselect a map. Station codes and additional passing stations are adapted from [davwheat](https://github.com/davwheat/uk-railway-stations), [Trainline EU and its sources](https://github.com/trainline-eu/stations#licence), including OpenStreetMap contributors, under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Adapted datasets are in [Liverpool](regions/liverpool/stations.geojson) and [the intercity corridor](regions/anglo-scottish/stations.geojson).

Intermediate points are station locations on or alongside the alignment, including stations where the through train uses separate tracks. They do not imply a scheduled call. Their fractional indices locate the nearest segment and fraction along it on the named route, or on the Bolton trace for shared sections. Historical entries cover the sites mapped so far.
