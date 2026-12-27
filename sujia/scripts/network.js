import {openAtlas,asset} from './sujia.js';
import {prepareHuhangyong,prepareSujia} from './huhangyong.js';

const el=id=>document.getElementById(id);
const main=document.querySelector('main');
const map=L.map('map',{minZoom:2,maxZoom:19,zoomAnimation:false,zoomControl:false,trackResize:false});
L.control.zoom({position:'topright',zoomInTitle:'放大',zoomOutTitle:'缩小'}).addTo(map);
L.control.scale({imperial:false}).addTo(map);
map.attributionControl.setPrefix(false);
const routeOrder={context:370,rail:390};
for(const [id,z] of Object.entries(routeOrder)){
 map.createPane(id).style.zIndex=z;
}
const warn=message=>{
 el('warning').textContent=message;
 el('warning').hidden=!message;
};
const osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
 className:'street-tiles',maxNativeZoom:19,maxZoom:19,keepBuffer:1,
 attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'
});
const imagery=L.tileLayer('https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{
 maxNativeZoom:18,maxZoom:19,keepBuffer:1,
 attribution:'<a href="https://www.esri.com/">Powered by Esri</a> · <a href="https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer">Esri, Vantor, Earthstar Geographics, and the GIS User Community</a>'
});
let base=osm;
for(const [layer,label] of [[osm,'OSM'],[imagery,'卫星影像']]){
 let failed=false;
 layer.on('loading',()=>{failed=false}).on('tileerror',()=>{failed=true})
  .on('load',()=>{if(map.hasLayer(layer))warn(failed?label+' 部分瓦片加载失败，可切换底图。':'')});
}
function selectBase(layer,enabled=true){
 warn('');
 if(layer!==base)base.remove();
 base=layer;
 if(enabled)base.addTo(map);else base.remove();
 el('streets').setAttribute('aria-pressed',enabled&&base===osm);
 el('satellite').setAttribute('aria-pressed',enabled&&base===imagery);
 if(el('online'))el('online').checked=enabled;
 if(el('modern')?.getAttribute('aria-pressed')==='true')el('note').textContent=baseNote();
}
function baseNote(){
 if(!map.hasLayer(base))return '在线底图已关闭。';
 return base===osm?'OpenStreetMap · 按当前缩放级别加载道路与水系。':'ArcGIS World Imagery · 影像日期因地区和缩放级别而异。';
}
el('streets').onclick=()=>selectBase(osm);
el('satellite').onclick=()=>selectBase(imagery);

const routes=new Map(), overview=L.featureGroup(), context=L.featureGroup().addTo(map);
const atlases=new Map([['sujia',prepareSujia],['huhangyong',prepareHuhangyong]]);
let grades;
function legend(container,features){
 const used=new Set(features.filter(f=>f.geometry.type.endsWith('LineString')).map(f=>f.properties?.grade));
 for(const [grade,{label,color}] of Object.entries(grades)){
  if(!used.has(grade))continue;
  const item=document.createElement('span');
  item.style.setProperty('--c',color);
  item.textContent=grade+label;
  container.append(item);
 }
 container.hidden=!container.childElementCount;
}
let current=null, dispose=null, overviewFolded=false;
// Keep the existing hash for route/sheet bookmarks. The query describes the
// actual view, including moves made after following a bookmark.
function readView(){
 const params=new URLSearchParams(location.search);
 const values=['lat','lon','z'].map(key=>params.get(key));
 if(values.some(v=>!v?.trim()))return null;
 const [lat,lon,zoom]=values.map(Number);
 if(!Number.isFinite(lat)||Math.abs(lat)>L.Projection.SphericalMercator.MAX_LATITUDE||
    !Number.isFinite(lon)||Math.abs(lon)>180||
    !Number.isInteger(zoom)||zoom<map.getMinZoom()||zoom>map.getMaxZoom())return null;
 return {center:L.latLng(lat,lon),zoom};
}
let restoring=false;
function saveView(){
 if(restoring||map.getZoom()===undefined)return;
 const url=new URL(location.href);
 const center=map.getCenter().wrap();
 url.searchParams.set('lat',center.lat.toFixed(6));
 url.searchParams.set('lon',center.lng.toFixed(6));
 url.searchParams.set('z',map.getZoom());
 if(url.href!==location.href)history.replaceState(history.state,'',url);
}
map.on('moveend',saveView);
function resizeMap(){
 if(map.getZoom()===undefined)return;
 const {clientWidth:w,clientHeight:h}=el('map');
 if(map.getSize().equals(L.point(w,h)))return;
 // Leaflet rounds the pan offset to whole pixels when the panel changes size.
 // Retain the geographic center even at overview zooms.
 const center=map.getCenter();
 const wasRestoring=restoring;
 restoring=true;
 try{
  map.invalidateSize({animate:false});
  map.setView(center,map.getZoom(),{animate:false,reset:true});
 }finally{restoring=wasRestoring}
}
const fit=bounds=>map.fitBounds(bounds,{padding:[42,32],maxZoom:17,animate:false});
function fitNetwork(){
 const panel=el('panel').getBoundingClientRect();
 const {clientWidth:w,clientHeight:h}=el('map');
 const left=w>760?panel.width+22:0;
 const top=w<=760?Math.min(h*.4,panel.height+10):0;
 map.fitBounds(overview.getBounds(),{paddingTopLeft:[left+28,top+34],paddingBottomRight:[64,42],maxZoom:16,animate:false});
}
function fold(value){
 main.classList.toggle('fold',value);
 const label=value?'展开面板':'收起面板';
 el('collapse').setAttribute('aria-expanded',!value);
 el('collapse').title=label;
 el('collapse').setAttribute('aria-label',label);
 resizeMap();
}
el('collapse').onclick=()=>fold(!main.classList.contains('fold'));
el('fit').onclick=()=>{
 if(!current)fitNetwork();
 else if(el('all'))el('all').click();
 else fit(current.group.getBounds());
};
map.on('zoomend',()=>{el('level').value='z'+map.getZoom()});
new ResizeObserver(resizeMap).observe(el('map'));

function createRoute(info,data){
 const paths=[],stops=[],byGrade=new Map();
 let length=0,modelKm;
 for(const {geometry,properties} of data.features){
  if(geometry.type==='Point'&&properties?.id!=null&&properties.name){
   stops.push({name:properties.name,point:L.latLng(geometry.coordinates[1],geometry.coordinates[0])});
  }
  if(!['LineString','MultiLineString'].includes(geometry.type))continue;
  if(properties?.end_km!=null)modelKm=properties.end_km;
  const lines=geometry.type==='LineString'?[geometry.coordinates]:geometry.coordinates;
  for(const line of lines){
   const path=line.map(([x,y])=>L.latLng(y,x));
   if(!properties?.branch)for(let i=1;i<path.length;i++)length+=path[i-1].distanceTo(path[i]);
   paths.push(path);
   const grade=properties?.grade;
   if(!byGrade.has(grade))byGrade.set(grade,[]);
   byGrade.get(grade).push(path);
  }
 }
 if(!paths.length)throw Error(info.id+' 缺少线路');
 const distance=Number(modelKm??info.km??length/1000).toFixed(3)+'km';
 const measure='按已绘主线累计，断点之间及另列的支段不计距离';
 const count=stops.length?stops.length+' 站':'';
 const ends=info.endpoints||(stops.length>1?stops[0].name+' — '+stops.at(-1).name:'');
 const group=L.featureGroup();
 const route={...info,data,distance,measure,count,ends,stops,group};
 const muted=L.featureGroup();
 const style={pane:'context',color:'#747f89',opacity:.85,weight:3.5};
 L.polyline(paths,{...style,weight:8,color:'white',opacity:.7,interactive:false}).addTo(muted);
 L.polyline(paths,style).addTo(muted);
 L.polyline(paths,{...style,weight:14,opacity:0}).bindTooltip(info.name,{sticky:true})
  .on('click',()=>choose(route)).addTo(muted);
 for(const {point,name} of stops){
  L.circleMarker(point,{...style,radius:4,weight:2,fillColor:'#e4e7ea',fillOpacity:1})
   .bindTooltip(info.name+' · '+name).on('click',()=>choose(route,point)).addTo(muted);
 }
 route.muted=muted;
 const add=layer=>layer.addTo(group);
 add(L.polyline(paths,{color:'white',weight:8,interactive:false}));
 for(const [grade,lines] of byGrade){
  add(L.polyline(lines,{color:grades[grade]?.color||'#526675',weight:4.5,interactive:false,smoothFactor:.4}));
 }
 const hit=add(L.polyline(paths,{weight:20,opacity:0}));
 hit.bindTooltip(info.name,{sticky:true}).on('click',()=>choose(route));
 const markers=stops.map(({point,name},i)=>{
  const end=i===0||i===stops.length-1;
  const m=add(L.circleMarker(point,{color:'#143b3a',weight:end?3:2.5,fillColor:'white',fillOpacity:1,radius:end?6:4.5}));
  m.on('click',()=>choose(route,point));
  return {m,name,end};
 });
 route.labels=reserve=>{
  for(const [i,{m,name,end}] of markers.entries()){
   const direction=i%2?'right':'left';
   const show=map.getZoom()>=12||(end&&map.getZoom()>=7)||(routes.size===1&&map.getZoom()>=10);
   const visible=show&&reserve(m.getLatLng(),name,direction);
   if(visible!==m.getTooltip()?.options.permanent){
    m.unbindTooltip().bindTooltip(name,{permanent:visible,direction,className:'station'});
   }
  }
 };
 const entry=document.createElement('button');
 entry.innerHTML='<i class="symbol"></i><strong></strong><span></span><small></small>';
 entry.querySelector('strong').textContent=info.name;
 entry.querySelector('span').textContent=distance;
 entry.querySelector('span').title=measure;
 entry.querySelector('small').textContent=[ends,count].filter(Boolean).join(' · ');
 entry.onclick=()=>choose(route);
 route.entry=entry;
 el('directory').append(entry);
 routes.set(info.id,route);
 overview.addLayer(group);
}
function refreshLabels(){
 if(atlases.has(current?.atlas))return;
 // Labels keep the same relative positions when panning. Recheck only on zoom or route changes.
 const occupied=[];
 function reserve(point,name,direction){
  if(current||routes.size===1)return true;
  const {x,y}=map.latLngToLayerPoint(point);
  const width=Array.from(name).length*14+18;
  const left=direction==='right'?x+6:x-width-6;
  if(occupied.some(b=>Math.abs(b.y-y)<26&&left<b.right&&left+width>b.left))return false;
  occupied.push({left,right:left+width,y});
  return true;
 }
 for(const r of routes.values())if(!current||current===r)r.labels(reserve);
}
map.on('zoomend',refreshLabels);

function showBasic(route){
 route.group.addTo(map);
 if(route.stops.length){
  const select=document.createElement('select');
  select.setAttribute('aria-label','按车站定位');
  select.add(new Option('按车站定位',''));
  route.stops.forEach((s,i)=>select.add(new Option(s.name,i)));
  select.onchange=()=>{if(select.value!=='')map.setView(route.stops[select.value].point,15)};
  el('tools').append(select);
 }
 refreshLabels();
 return ()=>route.group.remove();
}
function choose(route,point){
 if(current===route)return;
 saveView();
 const url=new URL(location.href);
 url.hash=route?'route-'+route.id:'';
 history.pushState(null,'',url);
 render(route,{point});
}
function render(route,options={}){
 restoring=true;
 try{
  showRoute(route,{...options,view:readView()});
 }finally{
  restoring=false;
  saveView();
 }
}
function showRoute(route,options){
 if(!current&&route)overviewFolded=main.classList.contains('fold');
 const old=current;
 map.closePopup();
 dispose?.();
 dispose=null;
 overview.remove();
 context.clearLayers();
 current=route;
 el('tools').replaceChildren();
 el('back').hidden=el('detail').hidden=!route;
 el('networkTitle').hidden=el('directory').hidden=!!route;
 el('networkLegend').hidden=!!route||!el('networkLegend').childElementCount;
 main.classList.toggle('selected',!!route);
 el('contents').scrollTop=0;
 fold(!route&&overviewFolded);
 const title=route?'查看全线':'查看全部线路';
 el('fit').title=title;
 el('fit').setAttribute('aria-label',title);
 if(options.satellite)selectBase(imagery);
 else selectBase(base);
 if(options.view)map.setView(options.view.center,options.view.zoom,{animate:false,reset:true});
 if(!route){
  overview.addTo(map);
  if(!options.view)fitNetwork();
  refreshLabels();
  if(old&&!main.classList.contains('fold')){
   old.entry.focus({preventScroll:true});
   old.entry.scrollIntoView({block:'nearest'});
  }
  return;
 }
 for(const other of routes.values())if(other!==route)context.addLayer(other.muted);
 el('routeName').textContent=route.name;
 el('endpoints').textContent=route.ends;
 el('stats').title=route.measure;
 el('stats').textContent=[route.opened&&route.opened+' 年通车',route.count,route.distance,'WGS84'].filter(Boolean).join(' · ');
 const kml=route.detailKml||route.kml;
 el('save').hidden=!kml;
 if(kml){el('save').href=asset(kml);el('save').download=kml}
 const formats=el('formats');
 formats.replaceChildren();
 el('downloads').open=false;
 for(const [label,file] of [['沪杭段里程CSV',route.guide],['甬曹段里程CSV',route.yongcao],['GPX',route.gpx],['GeoJSON',route.geojson],['连续主线KML',route.detailKml&&route.kml]]){
  if(!file)continue;
  const a=document.createElement('a');
  a.textContent=label;
  a.href=asset(file);
  a.download=file;
  formats.append(a);
 }
 el('downloads').hidden=!formats.childElementCount;
 const prepare=atlases.get(route.atlas);
 if(prepare){
  el('tools').append(el('atlas').content.cloneNode(true));
  legend(el('legend'),route.data.features);
  const data=prepare({map,el,data:route.data,shared:routes.get('sujia')?.data,regional:routes.get('huhangyong')?.data});
  const routeLayers={
   rail:{title:route.name,z:routeOrder.rail,opacity:90,locate:()=>el('all').click()},
   context:{title:'其他路线',z:routeOrder.context,opacity:100,locate:()=>{
    const bounds=context.getBounds();
    if(bounds.isValid())fit(bounds);
   }}
  };
  dispose=openAtlas({map,el,warn,fit,routeLayers,baseNote,setOnline:enabled=>selectBase(base,enabled),data,grades,primaryMaps:route.primaryMaps,...options});
 }else dispose=showBasic(route);
 resizeMap();
 if(!options.link&&!options.view&&!options.point)fit(route.group.getBounds());
 el('routeName').focus({preventScroll:true});
}
el('back').onclick=()=>choose(null);
function navigate(){
 const [link,key,background,baseLayer]=location.hash.slice(1).split('-');
 if(link==='route'&&routes.has(key))return render(routes.get(key));
 if(link==='hhy'&&routes.has('huhangyong')){
  return render(routes.get('huhangyong'),{link:key==='banks'?'east':key,key:background,bookmark:key,
   background:baseLayer,satellite:baseLayer==='satellite'});
 }
 // Old sheet, station and landmark bookmarks select the Sujia atlas directly.
 if(routes.has('sujia')&&['joint','ten','tenk','modern','satellite','h7','h16','city','ams','mix'].includes(link)){
  return render(routes.get('sujia'),{link,key,background,satellite:link==='satellite'||background==='satellite'});
 }
 render(null);
}
async function json(url){
 const response=await fetch(asset(url));
 if(!response.ok)throw Error(url+' '+response.status);
 return response.json();
}
async function start(){
 const [list,palette]=await Promise.all([json('routes.json'),json('grades.json')]);
 grades=palette;
 const files=await Promise.allSettled(list.map(r=>json(r.src)));
 const unavailable=[];
 files.forEach((result,i)=>{
  try{
   if(result.status==='rejected')throw result.reason;
   createRoute(list[i],result.value);
  }catch(error){console.error(error);unavailable.push(list[i].name)}
 });
 if(!routes.size)throw Error('没有可显示的线路');
 legend(el('networkLegend'),[...routes.values()].flatMap(r=>r.data.features));
 el('count').textContent=routes.size+' 条';
 navigate();
 window.addEventListener('popstate',navigate);
 if(unavailable.length)warn('未能加载 '+unavailable.join('、'));
}
start().catch(error=>{console.error(error);warn('地图数据加载失败，请刷新页面。')});
