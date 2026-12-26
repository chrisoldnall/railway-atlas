async function get(url) {
  const response = await fetch(url);
  if (!response.ok) throw Error(url);
  return response;
}
async function read(url) {
  return (await get(url)).json();
}
async function packed(url) {
  return new Response(
    (await get(url)).body.pipeThrough(new DecompressionStream("gzip")),
  ).json();
}
(async () => {
  const r = document.getElementById("merseyex"),
    c = r.querySelector("canvas"),
    g = c.getContext("2d"),
    B = r.querySelectorAll("button"),
    [pos, hist] = r.querySelectorAll("input"),
    status = r.querySelector("[aria-live]"),
    old = new Image();
  const [...lines] = await read("network.json");
  const exchange = lines.pop();
  const [geo, names] = await packed("assets/region.bin");
  const paths = {};
  for (let [k, rows] of Object.entries(geo)) {
    let p = (paths[k] = new Path2D());
    for (let row of rows) {
      p.moveTo(row[0] / 4, row[1] / 4);
      for (let j = 2; j < row.length; j += 2)
        p.lineTo(row[j] / 4, row[j + 1] / 4);
    }
  }
  const station = (p) => p[2],
    shades = ["#008054", "#c36a00", "#9239cc", "#677183"],
    states = [
      "Open",
      "Closed · remains documented",
      "Closed · demolished",
      "Closed · remains unconfirmed",
    ];
  let hit = [],
    selected = null,
    down = null;
  const [era, branch, chooser] = r.querySelectorAll("select"),
    detail = r.querySelector("output"),
    orange = "#c55e00";
  const historic = lines[0],
    trunk = lines[1],
    northern = lines.slice(2);
  const oldBranches = northern.map((a) =>
    a.filter(
      (p) =>
        !["Headbolt Lane", "Maghull North"].includes(p[2]) &&
        (!a.some((q) => q[2] === "Kirkby") ||
          a.indexOf(p) <= a.findIndex((q) => q[2] === "Kirkby")),
    ),
  );
  const historicSet = [
    historic,
    ...oldBranches.map((a) => exchange.concat(a.slice(1))),
  ];
  const titles = [
    "Central High Level → Lord Street",
    "Exchange → Southport",
    "Exchange → Ormskirk",
    "Exchange → Kirkby",
  ];
  const has = (a, n) => a.some((p) => p[2] === n);
  let shown = [],
    all = [],
    city = true,
    onlyExchange = false,
    stage = 0;
  function group(p) {
    let a = has(historic, p[2]),
      b = historicSet.slice(1).some((v) => has(v, p[2]));
    return (
      (a ? "Central High Level" : b ? "Exchange" : "Northern Line") +
      ((a || b) && p[3] === 0 ? " + Northern Line" : "")
    );
  }
  function rebuild() {
    stage = era.selectedIndex;
    shown = [];
    if (stage < 2)
      historicSet.forEach((p, i) => {
        if (!onlyExchange || i)
          shown.push({ p, title: titles[i], col: i ? orange : blue });
      });
    if (stage !== 1 && !onlyExchange) {
      let south = trunk;
      if (stage >= 2 && stage <= 4) {
        south = trunk.filter(
          (v) => !["Brunswick", "Liverpool South Parkway"].includes(v[2]),
        );
        south = south.slice();
        south.splice(
          south.findIndex((p) => p[0] < 392.007),
          0,
          historic.find((p) => p[2] === "Garston"),
        );
        let start = ["Liverpool Central", "Garston", "Hunts Cross"][stage - 2];
        south = south.slice(south.findIndex((p) => p[2] === start));
      }
      let branches = stage >= 2 && stage <= 4 ? oldBranches : northern;
      branches.forEach((a) => {
        let p = south.concat(a.slice(1));
        shown.push({
          p,
          col: red,
          title: p[0][2] + " → " + p.filter(station).at(-1)[2],
        });
      });
    }
    branch.replaceChildren(...shown.map((v, i) => new Option(v.title, i)));
    branch.selectedIndex = stage === 0 && !onlyExchange ? 4 : 0;
    all = [
      ...new Map(
        shown
          .flatMap((v) => v.p)
          .filter(station)
          .map((v) => [v[2], v]),
      ).values(),
    ];
    chooser.replaceChildren(
      new Option("Choose a station", "-1"),
      ...all.map((p, i) => new Option(p[2], i)),
    );
    selected = null;
    focus = false;
    pos.value = 0;
    detail.innerText = "";
    setup();
  }
  function pick(p) {
    stop();
    selected = p;
    focus = false;
    if (!p) {
      detail.innerText = "";
      if (W) draw();
      return;
    }
    if (!has(route, p[2])) {
      branch.selectedIndex = shown.findIndex((v) => has(v.p, p[2]));
      setup();
    }
    pos.value = Math.round(
      (1000 * dist[route.findIndex((v) => v[2] === p[2])]) / total,
    );
    X = p[0];
    Y = p[1];
    S = Math.max(S, 17);
    chooser.value = all.findIndex((v) => v[2] === p[2]);
    detail.innerText =
      group(p) +
      " · " +
      states[p[3]] +
      " · " +
      (p[4] ||
        (p[3] === 0
          ? "Passenger station in use."
          : "Surviving station structures have not been verified."));
    const lon = ((1006 + p[0] / 256) / 2048) * 360 - 180,
      lat =
        (Math.atan(Math.sinh(Math.PI * (1 - (2 * (660 + p[1] / 256)) / 2048))) *
          180) /
        Math.PI;
    const a = document.createElement("a");
    a.href =
      "https://maps.apple.com/?ll=" +
      lat.toFixed(6) +
      "," +
      lon.toFixed(6) +
      "&q=" +
      encodeURIComponent(p[2] + " (approximate site)") +
      "&z=17";
    a.textContent = "View site in Apple Maps ↗";
    a.target = "_blank";
    a.rel = "noopener";
    detail.append(" ", a);
    draw();
  }
  chooser.onchange = () => pick(all[+chooser.value]);
  c.addEventListener("click", (e) => {
    if (!down || Math.hypot(e.offsetX - down[0], e.offsetY - down[1]) > 6)
      return;
    let a = hit.find(
      ([x, y, w, h]) =>
        Math.abs(e.offsetX - x) < w && Math.abs(e.offsetY - y) < h,
    );
    if (a) pick(a[4]);
  });
  let survey = [],
    minor = [],
    roads = [],
    streets = [];
  const raw = await packed("assets/roads.bin");
  const addroads = await packed("assets/north.bin");
  for (let v of addroads) raw.push(v);
  minor = [
    [0, new Path2D()],
    [1, new Path2D()],
  ];
  for (let [k, a] of raw) {
    let p = minor[k][1];
    p.moveTo(a[0] / 128, a[1] / 128);
    for (let i = 2; i < a.length; i += 2) p.lineTo(a[i] / 128, a[i + 1] / 128);
  }
  streets = await read("assets/labels.json");
  survey = (await read("assets/tiles.json")).map(([x, y, b]) => {
    let im = new Image();
    im.onload = () => {
      if (hist.value > 0) draw();
    };
    im.src = "assets/" + b;
    return [x, y, im];
  });

  let W,
    H,
    S,
    X,
    Y,
    mode = 0,
    route,
    dist,
    idx,
    total,
    playing = false,
    last,
    frame,
    focus = false;
  const clamp = (a, b, d) => Math.min(d, Math.max(a, b)),
    blue = "#0077ed",
    red = "#ea345d";
  function setup() {
    route = shown[branch.selectedIndex].p;
    dist = [0];
    idx = [];
    route.forEach(([x, y], i) => {
      if (i)
        dist.push(
          dist[i - 1] + Math.hypot(x - route[i - 1][0], y - route[i - 1][1]),
        );
      if (station(route[i])) idx.push(i);
    });
    total = dist.at(-1);
  }
  function fit() {
    if (city) {
      X = 258;
      Y = 833.2;
      S = Math.min((W - 72) / 32, (H - 80) / 38);
      draw();
      return;
    }
    let p = shown.flatMap((v) => v.p),
      xx = p.map((a) => a[0]),
      yy = p.map((a) => a[1]);
    X = (Math.min(...xx) + Math.max(...xx)) / 2;
    Y = (Math.min(...yy) + Math.max(...yy)) / 2;
    S = Math.min(
      (W - 76) / (Math.max(...xx) - Math.min(...xx)),
      (H - 100) / (Math.max(...yy) - Math.min(...yy)),
    );
    draw();
  }
  function point() {
    let d = (total * pos.value) / 1000,
      i = 1;
    while (i < route.length - 1 && dist[i] < d) i++;
    let f = (d - dist[i - 1]) / (dist[i] - dist[i - 1]);
    return route[i]
      .slice(0, 2)
      .map((v, j) => route[i - 1][j] * (1 - f) + v * f);
  }
  const [lanes, streetsLocal] = await read("assets/city.json");
  const block = new Path2D();
  for (let row of lanes)
    row.forEach(([x, y], i) => (i ? block.lineTo(x, y) : block.moveTo(x, y)));
  const citymap = new Image();
  citymap.onload = () => {
    if (W) draw();
  };
  citymap.src = "assets/city.webp";
  function draw() {
    let dark = matchMedia("(prefers-color-scheme:dark)").matches,
      D = Math.min(devicePixelRatio || 1, 2),
      ink = dark ? "#f8f9ff" : "#172438",
      paper = dark ? "#222a36" : "#fff";
    g.setTransform(D, 0, 0, D, 0, 0);
    g.fillStyle = dark ? "#303642" : "#f2f1ee";
    g.fillRect(0, 0, W, H);
    X = clamp(X, Math.min(768, W / 2 / S), Math.max(768, 1536 - W / 2 / S));
    Y = clamp(Y, Math.min(640, H / 2 / S), Math.max(640, 1280 - H / 2 / S));
    let ox = W / 2 - X * S,
      oy = H / 2 - Y * S,
      px = (x) => ox + x * S,
      py = (y) => oy + y * S;
    g.save();
    g.translate(ox, oy);
    g.scale(S, S);
    g.lineCap = g.lineJoin = "round";
    function paint(k, light, night, width) {
      if (!paths[k]) return;
      g.fillStyle = g.strokeStyle = dark ? night : light;
      if (width) {
        g.lineWidth = width / S;
        g.stroke(paths[k]);
      } else g.fill(paths[k]);
    }
    paint("farmland", "#e6efdf", "#283c36");
    paint("grass", "#cdeac2", "#2b513f");
    paint("wood", "#b9dfb4", "#255038");
    paint("landuse", "#e5e5e9", "#3b4050");
    paint("sand", "#f4e8c9", "#51493e");
    paint("water", "#a8d8fa", "#153e61");
    paint("waterway", "#a8d8fa", "#153e61", 2);
    for (let [i, k] of [
      "tertiary",
      "secondary",
      "primary",
      "trunk",
      "motorway",
    ].entries())
      paint(
        k,
        i > 2 ? "#ffe0a1" : "#ffffff",
        i > 2 ? "#856844" : "#505866",
        Math.min(6, (1 + i * 0.42) * Math.sqrt(S)),
      );
    if (S > 2.5)
      for (let [i, p] of minor) {
        g.lineWidth = (i ? 1.1 : 1.8) / S;
        g.strokeStyle = i ? "#949899" : dark ? "#495360" : "#ffffff";
        g.stroke(p);
      }
    if (S > 3) {
      g.lineWidth = 2.6 / S;
      g.strokeStyle = dark ? "#535b63" : "#fff";
      g.stroke(block);
    }
    paint("rail", "#bec1c7", "#6a737f", 0.85);
    if (hist.value > 0 && old.naturalWidth) {
      g.globalAlpha = hist.value / 100;
      g.drawImage(old, 0, 96, 1536, 1024);
      g.globalAlpha = 1;
    }
    if (hist.value > 0 && S > 1.2) {
      g.globalAlpha = hist.value / 100;
      for (let [x, y, im] of survey)
        if (
          px(x) < W &&
          py(y) < H &&
          px(x + 32) > 0 &&
          py(y + 32) > 0 &&
          im.naturalWidth
        )
          g.drawImage(im, x, y, 32.03, 32.03);
      g.globalAlpha = 1;
    }
    if (hist.value > 0 && citymap.naturalWidth && S > 2) {
      g.globalAlpha = hist.value / 100;
      g.drawImage(citymap, 240, 776, 40, 88);
      g.globalAlpha = 1;
    }
    function path(row, col, width, dash = false) {
      g.beginPath();
      row.forEach((p) => g.lineTo(p[0], p[1]));
      g.strokeStyle = col;
      g.lineWidth = (width * (S > 5 ? 0.57 : 1)) / S;
      g.setLineDash(dash ? [8 / S, 8 / S] : []);
      g.stroke();
      g.setLineDash([]);
    }
    for (let a of shown) {
      path(a.p, paper, 9);
      path(a.p, a.col, 6);
    }
    if (stage === 0 && !onlyExchange) {
      for (let a of historicSet.slice(1))
        path(a.slice(exchange.findIndex((p) => p[1] < 806.2)), orange, 6, true);
      path(
        historic.slice(
          4,
          historic.findIndex((v) => v[2] === "Hunts Cross") + 1,
        ),
        blue,
        6,
        true,
      );
    }
    g.restore();
    let boxes = [
        [0, H - 193, 59, H - 35],
        [0, H - 33, W, H],
      ],
      font = getComputedStyle(r).fontSize;
    g.textBaseline = "middle";
    g.lineJoin = "round";
    function label(t, x, y, key = false, site = null) {
      g.font =
        (key ? "600 " : "400 ") +
        font +
        " -apple-system,BlinkMacSystemFont,Arial,sans-serif";
      let w = g.measureText(t).width;
      for (let [l, b] of key
        ? [
            [x + 10, y],
            [x - w - 10, y],
            [x - w / 2, y - 20],
            [x - w / 2, y + 20],
            [x - w - 10, y - 20],
            [x - w - 10, y + 20],
            [x + 12, y - 20],
            [x + 12, y + 20],
            [x - w / 2, y - 29],
            [x - w / 2, y + 29],
          ]
        : [[x - w / 2, y]]) {
        l = clamp(l, 6, W - w - 6);
        if (key && Math.abs(b - y) < 10 && l < x + 8 && l + w > x - 8) continue;
        if (
          b < 12 ||
          b > H - 14 ||
          boxes.some(
            ([a, c, d, e]) =>
              l < d + 4 && l + w > a - 4 && b + 10 > c && b - 10 < e,
          )
        )
          continue;
        if (site) hit.push([l + w / 2, b, w / 2, 10, site]);
        boxes.push([l, b - 10, l + w, b + 10]);
        g.lineWidth = key ? 4 : 3;
        g.strokeStyle = paper;
        g.strokeText(t, l, b);
        g.fillStyle = key ? ink : dark ? "#c0c9d5" : "#65707b";
        g.fillText(t, l, b);
        return true;
      }
    }
    function dot(x, y, col, size) {
      g.beginPath();
      g.arc(x, y, size, 0, 7);
      g.fillStyle = col;
      g.fill();
      g.strokeStyle = paper;
      g.lineWidth = 2;
      g.stroke();
    }
    hit = [];
    let items = all.slice(),
      prior = [
        "Liverpool Exchange",
        "Moorfields",
        "Liverpool Central",
        "Liverpool Central High Level",
        "Southport",
        "Southport Lord Street",
        "Hunts Cross",
        "Ormskirk",
        "Headbolt Lane",
        "Kirkby",
        "Sandhills",
      ];
    function rank(p) {
      return p === selected
        ? -1
        : prior.includes(p[2])
          ? prior.indexOf(p[2])
          : 12;
    }
    items.sort((a, b) => rank(a) - rank(b));
    for (let p of items) {
      let x = px(p[0]),
        y = py(p[1]);
      boxes.push([x - 3, y - 4, x + 3, y + 4]);
    }
    for (let p of items) {
      let x = px(p[0]),
        y = py(p[1]);
      if (x < 0 || y < 0 || x > W || y > H) continue;
      let name = p[2];
      if (name === "Liverpool Central High Level") name = "Central High Level";
      if (name === "Liverpool Central" && S > 3) name = "Central Low Level";
      label(name, x, y, true, p);
      {
        hit.unshift([x, y, 12, 12, p]);
        if (p === selected) dot(x, y, ink, 11);
        dot(x, y, shades[p[3]], S > 1.2 ? 6 : 3.8);
      }
    }
    if (S > 4 && stage !== 1 && !onlyExchange) {
      if (py(840) > 20 && py(840) < H - 20 && px(258) > 0 && px(258) < W)
        label("Link tunnel", px(258), py(840), true);
    }
    if (S > 5 && hist.value < 45) {
      let used = new Set();
      for (let [x, y, t] of [...streetsLocal, ...streets]) {
        if (
          px(x) < 5 ||
          px(x) > W ||
          py(y) < 10 ||
          py(y) > H - 20 ||
          used.has(t)
        )
          continue;
        if (label(t, px(x), py(y))) used.add(t);
      }
    }
    if (hist.value < 60)
      for (let [i, x, y, t] of names) {
        if (
          px(x) < ox ||
          py(y) < oy ||
          (i > 0 && S < [0, 0.58, 1.65, 2.5][i]) ||
          px(x) < 15 ||
          px(x) > W - 15 ||
          py(y) < 10 ||
          py(y) > H - 15 ||
          ["Liverpool", "Manchester", "Southport"].includes(t)
        )
          continue;
        label(t, px(x), py(y));
      }
    if (focus) {
      let [x, y] = point();
      g.strokeStyle = shown[branch.selectedIndex].col;
      g.lineWidth = 3;
      g.beginPath();
      g.arc(px(x), py(y), 12, 0, 7);
      g.stroke();
    }
    let km =
      [0.2, 0.5, 1, 2, 5, 10, 20].filter((k) => k * 22 * S < 83).pop() || 0.1;
    g.fillStyle = ink;
    g.font = font + " Arial";
    g.fillRect(10, H - 10, km * 22 * S, 2);
    g.fillText(km < 1 ? km * 1000 + " m" : km + " km", 10, H - 21);
    let j = idx.findIndex((i) => dist[i] >= (total * pos.value) / 1000 - 0.65),
      to = idx[j],
      from = idx[Math.max(0, j - 1)];
    let msg = !focus
      ? onlyExchange
        ? "Exchange trains ran north via Sandhills. The Wigan route is shown as far as Kirkby."
        : [
            "The Link tunnel took trains past Exchange, through Moorfields to Central Low Level. Dashes show shared corridors.",
            "The two surface termini served separate routes. This view combines different years.",
            "By late 1977, northern trains reached Central Low Level via Moorfields.",
            "Electric trains continued south to Garston on the former Central High Level corridor.",
            "The Northern Line reached Hunts Cross, completing the connection.",
            "Today the line reaches Headbolt Lane beyond Kirkby.",
          ][stage]
      : Math.abs(dist[to] - (total * pos.value) / 1000) < 0.7
        ? station(route[to])
        : station(route[from]) + " → " + station(route[to]);
    if (focus && Math.abs(dist[to] - (total * pos.value) / 1000) < 0.7)
      msg += " · " + states[route[to][3]];
    if (status.textContent !== msg) status.textContent = msg;
  }
  function size() {
    W = c.clientWidth;
    H = Math.min(740, Math.max(540, W * 1.12));
    let d = Math.min(devicePixelRatio || 1, 2);
    c.width = W * d;
    c.height = H * d;
    c.style.height = H + "px";
    fit();
  }
  function stop() {
    playing = false;
    cancelAnimationFrame(frame);
    B[6].textContent = "Follow";
  }
  function select(i) {
    stop();
    city = i === 0;
    onlyExchange = i === 2;
    if (onlyExchange) era.selectedIndex = 1;
    else if (mode === 2) era.selectedIndex = 0;
    mode = i;
    rebuild();
    B.forEach((b, j) => {
      if (j < 3) b.setAttribute("aria-pressed", i === j);
    });
    size();
  }
  era.onchange = () => {
    stop();
    if (onlyExchange) {
      onlyExchange = false;
      mode = 1;
      B[1].setAttribute("aria-pressed", true);
      B[2].setAttribute("aria-pressed", false);
    }
    rebuild();
    if (city) fit();
    else draw();
  };
  function seek() {
    if (selected) {
      selected = null;
      chooser.value = -1;
      detail.innerText = "";
    }
    focus = true;
    S = Math.max(S, 2.1);
    [X, Y] = point();
    draw();
  }
  function zoom(k, x = W / 2, y = H / 2) {
    let z = clamp(S * k, Math.min(W / 1380, H / 990), 24);
    X += (x - W / 2) * (1 / S - 1 / z);
    Y += (y - H / 2) * (1 / S - 1 / z);
    S = z;
    draw();
  }
  for (let i = 0; i < 3; i++) B[i].onclick = () => select(i);
  B[3].onclick = () => zoom(1.6);
  B[4].onclick = () => zoom(1 / 1.6);
  B[5].onclick = () => {
    stop();
    fit();
  };
  B[6].onclick = () => {
    if (playing) return stop();
    if (+pos.value === 1000) pos.value = 0;
    playing = true;
    B[6].textContent = "Pause";
    let start = performance.now(),
      initial = +pos.value;
    function run(t) {
      if (!playing) return;
      pos.value = initial + (t - start) / 42;
      seek();
      if (+pos.value >= 1000) stop();
      else frame = requestAnimationFrame(run);
    }
    run(start);
  };
  for (let j of [7, 8])
    B[j].onclick = () => {
      stop();
      let values = idx.map((i) => Math.round((1000 * dist[i]) / total));
      pos.value =
        j === 7
          ? (values.reverse().find((v) => v < +pos.value) ?? 0)
          : (values.find((v) => v > +pos.value) ?? 1000);
      seek();
    };
  branch.onchange = () => {
    stop();
    selected = null;
    focus = false;
    detail.innerText = "";
    chooser.value = -1;
    setup();
    pos.value = 0;
    draw();
  };
  pos.oninput = () => {
    stop();
    seek();
  };
  hist.oninput = draw;
  let pointers = new Map();
  function gesture() {
    let [a, b] = pointers.values();
    if (!a) return null;
    if (!b) return [...a, 0];
    return [
      (a[0] + b[0]) / 2,
      (a[1] + b[1]) / 2,
      Math.hypot(a[0] - b[0], a[1] - b[1]),
    ];
  }
  c.onpointerdown = (e) => {
    stop();
    down = [e.offsetX, e.offsetY];
    c.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, [e.offsetX, e.offsetY]);
    last = gesture();
  };
  c.onpointermove = (e) => {
    if (!pointers.has(e.pointerId)) return;
    pointers.set(e.pointerId, [e.offsetX, e.offsetY]);
    let a = gesture();
    X = clamp(X - (a[0] - last[0]) / S, 0, 1536);
    Y = clamp(Y - (a[1] - last[1]) / S, 0, 1280);
    zoom(last[2] ? a[2] / last[2] : 1, a[0], a[1]);
    last = a;
  };
  c.onpointercancel = c.onpointerup = (e) => {
    pointers.delete(e.pointerId);
    last = gesture();
  };
  c.onwheel = (e) => {
    e.preventDefault();
    zoom(Math.exp(-e.deltaY * 0.002), e.offsetX, e.offsetY);
  };
  c.ondblclick = (e) => zoom(2, e.offsetX, e.offsetY);
  rebuild();
  size();
  new ResizeObserver(() => {
    if (c.clientWidth !== W) size();
  }).observe(c);
  old.onload = draw;
  old.src = "assets/region.webp";
})().catch((e) => {
  console.error(e);
  document.querySelector("[aria-live]").textContent =
    "Map could not load. Serve the built site over HTTP and reload.";
});
