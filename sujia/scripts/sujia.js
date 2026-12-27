// This module owns the atlas layers and the controls in the Sujia template.
export function openSujia({map,data,el,warn,fit,baseNote,setOnline,link,key,background}){
 const online=el('online');
 online.onchange=()=>setOnline(online.checked);
 const rasters=data.rasters;
 const notes={
  joint:'吴江县城至嘉兴 · 吴江站在图外，站北至苏州的走向仍为推定。',
  ten:'盛泽至嘉兴 · 下睦港见联界图。两套图可原位切换对读。',
  city:'浙江省陆地测量局 · 1936 年 3 月《嘉兴县治》',
  h16:'江苏平望镇 · 按六处水系地物与浙江图配准。',
  h7:'浙江图南北两幅 · 王江泾至嘉兴。',
  ams:'1959 年印刷 · 上海西部、杭州。红色道路需与铁路区分。'
 };
 const sources={city:'浙江省陆地测量局 · 嘉兴县治',h16:'© 中央研究院 CCTS · 江苏',h7:'© 中央研究院 CCTS · 浙江',ams:'AMS 1959 · UT Austin'};
 function raster(id,pane){
  const r=rasters[id];
  if(!r.sheets)return L.imageOverlay(r.src,r.bounds,{pane,attribution:sources[id]}).on('error',()=>warn('历史地图加载失败。'));
  const files=new Set(r.tiles.map(t=>t.join('-')));
  const Grid=L.TileLayer.extend({
   _isValidTile(c){return files.has([c.z,c.x,c.y].join('-')) && L.TileLayer.prototype._isValidTile.call(this,c)}
  });
  return new Grid((id==='joint'?'joint':'hd')+'/{z}-{x}-{y}.webp',{
   tileSize:r.size,minNativeZoom:r.low,maxNativeZoom:r.high,maxZoom:19,pane,noWrap:true,keepBuffer:0,
   attribution:'浙江省陆地测量局 · '+(id==='joint'?'江浙联界':'浙江清绘')+' · 中研院 GIS'
  }).on('tileerror',()=>warn('历史地图分块加载失败。'));
 }
 const stations=el('stations'), selector=el('sheetSelect');
 const track=L.featureGroup().addTo(map), stops=L.featureGroup().addTo(map);
 const landmarks=L.layerGroup(), errors=L.layerGroup(), historical=L.layerGroup().addTo(map);
 const locations=new Map();
 const siteGroup=document.createElement('optgroup');
 siteGroup.label='参照地物';
 const outlines=[],axes=[];
 const menu=el('segments');
 menu.add(new Option('按区间查看线路依据',''));
 menu.onchange=()=>{
  if(menu.value===''){map.closePopup();el('segmentInfo').textContent='选择区间或点击地图上的线路查看依据。';return}
  const axis=axes[menu.value];
  fit(axis.getBounds());
  axis.openPopup();
 };
 stations.add(new Option('按车站或地物定位',''));
 function popup(title,body,source){return '<strong>'+title+'</strong>'+body+'<small>依据 '+source+'</small>'}
 for(const f of data.features){
  const p=f.properties, c=f.geometry.coordinates;
  if(f.geometry.type==='LineString'){
   const path=c.map(([x,y])=>[y,x]);
   outlines.push(L.polyline(path,{pane:'rail',color:'white',weight:7,interactive:false}).addTo(track));
   const axis=L.polyline(path,{pane:'rail',color:p.stroke,weight:4,smoothFactor:0}).addTo(track)
    .bindPopup(popup(p.label,p.start_km+' – '+p.end_km+' km<br>'+p.detail,p.source));
   const index=axes.length;
   axes.push(axis);
   menu.add(new Option(p.label,index));
   axis.on('popupopen',()=>{
    menu.value=String(index);
    el('segmentInfo').textContent=p.start_km+' – '+p.end_km+' km · '+p.detail+' 依据 '+p.source;
   });
  }else if(p.id){
   const marker=L.circleMarker([c[1],c[0]],{radius:6,color:'#143b3a',weight:3,fillColor:'white',fillOpacity:1})
    .bindPopup(popup(p.name+'站','文献里程 '+p.km+' km · 模型 '+p.model_km+' km<br>'+p.description,p.source))
    .bindTooltip(p.name,{permanent:true,direction:['S0','S2','S4','S5','S7'].includes(p.id)?'left':'right',offset:[0,0],className:'station'}).addTo(stops);
   stations.add(new Option(p.name+'　'+p.km+' km',p.id));
   locations.set(p.id,marker);
  }else{
   const coords='WGS84 · '+c[0].toFixed(6)+'°E, '+c[1].toFixed(6)+'°N';
   const marker=L.circleMarker([c[1],c[0]],{radius:6,color:'#803b71',fillOpacity:.35}).addTo(landmarks)
    .bindTooltip(p.label).bindPopup(popup(p.label,p.note+'<br>'+coords,p.source));
   siteGroup.append(new Option(p.label,p.key));
   locations.set(p.key,marker);
  }
 }
 stations.append(siteGroup);
 el('thin').onchange=()=>{
  const thin=el('thin').checked;
  for(const layer of outlines)layer.setStyle({opacity:thin?0:1});
  for(const layer of axes)layer.setStyle({weight:thin?1.5:4});
 };
 function toggle(id,layer){
  el(id).onchange=()=>el(id).checked?layer.addTo(map):layer.remove();
  el(id).onchange();
 }
 toggle('st',stops);toggle('land',landmarks);toggle('errors',errors);
 const water=L.geoJSON(data.water,{
  interactive:false,style:{color:'#007d9b',weight:2,opacity:.95,fill:false,smoothFactor:0},
  attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'
 });
 function showWater(){
  if(el('water').checked&&!el('local').hidden)water.addTo(map);
  else water.remove();
 }
 el('water').onchange=showWater;
 function precision(id){
  errors.clearLayers();
  const points=data.checks[id==='mix'?'h7':id]||[];
  el('errors').disabled=!points.length;
  el('precision').textContent=points.length?points.length+' 处检查点，线段连接图上地物和现代参考点。':'本图层无独立检查点。';
  const result=data.shore[id];
  el('local').hidden=!result?.count&&id!=='modern';
  el('shore').textContent='蓝绿色线为桥北荡及周边的 OSM 水岸。切换卫星影像可对照水体位置。';
  showWater();
  if(result?.count){
   el('shore').textContent='盛泽站北侧已做局部配准。'+result.count+' 处水岸检查截面的南北偏差均方根为 '+result.rms+' 米。西北侧老通道交点与现代参考点相距 '+data.shore.w1+' 米，对应关系待核。';
  }
  for(const p of points){
   const a=p.mapped.slice().reverse(), b=p.modern.slice().reverse();
   const line=L.polyline([a,b],{color:'#793772',weight:3}).addTo(errors);
   L.circleMarker(a,{radius:4,color:'#793772'}).addTo(errors)
    .bindTooltip(p.metres+' m',{permanent:true,className:'errorLabel'})
    .bindPopup(p.name+' · '+p.metres+' m');
   line.on('click',()=>map.fitBounds(line.getBounds(),{maxZoom:18,padding:[55,55]}));
  }
 }
 for(const [key,pane] of Object.entries({line:'rail',opacity:'history',bottom:'lower'})){
  const input=el(key);
  input.oninput=()=>{
   el(key+'Val').value=input.value+'%';
   map.getPane(pane).style.opacity=input.value/100;
   map.getPane(pane).style.visibility=input.value==='0'?'hidden':'visible';
  };
  input.oninput();
 }
 let active, flipped=false, extent, selected;

 function showReview(){
  const items=rasters[active]?.sheets;
  el('review').hidden=!items;
  const sheet=items?.find(t=>L.latLngBounds(t.corners).contains(map.getCenter()));
  const r=data.review[sheet?.id];
  el('reviewTitle').textContent=r?r.sheet+' '+r.name:'';
  el('reviewBody').hidden=!r;
  if(!r){
   el('reviewInfo').textContent='请按图幅定位，或把地图中心移入万分之一图。';
   return;
  }
  el('reviewInfo').textContent=r.action+' · '+(r.confidence==='中'?'可信度中等':'可信度较低')+'。'+r.reason;
  const table=el('reviewMetrics');
  table.replaceChildren();
  for(const [key,label] of [['east','东西'],['north','南北']]){
   const row=table.insertRow();
   for(const value of [label,r[key+'_n'],r['map_'+key+'_rms_m'],r['osm_'+key+'_rms_m']]){
    row.insertCell().textContent=value;
   }
  }
  const menu=el('reviewPoint');
  menu.replaceChildren(new Option('定位检查点 · 查看旧图偏差',''));
  const signed=(v,plus,minus)=>v===''?'':(v<0?minus:plus)+Math.abs(v)+'米';
  r.points.forEach((p,i)=>menu.add(new Option(p.name+'　'+signed(p.east,'东','西')+' '+signed(p.north,'北','南'),i)));
  menu.onchange=()=>{
   const p=r.points[menu.value];
   if(!p)return;
   map.setView([p.lat,p.lon],Math.max(16,map.getZoom()),{animate:false});
   L.popup().setLatLng([p.lat,p.lon]).setContent('<b>'+p.name+'</b><br>旧图相对影像　'+
     signed(p.east,'偏东','偏西')+' '+signed(p.north,'偏北','偏南')).openOn(map);
  };
 }
 function update(){
  showReview();
  el('outside').hidden=!extent||extent.some(b=>b.intersects(map.getBounds()));
 }
 function switchMap(id){
  if(active!==id)map.closePopup();
  active=id;
  historical.clearLayers();
  const top=id==='mix'?(flipped?'h7':'h16'):id;
  const lower=flipped?'h16':'h7';
  const r=rasters[top];
  const items=r?.sheets||[];
  extent=items.length?items.map(t=>L.latLngBounds(t.corners)):r?[L.latLngBounds(r.bounds)]:null;
  if(id==='mix'){
   historical.addLayer(raster(lower,'lower'));
   extent.push(L.latLngBounds(rasters[lower].bounds));
  }
  if(r)historical.addLayer(raster(top,'history'));
  else if(!online.checked)setOnline(true);
  for(const button of document.querySelectorAll('[data-map]')){
   button.setAttribute('aria-pressed',button.dataset.map===id);
  }
  el('extraName').textContent=el('extras').querySelector('[aria-pressed=true]')?.textContent||'';
  el('note').textContent=id==='mix'?(flipped?'浙江在上 · 江苏在下':'江苏在上 · 浙江在下'):id==='modern'?baseNote():notes[id];
  el('locator').hidden=el('opacityRow').hidden=!r;
  el('bottomRow').hidden=el('swap').hidden=id!=='mix';
  selector.hidden=!items.length;
  selector.replaceChildren(new Option('按图幅定位',''));
  for(const t of items)selector.add(new Option(t.id+'　'+t.name,t.grid));
  selected=items.find(t=>t.grid===selected?.grid);
  selector.value=selected?.grid||'';
  el('full').textContent=selected?'查看整幅':'查看整图';
  precision(id);
  if(map.getZoom()!==undefined)update();
 }
 for(const button of document.querySelectorAll('[data-map]'))button.onclick=()=>switchMap(button.dataset.map);
 el('swap').onclick=()=>{flipped=!flipped;switchMap('mix')};
 selector.onchange=()=>{
  selected=rasters[active].sheets.find(t=>t.grid===selector.value);
  el('full').textContent=selected?'查看整幅':'查看整图';
  stations.value='';
  if(selected)map.panTo(L.latLngBounds(selected.corners).getCenter(),{animate:false});
 };
 el('full').onclick=()=>fit(selected?selected.corners:extent.reduce((a,b)=>a.extend(b),L.latLngBounds([])));
 el('qiaobei').onclick=()=>{
  stations.value='';
  selected=rasters[active]?.sheets?.find(t=>t.grid==='015061');
  selector.value=selected?.grid||'';
  el('full').textContent='查看整幅';
  fit(data.shore.bounds);
 };
 el('all').onclick=()=>{stations.value='';fit(track.getBounds())};
 stations.onchange=()=>{
  const stop=locations.get(stations.value);
  if(stop){
   if(stops.hasLayer(stop)&&!el('st').checked)el('st').click();
   const site=landmarks.hasLayer(stop);
   if(site&&!el('land').checked)el('land').click();
   selected=rasters[active]?.sheets?.find(t=>L.latLngBounds(t.corners).contains(stop.getLatLng()));
   selector.value=selected?.grid||'';
   el('full').textContent=selected?'查看整幅':'查看整图';
   map.setView(stop.getLatLng(),Math.max(map.getZoom()||0,site?18:15),{animate:false});
   stop.openPopup();
  }
 };
 map.on('moveend',update);
 map.invalidateSize({animate:false});
 const initial=link==='tenk'?'ten':link==='satellite'?'modern':link;
 switchMap(document.querySelector('[data-map="'+CSS.escape(initial)+'"]')?initial:'joint');
 if(background==='satellite'&&rasters[active]?.sheets){
  el('opacity').value=45;
  el('opacity').oninput();
  el('review').open=key!=='qiaobei'&&!locations.has(key);
 }
 if(locations.has(key)){
  stations.value=key;
  stations.onchange();
 }else if(key==='qiaobei'&&!el('local').hidden){
  el('water').checked=true;
  showWater();
  el('qiaobei').click();
 }else if(link&&extent){
  selected=rasters[active]?.sheets?.find(t=>t.id===key);
  selector.value=selected?.grid||'';
  el('full').textContent=selected?'查看整幅':'查看整图';
  el('full').click();
 }else if(link)el('all').click();
 return ()=>{
  map.off('moveend',update);
  for(const layer of [track,stops,landmarks,errors,historical,water])layer.remove();
  for(const pane of ['rail','history','lower']){
   map.getPane(pane).style.removeProperty('visibility');
   map.getPane(pane).style.removeProperty('opacity');
  }
 };
}
