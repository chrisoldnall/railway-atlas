async function directory() {
  const { records, collections } = await (await fetch("directory.json")).json();
  const form = document.querySelector("form"),
    [region, search, route, status, photos] = form.elements;
  const params = new URLSearchParams(location.search);
  for (const [key, c] of Object.entries(collections))
    region.add(new Option(c.name, key));
  function options() {
    route.replaceChildren(new Option("All routes", ""));
    for (const [key, c] of Object.entries(collections)) {
      if (region.value && key !== region.value) continue;
      const group = document.createElement("optgroup");
      group.label = c.name;
      for (const [id, name] of Object.entries(c.routes))
        group.append(new Option(name, key + "/" + id));
      route.append(group);
    }
  }
  function restore(input, key) {
    const v = params.get(key);
    if (v && (!input.options || [...input.options].some((o) => o.value === v)))
      input.value = v;
  }
  restore(region, "region");
  options();
  restore(search, "q");
  restore(route, "route");
  restore(status, "status");
  restore(photos, "photos");
  const corridor = "anglo-scottish",
    root = "regions/" + corridor + "/";
  if (collections[corridor])
    for (const [id, name, , , , , via, period] of lancashire) {
      let record = records.find(
        (r) =>
          r.region === corridor &&
          r.name ===
            (id === "Bolton"
              ? "Bolton"
              : id === "Wigan"
                ? "Wigan North Western"
                : name),
      );
      if (!record) {
        record = {
          name,
          state: "closed",
          region: corridor,
          routes: [via],
          period,
          years: [],
          link: root + "preston.html#" + id,
        };
        records.push(record);
      }
      record.os = true;
      record.image = root + "media/" + id + ".webp";
    }
  const normal = (s) => s.toLowerCase().replace(/&|\band\b|[^a-z0-9]/g, "");
  for (const r of records.sort((a, b) => a.name.localeCompare(b.name))) {
    const a = document.createElement("a");
    a.href = r.link;
    a.dataset.state = r.state;
    const label = r.state === "open" ? "Open" : "Closed";
    const detail =
      r.os && r.period
        ? r.period + " · OS map"
        : r.years.length
          ? r.years.join(" → ")
          : r.time
            ? "08:12 service · " + r.time
            : "Locate on route";
    a.innerHTML =
      (r.image
        ? '<img loading="lazy" alt="" src="' + r.image + '">'
        : '<span class="service">' +
          (r.time || collections[r.region].routes[r.routes[0]]) +
          "</span>") +
      '<span class="summary"><small></small><span></span><small></small></span>';
    const block = a.lastChild;
    block.firstChild.textContent = label + " · " + collections[r.region].name;
    block.children[1].textContent = r.name;
    block.lastChild.textContent = detail;
    document.querySelector(".cards").append(a);
    r.card = a;
  }
  function update() {
    const c = collections[region.value],
      back = document.getElementById("back");
    document.getElementById("scope").textContent = c
      ? c.name
      : "All collections";
    document.getElementById("shortcuts").innerHTML =
      region.value === "liverpool"
        ? '<a href="regions/liverpool/1911.html">1911 timetable</a> · <a href="regions/liverpool/stations/blundellsands-crosby.html#timeline">Crosby timeline</a>'
        : region.value === corridor
          ? '<a href="./?region=anglo-scottish&view=2014">2014 via Wigan</a> · <a href="regions/anglo-scottish/preston.html">Route history</a>'
          : "";
    back.href = c ? "./?region=" + region.value : "./";
    back.textContent = c ? "View map →" : "Collections";
    let count = 0;
    for (const r of records) {
      const f = photos.value;
      const visible =
        (!region.value || r.region === region.value) &&
        normal(r.name).includes(normal(search.value)) &&
        (!route.value ||
          r.routes.some((id) => r.region + "/" + id === route.value)) &&
        (!status.value ||
          status.value === r.state ||
          (status.value === "closed" && r.state !== "open")) &&
        (!f ||
          f === String(r.years.length) ||
          (f === "archive" && r.years.length === 2 && r.years[0] < 1990) ||
          (f === "os" && r.os));
      r.card.hidden = !visible;
      if (visible) count++;
    }
    document.querySelector("output").textContent = count
      ? count + (count === 1 ? " station" : " stations")
      : "No matches. Try another name or clear the filters.";
    const url = new URL(location.href);
    url.search = "";
    for (const [k, v] of Object.entries({
      region: region.value,
      q: search.value,
      route: route.value,
      status: status.value,
      photos: photos.value,
    }))
      if (v) url.searchParams.set(k, v);
    history.replaceState(null, "", url);
  }
  form.oninput = (e) => {
    if (e.target === region) options();
    update();
  };
  form.onreset = () =>
    setTimeout(() => {
      options();
      update();
    });
  window.onpageshow = update;
  update();
}
directory().catch((e) => {
  console.error(e);
  document.querySelector("output").textContent =
    "Station list unavailable. Please reload.";
});
