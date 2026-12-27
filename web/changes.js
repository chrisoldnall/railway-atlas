async function changes() {
  const box = el("sites"),
    points = JSON.parse(box.dataset.points);
  const steps = [...document.querySelectorAll(".dates button")];
  const map = L.map(box, {
    scrollWheelZoom: false,
    minZoom: 11,
    maxZoom: 18,
    zoomSnap: 0.25,
  });
  map.attributionControl.setPrefix(false);
  const fit = () =>
    map
      .invalidateSize()
      .fitBounds(points, { padding: [50, 45], maxZoom: 16.5, animate: false });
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
  const pins = points.map((point, i) =>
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
  );
  function select(step) {
    const site = +step.dataset.site;
    steps.forEach((b) => b.setAttribute("aria-pressed", String(b === step)));
    pins.forEach((pin, i) => {
      pin.getElement().classList.toggle("chosen", i + 1 === site);
      pin.setZIndexOffset(i + 1 === site ? 500 : 0);
    });
    el("era").textContent = [
      step.querySelector("small").textContent,
      step.querySelector("strong").textContent,
      site ? "Site " + site : "Location unknown",
    ].join(" · ");
    if (site) map.panInside(points[site - 1], { padding: [35, 35] });
  }
  steps.forEach((b) => (b.onclick = () => select(b)));
  select(steps.find((b) => +b.dataset.site));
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
changes().catch(() => {
  el("era").textContent = "Map unavailable. The dates below remain readable.";
});
