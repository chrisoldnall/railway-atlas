// Both maps share station chapters and the same Mallaig extension geometry.
function highlands(map,region,lines,points,locate,filter) {
  const trip = region.replay;
  el("period").hidden = true;
  el("count").textContent = region.subtitle;
  el("description").textContent += " Approximate railway centreline from OpenStreetMap via OpenFreeMap. Station coordinates are aligned to the track. See the illustrated history for sources.";
  el("key").previousElementSibling.textContent = "Explore";
  const controls = text("div","");
  controls.className = "highlandLinks";
  el("key").replaceWith(controls);
  const bridge = L.marker([56.876285,-5.431914],{
    title:"Glenfinnan Viaduct",alt:"Glenfinnan Viaduct",
    icon:L.divIcon({className:"arch",html:"<span>∩∩</span>",iconSize:[32,26]})
  }).bindPopup(`<strong>Glenfinnan Viaduct</strong>
    <a href="regions/lochaber/history.html#glenfinnan"><img src="highlands/wh25.webp" alt="The Jacobite crossing the viaduct" style="display:block;width:194px;height:95px;object-fit:cover;margin:7px 0"></a>
    <small>96tommy · <a href="regions/lochaber/history.html">CC BY 2.0 · credits</a></small>
    <p>21 concrete arches carry the railway across the glen. This is the Hogwarts Express crossing in the Harry Potter films.</p>
    <a href="regions/lochaber/history.html#glenfinnan">How it was built →</a>`,{maxWidth:198,autoPanPaddingTopLeft:[15,75],autoPanPaddingBottomRight:[15,130]}).addTo(map);
  function focus(){
    el("close").click();
    if (!trip) filter("all");
    map.setView(bridge.getLatLng(),15,{animate:false});
    bridge.openPopup();
  }
  const jump = text("button","Glenfinnan Viaduct →");
  jump.onclick = focus;
  const other = text("a",trip ? "Wider map · Lochaber →" : "Replay The Jacobite →");
  other.href = trip ? "?region=lochaber" : "?region=jacobite";
  controls.append(jump,other);
  const stops=text("div","");
  stops.className="highlandLinks";
  el("story").after(text("h2",trip?"Stations along the route":"Stations"),stops);
  if(trip) {
    el("routes").hidden=true;
    el("routes").previousElementSibling.hidden=true;
    stops.append(text("p","The steam train passes most stations. A stop at Glenfinnan depends on the timetable."));
    steamClock(map,trip,coords(lines[0]),focus);
  }
  for(const {properties:p} of points){
    const b=text("button",p.name);
    b.append(text("small",p.crs));
    b.onclick=()=>locate(p.id);
    stops.append(b);
  }
  if(new URLSearchParams(location.search).get("focus")==="viaduct")focus();
}

function steamClock(map,trip,path,focus){
  const km=[0];
  path.slice(1).forEach((p,i)=>km.push(km[i]+p.distanceTo(path[i])/1000));
  map.createPane("excursion").style.zIndex=620;
  const train=L.circleMarker(path[0],{radius:9,weight:3,color:"white",fillColor:"#a33436",fillOpacity:1,pane:"excursion",interactive:false}).addTo(map);
  const box=text("div","");
  box.className="steam";
  box.innerHTML=`<div><select aria-label="2027 excursion"></select><a href="${trip.source}">2027 timetable</a><button class="crossing">Viaduct</button></div>
    <div><button class="play">Play</button><input type="range" aria-label="Time of day"><output></output></div>
    <small></small>`;
  el("frame").append(box);
  const select=box.querySelector("select"), slider=box.querySelector("input"), play=box.querySelector(".play");
  // Start just before the crossing, with enough context to watch the train approach.
  const bridgeIndex=path.reduce((best,p,i)=>p.distanceTo([56.876285,-5.431914]) <
    path[best].distanceTo([56.876285,-5.431914]) ? i : best,0);
  box.querySelector(".crossing").onclick=()=>{
    pause();
    const [start,end]=trip.services[select.value].times;
    slider.value=Math.round(start+(end-start)*km[bridgeIndex]/km.at(-1))-3;
    draw();
    map.closePopup();
    map.setView(path[bridgeIndex],13,{animate:false});
  };
  trip.services.forEach((s,i)=>select.add(new Option(s.name,i)));
  let timer;
  function pause(){
    cancelAnimationFrame(timer);
    play.textContent="Play";
    timer=null;
  }
  function draw(position=slider.valueAsNumber){
    const t=Math.floor(position),[a,b,c,d]=trip.services[select.value].times;
    const f=position<b?(position-a)/(b-a):position<=c?1:(d-position)/(d-c);
    const distance=f*km.at(-1);
    let i=1;
    while(km[i]<distance && i<km.length-1)i++;
    const p=path[i-1],q=path[i],u=(distance-km[i-1])/(km[i]-km[i-1]);
    train.setLatLng([p.lat+(q.lat-p.lat)*u,p.lng+(q.lng-p.lng)*u]);
    const clock=String(Math.floor(t/60)).padStart(2,"0")+":"+String(t%60).padStart(2,"0");
    slider.setAttribute("aria-valuetext",clock);
    box.querySelector("output").value=clock;
    box.querySelector("small").textContent=t===a || t===d?"Fort William":t>=b && t<=c?"At Mallaig · harbour stop":(t<b?"To Mallaig":"To Fort William")+" · estimated position";
    if(t===d)pause();
  }
  select.onchange=()=>{
    pause();
    const s=trip.services[select.value];
    slider.min=s.times[0];slider.max=s.times[3];slider.value=slider.min;
    box.querySelector("a").textContent="2027 timetable";
    box.querySelector("a").title=s.season;
    el("count").textContent="Fort William ⇄ Mallaig · "+s.season+" 2027";
    draw();
  };
  slider.oninput=()=>{pause();draw();};
  play.onclick=()=>{
    if(timer)return pause();
    if(slider.value===slider.max)slider.value=slider.min;
    play.textContent="Pause";
    let last=performance.now(), position=slider.valueAsNumber;
    function animate(now){
      const speed=map.getZoom()>=12 ? 700 : 125;
      position=Math.min(+slider.max,position+Math.max(0,Math.min(100,now-last))/speed);
      last=now;
      slider.value=Math.floor(position);
      draw(position);
      if(timer)timer=requestAnimationFrame(animate);
    }
    timer=requestAnimationFrame(animate);
  };
  select.onchange();
}
