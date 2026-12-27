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
async function sea(map) {
  const data = await read("regions/anglo-scottish/land.bin", true);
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
        ctx.fill(paths[key], "evenodd");
      }
      for (const [key, c, w] of [
        ["river", "#badbe7", 1.5],
        ["primary", "#ffffff", 0.7],
        ["trunk", "#ffffff", 1],
        ["motorway", "#fff9dd", 1.6],
      ]) {
        ctx.strokeStyle = c;
        ctx.lineWidth = (w * 16) / Math.sqrt(s);
        ctx.stroke(paths[key]);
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
  if (rail) await sea(map);
  else if (r.basemap)
    (await basemap(base + "assets/", r.basemap)).layer.addTo(map);
  for (const line of lines)
    L.polyline(coords(line), {
      weight: 3,
      color: line.properties.period === "current" ? teal : amber,
      interactive: false,
    }).addTo(map);
  const names = rail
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
  el("home").innerHTML =
    `<nav><b>Railway Atlas</b><a class="allStations" href="stations.html">Stations ↗</a></nav><h1>One railway, <em>many histories.</em></h1><div id="shelf"></div>
 <footer>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> via <a href="https://openfreemap.org/">OpenFreeMap</a> · <a href="https://github.com/chrisoldnall/railway-atlas">Project &amp; data ↗</a></footer>`;
  for (const r of await read("regions.json?v=10")) {
    const a = document.createElement("a");
    a.className = "collection";
    a.href = "?region=" + r.id;
    const rail = r.type === "corridor";
    a.innerHTML = `<div class="preview" aria-hidden="true"></div><div class="intro"><small>${rail ? "Intercity corridor" : "City network"}</small><h2>${r.name}</h2><p>${r.description}</p><strong>${rail ? "Follow the journey" : "Explore the network"} →</strong></div>`;
    el("shelf").append(a);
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
    read(root + "stations.geojson"),
    read("regions.json?v=10"),
  ]);
  const [main, old] = tracks.features.map(coords);
  const places = sites.features.map((f) => ({
    ...f.properties,
    ll: L.GeoJSON.coordsToLatLng(f.geometry.coordinates),
  }));
  document.title = r.name + " · Railway Atlas";
  document.body.innerHTML = `<header><a class="brand" href="./">← Railway Atlas</a><select id="switch" aria-label="Collection">${regions.map((item) => `<option value="${item.id}" ${item.id === r.id ? "selected" : ""}>${item.name}</option>`).join("")}</select><a href="stations.html?region=anglo-scottish" id="directory">Stations</a><button id="info">Sources</button></header>
 <div class="journey"><div class="panel" id="routePanel"><button id="hidePanel">Done ×</button>
 <div class="eyebrow">Intercity corridor · December 2026</div><h1>${r.name}</h1>
 <select id="section" aria-label="Journey section">${r.sections.map(([n], i) => `<option value="${i}">${n}</option>`).join("")}</select>
 <div class="tabs"><button id="today">08:12 service</button><button id="past">Route history</button></div>
 <div id="reader"></div></div>
 <div class="plot"><div id="routeMap" aria-label="Interactive railway map"></div><button id="reset">Fit section</button><div id="legend"></div>
 <div id="player" hidden>
 <div><b>2014 · Via Wigan</b><output id="kilometres"></output></div>
 <input id="distance" aria-label="Distance along the historic route in kilometres" type="range" min="0" step="any" value="0">
 <div><button id="play">Play</button><select id="speed" aria-label="Playback speed"><option value="2">Slow</option><option value="8" selected>Normal</option><option value="20">Fast</option></select><label><input type="checkbox" id="follow"> Follow</label></div>
 <small>Distance replay · no timetable timings</small></div>
 <nav id="routeDock"><button id="routesButton" aria-controls="routePanel" aria-expanded="false">Routes</button><button id="oldRoute">▶︎ 2014 via Wigan</button><a href="${root}preston.html">History</a></nav></div></div>
 <dialog id="credits"><button id="dismiss">Close ×</button><h2>How to read the map</h2>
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
  let playingRoute = false;
  let past = q.get("view") === "history",
    part = past
      ? 5
      : r.sections[q.get("section")]
        ? Number(q.get("section"))
        : 0,
    mode = "both";
  const map = L.map("routeMap", {
    zoomSnap: 0.25,
    minZoom: 6,
    maxZoom: 17,
    zoomControl: false,
  });
  map.fitBounds(main, {animate:false});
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
      paddingTopLeft: [38, map.getSize().x < 600 ? 45 : 74],
      paddingBottomRight: [46, playingRoute ? 238 : 128],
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
              : p.time || "Passing point") +
          (p.kind === "landmark"
            ? ""
            : '<br><a href="stations.html?region=anglo-scottish&q=' +
              encodeURIComponent(p.name) +
              '">Station directory →</a>') +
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
    if (past || playingRoute)
      for (const [id, name, y, x, , , via, years] of lancashire.slice(0, 6)) {
        if (playingRoute ? via !== "wigan" : mode !== "both" && mode !== via)
          continue;
        const pin = L.marker([y, x], {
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
            "preston.html#" +
            id +
            '">View historical OS map →</a>',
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
        (!past && part === 0 && !call && map.getZoom() < 8.5)
      )
        continue;
      const colour = playingRoute || i >= 18 ? amber : teal;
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
      for (const sign of i >= 18 || pt.x + w > map.getSize().x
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
    el("today").setAttribute("aria-pressed", !past);
    el("past").setAttribute("aria-pressed", past);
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
      el("reader").innerHTML =
        '<p>Edinburgh to Manchester Airport via Wigan North Western and Eccles. Points along the route include places passed without stopping.</p><button id="compare" class="compare">Compare both alignments →</button><div class="stops">' +
        [0, 1, 4, 5, 6, 8, 9, 10, 18, 19, 20, 15, 16, 17]
          .map(
            (i) =>
              '<button class="via" data-point="' +
              i +
              '">' +
              places[i].name +
              "</button>",
          )
          .join("") +
        "</div>";
      el("compare").onclick = showHistory;
    } else if (past) {
      if (mode === "wigan")
        selected = selected.filter((i) => i === 10 || i >= 15);
      if (mode !== "bolton") selected.push(18, 19, 20);
      if (mode !== "wigan") line(active, teal);
      if (mode !== "bolton") {
        const join = main.reduce(
          (j, x, k) =>
            x.distanceTo(old.at(-1)) < main[j].distanceTo(old.at(-1)) ? k : j,
          0,
        );
        line([...old, ...main.slice(join, places[b].index + 1)], amber, true);
      }
      el("reader").innerHTML =
        '<a class="compare" style="display:block;text-decoration:none" href="' +
        root +
        'preston.html">Read the full history →<br><small>8 OS maps · 6 closed stations · 4 photographs</small></a>' +
        historyText(mode);
    } else {
      if (part)
        L.polyline(main, {
          weight: 3,
          color: "#899e99",
          interactive: false,
        }).addTo(layers);
      line(active, teal);
      el("reader").innerHTML =
        `<p>Weekdays · 08:12–11:44 · 3 h 32 min</p><button class="compare" id="compare">Compare Bolton &amp; Wigan →</button><div class="stops">${selected.map((i) => `<button data-point="${i}" class="${places[i].time ? "call" : "via"}"><span>${places[i].name}</span><b>${i === 5 ? "09:31–32" : i === 10 ? "10:44–47" : places[i].time || "Pass"}</b></button>`).join("")}</div>`;
      el("compare").onclick = showHistory;
    }
    el("legend").innerHTML = past
      ? (mode !== "wigan" ? "<b>━ Bolton</b> " : "") +
        (mode !== "bolton" ? "<strong>┄ Wigan</strong>" : "") +
        " <span style='color:#59396e'>× Closed</span>"
      : "○ Scheduled stop　◆ Passing point";
    el("reader")
      .querySelectorAll("[data-point]")
      .forEach((btn) => (btn.onclick = () => focus(+btn.dataset.point)));
    el("reader")
      .querySelectorAll("[data-mode]")
      .forEach(
        (btn) =>
          (btn.onclick = () => {
            mode = btn.dataset.mode;
            render();
          }),
      );
    history.replaceState(
      null,
      "",
      "?region=" +
        r.id +
        (playingRoute
          ? "&view=2014"
          : past
            ? "&view=history&via=" + mode
            : "&section=" + part),
    );
    el("reader").scrollTop = 0;
    fit();
    background();
    dots();
  }
  function showHistory() {
    playingRoute = false;
    sheet(true);
    past = true;
    part = 5;
    mode = "both";
    render();
  }
  el("section").onchange = (e) => {
    part = Number(e.target.value);
    playingRoute = false;
    sheet(false);
    past = false;
    render();
  };
  el("past").onclick = showHistory;
  el("today").onclick = () => {
    playingRoute = false;
    sheet(false);
    past = false;
    render();
  };
  el("reset").onclick = () => {
    el("follow").checked = false;
    fit();
  };
  if (past && ["wigan", "bolton"].includes(q.get("via"))) mode = q.get("via");
  const initial = places.findIndex((p) => p.id === q.get("station"));
  if (initial >= 18) {
    past = true;
    part = 5;
    mode = "wigan";
  }
  if (q.get("view") === "2014") replay();
  else render();
  if (past && initial < 0) sheet(true);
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
function historyText(mode) {
  return `<div class="tabs">${["both", "wigan", "bolton"].map((m, j) => `<button data-mode="${m}" aria-pressed="${m === mode}">${["Compare", "2014", "2019"][j]}</button>`).join("")}</div>
<article class="notes"><h2>${{ both: "Two ways into Manchester", wigan: "2014 · The electric route", bolton: "2019 · Back through Bolton" }[mode]}</h2>
<p>Follow the line south from Preston. At Euxton, the Bolton route bends east towards Chorley. The other line continues south to Wigan. Both brought Scottish passengers to Manchester Airport at different times.</p>
${
  mode === "both"
    ? `<h3>1841–43 · Building the link</h3>
<p>The Bolton &amp; Preston Railway opened from Bolton to Rawlinson Bridge in February 1841. By December, trains could reach <button data-point="12">Chorley</button>. The missing piece was the connection to the North Union Railway. It opened at <button data-point="11">Euxton Junction</button> on 22 June 1843, giving trains a route north to Preston. The companies merged the following January.</p>
<a href="https://www.hslc.org.uk/wp-content/uploads/2017/06/105-10-Greville.pdf#page=10">Greville · Railways of Lancashire ↗</a>`
    : ""
}
${
  mode !== "bolton"
    ? `<h3>2014 · Following the wires</h3>
<p>The first route ready for electric trains from Scotland took the longer way round. From <button data-point="18">Wigan North Western</button>, follow the West Coast Main Line towards Golborne. At the <button data-point="19">Lowton curve</button>, trains swung east onto the Liverpool and Manchester line, crossing Chat Moss to <button data-point="20">Eccles</button>.</p>
<p>This explains why a passenger travelling between the same two cities could see a completely different stretch of Lancashire from the window. The change was in the timetable. Trains still ran through Chorley.</p>
<a href="https://www.orr.gov.uk/media/18704/download#page=1">Passenger Focus · Track access application ↗</a><br>
<a href="https://www.wigan.gov.uk/Docs/PDF/Council/Strategies-Plans-and-Policies/Transport-Strategy-and-Action-Plan-2013.pdf#page=25">Wigan’s 2013 route map ↗</a> · <a href="https://en.wikipedia.org/wiki/Liverpool_and_Manchester_Railway">2014 services ↗</a>`
    : ""
}
${
  mode !== "wigan"
    ? `<h3>2015 · Making room underground</h3>
<p>South of Bolton the overhead wires needed room above the trains. Engineers enlarged <button data-point="14">Farnworth Tunnel</button> to carry two electrified tracks. Passenger trains returned on 14 December 2015, more than three years before the first electric services on the corridor.</p>
<a href="https://www.networkrailmediacentre.co.uk/news/greater-manchester-rail-passengers-a-step-closer-to-greener-faster-more-reliable-services-as-enlarged-farnworth-tunnel-reopens">Network Rail · Reopening Farnworth ↗</a>
<h3>2019 · Two different firsts</h3>
<p>On 11 February, electric passenger trains began running between Manchester and Preston via <button data-point="13">Bolton</button>. The Scottish services followed with the May timetable. Northern’s trains from Barrow and Windermere to the airport moved the other way, taking the route through Wigan.</p>
<a href="https://democracy.greatermanchester-ca.gov.uk/documents/s1754/08%20GMTC%2020190913%20Annual%20Rail%20Report.pdf#page=4">Greater Manchester Annual Rail Report §§2.5–6 ↗</a>`
    : ""
}
</article>`;
}
