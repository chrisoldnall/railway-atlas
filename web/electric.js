async function electric() {
  const [data, regions] = await Promise.all([
    read("electric.json"),
    read("../../regions.json"),
  ]);
  const spec = regions.find((r) => r.id === "liverpool").basemap;
  const map = L.map("map", {
    zoomControl: false,
    zoomSnap: 0.25,
    minZoom: 9,
    maxZoom: 17,
  });
  map.attributionControl.setPrefix(false);
  const path = data.path.map(([x, y]) => L.latLng(y, x));
  const distances = [0];
  for (let j = 1; j < path.length; j++)
    distances.push(distances[j - 1] + path[j - 1].distanceTo(path[j]));
  const ends = {
    L: 0,
    H: distances[data.stops.find((s) => s.id === "hall-road").index],
    S: distances.at(-1),
  };
  const names = { L: "Exchange", S: "Southport", H: "Hall Road" };
  const kinds = { local: "Stopping", fast: "Express", short: "Local" };
  const fit = () => {
    const box = el("map").getBoundingClientRect(),
      panel = document.querySelector("section").getBoundingClientRect();
    const left = panel.top < box.bottom - 1 ? panel.right + 10 : 15;
    map.invalidateSize();
    map.fitBounds(L.latLngBounds(path), {
      paddingTopLeft: [left + 23, 35],
      paddingBottomRight: [Math.min(115, box.width * 0.26), 42],
      animate: false,
    });
  };
  fit();
  el("plus").onclick = () => map.zoomIn();
  el("minus").onclick = () => map.zoomOut();
  el("fit").onclick = fit;
  new ResizeObserver(fit).observe(el("map"));
  L.polyline(path, { color: "white", weight: 8, interactive: false }).addTo(
    map,
  );
  L.polyline(path, { color: "#336665", weight: 4, interactive: false }).addTo(
    map,
  );
  const labels = L.layerGroup().addTo(map);
  for (const s of data.stops) {
    const a = text("a", s.name + " · Station history →");
    a.href = "stations/" + s.id + ".html";
    L.circleMarker(path[s.index], {
      radius: 4,
      color: "#15383b",
      fillColor: "white",
      fillOpacity: 1,
      weight: 2,
    })
      .bindPopup(a)
      .addTo(map);
  }
  function relabel() {
    labels.clearLayers();
    const boxes = ["section", "#tools"].map((sel) =>
      document.querySelector(sel).getBoundingClientRect(),
    );
    const rect = el("map").getBoundingClientRect();
    const important = [0, 14, 8, 7, 10, 1];
    for (const i of [...new Set([...important, ...data.stops.keys()])]) {
      const s = data.stops[i],
        ll = path[s.index],
        pt = map.latLngToContainerPoint(ll);
      const x = pt.x + rect.left,
        y = pt.y + rect.top;
      for (const side of ["right", "left"]) {
        const width = s.name.length * (rect.width < 840 ? 6.4 : 7.5) + 8;
        const left = side === "right" ? x + 19 : x - width - 19,
          right = left + width;
        if (
          left < rect.left ||
          right > rect.right ||
          y < rect.top + 9 ||
          y > rect.bottom - 15 ||
          boxes.some(
            (b) =>
              left < b.right &&
              right > b.left &&
              y - 11 < b.bottom &&
              y + 11 > b.top,
          )
        )
          continue;
        boxes.push({ left, right, top: y - 10, bottom: y + 10 });
        L.tooltip({
          permanent: true,
          className: "place",
          direction: side,
          offset: [side === "right" ? 10 : -10, 0],
          opacity: 1,
        })
          .setLatLng(ll)
          .setContent(text("span", s.name))
          .addTo(labels);
        break;
      }
    }
  }
  map.on("moveend resize", relabel);
  relabel();
  basemap("assets/", spec)
    .then((b) => b.layer.addTo(map))
    .catch(() =>
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "© OpenStreetMap contributors",
      }).addTo(map),
    );
  const active = new Map(),
    slider = el("slider"),
    play = el("play");
  let time = Number(slider.value),
    running = false,
    chosen = null,
    last = 0,
    shown = "";
  const clock = (t) =>
    [Math.floor(t / 60) % 24, Math.floor(t) % 60]
      .map((n) => String(n).padStart(2, "0"))
      .join(":");
  function position(run) {
    let a = ends[run.origin],
      b = ends[run.end],
      from = run.start,
      to = run.finish;
    if (run.hall) {
      if (time < run.hall) {
        b = ends.H;
        to = run.hall;
      } else {
        a = ends.H;
        from = run.hall;
      }
    }
    const d = a + ((b - a) * (time - from)) / (to - from);
    let j = 1;
    while (j < path.length - 1 && distances[j] < d) j++;
    const f = (d - distances[j - 1]) / (distances[j] - distances[j - 1]);
    const p = path[j - 1],
      q = path[j];
    return [p.lat + f * (q.lat - p.lat), p.lng + f * (q.lng - p.lng)];
  }
  function select(run) {
    chosen = run;
    active.forEach((m, r) => {
      m.getElement()?.classList.toggle("selected", r === chosen);
      m.setZIndexOffset(r === chosen ? 2000 : 0);
    });
    shown = "";
    draw();
  }
  function draw() {
    slider.value = time;
    const display = clock(time);
    if (el("clock").textContent !== display) el("clock").textContent = display;
    slider.setAttribute("aria-valuetext", display);
    for (const r of data.runs) {
      let marker = active.get(r);
      if (time < r.start || time >= r.finish) {
        if (marker) {
          marker.remove();
          active.delete(r);
          if (chosen === r) chosen = null;
        }
        continue;
      }
      if (!marker) {
        const north = ends[r.origin] < ends[r.end];
        const label =
          kinds[r.kind] +
          " · " +
          clock(r.start) +
          " " +
          names[r.origin] +
          " → " +
          names[r.end];
        marker = L.marker(position(r), {
          title: label,
          icon: L.divIcon({
            className: "train " + r.kind,
            iconSize: [32, 32],
            iconAnchor: [north ? 26 : 6, 16],
            html:
              '<span style="transform:rotate(' +
              (north ? 0 : 180) +
              'deg)"></span>',
          }),
        })
          .on("click", () => select(r))
          .addTo(map);
        active.set(r, marker);
      } else marker.setLatLng(position(r));
    }
    const next = data.runs.find((r) => r.start > time);
    const title = chosen
      ? kinds[chosen.kind] +
        " · " +
        names[chosen.origin] +
        " → " +
        names[chosen.end]
      : active.size + " trains moving";
    const detail = chosen
      ? "Approx. " + clock(chosen.start) + " → " + clock(chosen.finish)
      : next
        ? "Next · " +
          clock(next.start) +
          " " +
          names[next.origin] +
          " → " +
          names[next.end]
        : "End of service · restart at 05:00";
    if (shown !== title + detail) {
      shown = title + detail;
      const block = el("details");
      block.replaceChildren();
      if (chosen) {
        const close = text("button", "Clear");
        close.onclick = () => select(null);
        block.append(close);
      }
      block.append(text("b", title), text("span", detail));
    }
  }
  function toggle(state) {
    running = state;
    play.textContent = running ? "Pause" : "Play";
    last = performance.now();
  }
  function tick(now) {
    if (running && !document.hidden) {
      time +=
        (Math.min(200, Math.max(0, now - last)) * Number(el("speed").value)) /
        60000;
      if (time >= 1450) {
        time = 1450;
        toggle(false);
      }
      draw();
    }
    last = now;
    requestAnimationFrame(tick);
  }
  play.disabled = false;
  play.onclick = () => {
    if (time >= 1450) time = 300;
    toggle(!running);
  };
  slider.oninput = () => {
    time = Number(slider.value);
    toggle(false);
    select(null);
  };
  document.querySelectorAll("[data-at]").forEach(
    (b) =>
      (b.onclick = () => {
        time = Number(b.dataset.at);
        select(null);
      }),
  );
  const dialog = document.querySelector("dialog");
  el("about").onclick = el("how").onclick = () => {
    toggle(false);
    dialog.showModal();
  };
  el("close").onclick = () => dialog.close();
  draw();
  toggle(!matchMedia("(prefers-reduced-motion: reduce)").matches);
  requestAnimationFrame(tick);
}
electric().catch((e) => {
  console.error(e);
  el("details").textContent = "Timetable unavailable. Reload to try again.";
});
