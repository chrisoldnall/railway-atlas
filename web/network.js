// The overview renders the same layers as the individual maps.
const shelves = {
  lines: ["Lines", "Follow the physical railway from terminus to terminus."],
  regions: ["Regions", "Explore local networks, closed stations and former alignments."],
  routes: ["Routes", "Follow a passenger service across the lines it uses."],
};
function atlasNav(page) {
  const pages = {network:["Network"], ...shelves, stations:["Stations"], companies:["Companies"], trains:["Trains"]};
  return `<nav aria-label="Atlas"><a class="atlasLogo" href="./"><b>Railway Atlas</b></a>
    <div class="pageLinks">${Object.entries(pages).map(([id,[title]]) =>
      `<a href="${id === "network" ? "./" : id+".html"}" ${id === page ? 'aria-current="page"' : ""}>${title}</a>`).join("")}</div></nav>`;
}

async function network(collections) {
  const home = el("home");
  home.className = "network";
  home.innerHTML = atlasNav("network") + `
    <div id="networkMap" aria-label="Railway network"></div>
    <button id="toggleLayers" aria-controls="networkPanel" aria-expanded="false">Map layers</button>
    <div id="networkPanel"><div class="netHeading"><h1>Rail network</h1><button id="netFit">Fit all</button></div>
    <p id="netCount" aria-live="polite">Loading stations…</p>
    <div id="groups"></div>
    <label class="netOption"><input type="checkbox" id="showStations" checked> Station markers</label>
    <label class="netOption"><input type="checkbox" id="showPast" checked> Historic alignments</label>
    </div>`;
  const map = L.map("networkMap", {zoomSnap:.1, minZoom:5, maxZoom:18,
    zoomControl:false, preferCanvas:true, attributionControl:false});
  L.control.zoom({position:"topright"}).addTo(map);
  L.control.attribution({prefix:false}).addAttribution(
    '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · <a href="https://openfreemap.org/">OpenFreeMap</a> · <a href="stations.html">Station credits</a>'
  ).addTo(map);
  const narrow = matchMedia("(max-width: 790px)");
  const all = L.latLngBounds(), sites = new Map();
  const layers = await Promise.all(collections.map(async r => {
    const base = "regions/"+r.id+"/";
    const [rail, stations] = await Promise.all(["routes","stations"].map(name=>read(base+name+".geojson")));
    const colour = r.colour || (r.category==="routes" ? "#dd691e" : "#793e99");
    const item = {r, colour, on:true, tracks:[], bounds:L.latLngBounds()};
    for (const f of rail.features) {
      const points = coords(f), old = f.properties.period==="historic";
      item.bounds.extend(L.latLngBounds(points));
      const line = L.polyline(points, {color:colour, opacity:old ? 0.8 : 1,
        weight:r.category==="routes"?3:5, dashArray:old?"5 7":r.category==="routes"?"10 5":null});
      line.bindTooltip(r.name+" · "+f.properties.name);
      line.on("click", () => {location.href="./?region="+r.id;});
      item.tracks.push({line,old});
    }
    all.extend(item.bounds);
    for (const f of stations.features) {
      const p=f.properties;
      if (p.kind==="landmark") continue;
      if (!sites.has(p.id)) sites.set(p.id,{p, ll:L.GeoJSON.coordsToLatLng(f.geometry.coordinates),maps:[]});
      sites.get(p.id).maps.push(item);
    }
    return item;
  }));
  function fit(bounds) {
    map.fitBounds(bounds,{animate:false,paddingTopLeft:[narrow.matches?32:350,60],paddingBottomRight:[60,48]});
  }
  fit(all);
  sea(map,"regions/east-coast/").catch(console.warn);
  const streets=L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:18,zIndex:3,className:"muted"});
  function background() {
    if(map.getZoom()>=8) streets.addTo(map);
    else streets.remove();
  }
  background();
  map.on("zoomend",background);
  new ResizeObserver(()=>map.invalidateSize()).observe(el("networkMap"));
  const panel=el("networkPanel");
  function expand(open) {
    panel.classList.toggle("opened",open);
    el("toggleLayers").setAttribute("aria-expanded",open);
    el("toggleLayers").textContent=open?"Close layers":"Map layers";
  }
  el("toggleLayers").onclick=()=>expand(!panel.classList.contains("opened"));
  el("netFit").onclick=()=>{expand(false);map.closePopup();fit(all);};
  map.on("click",()=>expand(false));
  const priority = ["fort-william","mallaig","glenfinnan","glasgow-central","edinburgh-waverley","newcastle","carlisle","preston","york",
    "liverpool-central","manchester-airport","crewe","london-euston","peterborough","rugby","doncaster","lancaster","southport"];
  const stationLayer=L.layerGroup().addTo(map);
  const labels=L.layerGroup().addTo(map);
  const ordered=[...sites.values()].sort((a,b)=>rank(a)-rank(b));
  function rank(s) {const i=priority.indexOf(s.p.id);return i<0?999:i;}
  function drawStations() {
    labels.clearLayers();
    stationLayer.clearLayers();
    const taken=[], size=map.getSize(), zoom=map.getZoom();
    let count=0;
    for (const site of ordered) {
      const {ll,p,maps}=site;
      if(!maps.some(m=>m.on && (m.r.type!=="historic" || el("showPast").checked)) || (!el("showPast").checked && p.status!=="open")) continue;
      count++;
      if(!el("showStations").checked) continue;
      const prominent=rank(site)<999, radius=zoom>=10?6:prominent?4:2.5;
      const pin=L.circleMarker(ll,{radius,weight:radius>=4?2:1,color:"#fff",
        fillColor:p.status==="open"?"#143b40":"#9a4b20",fillOpacity:1}).addTo(stationLayer);
      pin.bindTooltip(p.name);
      pin.bindPopup(()=>{
        const box=text("div","");box.className="netPopup";
        box.append(text("strong",p.name),text("small",p.status==="open"?(p.crs||"Open"):"Closed"));
        const owner=maps.find(m=>m.r.hasProfiles);
        if(owner){
          const history=text("a","Station history →");
          history.href="regions/"+(p.profileCollection||owner.r.id)+"/stations/"+p.id+".html";
          box.append(history);
        }
        for(const {r} of maps){
          if(r.type==="historic" || r.id==="lochaber"){
            const story=text("a","Station story · "+r.name);
            story.href="regions/"+r.id+"/stations/"+p.id+".html";
            box.append(story);
          }
          const link=text("a",r.name+" ↗");
          link.href="./?region="+r.id+"&station="+p.id;
          box.append(link);
        }
        return box;
      },{autoPanPaddingTopLeft:[narrow.matches?15:335,55]});
      if(!prominent && zoom<8)continue;
      const {x,y}=map.latLngToContainerPoint(ll);
      const name=zoom<8 ? p.name.replace(" Waverley","").replace(" Central","").replace(" Euston","").replace(" Airport","") : p.name;
      const w=name.length*7.6+18;
      const above = zoom<8 && ["edinburgh-waverley","glasgow-central"].includes(p.id);
      const dy = above ? -18 : 0;
      const leftFirst = ["glasgow-central","liverpool-central","preston","lancaster","crewe"].includes(p.id);
      for(const side of leftFirst?[-1,1]:[1,-1]) {
        const left=above?x-w/2:x+(side>0?7:-w-7);
        if(left<(narrow.matches?4:328)||left+w>size.x-3||y<18||y>size.y-27||
          taken.some(([a,b,c])=>Math.abs(y+dy-b)<23 && left<c && left+w>a))continue;
        taken.push([left,y+dy,left+w]);
        L.tooltip({permanent:true,direction:above?"top":side>0?"right":"left",offset:[0,above?-6:0],className:"mapname",opacity:1})
          .setLatLng(ll).setContent(text("span",name)).addTo(labels);
        break;
      }
    }
    el("netCount").textContent=count+" stations · "+layers.filter(m=>m.on).length+" maps selected";
  }
  function draw() {
    map.closePopup();
    for(const item of layers)for(const {line} of item.tracks)line.remove();
    for(const item of layers) if(item.on)for(const {line,old} of item.tracks)
      if(!old||el("showPast").checked)line.addTo(map);
    drawStations();
  }
  for(const [category,[title]] of Object.entries(shelves)){
    const heading=text("a",title+" →");heading.href=category+".html";heading.className="netCategory";
    el("groups").append(heading);
    for(const item of layers.filter(m=>m.r.category===category)){
      const row=text("div","");row.className="netRow";
      const toggle=document.createElement("input");toggle.type="checkbox";toggle.checked=true;
      toggle.setAttribute("aria-label","Show "+item.r.name);
      toggle.style.accentColor=item.colour;
      toggle.onchange=()=>{item.on=toggle.checked;draw();};
      const link=text("a",item.r.name);link.href="./?region="+item.r.id;
      const zoom=text("button","⤢");zoom.title="Zoom to "+item.r.name;zoom.setAttribute("aria-label",zoom.title);
      zoom.onclick=()=>{toggle.checked=item.on=true;expand(false);draw();fit(item.bounds);};
      row.append(toggle,link,zoom);el("groups").append(row);
    }
  }
  el("showStations").onchange=el("showPast").onchange=draw;
  map.on("moveend resize",()=>{if(!map.getContainer().querySelector(".leaflet-popup")) drawStations();});
  draw();
}

async function guideDirectory(page, collections) {
  const entries = (await read("guides.json")).filter(row => row.kind === page);
  const home = el("home");
  home.innerHTML = atlasNav(page) + `
    <h1>${page === "companies" ? "Companies" : "Trains"}</h1>
    <p class="shelfLead">${page === "companies" ? "Meet the railway builders, joint committees and operators." : "Explore the trains that worked each railway, from steam to battery power."}</p>
    <div class="guideControls">
      <div id="guideTypes" role="group" aria-label="Filter by map type"></div>
      <select id="guideMap" aria-label="Choose a line, region or route"></select>
      <input id="guideSearch" type="search" aria-label="Search ${page}" placeholder="${page === "companies" ? "Search companies" : "Train name or class"}">
    </div>
    <div class="guideStatus"><output id="matches"></output><button id="clearGuide">Clear filters</button></div>
    <div id="guideCards"></div>`;
  const url = new URL(location.href);
  const query = url.searchParams;
  const menu = el("guideMap"), search = el("guideSearch");
  const current = collections.find(c => c.id === query.get("collection"));
  let category = current?.category || (Object.hasOwn(shelves,query.get("type")) ? query.get("type") : "");
  search.value = query.get("q") || "";
  const categories = [["", "All"], ...Object.entries(shelves).map(([id,[title]])=>[id,title])];
  for (const [id,title] of categories) {
    const button = text("button",title);
    button.dataset.type = id;
    button.onclick = () => {category = id; options(); render();};
    el("guideTypes").append(button);
  }
  function options() {
    menu.replaceChildren(new Option(category ? "All "+category : "All maps",""));
    for (const [id,title] of categories.slice(1)) {
      if (category && id !== category) continue;
      const group = document.createElement("optgroup");
      group.label = title;
      for (const c of collections.filter(c=>c.category === id)) group.append(new Option(c.name,c.id));
      menu.append(group);
    }
  }
  function render() {
    const id = menu.value;
    const type = collections.find(c=>c.id === id)?.category || category;
    for (const button of el("guideTypes").children)
      button.setAttribute("aria-pressed",button.dataset.type === type);
    const matches = collections.filter(c=>id ? c.id === id : !type || c.category === type);
    const words = search.value.trim().toLowerCase().split(/\s+/);
    const cards = el("guideCards");
    cards.replaceChildren();
    for (const row of entries) {
      if (!matches.some(c=>row.maps.includes(c.id))) continue;
      const haystack = (/^(class )?\d{3}$/.test(words.join(" ")) && page === "trains"
        ? row.title : [row.title,row.copy,row.date,row.keywords].join(" ")).toLowerCase();
      if (!words.every(w=>haystack.includes(w))) continue;
      const card = document.createElement("article");
      const link = text("a",row.title);
      link.href = row.href;
      if (row.illustration) card.innerHTML = row.illustration;
      const body = text("div","");
      const title = text("h2","");
      title.append(link);
      const maps = text("div","");
      maps.className = "guideTags";
      for (const map of collections.filter(c=>row.maps.includes(c.id))) {
        const tag = text("a",map.name);
        tag.href = "./?region="+map.id;
        tag.title = "Open map";
        maps.append(tag);
      }
      const more = text("a","Explore history and map →");
      more.href = row.href;
      body.append(text("small",row.date),title,text("p",row.copy),more,maps);
      card.append(body);
      cards.append(card);
    }
    const count = cards.childElementCount;
    el("matches").textContent = count ? count + (count===1?" entry":" entries") : "No matches. Try another filter.";
    for (const [key,value] of Object.entries({collection:id,type:id?"":type,q:search.value.trim()}))
      value ? query.set(key,value) : query.delete(key);
    history.replaceState(null,"",url);
    const other = page === "companies" ? "trains" : "companies";
    const target = new URL(other+".html",location.href);
    if (id) target.searchParams.set("collection",id);
    else if (type) target.searchParams.set("type",type);
    home.querySelector('.pageLinks a[href*="'+other+'.html"]').href = target;
    home.querySelector('.pageLinks a[href*="stations.html"]').href = "stations.html" + (id ? "?region="+id : "");
  }
  options();
  if (current) menu.value = current.id;
  menu.onchange = () => {
    const id = menu.value;
    if (id) {category = collections.find(c=>c.id === id).category; options(); menu.value = id;}
    render();
  };
  search.oninput = render;
  el("clearGuide").onclick = () => {category = ""; search.value = ""; options(); render();};
  render();
}
