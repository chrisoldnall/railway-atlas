const teal = "#00685c",
  amber = "#ba4c16";
const coords = (f) => L.GeoJSON.coordsToLatLngs(f.geometry.coordinates);
function label(layer, name, direction = "right") {
  return layer.bindTooltip(name, {
    permanent: true,
    direction,
    className: "mapname",
    opacity: 1,
  });
}
async function sea(map, folder = "regions/anglo-scottish/") {
  const data = await read(folder + "land.bin", true);
  const paths = {};
  for (const [key, rows] of Object.entries(data)) {
    const path = (paths[key] = new Path2D());
    for (const row of rows) {
      path.moveTo(row[0], row[1]);
      for (let i = 2; i < row.length; i += 2) path.lineTo(row[i], row[i + 1]);
    }
  }
  const Local = L.GridLayer.extend({
    createTile({ x, y, z }) {
      const d = 2,
        s = 2 ** (z - 8),
        canvas = document.createElement("canvas");
      canvas.width = canvas.height = 256 * d;
      const ctx = canvas.getContext("2d");
      ctx.setTransform(
        (d * s) / 16,
        0,
        0,
        (d * s) / 16,
        (126 * s - x) * 256 * d,
        (82 * s - y) * 256 * d,
      );
      for (const [key, c] of Object.entries({
        residential: "#e2e2d9",
        ocean: "#badbe7",
        lake: "#badbe7",
      })) {
        ctx.fillStyle = c;
        if (paths[key]) ctx.fill(paths[key], "evenodd");
      }
      for (const [key, c, w] of [
        ["river", "#badbe7", 1.5],
        ["primary", "#ffffff", 0.7],
        ["trunk", "#ffffff", 1],
        ["motorway", "#fff9dd", 1.6],
      ]) {
        ctx.strokeStyle = c;
        ctx.lineWidth = (w * 16) / Math.sqrt(s);
        if (paths[key]) ctx.stroke(paths[key]);
      }
      return canvas;
    },
  });
  return new Local({ maxNativeZoom: 11, zIndex: 1 }).addTo(map);
}
async function preview(node, r) {
  const base = "regions/" + r.id + "/",
    rail = r.type === "corridor";
  const map = L.map(node, {
    zoomControl: false,
    attributionControl: false,
    zoomSnap: 0.1,
    dragging: false,
    scrollWheelZoom: false,
    doubleClickZoom: false,
    boxZoom: false,
    keyboard: false,
    touchZoom: false,
  });
  const lines = (await read(base + "routes.geojson")).features;
  const fit = () =>
    map
      .invalidateSize()
      .fitBounds(lines.flatMap(coords), { padding: [26, 24], animate: false });
  fit();
  new ResizeObserver(fit).observe(node);
  if (r.type === "highland") await sea(map,"regions/lochaber/");
  else if (r.type === "historic") { await sea(map, "regions/east-coast/"); } else if (r.type === "mainline") {
    await sea(map, "regions/east-coast/");
  } else if (rail) await sea(map);
  else if (r.basemap)
    (await basemap(base + "assets/", r.basemap)).layer.addTo(map);
  for (const line of lines)
    L.polyline(coords(line), {
      weight: 3,
      color: line.properties.period === "current" ? r.colour || teal : amber,
      interactive: false,
    }).addTo(map);
  const names = r.type === "highland" ? [[57.006,-5.83,"Mallaig"],[56.821,-5.105,"Fort William",r.replay?"left":"right"],...(r.replay?[]:[[56.76,-4.69,"Corrour","left"]])] : r.type === "historic" ? [lines[0].geometry.coordinates[0],lines[0].geometry.coordinates.at(-1)].map(([x,y],i)=>[y,x,r.subtitle.split(" → ")[i],i?"left":"right"]) : r.id === "west-coast"
    ? [[55.858,-4.258,"Glasgow"],[54.89,-2.933,"Carlisle"],[53.756,-2.708,"Preston"],[51.529,-.134,"London","left"]]
    : r.id === "preston-manchester"
    ? [[53.756,-2.708,"Preston"],[53.543,-2.633,"Wigan","left"],[53.57,-2.43,"Bolton"],[53.365,-2.273,"Airport"]]
    : r.type === "mainline"
    ? [[55.952,-3.189,"Edinburgh"],[54.968,-1.616,"Newcastle"],
       [53.958,-1.093,"York","left"],[51.532,-.123,"London","left"]]
    : rail
    ? [
        [55.952, -3.189, "Edinburgh"],
        [54.89, -2.93, "Carlisle"],
        [53.756, -2.708, "Preston", "left"],
        [53.365, -2.273, "Manchester"],
      ]
    : r.id !== "liverpool"
      ? []
      : [
          [53.646, -3.003, "Southport"],
          [53.41, -2.99, "Liverpool", "left"],
          [53.566, -2.88, "Ormskirk"],
        ];
  for (const [y, x, n, d] of names)
    label(
      L.circleMarker([y, x], {
        radius: 4,
        weight: 2,
        color: teal,
        fillColor: "white",
        fillOpacity: 1,
      }).addTo(map),
      n,
      d,
    );
}
async function home() {
  const page = document.documentElement.dataset.page;
  const collections = await read("regions.json?v=17");
  if (!page) return network(collections.sort((a,b)=>a.category.localeCompare(b.category)));
  if (["companies","trains"].includes(page)) return guideDirectory(page,collections);
  const [title, description] = shelves[page];
  el("home").innerHTML = atlasNav(page) +
    `<h1>${title}</h1><p class="shelfLead">${description}</p><div id="shelf"></div>
    <footer>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> via <a href="https://openfreemap.org/">OpenFreeMap</a> · <a href="https://github.com/chrisoldnall/railway-atlas">Project &amp; data ↗</a></footer>`;
  for (const r of collections.filter(r=>r.category===page)) {
    const a = document.createElement("a");
    a.className = "collection";
    a.href = "./?region=" + r.id;
    const rail = ["corridor","mainline"].includes(r.type);
    a.innerHTML = `<div class="preview" aria-hidden="true"></div><div class="intro"><small>${r.type==="historic" ? "Historic railway" : r.id==="jacobite" ? "Steam excursion" : r.overview ? "Through service" : rail ? "Main line" : "Regional network"}</small><h2>${r.name}</h2><b class="endpoints">${r.subtitle || ""}</b><p>${r.description}</p><strong>${rail || r.category==="routes" ? "Follow the journey" : "Explore the network"} →</strong></div>`;
    const card = document.createElement("div");
    card.style.cssText = "display:flex;flex-direction:column;gap:12px";
    a.style.flex = "auto";
    card.append(a);
    {
      const links = document.createElement("div");
      links.style.cssText = "display:flex;gap:24px;padding:0 20px;font:600 16px system-ui";
      for (const section of ["Companies", "Trains"]) {
        const link = document.createElement("a");
        link.href = section.toLowerCase() + ".html?collection=" + r.id;
        link.textContent = section + " →";
        link.style.color = "#006954";
        links.append(link);
      }
      if(r.type==="historic"){
        const history=text("a","History →");
        history.href="regions/"+r.id+"/history.html";
        links.append(history);
        links.style.flexWrap="wrap";
        links.style.gap="12px";
      }
      card.append(links);
    }
    if (r.guide) {
      const guide = text("a",r.guideTitle+" →");
      guide.href = "regions/"+r.id+"/"+r.guide;
      card.append(guide);
    }
    el("shelf").append(card);
    preview(a.firstChild, r).catch(console.warn);
  }
}
if (el("home"))
  home().catch(
    () => (el("home").textContent = "Collections unavailable. Please refresh."),
  );
async function corridor(r) {
  const root = "regions/" + r.id + "/";
  const [tracks, sites, regions] = await Promise.all([
    read(root + "routes.geojson"),
    read(root + "stations.geojson?v=14"),
    read("regions.json?v=17"),
  ]);
  const [main, old] = tracks.features.map(coords);
  const places = sites.features.map((f) => ({
    ...f.properties,
    ll: L.GeoJSON.coordsToLatLng(f.geometry.coordinates),
  }));
  document.title = r.name + " · Railway Atlas";
  document.body.innerHTML = `<header><a class="brand" href="./">← Railway Atlas</a><select id="switch" aria-label="Collection">${regions.map((item) => `<option value="${item.id}" ${item.id === r.id ? "selected" : ""}>${item.name}</option>`).join("")}</select><a href="stations.html?region=anglo-scottish" id="directory">Stations</a><button id="info">Sources</button></header>
 <div class="journey"><div class="panel" id="routePanel"><button id="hidePanel">Done ×</button>
 <h2>Routes</h2>
 <div class="group" aria-label="Route period" role="group">
 <button data-mode="both">Compare</button><button data-mode="wigan">Historic</button><button data-mode="bolton">Today</button></div>
 <div id="routes">
 <label><span class="swatch" style="--c:#00685c"></span>Via Bolton<input id="bolton" type="checkbox"></label>
 <label><span class="swatch old" style="--c:#ba4c16"></span>Via Wigan · 2014<input id="wigan" type="checkbox"></label></div>
 <select id="section" aria-label="Journey section">${r.sections.map(([n], i) => `<option value="${i}">${n}</option>`).join("")}</select>
 <select id="jump" aria-label="Find a station or landmark"></select></div>
 <div class="plot"><div id="routeMap" aria-label="Interactive railway map"></div><div id="journeyViews">
 <select id="overview" aria-label="View full journey or section">
 ${r.overview.map(i => `<option value="${i}">${r.sections[i][0]}</option>`).join("")}
 <option hidden value="">Detailed section</option></select>
 <button id="reset">Fit section</button></div><div id="legend"></div>
 <div id="player" hidden>
 <div><b>2014 · Via Wigan</b><output id="kilometres"></output></div>
 <input id="distance" aria-label="Distance along the historic route in kilometres" type="range" min="0" step="any" value="0">
 <div><button id="play">Play</button><select id="speed" aria-label="Playback speed"><option value="2">Slow</option><option value="8" selected>Normal</option><option value="20">Fast</option></select><label><input type="checkbox" id="follow"> Follow</label></div>
 <small>Distance replay · no timetable timings</small></div>
 <nav id="routeDock"><button id="routesButton" aria-controls="routePanel" aria-expanded="false">Routes</button><button id="oldRoute">▶︎ 2014 via Wigan</button><a href="${root}preston.html">History</a></nav></div></div>
 <dialog id="credits"><button id="dismiss">Close ×</button><h2>How to read the map</h2>
 <p>Preston divides the journey into two convenient parts. From Edinburgh the train joins the Glasgow–London trunk at <a href="https://www.networkrailmediacentre.co.uk/news/carstairs-station-to-reopen-following-successful-delivery-of-enhancement-programme">Carstairs Junction</a>. It continues through Preston to <a href="https://www.railscot.co.uk/locations/E/Euxton_Junction/4.html">Euxton Junction</a>, where the Bolton route branches off. The 2014 service continued through Wigan.</p>
 <p>The 2014 replay follows the <a href="https://www.orr.gov.uk/sites/default/files/om/s22-ftpe-15th-sa-agreement.pdf#page=32">Scottish route via Wigan</a> using modern track geometry. Playback is at a constant map distance per second. The replay does not simulate station stops or timetable times. Crosses mark former stations. <a href="?region=anglo-scottish&amp;view=history">Compare the approaches</a>.</p>
 <p>The example is the weekday 08:12 from Edinburgh in the <a href="https://www.tpexpress.co.uk/-/media/PDFs/Dec-26-TT/Drafts/DEC-26-Anglo-Scot.pdf">December 2026 Anglo-Scottish timetable</a>. Times are scheduled, with arrival shown where both times are available. Haymarket is pick-up only and Bolton is set-down only. Other journeys can differ.</p>
 <p>Lines follow connected railway geometry from OpenStreetMap via OpenFreeMap. Parallel tracks are generalised. Pins are approximate and the map does not identify individual platforms or verify a particular train’s path. Historical routes use modern track positions.</p>
 <p>The comparison covers the section between Preston and Manchester. The orange route remains in use by other trains. Diamonds mark selected places passed along the line.</p>
 <p><a href="https://github.com/chrisoldnall/railway-atlas#edinburgh-to-manchester-airport">Mapping notes</a> · <a href="${root}routes.geojson">Route GeoJSON</a> · <a href="${root}stations.geojson">Points GeoJSON</a> · <a href="https://www.tpexpress.co.uk/travel-updates/timetables">Latest timetables</a></p></dialog>`;
  el("switch").onchange = (e) =>
    (location.search = "?region=" + e.target.value);
  el("info").onclick = () => {
    pause();
    el("credits").showModal();
  };
  el("dismiss").onclick = () => el("credits").close();
  const q = new URLSearchParams(location.search);
  const full = 0, approaches = 5, airport = 8;
  const comparable = [full, approaches, airport];
  const requestedPart = Number(q.get("section") ?? -1);
  let playingRoute = false;
  let past = q.get("view") === "history",
    part = past
      ? comparable.includes(requestedPart) ? requestedPart : approaches
      : r.sections[requestedPart] ? requestedPart : full,
    mode = "both";
  const map = L.map("routeMap", {
    zoomSnap: 0.25,
    minZoom: 6,
    maxZoom: 17,
    zoomControl: false,
  });
  map.fitBounds(main, { animate: false });
  L.control.zoom({ position: "topright" }).addTo(map);
  map.attributionControl
    .setPrefix(false)
    .addAttribution(
      '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · <a href="https://openfreemap.org/">OpenFreeMap</a>',
    );
  const layers = L.layerGroup().addTo(map),
    markers = L.layerGroup().addTo(map);
  let selected = [],
    extent = [];
  const streets = L.tileLayer(
    "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    { maxZoom: 17, zIndex: 3, className: "muted" },
  );
  function background() {
    if (map.getZoom() >= 12) {
      streets.addTo(map);
    } else {
      streets.remove();
    }
  }
  function fit() {
    map.closePopup();
    map.invalidateSize();
    map.fitBounds(extent, {
      animate: false,
      paddingTopLeft: [38, map.getSize().x < 600 ? 64 : 74],
      paddingBottomRight: [
        46,
        el("routeDock").offsetWidth === 0 ? 58 : playingRoute ? 238 : 128,
      ],
      maxZoom: 14,
    });
  }
  function focus(i) {
    if (document.querySelector(".journey").classList.contains("expanded")) {
      sheet(false);
      requestAnimationFrame(() => requestAnimationFrame(() => focus(i)));
      return;
    }
    pause();
    const p = places[i];
    map.setView(p.ll, Math.max(13, map.getZoom()), { animate: false });
    L.popup()
      .setLatLng(p.ll)
      .setContent(
        "<b>" +
          p.name +
          "</b><br>" +
          (playingRoute
            ? "2014 route"
            : past
              ? "Route history"
              : p.time ||
                (p.kind === "station"
                  ? "Passed by the 08:12"
                  : "Passing point")) +
          (p.kind === "landmark"
            ? ""
            : '<br><a href="' + root + 'stations/' + p.id + '.html">Station history →</a>') +
          ([13, 18].includes(i)
            ? '<br><a href="' +
              root +
              "preston.html#" +
              (i === 13 ? "Bolton" : "Wigan") +
              '">Historical map →</a>'
            : ""),
      )
      .openOn(map);
  }
  function dots() {
    markers.clearLayers();
    if ((past || playingRoute) && (part === approaches || part === airport || map.getZoom() >= 9))
      for (const {
        id: stationId,
        name,
        ll,
        via,
        period: years,
        kind,
      } of places) {
        if (kind !== "former") continue;
        if (playingRoute ? via !== "wigan" : mode !== "both" && mode !== via)
          continue;
        const pin = L.marker(ll, {
          title: name + " · closed",
          icon: L.divIcon({
            className: "former",
            iconSize: [18, 18],
            html: '<span style="display:block;background:#59396e;color:white;border-radius:50%;text-align:center;font:bold 15px/16px system-ui;border:1px solid white">×</span>',
          }),
        }).addTo(markers);
        pin.bindPopup(
          "<b>" +
            name +
            "</b><br>" +
            years +
            '<br><a href="' +
            root +
            "stations/" +
            stationId + ".html" +
            '">Station history and OS map →</a>',
        );
      }
    const taken = [];
    for (const i of [...selected].sort(
      (a, b) => Number(!!places[b].time) - Number(!!places[a].time),
    )) {
      const p = places[i],
        pt = map.latLngToContainerPoint(p.ll),
        call = !!p.time;
      if (
        !map.getBounds().contains(p.ll) ||
        (part === 0 && !call && map.getZoom() < 8.5 && i !== 18)
      )
        continue;
      const colour = playingRoute || p.via === "wigan" ? amber : teal;
      const pin = call
        ? L.circleMarker(p.ll, {
            radius: 5,
            color: colour,
            weight: 3,
            fillColor: "white",
            fillOpacity: 1,
          })
        : L.marker(p.ll, {
            icon: L.divIcon({
              className: "diamond",
              html: `<span style="background:${colour}"></span>`,
              iconSize: [10, 10],
            }),
          });
      pin.addTo(markers).on("click", () => focus(i));
      const name = p.name
        .replace(" Lake District", "")
        .replace(" North Lakes", "")
        .replace("Edinburgh Waverley", "Edinburgh");
      const w = name.length * 7.3 + 20;
      for (const sign of p.via === "wigan" || pt.x + w > map.getSize().x
        ? [-1, 1]
        : [1, -1]) {
        const a = pt.x + (sign === 1 ? 8 : -w),
          b = a + w - 8;
        if (
          a < 0 ||
          b > map.getSize().x ||
          taken.some(([x, y, t]) => a < y && b > x && Math.abs(t - pt.y) < 24)
        )
          continue;
        taken.push([a, b, pt.y]);
        label(pin, name, sign === 1 ? "right" : "left");
        break;
      }
    }
  }
  function line(path, color, dashed = false) {
    for (const [weight, c] of [
      [8, "#ffffff"],
      [4.6, color],
    ])
      L.polyline(path, {
        weight,
        color: c,
        opacity: 0.98,
        dashArray: dashed ? "9 6" : null,
        smoothFactor: 0.35,
        interactive: false,
      }).addTo(layers);
  }
  const join = main.reduce(
    (best, p, i) =>
      p.distanceTo(old.at(-1)) < main[best].distanceTo(old.at(-1)) ? i : best,
    0,
  );
  const historic = [
    ...main.slice(0, places[10].index),
    ...old,
    ...main.slice(join),
  ];
  const km = [0];
  for (let j = 1; j < historic.length; j++)
    km.push(km[j - 1] + historic[j - 1].distanceTo(historic[j]) / 1000);
  const token = L.circleMarker(historic[0], {
    radius: 8,
    weight: 3,
    color: "#fff",
    fillColor: "#b34714",
    fillOpacity: 1,
    interactive: false,
  });
  const scrub = el("distance");
  scrub.max = km.at(-1);
  let frame = 0,
    last = 0;
  function position(distance) {
    const d = Math.min(km.at(-1), distance);
    scrub.value = d;
    const j = Math.max(
        1,
        km.findIndex((v) => v >= d),
      ),
      a = historic[j - 1],
      b = historic[j];
    const t = (d - km[j - 1]) / (km[j] - km[j - 1] || 1);
    token
      .setLatLng([a.lat + t * (b.lat - a.lat), a.lng + t * (b.lng - a.lng)])
      .bringToFront();
    el("kilometres").textContent =
      Math.round(d) + " / " + Math.round(km.at(-1)) + " km";
    if (el("follow").checked)
      map.panInside(token.getLatLng(), {
        paddingTopLeft: [50, 70],
        paddingBottomRight: [50, 160],
        animate: false,
      });
  }
  function pause() {
    cancelAnimationFrame(frame);
    frame = 0;
    el("play").textContent = "Play";
  }
  function advance(now) {
    const d =
      Number(scrub.value) +
      (Math.min(100, now - last) * Number(el("speed").value)) / 1000;
    last = now;
    position(d);
    if (d >= km.at(-1)) pause();
    else frame = requestAnimationFrame(advance);
  }
  function play() {
    if (frame) return pause();
    if (+scrub.value >= km.at(-1) - 0.01) position(0);
    el("play").textContent = "Pause";
    last = performance.now();
    frame = requestAnimationFrame(advance);
  }
  el("play").onclick = play;
  scrub.oninput = () => {
    pause();
    position(+scrub.value);
  };
  el("follow").onchange = () => {
    if (el("follow").checked)
      map.setView(token.getLatLng(), 11, { animate: false });
    else fit();
  };
  function sheet(open) {
    document.querySelector(".journey").classList.toggle("expanded", open);
    el("routesButton").setAttribute("aria-expanded", open);
    el("routesButton").textContent = open ? "Close routes" : "Routes";
    if (open) {
      pause();
      el("follow").checked = false;
    }
  }
  el("routesButton").onclick = () =>
    sheet(!document.querySelector(".journey").classList.contains("expanded"));
  el("hidePanel").onclick = () => sheet(false);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") sheet(false);
  });
  function replay() {
    sheet(false);
    past = false;
    part = 0;
    playingRoute = true;
    render();
    position(0);
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) play();
  }
  el("oldRoute").onclick = () => {
    if (playingRoute) {
      playingRoute = false;
      render();
    } else replay();
  };

  function render() {
    pause();
    token.remove();
    el("follow").checked = false;
    el("player").hidden = !playingRoute;
    el("legend").hidden = playingRoute;
    el("oldRoute").textContent = playingRoute
      ? "Today’s route"
      : "▶︎ 2014 via Wigan";
    el("oldRoute").setAttribute("aria-pressed", playingRoute);
    layers.clearLayers();
    el("section").value = part;
    el("overview").value = r.overview.includes(part) ? String(part) : "";
    el("overview").title = r.sections[part][0];
    const view = playingRoute ? "wigan" : past ? mode : "bolton";
    for (const button of el("routePanel").querySelectorAll("[data-mode]"))
      button.setAttribute("aria-pressed", button.dataset.mode === view);
    el("bolton").checked = view !== "wigan";
    el("wigan").checked = view !== "bolton";
    const [, a, b] = r.sections[part],
      active = main.slice(places[a].index, places[b].index + 1);
    extent = past && mode !== "bolton" ? active.concat(old) : active;
    selected = Array.from({ length: b - a + 1 }, (_, j) => a + j);
    if (playingRoute) {
      selected = selected
        .filter((i) => i <= 10 || i >= 15)
        .concat([18, 19, 20]);
      extent = historic;
      line(historic, amber);
      token.addTo(map);
    } else if (past) {
      if (mode === "wigan")
        selected = selected.filter((i) => i <= 10 || i >= 15);
      if (mode !== "bolton") selected.push(18, 19, 20);
      if (mode !== "wigan") line(active, teal);
      if (mode !== "bolton") {
        const path =
          part === 0 && mode === "wigan"
            ? historic
            : [...old, ...main.slice(join, places[b].index + 1)];
        line(path, amber, true);
      }
    } else {
      if (part)
        L.polyline(main, {
          weight: 3,
          color: "#899e99",
          interactive: false,
        }).addTo(layers);
      line(active, teal);
    }
    places.forEach((p, i) => {
      if (!p.intermediate) return;
      if (p.via === "wigan") {
        if (view !== "bolton") selected.push(i);
      } else if (
        (view !== "wigan" || p.shared) &&
        p.index >= places[a].index &&
        p.index <= places[b].index
      )
        selected.push(i);
    });
    const jump = el("jump");
    jump.replaceChildren(new Option("Find a station or landmark…", ""));
    for (const i of selected
      .slice()
      .sort((a, b) => places[a].name.localeCompare(places[b].name)))
      jump.add(
        new Option(
          places[i].name +
            (places[i].time && !past && !playingRoute
              ? " · " + places[i].time
              : ""),
          String(i),
        ),
      );
    el("legend").innerHTML = past
      ? (mode !== "wigan" ? "<b>━ Bolton</b> " : "") +
        (mode !== "bolton" ? "<strong>┄ Wigan</strong>" : "") +
        " <span style='color:#59396e'>× Closed</span>"
      : "○ Scheduled stop　◆ Passing point";
    history.replaceState(
      null,
      "",
      "?region=" +
        r.id +
        (playingRoute
          ? "&view=2014"
          : past
            ? "&view=history&via=" + mode + "&section=" + part
            : "&section=" + part),
    );

    fit();
    background();
    dots();
  }
  function chooseRoute(next) {
    playingRoute = false;
    mode = next;
    past = mode !== "bolton";
    if (past && !comparable.includes(part)) part = approaches;
    render();
  }
  for (const button of el("routePanel").querySelectorAll("[data-mode]"))
    button.onclick = () => chooseRoute(button.dataset.mode);
  for (const id of ["bolton", "wigan"])
    el(id).onchange = () => {
      const other = id === "bolton" ? "wigan" : "bolton";
      chooseRoute(
        el(id).checked && el(other).checked
          ? "both"
          : el(id).checked
            ? id
            : other,
      );
    };
  el("jump").onchange = (e) => {
    if (e.target.value !== "") focus(Number(e.target.value));
  };
  el("overview").onchange = el("section").onchange = (e) => {
    part = Number(e.target.value);
    if (playingRoute) {
      mode = "wigan";
      past = true;
    }
    playingRoute = false;
    if (!comparable.includes(part)) past = false;
    if (e.target === el("overview")) sheet(false);
    render();
  };
  el("reset").onclick = () => {
    el("follow").checked = false;
    fit();
  };
  if (past && ["wigan", "bolton"].includes(q.get("via"))) mode = q.get("via");
  const initial = places.findIndex((p) => p.id === q.get("station"));
  if (places[initial]?.via === "wigan" || places[initial]?.kind === "former") {
    past = true;
    part = 5;
    mode = places[initial].via;
  }
  if (q.get("view") === "2014") replay();
  else render();
  if (past && initial < 0 && !q.has("section")) sheet(true);
  map.on("moveend", dots).on("zoomend", background);
  let first = true;
  new ResizeObserver(() => {
    if (first) {
      first = false;
      if (initial >= 0) {
        focus(initial);
        history.replaceState(
          null,
          "",
          "?region=" + r.id + "&station=" + places[initial].id,
        );
      }
    } else fit();
  }).observe(el("routeMap"));
  sea(map).catch(console.warn);
}
