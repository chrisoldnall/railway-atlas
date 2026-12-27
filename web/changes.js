async function changes() {
  const box = el("sites"),
    points = JSON.parse(box.dataset.points);
  const steps = [...document.querySelectorAll(".dates button")];
  const timeline = el("timeline");
  const corridor = box.dataset.region === "anglo-scottish";
  const pins = [];
  let map, current = 0;
  function select(step) {
    current = steps.indexOf(step);
    const site = +step.dataset.site;
    steps.forEach(b => b.setAttribute("aria-pressed", String(b === step)));
    pins.forEach((pin, i) => {
      pin.getElement()?.classList.toggle("chosen", i + 1 === site);
      pin.setZIndexOffset(i + 1 === site ? 500 : 0);
    });
    el("era").textContent = [
      step.querySelector("small").textContent,
      step.querySelector("strong").textContent,
      site ? "Site " + site : "Position uncertain",
    ].join(" · ");
    const detail = el("detail");
    detail.replaceChildren(...[...step.querySelectorAll(".event-note,.diagram")].map(n => n.cloneNode(true)));
    el("previous").disabled = current === 0;
    el("next").disabled = current === steps.length - 1;
    el("progress").textContent = (current + 1) + " of " + steps.length;
    if (site && map) map.panInside(points[site - 1], { padding: [35, 35] });
    const rail = step.parentElement;
    rail.scrollLeft = step.offsetLeft - (rail.clientWidth - step.offsetWidth) / 2;
    rail.scrollTop = step.offsetTop - (rail.clientHeight - step.offsetHeight) / 2;
  }
  steps.forEach((step,i) => {
    step.onclick = () => select(step);
    step.onkeydown = event => {
      const n = {ArrowUp:i-1,ArrowLeft:i-1,ArrowDown:i+1,ArrowRight:i+1,
                 Home:0,End:steps.length-1}[event.key];
      if (!steps[n]) return;
      event.preventDefault();
      steps[n].focus({preventScroll:true});
      select(steps[n]);
    };
  });
  el("previous").onclick = () => select(steps[current - 1]);
  el("next").onclick = () => select(steps[current + 1]);
  timeline.classList.add("ready");
  select(steps[0]);
  map = L.map(box, {
    scrollWheelZoom: false,
    minZoom: corridor ? 16 : 11,
    maxZoom: 18,
    zoomSnap: 0.25,
  });
  map.attributionControl.setPrefix(false);
  const fit = () =>
    map
      .invalidateSize()
      .fitBounds(points, { padding: [50, 45], maxZoom: corridor ? 17 : 16.5, animate: false });
  fit();
  new ResizeObserver(fit).observe(box);
  if (box.dataset.key === "blundellsands-crosby") {
    for (const [label, line] of [
      [
        "Mersey Road",
        [
          [53.484448, -3.040536],
          [53.485594, -3.037875],
          [53.486782, -3.035338],
        ],
      ],
      [
        "Blundellsands Rd",
        [
          [53.484624, -3.047279],
          [53.487251, -3.040456],
          [53.487637, -3.03957],
          [53.489035, -3.035987],
        ],
      ],
    ])
      L.polyline(line, { weight: 3, color: "#bc8144", interactive: false })
        .addTo(map)
        .bindTooltip(label, {
          permanent: true,
          direction: "right",
          offset: [25, 12],
          className: "street",
        });
  }
  const knownSites = steps.some(step => +step.dataset.site);
  if (knownSites) pins.push(...points.map((point, i) =>
    L.marker(point, {
      title: "Site " + (i + 1),
      icon: L.divIcon({
        className: "site-pin",
        html: String(i + 1),
        iconSize: [26, 26],
      }),
    })
      .addTo(map)
      .on("click", () => select(steps.find((b) => +b.dataset.site === i + 1))),
  ));
  select(steps[current]);
  if (corridor) {
    // The same four XYZ tiles as the survey comparison further down the page.
    const centre = map.project(JSON.parse(box.dataset.centre),16).divideBy(256).round().multiplyBy(256);
    const bounds = L.latLngBounds(map.unproject(centre.subtract([256,256]),16),
                                  map.unproject(centre.add([256,256]),16));
    const overlay = L.imageOverlay("../modern/" + box.dataset.key + ".svg", bounds,
      {attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> · OpenFreeMap'});
    overlay.on("error", unavailable).addTo(map);
    map.setMaxBounds(bounds);
    return;
  }
  const routes = await read("../routes.geojson");
  L.geoJSON(routes, {
    filter: f => f.properties.stops.includes(box.dataset.key),
    style: {color:"#154a53",weight:3,opacity:0.8,interactive:false}
  }).addTo(map);
  const regions = await read("../../../regions.json");
  const base = await basemap(
    "../assets/",
    regions.find((r) => r.id === "liverpool").basemap,
  );
  base.layer.addTo(map);
}
function unavailable() {
  el("sites").hidden = true;
  if (!el("map-fallback")) {
    const note = text("small", "Map unavailable. Select a date to explore the station records.");
    note.id = "map-fallback";
    el("sites").after(note);
  }
}
changes().catch(unavailable);
