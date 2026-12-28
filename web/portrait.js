(() => {
  const paths = JSON.parse(el("geometry").textContent);
  const map = L.map("coverageMap", {scrollWheelZoom:false, zoomSnap:.1, maxZoom:17});
  map.attributionControl.setPrefix(false).addAttribution('© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · <a href="https://openfreemap.org/">OpenFreeMap</a>');
  const layers = L.layerGroup().addTo(map);
  const streets = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{zIndex:3});
  const buttons = [];
  function show(index) {
    layers.clearLayers();
    const bounds = L.latLngBounds(), stops = new Map();
    paths.forEach(({title,points,stops:sites}, i) => {
      if (index !== -1 && i !== index) return;
      const line = L.polyline(points.map(([x,y])=>[y,x]),{
        color:["#006754","#b9511c","#4d519d","#86284e"][i%4],
        weight:5, dashArray:title.includes("via Wigan")?"8 6":null
      }).bindTooltip(title).addTo(layers);
      bounds.extend(line.getBounds());
      sites.forEach(([name,[x,y]],j)=>{
        if(!stops.has(name) || j===0 || j===sites.length-1)
          stops.set(name,{position:[y,x],end:j===0||j===sites.length-1});
      });
    });
    map.fitBounds(bounds,{padding:[40,55],animate:false});
    for(const [name,{position,end}] of stops) {
      const pin=L.circleMarker(position,{radius:end?6:4,color:"white",weight:2,fillOpacity:1,fillColor:"#143c3d"}).addTo(layers);
      const direction=map.latLngToContainerPoint(position).x>map.getSize().x/2?"left":"right";
      pin.bindTooltip(name,{permanent:end && (index!==-1 || paths.length<=3),className:"mapname",direction});
      pin.bindPopup(text("strong",name));
    }
    buttons.forEach(([button,i])=>button.setAttribute("aria-pressed",i===index));
  }
  function control(name,index) {
    const button=text("button",name);
    button.onclick=()=>show(index);
    buttons.push([button,index]);
    el("segments").append(button);
  }
  control(paths.length===1?"Fit route":"All sections",-1);
  if(paths.length>1) paths.forEach((p,i)=>control(p.title,i));
  show(-1);
  sea(map,"../regions/east-coast/").catch(console.warn);
  function detail(){
    if(map.getZoom()>=8) streets.addTo(map);
    else streets.remove();
  }
  detail();
  map.on("zoomend",detail);
  new ResizeObserver(()=>map.invalidateSize()).observe(el("coverageMap"));
})();
