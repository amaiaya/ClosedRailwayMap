import {mapSources} from './mapsources.js';
import {layerPanel} from './layers.js';
const versions=JSON.parse(document.getElementById('versions')?.textContent||'{}');
export function asset(path){
 // A tile directory shares one revision across zooms. Leave external URLs alone.
 const version=versions[path.split('/',1)[0]];
 return version?path+'?v='+version:path;
}
// Keep words within English names separate. Compact mixed Chinese text only
// on display, leaving the transcription and downloads unchanged.
function displayText(text){
 return text.replace(/(\p{Script=Han}) +(?=[A-Za-z])/gu,'$1')
  .replace(/([A-Za-z][\w-]*) +(?=\p{Script=Han})/gu,'$1');
}
// Both railways use the same controls, map panes and layer lifecycle.
export function openAtlas({map,data,grades,routeLayers,primaryMaps=['joint','ten'],point,view,el,warn,fit,baseNote,setOnline,link,key,background,bookmark=link}){
 const online=el('online');
 online.onchange=()=>setOnline(online.checked);
 const rasters=data.rasters;
 function raster(id,pane,r=rasters[id]){
  if(r.xyz){
   const tiles=L.tileLayer(r.xyz,{pane,bounds:r.bounds,noWrap:true,maxZoom:19,keepBuffer:0,
    minNativeZoom:r.minNativeZoom,maxNativeZoom:r.maxNativeZoom});
   let loaded=false;
   return tiles.on('loading',()=>{loaded=false}).on('tileload',()=>{loaded=true})
    .on('load',()=>{if(!loaded&&map.hasLayer(tiles)&&map.getBounds().intersects(r.bounds))warn('未能加载'+catalog[id].title+'，请检查网络或移至影像覆盖区。')});
  }
  if(r.parts)return L.layerGroup(r.parts.map(part=>raster(id,pane,part)));
  if(!r.tiles)return L.imageOverlay(asset(r.src),r.bounds,{pane}).on('error',()=>warn('历史地图加载失败。'));
  const files=new Set(r.tiles.map(t=>t.join('-')));
  const Grid=L.TileLayer.extend({
   _isValidTile(c){return files.has([c.z,c.x,c.y].join('-')) && L.TileLayer.prototype._isValidTile.call(this,c)}
  });
  return new Grid(asset((r.dir||(id==='joint'?'joint':'hd'))+'/{z}-{x}-{y}.webp'),{
   tileSize:r.size,minNativeZoom:r.low,maxNativeZoom:r.high,maxZoom:19,pane,noWrap:true,keepBuffer:0
  }).on('tileerror',()=>warn('历史地图分块加载失败。'));
 }
 const stations=el('stations'), selector=el('sheetSelect');
 const track=L.featureGroup().addTo(map), stops=L.featureGroup().addTo(map);
 const landmarks=L.layerGroup(), errors=L.layerGroup(), historical=L.layerGroup().addTo(map);
 const locations=new Map(), labels=[];
 const stationGroups=new Map(),siteGroup=document.createElement('optgroup');
 siteGroup.label='参照地物';
 const outlines=[],axes=[];
 const variants=new Map(), visibility=new Map();
 function registerVariant(name,group,...layers){
  if(!name)return;
  if(!variants.has(name))variants.set(name,[]);
  for(const layer of layers)variants.get(name).push({group,layer});
 }
 function reveal(layer){
  const input=visibility.get(layer);
  if(input&&!input.checked)input.click();
 }
 const menu=el('segments');
 menu.add(new Option('按区间查看线路依据',''));
 menu.onchange=()=>{
  if(menu.value===''){map.closePopup();el('segmentInfo').textContent='选择区间或点击地图上的线路查看依据。';return}
  const axis=axes[menu.value];
  if(!routeVisible)layers.show('rail');
  reveal(axis);
  fit(axis.getBounds());
  axis.openPopup();
 };
 stations.add(new Option('按车站或参照地物定位',''));
 function popup(title,body,source){return '<strong>'+title+'</strong>'+displayText(body)+(source?'<small>'+displayText('依据 '+source)+'</small>':'')}
 for(const f of data.features){
  const p=f.properties, c=f.geometry.coordinates;
  if(f.geometry.type==='LineString'){
   const path=c.map(([x,y])=>[y,x]);
   const grade=grades[p.grade], title=p.grade+' · '+p.label;
   const km=p.start_km!=null?p.start_km+' – '+p.end_km+'km · ':'';
   const description=km+grade.label+' · '+p.detail;
   const outline=L.polyline(path,{pane:'rail',color:'white',weight:7,interactive:false,smoothFactor:0}).addTo(track);
   outlines.push(outline);
   const axis=L.polyline(path,{pane:'rail',color:grade.color,weight:4,smoothFactor:0}).addTo(track)
    .bindPopup(popup(title,description,p.source));
   const index=axes.length;
   axes.push(axis);
   registerVariant(p.variant,track,outline,axis);
   menu.add(new Option(title,index));
   axis.on('popupopen',()=>{
    menu.value=String(index);
    el('segmentInfo').textContent=displayText(description+(p.source?' 依据 '+p.source:''));
   });
   continue;
  }
  const coords='WGS84 · '+c[0].toFixed(6)+'°E, '+c[1].toFixed(6)+'°N';
  if(p.id){
   const km=p.km!=null?'文献里程 '+p.km+'km · 模型 '+p.model_km+'km<br>':'';
   const marker=L.circleMarker([c[1],c[0]],{radius:6,color:'#143b3a',weight:3,fillColor:'white',fillOpacity:1})
    .bindPopup(popup(p.name+'站',km+p.description+'<br>'+coords,p.source)).addTo(stops);
   labels.push({marker,p});
   registerVariant(p.variant,stops,marker);
   const section=p.section||'车站';
   if(!stationGroups.has(section)){
    const group=document.createElement('optgroup');
    group.label=section;
    stationGroups.set(section,group);
   }
   stationGroups.get(section).append(new Option(p.name,p.id));
   locations.set(p.id,marker);
  }else{
   const marker=L.circleMarker([c[1],c[0]],{radius:6,color:'#803b71',fillOpacity:.35}).addTo(landmarks)
    .bindTooltip(p.label).bindPopup(popup(p.label,p.note+'<br>'+coords,p.source));
   siteGroup.append(new Option(p.label,p.key));
   registerVariant(p.variant,landmarks,marker);
   locations.set(p.key,marker);
  }
 }
 if(variants.size){
  const controls=document.createElement('div');
  controls.className='switches';
  controls.setAttribute('role','group');
  controls.setAttribute('aria-label','分段线位');
  el('legend').after(controls);
  for(const [name,members] of variants){
   const label=document.createElement('label'),input=document.createElement('input');
   input.type='checkbox';
   input.checked=true;
   for(const {layer} of members)visibility.set(layer,input);
   input.onchange=()=>{
    for(const {layer,group} of members){
     if(input.checked)group.addLayer(layer);
     else group.removeLayer(layer);
    }
   };
   label.append(input,name);
   controls.append(label);
  }
 }
 function refreshLabels(){
  for(const {marker,p} of labels){
   const permanent=!p.labelZoom||map.getZoom()>=p.labelZoom;
   if(marker.getTooltip()?.options.permanent===permanent)continue;
   const left=p.left??['S0','S2','S4','S5','S7'].includes(p.id);
   marker.unbindTooltip().bindTooltip(p.name,{permanent,direction:left?'left':'right',className:'station'});
  }
 }
 map.on('zoomend',refreshLabels);
 refreshLabels();
 stations.append(...stationGroups.values(),siteGroup);
 const sheet=el('mileage');
 const mileages=data.mileage||[{
  columns:['文献里程','模型里程'],
  values:p=>p.km!=null&&[p.km,p.model_km]
 }];
 for(const mileage of mileages){
  const table=document.createElement('table'), caption=table.createCaption();
  if(mileage.source){
   const link=document.createElement('a');
   link.textContent=mileage.source;
   link.href=mileage.href;
   link.target='_blank';
   link.rel='noopener noreferrer';
   caption.append(link,' · ');
  }
  caption.append('单位为公里');
  const header=table.createTHead().insertRow(),body=table.createTBody();
  for(const name of ['车站',...mileage.columns]){
   const th=document.createElement('th');
   th.scope='col';
   th.textContent=name;
   header.append(th);
  }
  let section;
  for(const p of mileage.rows||labels.map(label=>label.p)){
   const values=mileage.values(p);
   if(!values)continue;
   if(p.section&&p.section!==section){
    section=p.section;
    const title=body.insertRow().insertCell();
    title.colSpan=values.length+1;
    title.textContent=section;
   }
   const row=body.insertRow(),name=row.insertCell();
   if(p.id){
    const go=document.createElement('button');
    go.textContent=p.name;
    go.onclick=()=>locate(p.id);
    name.append(go);
   }else name.textContent=p.name+'（站址待考）';
   for(const value of values)row.insertCell().textContent=value;
  }
  if(body.rows.length){
   sheet.hidden=false;
   sheet.append(table);
  }
 }
 el('thin').onchange=()=>{
  const thin=el('thin').checked;
  for(const layer of outlines)layer.setStyle({opacity:thin?0:1});
  for(const layer of axes)layer.setStyle({weight:thin?1.5:4});
 };
 function toggle(id,layer){
  el(id).onchange=()=>el(id).checked?layer.addTo(map):layer.remove();
  el(id).onchange();
 }
 // Station labels follow the route eye, but remain available for line-only opacity checks.
 let routeVisible=true;
 function showStations(){
  if(routeVisible&&el('st').checked)stops.addTo(map);
  else stops.remove();
 }
 routeLayers.rail.visibility=enabled=>{
  if(enabled===routeVisible)return;
  routeVisible=enabled;
  showStations();
  if(!enabled)map.closePopup();
 };
 el('st').onchange=showStations;
 showStations();
 toggle('land',landmarks);toggle('errors',errors);
 const water=L.geoJSON(data.water,{
  interactive:false,style:{color:'#007d9b',weight:2,opacity:.95,fill:false,smoothFactor:0}
 });
 function showWater(){
  if(el('water').checked&&!el('local').hidden)water.addTo(map);
  else water.remove();
 }
 el('water').onchange=showWater;
 function precision(id){
  errors.clearLayers();
  const points=data.checks[id]||[];
  el('errors').disabled=!points.length;
  const reference=rasters[id]?.reference;
  el('precision').textContent=reference&&points.length
   ?points.length+' 个留出点，与'+reference+'对照，最大偏差约 '+Math.round(Math.max(...points.map(p=>p.metres)))+' 米。'
   :points.length?points.length+' 条配准记录，线段连接图上地物和对应参考点。':'本图层无独立检查点。';
  const result=data.shore?.[id];
  el('local').hidden=!result?.count&&!(id==='modern'&&data.shore);
  el('shore').textContent='';
  showWater();
  if(result?.count){
   el('shore').textContent=result.count+' 处水岸截面，南北偏差均方根 '+result.rms+' 米。';
  }
  for(const p of points){
   const a=p.mapped.slice().reverse(), b=p.modern.slice().reverse();
   if(p.layer)L.circleMarker(b,{radius:4,color:'#007c93'}).addTo(errors).bindTooltip((p.reference||reference||'现代')+' · '+p.name);
   const line=L.polyline([a,b],{color:'#793772',weight:3}).addTo(errors);
   L.circleMarker(a,{radius:4,color:'#793772'}).addTo(errors)
    .bindTooltip(p.metres+'m',{permanent:true,className:'errorLabel'})
    .bindPopup(p.name+' · '+p.metres+'m');
   line.on('click',()=>map.fitBounds(line.getBounds(),{maxZoom:18,padding:[55,55]}));
  }
 }
 let active, extent, selected;

 function observationMenu(menu,points){
  menu.replaceChildren(new Option('定位配准点',''));
  points.forEach((p,i)=>menu.add(new Option(p.name+' · '+p.metres+' 米',i)));
  menu.onchange=()=>{
   const p=points[menu.value];
   if(!p)return;
   layers.show(p.layer);
   if(!el('errors').checked)el('errors').click();
   selectSheet(rasters[active].sheets.find(t=>t.id===p.sheet));
   const center=L.latLngBounds([...p.mapped].reverse(),[...p.modern].reverse()).getCenter();
   map.setView(center,16,{animate:false});
   L.popup().setLatLng(center).setContent(p.name+'<br>旧图与参考点相距 '+p.metres+' 米').openOn(map);
  };
 }
 if(data.observations){
  el('control').hidden=false;
  observationMenu(el('control'),data.observations);
 }
 function showReview(){
  const items=rasters[active]?.sheets;
  el('review').hidden=!['joint','ten','east'].includes(active);
  if(el('review').hidden)return;
  const sheet=items?.find(t=>L.latLngBounds(t.corners).contains(map.getCenter()));
  const observations=sheet?.observations;
  el('directionStats').hidden=!!observations;
  if(observations){
   el('reviewTitle').textContent=sheet.id+' '+sheet.name;
   el('reviewBody').hidden=!observations.length;
   el('reviewInfo').textContent=observations.length?'旧图与参考点的间距。拟合点不能用于独立验证轨道位置。':'本幅暂无配准记录。';
   observationMenu(el('reviewPoint'),observations);
   return;
  }
  const r=data.review?.[sheet?.id];
  el('reviewTitle').textContent=r?r.sheet+' '+r.name:'';
  el('reviewBody').hidden=!r;
  if(!r){
   el('reviewInfo').textContent='按图幅定位，或将地图中心移入图幅。';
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
 const catalog={},coverage={};
 for(const [id,info] of Object.entries(mapSources)){
  const r=rasters[id];
  if(!r)continue;
  catalog[id]=info;
  if(id==='ten'){
   const years=r.sheets.map(t=>Number.parseInt(t.citation?.date,10)).filter(Number.isFinite);
   if(years.length)catalog[id]={...info,date:Math.min(...years)+'–'+Math.max(...years)+' 年（已知图幅）'};
  }
  coverage[id]=r.sheets?r.sheets.map(t=>L.latLngBounds(t.corners)):[L.latLngBounds(r.bounds)];
 }
 const inView=(id,bounds)=>coverage[id].some(area=>area.intersects(bounds));
 const layers=layerPanel({map,el,historical,raster,catalog,routeLayers,primaryMaps,activate,inView});
 function selectSheet(sheet){
  selected=sheet;
  selector.value=sheet?.grid||'';
  el('full').textContent=sheet?'查看整幅':'查看整图';
  layers.cite(active,sheet);
 }
 function activate(id){
  if(active!==id)map.closePopup();
  active=id;
  if(id==='modern'&&!online.checked)setOnline(true);
  const r=rasters[id];
  const items=r?.sheets||[];
  extent=coverage[id];
  el('note').textContent=id==='modern'?baseNote():'';
  el('locator').hidden=!r;
  selector.hidden=!items.length;
  selector.replaceChildren(new Option('按图幅定位',''));
  for(const t of items)selector.add(new Option(t.id+'　'+t.name,t.grid));
  selectSheet(items.find(t=>t.grid===selected?.grid));
  precision(id);
  if(map.getZoom()!==undefined)update();
 }
 selector.onchange=()=>{
  selectSheet(rasters[active].sheets.find(t=>t.grid===selector.value));
  stations.value='';
  if(selected)map.panTo(L.latLngBounds(selected.corners).getCenter(),{animate:false});
 };
 el('full').onclick=()=>fit(selected?selected.corners:extent.reduce((a,b)=>a.extend(b),L.latLngBounds([])));
 el('qiaobei').onclick=()=>{
  stations.value='';
  selectSheet(rasters[active]?.sheets?.find(t=>t.grid==='015061'));
  fit(data.shore.bounds);
 };
 el('all').onclick=()=>{map.closePopup();stations.value='';fit(track.getBounds())};
 function locate(id,keepView=false){
  stations.value=id;
  const stop=locations.get(id);
  if(stop){
   reveal(stop);
   if(stops.hasLayer(stop)){
    if(!routeVisible)layers.show('rail');
    if(!el('st').checked)el('st').click();
   }
   const site=landmarks.hasLayer(stop);
   if(site&&!el('land').checked)el('land').click();
   selectSheet(rasters[active]?.sheets?.find(t=>L.latLngBounds(t.corners).contains(stop.getLatLng())));
   if(!keepView)map.setView(stop.getLatLng(),rasters[active]?.referenceZoom??Math.max(map.getZoom()||0,site?18:15),{animate:false});
   const popup=stop.getPopup();
   const autoPan=popup.options.autoPan;
   if(keepView)popup.options.autoPan=false;
   stop.openPopup();
   popup.options.autoPan=autoPan;
  }
 }
 stations.onchange=()=>locate(stations.value);
 map.on('moveend',update);
 const initial=link==='tenk'?'ten':link==='satellite'?'modern':link;
 layers.reset(initial==='modern'||initial==='mix'||Object.hasOwn(catalog,initial)?initial:null);
 if(background==='satellite'&&rasters[active]?.sheets){
  const {input}=layers.entries.get(active);
  input.value=45;
  input.oninput();
  el('review').open=key!=='qiaobei'&&!locations.has(key);
 }
 const handled=data.bookmark?.({locations,fit,link:bookmark,key,layers,selectSheet,view});
 if(point){
  const match=[...locations].find(([,marker])=>marker.getLatLng().equals(point));
  if(match)locate(match[0],!!view);
 }else if(locations.has(key)){
  if(!view||map.getBounds().contains(locations.get(key).getLatLng()))locate(key,!!view);
 }
 else if(key==='qiaobei'&&!el('local').hidden){
  el('water').checked=true;
  showWater();
  if(!view)el('qiaobei').click();
 }else if(!handled&&link&&extent){
  selectSheet(rasters[active]?.sheets?.find(t=>t.id===key));
  if(!view)el('full').click();
 }else if(!handled&&link&&!view)el('all').click();
 return ()=>{
  layers.clear();
  map.off('moveend',update).off('zoomend',refreshLabels);
  for(const layer of [track,stops,landmarks,errors,historical,water])layer.remove();
 };
}
