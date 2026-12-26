const el = (id) => document.getElementById(id);
async function read(url) {
  const response = await fetch(url);
  if (!response.ok) throw Error(url);
  return response.json();
}
async function start() {
  const regions = await read("regions.json");
  const query = new URLSearchParams(location.search);
  const region =
    regions.find((r) => r.id === query.get("region")) || regions[0];
  for (const item of regions) el("region").add(new Option(item.name, item.id));
  el("region").value = region.id;
  el("region").onchange = (e) =>
    (location.search = "?region=" + e.target.value);
  const base = "regions/" + region.id + "/";
  document.querySelector("h1").textContent = region.name;
  el("description").textContent = region.description || "";
  if (region.story) {
    const link = el("story");
    link.hidden = false;
    link.href = base;
    link.textContent = region.story + " →";
  }
  el("linefile").href = base + "routes.geojson";
  el("pointfile").href = base + "stations.geojson";
  const [lines, points] = await Promise.all([
    read(el("linefile").href),
    read(el("pointfile").href),
  ]);
  const map = L.map("map");
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution:
      '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
  }).addTo(map);
  const layers = L.featureGroup();
  function title(text) {
    const node = document.createElement("span");
    node.textContent = text;
    return node;
  }
  for (const feature of lines.features) {
    const p = feature.properties,
      historical = p.period === "historic",
      color = historical ? "#ae4612" : "#005ec2";
    const line = L.geoJSON(feature, {
      style: {
        color,
        weight: historical ? 7 : 4,
        dashArray: historical ? "10 7" : null,
      },
    }).bindTooltip(title(p.name));
    layers.addLayer(line);
    const label = document.createElement("label"),
      toggle = document.createElement("input");
    toggle.type = "checkbox";
    toggle.checked = true;
    toggle.onchange = () => (toggle.checked ? line.addTo(map).bringToBack() : line.remove());
    label.style.color = color;
    label.append(toggle, p.name + " · " + p.period);
    el("routes").append(label);
  }
  const colours = {
    open: "#007059",
    remains: "#b75d00",
    demolished: "#8735bd",
    unknown: "#505867",
  };
  for (const [key, color] of Object.entries(colours)) {
    const label = title("● " + key);
    label.style.color = color;
    el("key").append(label);
  }
  const markers = new Map(),
    list = el("stations");
  list.add(new Option("Find a station…", ""));
  for (const feature of points.features.sort((a, b) =>
    a.properties.name.localeCompare(b.properties.name),
  )) {
    const p = feature.properties;
    const marker = L.circleMarker([...feature.geometry.coordinates].reverse(), {
      radius: 6,
      color: "white",
      weight: 2,
      fillOpacity: 1,
      fillColor: colours[p.status],
    });
    marker.bindPopup(
      title(p.name + " · " + p.status + (p.note ? " — " + p.note : "")),
    );
    marker.on("click", () => (list.value = p.id));
    markers.set(p.id, marker);
    layers.addLayer(marker);
    list.add(new Option(p.name, p.id));
  }
  list.onchange = () => {
    const m = markers.get(list.value);
    if (m) {
      map.setView(m.getLatLng(), 16);
      m.openPopup();
    }
  };
  el("fit").onclick = () => {
    map.closePopup();
    map.fitBounds(layers.getBounds(), { padding: [24, 24], maxZoom: 16 });
  };
  // Initialise the viewport before Leaflet clips any SVG paths.
  el("fit").onclick();
  layers.addTo(map);
}
start().catch((e) => {
  console.error(e);
  el("description").textContent =
    "Could not load the atlas. Check the local server and regional data.";
});
