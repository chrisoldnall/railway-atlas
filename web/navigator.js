(() => {
  const root = new URL(".", document.currentScript.src);
  const scope = location.pathname.match(/\/regions\/([^/]+)/)?.[1] ||
    new URLSearchParams(location.search).get("region");
  const host = document.createElement("atlas-finder");
  const ui = host.attachShadow({ mode: "open" });
  ui.innerHTML = `
    <link rel="stylesheet" href="${new URL("navigator.css", root)}">
    <button id="launch" aria-label="Search the atlas" aria-haspopup="dialog" aria-keyshortcuts="Control+k Meta+k" title="Search the atlas (Ctrl or ⌘ K)">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>
      <span>Search atlas</span>
    </button>
    <dialog aria-label="Search the atlas">
      <div class="bar"><input type="search" placeholder="Station, route, company or train" aria-label="Search all collections" autocomplete="off" autofocus><button id="close" aria-label="Close search">×</button></div>
      <div id="filters"></div>
      <div class="meta"><span role="status"></span><button id="random">Surprise me</button></div>
      <div id="results"></div>
    </dialog>`;
  const get = selector => ui.querySelector(selector);
  const dialog = get("dialog"), input = get("input"), results = get("#results");
  const status = get("[role=status]");
  // The corridor replaces the initial map header after fetching its geometry.
  function mount() {
    const bar = document.querySelector("#home nav, body > header");
    if (bar && !bar.contains(host)) {
      bar.firstElementChild.after(host);
      bar.style.columnGap = "min(2vw, 16px)";
      if (bar.querySelector(".brand")) host.style.marginLeft = "auto";
    } else if (!bar && !host.isConnected && document.querySelector("#merseyex")) {
      document.body.prepend(host);
      host.style.float = "right";
    }
  }
  mount();
  new MutationObserver(mount).observe(document.body, {childList:true});
  const home = document.querySelector("#home");
  if (home) new MutationObserver(mount).observe(home, {childList:true});

  let entries, names, filter = "All", choices = [];
  const normal = value => value.toLowerCase().replace(/&/g," and ")
    .replace(/['’]/g,"").replace(/[^a-z0-9]+/g," ").trim();
  function render() {
    if (!entries) return;
    const query = normal(input.value);
    const words = query.split(" ");
    choices = [];
    for (const item of entries) {
      const [title, kind, path, region, tags] = item;
      if (filter !== "All" && filter !== kind) continue;
      const label = normal(title), extra = normal(tags);
      const text = label + " " + normal(kind === "Station" ? "stations" : kind) +
        " " + extra + " " + normal(names[region] || "");
      if (!words.every(word => text.includes(word))) continue;
      let score = region && region === scope ? 2 : 0;
      if (query) {
        if (label === query || (kind === "Station" && extra.split(" ")[0] === query)) score += 50;
        else if (label.startsWith(query)) score += 25;
        else if (words.some(word => label.includes(word))) score += 10;
      }
      if (!path.includes("#")) score += 1;
      choices.push({item, score});
    }
    choices.sort((a,b) => b.score - a.score);
    status.textContent = choices.length + (choices.length === 1 ? " result" : " results");
    results.replaceChildren();
    results.scrollTop = 0;
    choices.forEach(({item:[title, kind, path, region, tags, image]}) => {
      const a = document.createElement("a");
      a.href = new URL(path,root);
      const badge = document.createElement("span");
      badge.className = "badge " + kind;
      const icons = {
        Map: "M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z M9 3v16 M15 5v16",
        History: "M12 3a9 9 0 1 0 .01 0 M12 7v5l4 2",
        Station: "M12 3a9 9 0 1 0 .01 0 M12 8a4 4 0 1 0 .01 0",
        Companies: "M2 9l10-6 10 6z M5 12v6 M12 12v6 M19 12v6 M2 21h20",
        Trains: "M3 8h17l-5-5 M21 16H4l5 5",
      };
      badge.innerHTML = `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="${icons[kind]}"/></svg>`;
      badge.ariaHidden = "true";
      if (image) {
        const img = new Image();
        img.alt = "";
        img.loading = "lazy";
        img.onerror = () => img.remove();
        img.src = new URL(image,root);
        badge.append(img);
      }
      const label = document.createElement("div");
      label.textContent = title;
      const note = document.createElement("small");
      note.textContent = [kind, names[region], kind === "Station" && tags.split(" ").find(s => /^[A-Z]{3}$/.test(s))].filter(Boolean).join(" · ");
      label.append(note);
      a.append(badge,label);
      a.onclick = () => dialog.close();
      results.append(a);
    });
    if (!choices.length) results.textContent = "No matches. Try a shorter name or select All.";
  }
  for (const kind of ["All","Map","Station","History","Companies","Trains"]) {
    const btn = document.createElement("button");
    btn.textContent = ({Map:"Maps",Station:"Stations"})[kind] || kind;
    btn.setAttribute("aria-pressed",kind === filter);
    btn.onclick = () => {
      filter = kind;
      for (const other of get("#filters").children)
        other.setAttribute("aria-pressed",other === btn);
      render();
    };
    get("#filters").append(btn);
  }
  async function open() {
    dialog.showModal();
    input.select();
    if (entries) return;
    status.textContent = "Loading…";
    try {
      const response = await fetch(new URL("navigator.json",root));
      if (!response.ok) throw Error();
      [names, entries] = await response.json();
      render();
    } catch {
      status.textContent = "Unable to load. Reopen to retry.";
    }
  }
  get("#launch").onclick = open;
  get("#close").onclick = () => dialog.close();
  get("#random").onclick = () => {
    if (!entries) return;
    const pool = entries.filter(row => row[1] === "Station" && row[3] && !location.pathname.endsWith(row[2]));
    if (pool.length) location.assign(new URL(pool[Math.floor(Math.random()*pool.length)][2],root));
  };
  input.oninput = render;
  dialog.onclick = e => {
    if (e.target === dialog && !dialog.matches(":hover")) dialog.close();
  };
  dialog.onkeydown = e => {
    e.stopPropagation();
    if (e.isComposing) return;
    if (e.key === "Escape") {
      e.preventDefault();
      dialog.close();
      return;
    }
    if (e.target === input && e.key === "Enter") results.firstElementChild?.click();
    if (e.target !== input && !results.contains(e.target)) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const next = e.key === "ArrowDown";
      const link = e.target === input ? (next ? results.firstElementChild : results.lastElementChild)
        : (next ? e.target.nextElementSibling : e.target.previousElementSibling);
      (link || input).focus();
    }
  };
  document.addEventListener("keydown", e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k" && !document.querySelector("dialog[open]")) {
      e.preventDefault();
      if (dialog.open) dialog.close();
      else open();
    }
  });
})();
