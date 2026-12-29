// Timetable times are civil minutes. Positions between endpoints are estimates.
function heritage(map, region, feature, markers, labels, locate) {
  const docks = region.id === "overhead";
  el("message").textContent="";
  document.documentElement.style.setProperty("--rail",region.colour);
  const table=region.replay;
  const path = coords(feature);
  const ids = feature.properties.stops;
  const stops = ids.map(id => markers.find(m => m.p.id === id));
  const panel = el("routes");
  panel.replaceChildren();
  panel.previousElementSibling.textContent = docks ? "Dock railway" : "March 1831 handbill";
  el("period").hidden = true;
  el("open").textContent = "Journey & stops";
  panel.innerHTML = `<div class="heritageControls">
    <select aria-label="Service" id="service">${docks ?
      '<option value="0">All station sites · no replay</option><option value="1893">1893 · original line</option><option value="1902">1902 · 22 min</option><option value="1910" selected>1910 · 28 min</option><option value="1956">1956 · final year</option>' :
      '<option>Weekday</option><option>Manchester market day</option><option>Sunday</option>'}</select>
    <p>${docks ? 'Choose 1902 or 1910 to simulate a train each way. The clock shows elapsed time.' : 'Printed departures in both directions. Gold for first class, blue for second. Allow about two hours each way.'}</p>
    <div id="departures"></div>
    ${docks?'':'<a href="regions/liverpool-manchester/history.html#fares">Look up an 1831 fare →</a>'}
    <a href="regions/${region.id}/history.html">Illustrated history &amp; station stories →</a>
    <p>Estimated positions follow distance along the route. The replay omits station dwell times.</p>
    <a class="ridePhoto" href="companies/${docks?'liverpool-overhead':'liverpool-and-manchester'}.html#archive"><img src="portraits/${docks?'lor_0':'lm_0'}.webp" alt="${docks?'Electric train at Seaforth Sands':'Opening of the Liverpool and Manchester Railway'}"></a>
    <small>${docks?'<a href="https://commons.wikimedia.org/wiki/File:Seaforth_Sands_railway_station_1.jpg">Dr Neil Clifton</a> · <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>':'A. B. Clayton · public domain'}</small>
    <a id="evidence" href="companies/${docks?'liverpool-overhead':'liverpool-and-manchester'}.html#archive">View the archive ↗</a>
    <button id="osLayer" aria-pressed="false">Historic OS overlay</button>
    <small>Mixed survey dates · Liverpool area only. Zoom in for local detail.</small>
    </div>`;
  const list = text("div", "");
  list.className = "railStops";
  el("story").after(text("h2","Along the line"),list);
  const assets = "regions/liverpool/assets/";
  const survey = L.layerGroup();
  function overlay(file,x,y,w,h) {
    const pt=(i,j)=>map.unproject([1006*256+i,660*256+j],11);
    L.imageOverlay(assets+file,[pt(x,y),pt(x+w,y+h)],{opacity:.91}).addTo(survey);
  }
  overlay("region.webp",0,96,1536,1024);
  let loaded = false;
  el("osLayer").onclick=async function() {
    if(map.hasLayer(survey)) survey.remove();
    else survey.addTo(map);
    this.setAttribute("aria-pressed",map.hasLayer(survey));
    if (!loaded) {
      loaded=true;
      for(const [x,y,f] of await read(assets+"tiles.json")) overlay(f,x,y,32,32);
      overlay("city.webp",240,776,40,88);
    }
  };
  map.attributionControl.addAttribution('OS six-inch · <a href="https://maps.nls.uk/">NLS</a>');
  const player = text("div","");
  player.className = "ride";
  player.innerHTML = '<button id="go">Play</button><input type="range" aria-label="Journey clock" id="when" step="0.05"><output id="clock"></output>';
  el("frame").append(player);
  const range=el("when"), go=el("go"), service=el("service");
  const lengths=[0];
  path.slice(1).forEach((p,i)=>lengths.push(lengths[i]+p.distanceTo(path[i])));
  function position(t) {
    const d=t*lengths.at(-1);
    let i=1;
    while (i<lengths.length-1 && lengths[i]<d) i++;
    const ratio=(d-lengths[i-1])/(lengths[i]-lengths[i-1]);
    const a=path[i-1],b=path[i];
    return [a.lat+(b.lat-a.lat)*ratio,a.lng+(b.lng-a.lng)*ratio];
  }
  const format=n=>[Math.floor(n/60),Math.floor(n%60)].map(x=>String(x).padStart(2,"0")).join(":");
  let runs=[], duration, frame, last;
  function paint() {
    const n=+range.value;
    el("clock").value=docks ? "+"+format(n*60) : format(n);
    for(const r of runs) {
      const t=(n-r.start)/duration;
      if(t<0 || t>1) {r.dot.remove();continue;}
      r.dot.setLatLng(position(r.reverse?1-t:t)).addTo(map);
    }
  }
  function pause(){
    cancelAnimationFrame(frame); frame=null;go.textContent="Play";
  }
  function tick(now){
    range.value=+range.value+Math.min(100,now-last)*duration/24000;
    last=now;paint();
    if(+range.value>=+range.max) pause();
    else frame=requestAnimationFrame(tick);
  }
  go.onclick=()=>{
    if(frame) return pause();
    if(+range.value>=+range.max)range.value=range.min;
    last=performance.now();go.textContent="Pause";frame=requestAnimationFrame(tick);
  };
  range.oninput=()=>{pause();paint()};
  function select(){
    pause();map.closePopup();
    const year=+service.value;
    if(docks){
      const stop=stops.find(s=>s.p.id==="lor-canning");
      stop.p.name=year && year<1947?"Custom House":"Canning";
      stop.marker.getPopup().getContent().querySelector("strong").textContent=stop.p.name;
    }
    const active=stops.filter(({p,marker})=>{
      const [from,to]=region.years?.[p.id]||[];
      const ok=!docks || !year || year>=from && year<=to;
      if(ok) marker.addTo(map); else marker.remove();
      return ok;
    });
    featureLayer.setLatLngs(year===1893 ? path.slice(2,18) : path);
    list.replaceChildren();
    for(const {p} of active){
      const b=text("button",p.name);
      b.onclick=()=>locate(p.id);list.append(b);
    }
    el("summary").textContent=active.length+" sites shown";
    el("count").textContent=active.length+" sites · approximate reconstruction";
    labels();
    runs.forEach(r=>r.dot.remove());runs=[];
    player.hidden=docks && ![1902,1910].includes(year);
    if(player.hidden) return;
    duration=docks ? table.duration[year] : table.estimatedMinutes;
    const schedules=[false,true].map(reverse=>{
      if(docks) return [[0],[]];
      if(service.selectedIndex===2) return table.sunday;
      return reverse && service.selectedIndex===1 ? table.marketManchester : table.weekday;
    });
    if (!docks) {
      const board=el("departures");
      board.replaceChildren();
      for(const [i,times] of schedules.entries()){
        board.append(text("strong",i?"From Manchester":"From Liverpool"));
        for(const minute of times.flat().sort((a,b)=>a-b)){
          const b=text("button",format(minute));
          b.className=times[0].includes(minute)?"first":"second";
          b.onclick=()=>{pause();range.value=minute;paint();el("close").click()};
          board.append(b);
        }
      }
    }
    range.min=Math.min(...schedules.flat(2));
    range.max=Math.max(...schedules.flat(2))+duration;
    range.value=range.min;
    for(const [reverse,times] of schedules.entries()){
      times.forEach((group,i)=>group.forEach(start=>{
        const dest=reverse?stops[0]:stops.at(-1);
        const dot=L.circleMarker(path[0],{pane:"markerPane",radius:8,weight:3,color:"#162e40",fillOpacity:1,fillColor:i?"#66cbff":"#ffc042"})
          .bindTooltip((docks?"Simulated":format(start))+" → "+dest.p.name);
        runs.push({dot,start,reverse});
      }));
    }
    paint();
  }
  const featureLayer=L.polyline(path,{color:region.colour,weight:5}).addTo(map);
  service.onchange=select;
  if(docks && new URLSearchParams(location.search).has("station")) service.value="0";
  select();
  return ()=>{service.value="0";select()};
}
