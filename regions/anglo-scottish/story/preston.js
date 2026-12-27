const profiles = {
  "Bolton": "bolton",
  "Wigan": "wigan-north-western",
  "Coppull": "coppull",
  "Standish": "standish",
  "Golborne": "golborne-south",
  "Lostock": "lostock-lane",
  "Agecroft": "agecroft-bridge",
  "Pendleton": "pendleton-bridge"
};
const byId = (id) => document.getElementById(id);
const choose = byId("site"),
  picture = byId("sheet"),
  ink = byId("ink");
const geo = fetch("routes.geojson").then((r) => r.json());
for (const [id, name, , , , , via, dates] of lancashire)
  choose.add(new Option(name + " · " + dates, id));
function show() {
  const item =
    lancashire.find((s) => s[0] === location.hash.slice(1)) || lancashire[0];
  const [id, name, y, x, left, top, via, dates, note, wiki] = item;
  choose.value = id;
  picture.src = "media/" + id + ".webp";
  byId("enlarge").href = picture.src;
  picture.alt = "OS six-inch map around " + name;
  byId("place").textContent = name;
  byId("era").textContent =
    "Via " + (via === "wigan" ? "Wigan" : "Bolton") + " · " + dates;
  byId("detail").textContent = note;
  byId("record").href = "stations/" + profiles[id] + ".html";
  byId("extra").hidden = id !== "Golborne";
  byId("full").href =
    "https://maps.nls.uk/geo/explore/#zoom=16.0&lat=" +
    y +
    "&lon=" +
    x +
    "&layers=6&b=1";
  const project = ([lon, lat]) => [
    (((lon + 180) / 360) * 65536 - left) * 256,
    ((1 - Math.asinh(Math.tan((lat * Math.PI) / 180)) / Math.PI) * 32768 -
      top) *
      256,
  ];
  const [cx, cy] = project([x, y]);
  ink.innerHTML = "";
  geo
    .then((data) => {
      if (choose.value !== id) return;
      const points = data.features
        .find((f) => f.properties.id === via)
        .geometry.coordinates.map(project);
      ink.innerHTML =
        '<polyline fill="none" stroke="' +
        (via === "wigan" ? "#bb4512" : "#006757") +
        '" stroke-width="5" points="' +
        points.join(" ") +
        '"/><circle cx="' +
        cx +
        '" cy="' +
        cy +
        '" r="9" fill="#59396e" stroke="white" stroke-width="3"/>';
    })
    .catch(() => (byId("toggle").disabled = true));
  if (location.hash === "#" + id) byId("maps").scrollIntoView();
}
choose.onchange = () => (location.hash = choose.value);
window.addEventListener("hashchange", show);
byId("toggle").onchange = (e) =>
  (ink.style.display = e.target.checked ? "block" : "none");
show();
