import {openSujia} from './sujia.js';

const el=id=>document.getElementById(id);
const main=document.querySelector('main');
const map=L.map('map',{minZoom:2,maxZoom:19,zoomAnimation:false,zoomControl:false});
L.control.zoom({position:'topright',zoomInTitle:'放大',zoomOutTitle:'缩小'}).addTo(map);
L.control.scale({imperial:false}).addTo(map);
map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
for(const [id,z] of Object.entries({lower:310,history:320,rail:390})){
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

const routes=new Map(), overview=L.featureGroup();
let current=null, dispose=null, previousView=null;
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
 map.invalidateSize({animate:false});
}
el('collapse').onclick=()=>fold(!main.classList.contains('fold'));
el('fit').onclick=()=>current?fit(current.group.getBounds()):fitNetwork();
map.on('zoomend',()=>{el('level').value='z'+map.getZoom()});
new ResizeObserver(()=>map.invalidateSize({animate:false})).observe(el('map'));

function createRoute(info,data){
 const paths=[],stops=[];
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
   for(let i=1;i<path.length;i++)length+=path[i-1].distanceTo(path[i]);
   paths.push(path);
  }
 }
 if(!paths.length)throw Error(info.id+' 缺少线路');
 const km=info.km??modelKm??(length/1000).toFixed(2);
 const ends=info.endpoints||(stops.length>1?stops[0].name+' — '+stops.at(-1).name:'');
 const group=L.featureGroup();
 const route={...info,data,km,ends,stops,group};
 const add=layer=>layer.addTo(group);
 add(L.polyline(paths,{color:'white',weight:8,interactive:false}));
 add(L.polyline(paths,{color:info.color,weight:4.5,interactive:false,smoothFactor:.4}));
 const hit=add(L.polyline(paths,{weight:20,opacity:0}));
 hit.bindTooltip(info.name,{sticky:true}).on('click',e=>choose(route,e.latlng));
 const markers=stops.map(({point,name},i)=>{
  const end=i===0||i===stops.length-1;
  const m=add(L.circleMarker(point,{color:info.color,weight:end?3:2.5,fillColor:'white',fillOpacity:1,radius:end?6:4.5}));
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
 entry.style.setProperty('--route',info.color);
 entry.querySelector('strong').textContent=info.name;
 entry.querySelector('span').textContent=km+' km';
 entry.querySelector('small').textContent=[ends,stops.length&&stops.length+' 站'].filter(Boolean).join(' · ');
 entry.onclick=()=>choose(route);
 route.entry=entry;
 el('directory').append(entry);
 routes.set(info.id,route);
 overview.addLayer(group);
}
function refreshLabels(){
 if(current?.atlas==='sujia')return;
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
 history.pushState(null,'','#route-'+route.id);
 render(route,{point});
}
function render(route,options={}){
 if(!current&&route&&map.getZoom()!==undefined){
  previousView={center:map.getCenter(),zoom:map.getZoom(),fold:main.classList.contains('fold')};
 }
 const old=current;
 map.closePopup();
 dispose?.();
 dispose=null;
 overview.remove();
 current=route;
 el('tools').replaceChildren();
 el('back').hidden=el('detail').hidden=!route;
 el('networkTitle').hidden=el('directory').hidden=!!route;
 main.classList.toggle('selected',!!route);
 el('contents').scrollTop=0;
 fold(!route&&!!previousView?.fold);
 const title=route?'查看全线':'查看全部线路';
 el('fit').title=title;
 el('fit').setAttribute('aria-label',title);
 if(options.satellite)selectBase(imagery);
 else selectBase(base);
 if(!route){
  overview.addTo(map);
  if(previousView)map.setView(previousView.center,previousView.zoom,{animate:false});
  else fitNetwork();
  refreshLabels();
  previousView=null;
  if(old&&!main.classList.contains('fold')){
   old.entry.focus({preventScroll:true});
   old.entry.scrollIntoView({block:'nearest'});
  }
  return;
 }
 el('routeName').textContent=route.name;
 el('endpoints').textContent=route.ends;
 el('stats').textContent=[route.opened&&route.opened+' 年通车',route.stops.length&&route.stops.length+' 站',route.km+' km','WGS84'].filter(Boolean).join(' · ');
 el('save').hidden=!route.kml;
 if(route.kml)el('save').href=el('save').download=route.kml;
 if(route.atlas==='sujia'){
  el('tools').append(el('sujia').content.cloneNode(true));
  dispose=openSujia({map,el,warn,fit,baseNote,setOnline:enabled=>selectBase(base,enabled),data:route.data,...options});
 }else dispose=showBasic(route);
 map.invalidateSize({animate:false});
 if(!options.link){
  if(!options.point)fit(route.group.getBounds());
  else if(!map.getBounds().pad(-.05).contains(options.point))map.panTo(options.point,{animate:false});
 }
 el('routeName').focus({preventScroll:true});
}
el('back').onclick=()=>{
 history.pushState(null,'',location.pathname+location.search);
 render(null);
};
function navigate(){
 const [link,key,background]=location.hash.slice(1).split('-');
 if(link==='route'&&routes.has(key))return render(routes.get(key));
 // Old sheet, station and landmark bookmarks select the Sujia atlas directly.
 if(routes.has('sujia')&&['joint','ten','tenk','modern','satellite','h7','h16','city','ams','mix'].includes(link)){
  return render(routes.get('sujia'),{link,key,background,satellite:link==='satellite'||background==='satellite'});
 }
 render(null);
}
async function json(url){
 const response=await fetch(url);
 if(!response.ok)throw Error(url+' '+response.status);
 return response.json();
}
async function start(){
 const list=await json('routes.json');
 const files=await Promise.allSettled(list.map(r=>json(r.src)));
 const unavailable=[];
 files.forEach((result,i)=>{
  try{
   if(result.status==='rejected')throw result.reason;
   createRoute(list[i],result.value);
  }catch(error){console.error(error);unavailable.push(list[i].name)}
 });
 if(!routes.size)throw Error('没有可显示的线路');
 el('count').textContent=routes.size+' 条';
 navigate();
 window.addEventListener('hashchange',navigate);
 if(unavailable.length)warn('未能加载 '+unavailable.join('、'));
}
start().catch(error=>{console.error(error);warn('地图数据加载失败，请刷新页面。')});
