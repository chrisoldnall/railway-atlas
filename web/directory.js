async function directory() {
  const { records, collections } = await (
    await fetch("directory.json?v=25")
  ).json();
  const form = document.querySelector("form"),
    [search, route, status, photos] = form.elements;
  const params = new URLSearchParams(location.search);
  const scope = document.getElementById("maps");
  let region = Object.hasOwn(collections, params.get("region"))
    ? params.get("region")
    : "";
  for (const [id, title] of [
    ["", "All stations"],
    ...Object.entries(collections).map(([k, v]) => [k, v.name]),
  ]) {
    const button = document.createElement("button");
    button.dataset.region = id;
    button.textContent = title;
    const count = document.createElement("b");
    count.textContent = new Set(
      records.filter((r) => !id || r.region === id).map((r) => r.id || r.link),
    ).size;
    button.append(count);
    button.onclick = () => {
      region = id;
      form.reset();
    };
    scope.append(button);
  }
  function options() {
    route.replaceChildren(new Option("All routes", ""));
    for (const [key, c] of Object.entries(collections)) {
      if (region && key !== region) continue;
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

  options();
  restore(search, "q");
  restore(route, "route");
  restore(status, "status");
  restore(photos, "photos");
  const corridor = "anglo-scottish";
  const normal = (s) => s.toLowerCase().replace(/&|\band\b|[^a-z0-9]/g, "");
  for (const r of records.sort((a, b) => a.name.localeCompare(b.name))) {
    const a = document.createElement("a");
    a.href = r.link;
    a.dataset.state = r.state;
    const label = r.state === "open" ? "Open" : "Closed";
    const detail =
      r.story ? "Read station history" : r.os && r.period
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
          (r.crs || r.time || collections[r.region].routes[r.routes[0]]) +
          "</span>") +
      '<span class="summary"><small></small><span></span><small></small></span>';
    const block = a.lastChild;
    block.firstChild.textContent =
      label + (r.crs ? " · " + r.crs : "") + " · " + collections[r.region].name;
    block.children[1].textContent = r.name;
    block.lastChild.textContent = detail;
    document.querySelector(".cards").append(a);
    r.card = a;
  }
  function update() {
    for (const button of scope.children)
      button.setAttribute("aria-pressed", button.dataset.region === region);
    const c = collections[region],
      back = document.getElementById("back");
    document.getElementById("scope").textContent = c ? c.name : "Railway Atlas";
    document.getElementById("shortcuts").innerHTML =
      region === "liverpool"
        ? '<a href="regions/liverpool/1911.html">1911 timetable</a> · <a href="regions/liverpool/stations/blundellsands-crosby.html#timeline">Crosby timeline</a>'
        : region === "preston-manchester"
          ? '<a href="regions/anglo-scottish/preston.html">Regional history</a> · <a href="./?region=anglo-scottish">Through service</a>'
        : region === corridor
          ? '<a href="./?region=anglo-scottish&view=2014">2014 via Wigan</a> · <a href="regions/anglo-scottish/preston.html">Route history</a>'
          : "";
    for (const topic of ["companies","trains"])
      document.getElementById(topic+"Link").href = topic+".html" + (c ? "?collection="+region : "");
    back.href = c ? "./?region=" + region : "./";
    back.textContent = c ? "View map →" : "Network";
    const seen = new Set();
    for (const r of records) {
      const f = photos.value;
      const visible =
        (!region || r.region === region) &&
        (normal(r.name).includes(normal(search.value)) || normal(r.alias||"").includes(normal(search.value)) ||
          r.crs.toLowerCase() === search.value.trim().toLowerCase()) &&
        (!route.value ||
          r.routes.some((id) => r.region + "/" + id === route.value)) &&
        (!status.value ||
          status.value === r.state ||
          (status.value === "closed" && r.state !== "open")) &&
        (!f ||
          (f === "story" && r.story) || f === String(r.years.length) ||
          (f === "archive" && r.years.length === 2 && r.years[0] < 1990) ||
          (f === "os" && r.os));
      const key = r.id || r.link;
      r.card.hidden = !visible || seen.has(key);
      if (visible) seen.add(key);
    }
    const count = seen.size;
    document.querySelector("output").textContent = count
      ? count + (count === 1 ? " station" : " stations")
      : "No matches. Try another name or clear the filters.";
    const url = new URL(location.href);
    url.search = "";
    for (const [k, v] of Object.entries({
      region: region,
      q: search.value,
      route: route.value,
      status: status.value,
      photos: photos.value,
    }))
      if (v) url.searchParams.set(k, v);
    history.replaceState(null, "", url);
  }
  form.oninput = update;
  form.querySelector("button").onclick = () => {
    region = "";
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
