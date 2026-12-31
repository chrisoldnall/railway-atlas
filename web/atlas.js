const el = (id) => document.getElementById(id);
const text = (tag, value) => {
  const n = document.createElement(tag);
  n.textContent = value;
  return n;
};
const states = {
  open: ["Open", "#008267"],
  remains: ["Remains", "#ba6000"],
  demolished: ["Demolished", "#9344b9"],
  unknown: ["Unconfirmed", "#647080"],
};
async function read(url, compressed = false) {
  const response = await fetch(url);
  if (!response.ok) throw Error(url);
  return compressed
    ? new Response(
        response.body.pipeThrough(new DecompressionStream("gzip")),
      ).json()
    : response.json();
}
// The archived Liverpool basemap uses local zoom-11 Mercator coordinates.
async function basemap(base, spec) {
  const [geo, places] = await read(base + "region.bin", true);
  const paths = {};
  function make(rows, divisor) {
    const path = new Path2D();
    for (const row of rows) {
      path.moveTo(row[0] / divisor, row[1] / divisor);
      for (let i = 2; i < row.length; i += 2)
        path.lineTo(row[i] / divisor, row[i + 1] / divisor);
    }
    return path;
  }
  for (const [k, rows] of Object.entries(geo)) paths[k] = make(rows, 4);
  const [ox, oy] = spec.origin;
  const Layer = L.GridLayer.extend({
    createTile({ x, y, z }) {
      const canvas = document.createElement("canvas"),
        g = canvas.getContext("2d");
      const d = Math.min(2, window.devicePixelRatio || 1),
        s = 2 ** (z - 11);
      canvas.width = canvas.height = 256 * d;
      g.fillStyle = x < ox * s ? "#deeaed" : "#f4f3ec";
      g.fillRect(0, 0, canvas.width, canvas.height);
      g.setTransform(
        d * s,
        0,
        0,
        d * s,
        d * (ox * s - x) * 256,
        d * (oy * s - y) * 256,
      );
      function paint(k, color, w) {
        if (!paths[k]) return;
        if (!w) {
          g.fillStyle = color;
          g.fill(paths[k]);
          return;
        }
        g.lineWidth = w / s;
        g.strokeStyle = color;
        g.stroke(paths[k]);
      }
      paint("farmland", "#e6efe0");
      paint("grass", "#cfe7c6");
      paint("wood", "#badfb9");
      paint("landuse", "#e8e6e2");
      paint("sand", "#eee5c7");
      paint("water", "#aed8ea");
      paint("waterway", "#aed8ea", 2);
      if (z >= 13) paint("minor", "#fff", 1.8);
      for (const [i, k] of [
        "tertiary",
        "secondary",
        "primary",
        "trunk",
        "motorway",
      ].entries()) {
        let w = Math.min(7, (1 + i * 0.34) * Math.sqrt(s));
        if (i >= 2) paint(k, "#dcdcd2", w + 1);
        paint(k, i < 3 ? "#fff" : "#ffe6ac", w);
      }
      paint("rail", "#b1b8b8", 0.9);
      return canvas;
    },
  });
  const layer = new Layer({
    zIndex: 1,
    noWrap: true,
    attribution:
      '© <a href="https://openfreemap.org/">OpenFreeMap</a> · <a href="https://osm.org/copyright">OpenStreetMap contributors</a>',
  });
  let pending = false;
  layer.on("add tileload", async () => {
    if (pending || !layer._map || layer._map.getZoom() < 13) return;
    pending = true;
    try {
      const rows = await Promise.all(
        ["roads", "north"].map((k) => read(base + k + ".bin", true)),
      );
      paths.minor = make(
        rows
          .flat()
          .filter((r) => !r[0])
          .map((r) => r[1]),
        128,
      );
      if (layer._map) layer.redraw();
    } catch (error) {
      console.warn(error);
    }
  });
  return { layer, places };
}
async function start() {
  const regions = await read("regions.json?v=17");
  const region =
    regions.find(
      (r) => r.id === new URLSearchParams(location.search).get("region"),
    ) || regions.find(r=>r.id==="liverpool") || regions[0];
  if(region.type==="corridor") return corridor(region);
  for (const item of regions) el("region").add(new Option(item.name, item.id));
  el("region").value = region.id;
  el("region").onchange = (e) =>
    (location.search = "?region=" + e.target.value);
  const mainline = region.type === "mainline";
  const base = "regions/" + region.id + "/";
  const highland = region.type === "highland";
  if (mainline || highland) document.documentElement.style.setProperty("--rail",region.colour);
  document.querySelector("h1").textContent = region.name;
  document.title = region.name + " · Railway Atlas";
  el("description").textContent = region.description || "";
  el("directory").hidden = false;
  el("directory").href = "stations.html?region=" + region.id;
  if (region.story || region.guide) {
    if (region.id === "liverpool") {
      document.querySelectorAll(".replay-link").forEach(a=>a.hidden=false);
    }
    for (const id of ["story", "mobileStory"]) {
      el(id).hidden = false;
      el(id).href = base + (region.guide || "");
    }
    el("story").querySelector("strong").textContent = region.story || region.guideTitle;
  }
  el("linefile").href = base + "routes.geojson";
  el("pointfile").href = base + "stations.geojson";
  const [lines, points] = await Promise.all([
    read(el("linefile").href),
    read(el("pointfile").href),
  ]);
  el("count").textContent =
    lines.features.length +
    " routes · " +
    points.features.length +
    " station sites";
  const map = L.map("map", {
    zoomControl: false,
    zoomSnap: 0.25,
    zoomDelta: 0.75,
    preferCanvas: true,
  });
  map.attributionControl.setPrefix(false);
  const bounds = L.latLngBounds();
  for (const f of lines.features)
    for (const [x, y] of f.geometry.coordinates) bounds.extend([y, x]);
  for (const f of points.features)
    bounds.extend([...f.geometry.coordinates].reverse());
  function fit() {
    map.closePopup();
    map.invalidateSize();
    const narrow = map.getSize().x < 550;
    map.fitBounds(bounds, {
      paddingTopLeft: [narrow ? 22 : 90, 86],
      paddingBottomRight: [narrow ? 24 : 90, highland && region.replay ? 150 : region.type==="historic" ? 115 : 76],
      maxZoom: 16,
      animate: false,
    });
  }
  // Always initialise the viewport before attaching renderers.
  fit();
  el("fit").onclick = fit;
  el("plus").onclick = () => map.zoomIn();
  el("minus").onclick = () => map.zoomOut();
  const streets = L.tileLayer(
    "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    {
      maxZoom: 19,
      zIndex: 2,
      attribution:
        '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
    },
  );
  const spec = region.basemap;
  let local,
    places = [],
    streetMode = !spec;
  function layerMode(enabled) {
    streetMode = enabled;
    if (enabled) streets.addTo(map);
    else streets.remove();
    el("street").setAttribute("aria-pressed", enabled);
    el("atlas").setAttribute("aria-pressed", !enabled);
  }
  if (spec) {
    map.setMaxBounds(L.latLngBounds(spec.bounds));
    map.setMinZoom(Math.min(9, map.getZoom()));
    map.setMaxZoom(19);
    basemap(base + "assets/", spec)
      .then((data) => {
        local = data.layer;
        places = data.places;
        local.addTo(map);
        el("layers").hidden = false;
        updateLabels();
      })
      .catch((error) => {
        console.warn(error);
        layerMode(true);
      });
  } else if (mainline || highland) {
    map.setMinZoom(Math.floor(map.getZoom()));
    map.setMaxZoom(19);
    map.attributionControl.addAttribution('© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · <a href="https://openfreemap.org/">OpenFreeMap</a>');
    sea(map, highland ? "regions/lochaber/" : "regions/east-coast/").catch(console.warn);
    const detail = () => layerMode(map.getZoom() >= (highland ? 12 : 8));
    map.on("zoomend", detail);
    detail();
  } else {
    layerMode(true);
    if (region.guide) sea(map, "regions/anglo-scottish/").catch(console.warn);
  }
  el("street").onclick = () => {
    layerMode(true);
    updateLabels();
  };
  el("atlas").onclick = () => {
    layerMode(false);
    updateLabels();
  };
  streets.on("tileerror", () => {
    if (local && streetMode) {
      layerMode(false);
      updateLabels();
      el("message").textContent = "Street tiles unavailable · Showing Atlas";
      setTimeout(() => (el("message").textContent = ""), 2800);
    }
  });
  const pane = map.createPane("stations");
  pane.style.zIndex = 450;
  const routeList = [],
    markers = [];
  const namedColours = { central: "#c14e14", exchange: "#8844b0" };
  for (const f of lines.features) {
    const p = f.properties,
      old = p.period === "historic",
      color = old ? namedColours[p.id] || "#c14e14" : region.colour || "#075bc5";
    const line = L.geoJSON(f, {
      style: { weight: old ? 5 : 4, color, dashArray: old ? "9 7" : null },
    }).bindTooltip(text("span", p.name));
    const label = document.createElement("label"),
      toggle = document.createElement("input"),
      sample = document.createElement("i");
    sample.className = "swatch" + (old ? " old" : "");
    sample.style.setProperty("--c", color);
    toggle.type = "checkbox";
    toggle.checked = true;
    toggle.onchange = () => {
      renderRoutes();
      document
        .querySelectorAll("[data-period]")
        .forEach((b) => b.setAttribute("aria-pressed", false));
    };
    label.append(sample, text("span", p.name), toggle);
    el("routes").append(label);
    routeList.push({ line, toggle, p, old });
  }
  for (const [key, [name, color]] of Object.entries(states)) {
    const item = text("span", name),
      dot = document.createElement("i");
    dot.style.setProperty("--c", color);
    item.prepend(dot);
    el("key").append(item);
  }
  for (const f of points.features) {
    const p = f.properties,
      [status, color] = states[p.status],
      ll = L.latLng([...f.geometry.coordinates].reverse());
    const marker = L.circleMarker(ll, {
      pane: "stations",
      radius: mainline ? 4 : 6,
      color: "white",
      weight: 2,
      fillOpacity: 1,
      fillColor: color,
    });
    const popup = text("div", status + (p.note ? " · " + p.note : ""));
    popup.prepend(text("strong", p.name));
    const link = text("a", "View in Apple Maps ↗");
    link.href =
      "https://maps.apple.com/?ll=" +
      ll.lat +
      "," +
      ll.lng +
      "&q=" +
      encodeURIComponent(p.name);
    popup.append(document.createElement("br"), link);
    if (mainline) {
      const index = points.features.indexOf(f);
      popup.firstChild.after(text("small", " " + p.crs + " · "));
      const steps = text("div", "");
      steps.className = "railSteps";
      for (const offset of [-1, 1]) {
        const next = points.features[index + offset];
        if (!next) continue;
        const button = text("button", offset < 0 ? "← Previous" : "Next →");
        button.title = next.properties.name;
        button.onclick = () => locate(next.properties.id);
        steps.append(button);
      }
      popup.append(steps);
    }
    if (region.type!=="historic" && (region.id === "liverpool" || p.profileCollection)) {
      const profile = text("a", "Read station history →");
      profile.href = "regions/" + (p.profileCollection || region.id) + "/stations/" + p.id + ".html";
      profile.className = "profile";
      popup.append(profile);
    }
    if (highland || region.type==="historic") {
      const story=text("a","Read the station story →");
      story.className="profile";
      story.href=(region.reader ? "regions/"+region.reader+"/" : base)+"stations/"+p.id+".html";
      popup.append(story);
    }
    if (region.stationSources) {
      for(const [title,url] of [["Station record ↗",region.stationSources[p.id]],["Historic OS at this site ↗","https://maps.nls.uk/geo/explore/#zoom=16&lat="+ll.lat+"&lon="+ll.lng+"&layers=6&b=1"]]){
        const a=text("a",title);a.href=url;popup.append(document.createElement("br"),a);
      }
    }
    marker.bindPopup(popup, {
      autoPanPaddingTopLeft: [20, 80],
      autoPanPaddingBottomRight: [60, 70],
      maxWidth: 230,
    });
    markers.push({ marker, ll, p });
  }
  const priority = region.priority || spec?.priority || [];
  const rank = (m) =>
    priority.includes(m.p.id) ? priority.indexOf(m.p.id) : 100;
  markers.sort((a, b) => rank(a) - rank(b));
  const labels = L.layerGroup().addTo(map);
  function updateLabels() {
    labels.clearLayers();
    const { x: w, y: h } = map.getSize(),
      zoom = map.getZoom();
    const taken = [
      [0, 0, 320, 73],
      [w - 73, 0, w, 170],
      [0, h - 76, 165, h],
      [0, h - 22, w, h],
    ];
    if (highland) {
      const bridge=map.latLngToContainerPoint([56.876285,-5.431914]);
      taken.push([bridge.x-18,bridge.y-15,bridge.x+18,bridge.y+15]);
      if(region.replay)taken.push([0,h-140,w,h]);
    }
    const visible = markers.filter(m => map.hasLayer(m.marker) && (!mainline || zoom >= 8 || priority.includes(m.p.id)));
    for (const { ll } of visible) {
      const { x, y } = map.latLngToContainerPoint(ll);
      taken.push([x - 5, y - 5, x + 5, y + 5]);
    }
    function place(ll, name, isStation) {
      const { x, y } = map.latLngToContainerPoint(ll),
        width = name.length * 7.4 + 12;
      if (x < 0 || x > w || y < 0 || y > h) return;
      for (const [dx, dy] of mainline && zoom < 8 && name === "Edinburgh Waverley" ? [[-width / 2 - 8,0],[0,-20],[width / 2 + 8,0]] : isStation
        ? [
            [width / 2 + 7, 0],
            [-width / 2 - 7, 0],
            [0, 21],
            [0, -21],
            ...(highland && name==="Glenfinnan" ? [[0,34],[0,-34]] : []),
          ]
        : [[0, 0]]) {
        let l = x + dx - width / 2,
          r = l + width,
          t = y + dy - 10,
          b = t + 20;
        if (
          l < 3 ||
          r > w - 3 ||
          t < 3 ||
          b > h - 3 ||
          taken.some(
            ([a, c, d, e]) => l < d + 1 && r > a - 1 && t < e + 1 && b > c - 1,
          )
        )
          continue;
        taken.push([l, t, r, b]);
        L.tooltip({
          permanent: true,
          interactive: false,
          className: "place" + (isStation ? "" : " town"),
          direction: "center",
          offset: [dx, dy],
          opacity: 1,
        })
          .setLatLng(ll)
          .setContent(text("span", name))
          .addTo(labels);
        break;
      }
    }
    for (const { ll, p } of visible) place(ll, p.name, true);
    if (!streetMode && spec)
      for (const [rank, x, y, name] of places) {
        if (zoom < 10 + rank || visible.some((m) => m.p.name === name))
          continue;
        place(
          map.unproject(
            [spec.origin[0] * 256 + x, spec.origin[1] * 256 + y],
            11,
          ),
          name,
          false,
        );
      }
  }
  function renderRoutes() {
    const stops = new Set();
    for (const { line } of routeList) line.remove();
    for (const { line, toggle, p } of routeList
      .filter((v) => v.toggle.checked)
      .sort((a, b) => a.old - b.old)) {
      line.addTo(map);
      p.stops.forEach((id) => stops.add(id));
    }
    for (const { marker, p } of markers)
      if (stops.has(p.id)) marker.addTo(map);
      else marker.remove();
    el("summary").textContent = stops.size + " stations shown";
    el("message").textContent = routeList.some((v) => v.toggle.checked)
      ? ""
      : "Select a route to see it on the map";
    updateLabels();
  }
  function filter(period) {
    document
      .querySelectorAll("[data-period]")
      .forEach((b) =>
        b.setAttribute("aria-pressed", b.dataset.period === period),
      );
    for (const v of routeList)
      v.toggle.checked = period === "all" || period === v.p.period;
    renderRoutes();
  }
  for (const b of document.querySelectorAll("[data-period]"))
    b.onclick = () => filter(b.dataset.period);
  map.on("moveend resize", updateLabels);
  let reveal;
  if (region.type==="historic") {
    reveal=heritage(map,region,lines.features[0],markers,updateLabels,locate);
  } else renderRoutes();
  if (highland) highlands(map,region,lines.features,points.features,locate,filter);
  function locate(id) {
    const stop = markers.find(m => m.p.id === id);
    if (!stop) return;
    panel(false);
    if (highland && !map.hasLayer(stop.marker)) filter("all");
    map.setView(stop.ll, 13, {animate:false});
    stop.marker.openPopup();
    const url = new URL(location.href);
    url.searchParams.delete("focus");
    url.searchParams.set("station", id);
    history.replaceState(null, "", url);
  }
  if (mainline) {
    el("period").hidden = true;
    el("count").textContent = region.subtitle;
    el("routes").hidden = true;
    el("routes").previousElementSibling.textContent = "Explore by section";
    const choices = text("div", "");
    choices.className = "railSections";
    el("routes").after(choices);
    const stations = points.features;
    const list = text("div", "");
    list.className = "railStops";
    el("key").replaceChildren(list);
    el("key").previousElementSibling.textContent = "Stations along the line";
    list.before(text("p", "Includes local stations. Calling patterns vary by train."));
    for (const [name, first, last] of region.sections) {
      const b = text("button", name);
      b.onclick = () => {
        panel(false);
        map.closePopup();
        map.fitBounds(stations.slice(first,last+1).map(f => [...f.geometry.coordinates].reverse()),
          {paddingTopLeft:[40,95],paddingBottomRight:[40,65],animate:false});
        const url = new URL(location.href);
        url.searchParams.delete("station");
        history.replaceState(null,"",url);
      };
      choices.append(b);
    }
    for (const {properties:p} of stations) {
      const b = text("button",p.name);
      b.append(text("small",p.crs));
      b.onclick = () => locate(p.id);
      list.append(b);
    }
    el("open").textContent = "Sections & stations";
    el("description").textContent += " This is a generalised route centreline. Station markers show approximate locations.";
    const credit = text("a","Station data © davwheat · ODbL");
    credit.href = "https://github.com/davwheat/uk-railway-stations";
    el("description").append(document.createElement("br"),credit);
    function scaleStops() {
      for (const {p,marker} of markers) {
        const major = priority.includes(p.id);
        marker.setStyle({radius: major ? 6 : 4, weight: major || map.getZoom() >= 9 ? 2 : 0,
          fillColor: region.colour});
        if (!major) marker.setRadius(map.getZoom() >= 9 ? 5 : 2);
      }
    }
    map.on("zoomend",scaleStops);
    scaleStops();
  }
  const selected = new URLSearchParams(location.search).get("station");
  const target = markers.find((m) => m.p.id === selected);
  if (target && (mainline || highland)) locate(selected);
  else if (target) {
    map.setView(target.ll, 16, { animate: false });
    target.marker.openPopup();
  }
  const search = el("search"),
    results = el("results");
  function hide() {
    results.hidden = true;
  }
  function find() {
    const q = search.value.toLowerCase().trim();
    results.replaceChildren();
    const matches = markers
      .filter((m) => (m.p.id==="lor-canning" ? "Custom House Canning" : m.p.name).toLowerCase().replaceAll("’", "'").includes(q.replaceAll("’", "'")) || m.p.crs?.toLowerCase() === q)
      .slice(0, 15);
    for (const { p, ll, marker } of matches) {
      const b = text("button", p.name);
      b.onclick = () => {
        hide();
        search.blur();
        search.value = "";
        if (mainline || highland) return locate(p.id);
        if (!map.hasLayer(marker)) reveal ? reveal() : filter("all");
        map.setView(ll, 16, { animate: false });
        marker.openPopup();
      };
      results.append(b);
    }
    if (!matches.length) results.append(text("button", "No matching stations"));
    results.hidden = false;
  }
  search.onfocus = search.oninput = find;
  search.onkeydown = (e) => {
    if (e.key === "Escape") hide();
    if (e.key === "Enter") results.firstElementChild?.click();
  };
  document.addEventListener("click", (e) => {
    if (!el("top").contains(e.target)) hide();
  });
  function panel(open) {
    el("panel").classList.toggle("expanded", open);
    el("open").setAttribute("aria-expanded", open);
  }
  el("open").onclick = () => panel(true);
  el("close").onclick = () => panel(false);
  map.on("click", () => panel(false));
  el("info").onclick = () => el("about").showModal();
  el("dismiss").onclick = () => el("about").close();
  new ResizeObserver(() => map.invalidateSize()).observe(el("map"));
}
if (document.getElementById("region"))
  start().catch((error) => {
    console.error(error);
    const message=el("message") || document.body.appendChild(text("p",""));
    message.textContent = "Map unavailable. Refresh to retry.";
  });
