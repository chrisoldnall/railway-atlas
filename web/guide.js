async function guide() {
  const i = Number(document.querySelector("article").dataset.chapter);
  const [lines, sites, regions] = await Promise.all(
    ["routes.geojson", "stations.geojson", "../../regions.json?v=4"].map(
      (path) => read(path),
    ),
  );
  const spec = regions.find((r) => r.id === "liverpool").basemap;
  const stops = Object.fromEntries(
    sites.features.map((f) => [f.properties.id, f]),
  );
  const map = L.map("map", {
    scrollWheelZoom: false,
    zoomSnap: 0.25,
    maxZoom: 17,
    minZoom: 9,
  });
  const bounds = L.latLngBounds(),
    layers = [];
  const purple = "#833780",
    orange = "#bd480e",
    blue = "#0065b2";
  const palettes = [
    { central: orange, exchange: purple, southport: purple },
    { central: orange, exchange: purple },
    { exchange: purple, trunk: blue },
    { trunk: blue, southport: blue, ormskirk: blue, kirkby: blue },
  ];
  const ll = (id) => L.GeoJSON.coordsToLatLng(stops[id].geometry.coordinates);
  for (const f of lines.features) {
    const key = f.properties.id,
      color = palettes[i][key];
    if (!color) continue;
    let coords = f.geometry.coordinates.map((p) => L.GeoJSON.coordsToLatLng(p));
    function draw(points, colour, dashArray) {
      layers.push(
        L.polyline(points, {
          color: colour,
          weight: 4,
          dashArray,
          interactive: false,
        }),
      );
      if (i !== 2) bounds.extend(L.latLngBounds(points));
    }
    if (i === 1 && key === "central") {
      let k = coords.reduce(
        (a, p, j) =>
          p.distanceTo(ll("gateacre")) < coords[a].distanceTo(ll("gateacre"))
            ? j
            : a,
        0,
      );
      draw(coords.slice(k), "#737b81", "5 6");
      coords = coords.slice(0, k + 1);
    }
    draw(coords, color);
  }
  const ids = [
    [
      "liverpool-exchange",
      "liverpool-central-high-level",
      "hunts-cross",
      "aintree-central",
      "southport-lord-street",
      "southport",
    ],
    [
      "liverpool-central-high-level",
      "hunts-cross",
      "gateacre",
      "southport-lord-street",
      "liverpool-exchange",
    ],
    ["sandhills", "liverpool-exchange", "moorfields", "liverpool-central"],
    [
      "garston",
      "liverpool-south-parkway",
      "maghull-north",
      "kirkby",
      "headbolt-lane",
    ],
  ][i];
  ids.forEach((id) => bounds.extend(ll(id)));
  function fit() {
    map.closePopup();
    map.fitBounds(bounds, { padding: [25, 25], animate: false });
  }
  fit();
  layers.forEach((l) => l.addTo(map));
  function button(name, action) {
    const b = text("button", name);
    b.onclick = action;
    el("points").append(b);
  }
  button("Overview", fit);
  ids.forEach((id, j) => {
    const name = stops[id].properties.name;
    const profile = text("a", name + " · Station history →");
    profile.href = "stations/" + id + ".html";
    const marker = L.marker(ll(id), {
      title: name,
      icon: L.divIcon({
        className: "pin " + (id === "garston" ? "old" : ""),
        html: String(j + 1),
        iconSize: [24, 24],
      }),
    })
      .addTo(map)
      .bindPopup(profile);
    button(j + 1 + " · " + name, () => {
      map.setView(
        ll(id),
        id === "garston" || id === "liverpool-south-parkway" ? 15 : 14,
        { animate: false },
      );
      marker.openPopup();
    });
  });
  try {
    const data = await basemap("assets/", spec);
    data.layer.addTo(map);
  } catch {
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap contributors",
    }).addTo(map);
  }
}
guide().catch(
  () =>
    (el("map").textContent =
      "Map unavailable. Open the atlas to explore the routes."),
);
