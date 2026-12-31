# Railway Atlas

An interactive atlas of railway history and current networks. Liverpool and Merseyside is the first region. Its [story](regions/liverpool/story/) compares Exchange, Central High Level and the Northern Line across six eras.

## Network and collections

The homepage draws the published layers of every collection. The `category` field in each region manifest and SQLite collection distinguishes physical **lines**, geographical **regions** and passenger **routes**. The build generates `lines.html`, `regions.html` and `routes.html`. Shared station IDs resolve to one record and one profile, with separate map memberships.

- West Coast Main Line runs from London Euston via Rugby, the Trent Valley, Crewe, Preston and Motherwell to Glasgow Central. This is the direct trunk, excluding loops and branches. The 48 locations include stations alongside the fast tracks. The [path recipe](data/paths/wcml.json) uses generalised OpenStreetMap railway geometry from OpenFreeMap at zoom 10 for the new southern and Scottish sections, joined to reversed slices of the Wigan and Bolton alignments. It represents the corridor rather than platform tracks.
- Lancashire & Greater Manchester covers Preston to Manchester Airport. It shows both the Bolton and Wigan approaches and uses the same source geometry as the through route. In `data/paths/`, each referenced section specifies inclusive vertex indices in traversal order. Update and test those indices when source geometry changes.

- Liverpool & Merseyside covers the Merseyrail Northern Line and former routes.
- Edinburgh to Manchester Airport is a through service. Its two journey sections meet at Preston. The West Coast Main Line view isolates the Carstairs–Euxton stretch used by the Bolton service.
- East Coast Main Line follows Edinburgh Waverley to London King’s Cross via Newcastle and York. The 53 station locations include local services. This is a corridor map, with no implied stopping pattern or timetable.

The [East Coast centreline](data/routes/ecml.geojson) is a generalised tracing of rail features from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [OpenFreeMap](https://openfreemap.org/) (20 December 2026 tiles, zoom 10). The extraction joined intersecting lines, bridged small gaps, routed between stations in order and simplified the resulting path. It cannot identify individual tracks or platforms. The overview uses ocean polygons from zoom 6. The [station catalogue](data/places.geojson) incorporates [davwheat’s UK railway stations](https://github.com/davwheat/uk-railway-stations) and the shared Edinburgh record. These derived data are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Develop

From the repository root with Python 3.11 or newer, run

```sh
python3 -m unittest
python3 build.py
python3 -m http.server 8000 --directory _site
```

Open [the atlas](http://localhost:8000/), [the Liverpool guide](http://localhost:8000/regions/liverpool/) or [the map explorer](http://localhost:8000/regions/liverpool/explorer.html). The Python build uses only the standard library. Rebuild after editing. The build replaces the ignored _site directory. The shared map uses vendored Leaflet and online OpenStreetMap tiles. The Liverpool explorer has its own cached basemap.

## Shared catalogue

Edit the files under [data](data/). Running `python3 build.py` validates them, writes a local `atlas.sqlite` for analysis and builds the static site in a temporary directory before replacing `_site`. Both outputs are regenerated. GitHub Pages serves the static site and needs no database server.

| File | Contents |
| --- | --- |
| [places.geojson](data/places.geojson) | One WGS84 point per station or landmark, in longitude, latitude order. A stable ID identifies each site even if two sites share a name. |
| [routes](data/routes/) | One GeoJSON LineString feature per route. Filename stems match the route IDs. The ordered stops list references place IDs. |
| [profiles](data/profiles/) | One JSON file per illustrated station. The collection field identifies the publisher of its page and media. Each photo records its date, caption, credit, licence and source. |
| [events.json](data/events.json) | Dated station names and moves. The optional latlon pair uses latitude first. A null position means unknown, while omission uses the station point. |
| [timetables](data/timetables/) | Source observations for replays. The 1911 diagram uses minute offsets from 05:00. |
| [Collection example](regions/anglo-scottish/collection.json) | Ordered route and place references, map-specific journey times, track indices, display labels and attribution. |

For example, after a build this query lists the stations with the most photographs.

```sql
SELECT p.name, count(*) AS photographs
FROM places p JOIN photos f ON f.place = p.id
GROUP BY p.id ORDER BY photographs DESC, p.name LIMIT 10;
```

See [database.py](database.py) for the tables and [catalogue.py](catalogue.py) for validation. Images and survey tiles stay with their original publisher so existing links remain stable.

## Archive stories and photography

Each illustrated profile has a feature with a heading, two paragraphs and a page reference into [M. E. Quick’s chronology, edition 5.05](https://rchs.org.uk/wp-content/uploads/2023/09/Railway-Passenger-Stations.pdf). Where dates differ, preserve the distinction between contemporary evidence and later accounts. See the [RCHS publication page](https://rchs.org.uk/railway-passenger-stations-in-great-britain-a-chronology/) for revisions.

A photo tagged `"role": "detail"` illustrates the feature. Untagged photographs retain their original comparison order. The directory filters refer to the comparison set. The numbered details, survey and modern archives unpack into the collection folder on build. The OS and modern images use matching two-by-two tile windows at zoom 16 centred on the nearest tile corner. A survey may predate the station or show the site after closure.

## Station timelines

The shared profile template uses [events.json](data/events.json). Add at least two milestones for each illustrated station, in reading order. Keep approximate dates as text and use the station name recorded for the period where known. Explain the change in the note and provide the evidence in the station bibliography. A change of name can keep the same location.

```json
{"date":"December 2008","name":"Manchester Airport","note":"A third platform opened.","layout":"3"}
```

Use an explicit latlon pair for each event away from the catalogue site. Use null where the earlier position cannot be placed confidently. The optional layout selects a passenger service diagram from [station_changes.py](station_changes.py). These symbols illustrate train movements. Use exact platform counts only where supported by records. The map always provides modern geographical context.

## Add a collection

Create a folder such as `regions/exchange-study/`. Use lowercase letters, digits and single hyphens in IDs. Give it a `region.json` containing the display metadata.

```json
{"name":"Exchange approach","description":"Liverpool Exchange to Sandhills"}
```

Add a `collection.json` alongside it. This working example reuses the existing route, stations, histories and photographs.

```json
{
  "schema": 1,
  "renderer": "map",
  "routes": ["exchange"],
  "places": [{"id":"liverpool-exchange"}, {"id":"sandhills"}]
}
```

Run the tests and build, then visit `/?region=exchange-study` locally. The shared directory includes each station once in the unfiltered view. Each relevant collection can find it with its own filters.

For a new alignment, add a feature to its own file in [routes](data/routes/) with properties id, name, period (historic or current), stops and optional source. Add any missing points to [places.geojson](data/places.geojson) with id, name, status (open, remains, demolished or unknown) and optional crs and note. Include every stop in the manifest. Use the existing ID wherever a station is already recorded.

The default map renderer supports new maps and links to existing profiles. New places without profiles link to their map position. The mersey and corridor renderers handle the original collections’ bespoke histories, survey maps and animations. Adding a new illustrated page layout or replay still requires a renderer. Keep the existing collection order intact where the journey player relies on track indices.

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

[Open the journey](https://chrisoldnall.github.io/railway-atlas/?region=anglo-scottish) or [compare approaches to Manchester](https://chrisoldnall.github.io/railway-atlas/?region=anglo-scottish&view=history). This first corridor has a dedicated reader in web/collections.js. The section ranges in region.json index the ordered places in collection.json. Each point indexes its own route geometry. Keep those references aligned if editing. The Wigan line begins at Preston and hands back to the main route near Deansgate. The historical flag describes the Scottish service using that route, not a closed railway.

The calls and timings follow the [December 2026 weekday timetable](https://www.tpexpress.co.uk/-/media/PDFs/Dec-26-TT/Drafts/DEC-26-Anglo-Scot.pdf), 08:12 from Edinburgh. Additional landmarks have no time. The selector shows dated service examples rather than a complete history of each track.

Geometry and regional cartography are derived from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL via [OpenFreeMap](https://openfreemap.org/) snapshot 20261220_080001_pt. The railway trace follows connected rail features from zoom 12, with zoom 14 detail at Edinburgh, Carstairs, Lowton and Manchester. Short joins between nearby vertices bridge tile boundaries and parallel tracks. Generalisation and snapping introduce uncertainty, especially at junctions. The trace is for corridor interpretation, not individual running lines. The base64 file holds gzipped JSON of simplified zoom 8 paths in tile units relative to tile 126/82, extent 4096. The build decodes it to land.bin. Street detail uses online OSM tiles at zoom 12 and above.

Further sources include the [Shap summit gradient post](https://www.lakesguides.co.uk/html/lgaz/lk10326.htm), [Beattock Summit](https://www.railscot.co.uk/locations/B/Beattock_Summit/) and the linked records in the Preston to Manchester history.

### Shared station directory

The [directory](https://chrisoldnall.github.io/railway-atlas/stations.html) indexes the station features in each map. Use the collection identifier in the query string, e.g. `stations.html?region=liverpool`, to preselect a map. Station codes and additional passing stations are adapted from [davwheat](https://github.com/davwheat/uk-railway-stations), [Trainline EU and its sources](https://github.com/trainline-eu/stations#licence), including OpenStreetMap contributors, under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Adapted datasets are in the [shared place catalogue](data/places.geojson).

Intermediate points are station locations on or alongside the alignment, including stations where the through train uses separate tracks. They do not imply a scheduled call. Their fractional indices locate the nearest segment and fraction along it on the named route, or on the Bolton trace for shared sections. Historical entries cover the sites mapped so far.

### Company and train histories

The individual histories under `companies/` and `trains/` are built by `portraits.py`. The directory and the pages share the same records in `data/portraits/`. Each record starts with the key, name, period, collection codes, mapped sections, map caveat, related keys and source key. Follow this with three dated chapters and the identity notes. Optional hex values describe illustrative colour swatches.

Use `references.txt` for the reference article and `SOURCES` for the additional historical source. The `PHOTOS` list selects images with captions, original file links, credits and rights information. Published WebP files are resized or format-converted copies. Use the linked original to inspect detail and licence terms.

The maps show selected workings or infrastructure, using the same generalised coordinates as the atlas. Named station limits in `SLICES` restrict the highlighted sections. Historic routes may have differed from those alignments. Station markers do not imply scheduled calls.

### Historical line replays

The [Liverpool & Manchester](https://chrisoldnall.github.io/railway-atlas/?region=liverpool-manchester) and [Overhead](https://chrisoldnall.github.io/railway-atlas/?region=overhead) collections share the map renderer. The historic type publishes one timetable per collection to the client and SQLite. Route stops must be in travel order. The stationSources field links to the individual station articles used for approximate positions. The alignments connect these points, including a section of the existing Wigan approach through Eccles. They are unsuitable for locating individual tracks. The OS overlay reuses the Liverpool survey mosaic, which combines different dates.

- [March 1831 handbill](https://commons.wikimedia.org/wiki/File:Liverpool_and_Manchester_Railway_1831_billboard.jpg) gives departures by class. The market-day exception applies only from Manchester on Tuesdays and Saturdays. Modelled running time is two hours. Stops describe the early corridor across several years.
- [Overhead history](https://en.wikipedia.org/wiki/Liverpool_Overhead_Railway) gives running times. Paired starts are illustrative. The years field gives the first and last calendar year for each site. The map samples selected years and the 1893 view is restricted to the original section.
- The H and O profile codes refer to these lines. Sources and individual image credits are in the portraits catalogue. New images are resized WebP copies.

### Illustrated line and station histories

The two historical collections publish a history.html reader and one chapter per site in travel order. The map, station directory and company pages link to them. For Eccles and Patricroft, the earlier regional pages remain available through the station chapters.

Edit data/histories/lines.txt for line essays and the corresponding collection text file for station chapters. Each block begins with a site ID, heading, picture IDs and source IDs separated by vertical bars. Start a line essay with a dated subheading and first paragraph. Further lines are paragraphs. Station chapters use one date and paragraph per row. The source keys live in histories.py. Each station also links to its record in the region manifest. Photo credits in images.json follow the portraits schema and link back to the originals. Images are resized WebP copies.

The lookup in fares.csv transcribes the second-class columns in pre-decimal pence. The 1831 handbill groups some localities differently by direction. Its tariff establishes names used in sales material, which can predate full station buildings.

### Lochaber and The Jacobite

[Lochaber](https://chrisoldnall.github.io/railway-atlas/?region=lochaber) combines the northern West Highland Line from Corrour with the Mallaig extension. [The Jacobite](https://chrisoldnall.github.io/railway-atlas/?region=jacobite) reuses the latter. Stations along the route include places passed without a call. Both collections share the reader and image credits in `data/histories/lochaber.txt`, `data/histories/lines.txt` and `data/portraits/highlands.json`. Photographs are resized WebP copies. Follow the author links for originals and licence details.

The generalised centrelines use [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL) via [OpenFreeMap](https://openfreemap.org/) snapshot 20261227_080001_pt. Rail features from zoom 12 were joined at tile boundaries and routed in station order, bridging short gaps. The local background uses simplified water, land use and roads at zoom 10. Station coordinates from the linked station references were projected onto the centrelines. The geometry represents the modern alignment including the replacement Fort William terminus. It is unsuitable for surveying or navigation.

The [operator’s timetable](https://westcoastrailways.co.uk/jacobite/timetables) supplies minutes after local midnight for departure, arrival at Mallaig, return departure and arrival at Fort William. The replay interpolates by distance and holds at Mallaig. Intermediate positions, including the viaduct shortcut, are illustrative. No intermediate call or crossing time is implied.
