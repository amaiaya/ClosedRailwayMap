// Adapt the route's evidence and additional sheets to the shared atlas.
export function prepareHuhangyong({map,data,shared}){
 const rasters={...shared?.rasters}, checks={...shared?.checks};
 const roles={fit:'拟合',check:'留出检查',probe:'存疑',satellite:'影像复核'};
 const observations=data.controls.map(p=>({
  layer:p.sheet.startsWith('t')?'joint':'ten',sheet:p.sheet.replace(/^t/,''),
  reference:p.feature.startsWith('U-2 · ')?'1964 年航照':'现代',
  name:p.sheet+' · '+p.feature+' · '+roles[p.role],
  mapped:[...p.old].reverse(),modern:[...p.now].reverse(),
  metres:Math.round(L.latLng(p.old).distanceTo(p.now))
 }));
 for(const id of ['joint','ten']){
  const dir='hhy-'+id, own=data.atlas.rasters[dir], common=rasters[id];
  const points=observations.filter(p=>p.layer===id);
  // Sheet numbers repeat across editions. Join observations within their own layer.
  const sheets=own.sheets.map(s=>({...s,observations:points.filter(p=>p.sheet===s.id)}));
  rasters[id]={parts:[{...own,dir},common].filter(Boolean),sheets:[...sheets,...(common?.sheets||[])]};
  checks[id]=[...points,...(checks[id]||[])];
 }
 addRegionalLayers(map,data,rasters,checks);
 observations.push(...checks.east);
 const features=data.features.map(({geometry,properties:p})=>{
  let properties;
  if(geometry.type==='LineString')properties={...p,label:p.name,detail:p.note};
  else if(p.key)properties=p;
  else {
   const km=p.guide_km;
   const distance=v=>v==null?'起点':v+'km';
   const yc=p.yongcao_km;
   const guide=km?'下行（上海北起）'+distance(km.down)+'<br>上行（闸口起）'+distance(km.up)+'<br>':
    yc?'宁波起 '+distance(yc.ningbo)+'<br>曹娥江起 '+distance(yc.caoejiang)+'<br>':'';
   const section=km?(p.variant==='上海北进路'?'上海北进路':['sh','lh'].includes(p.id)?'上海南进路':'新龙华至闸口'):'钱塘江以南及甬曹段';
   properties={...p,section,description:guide+p.kind+' · '+p.note,
   left:['sh','nb','ce','sj'].includes(p.id),
   labelZoom:['sh','shb','nb','hz','jx','sx','yy'].includes(p.id)?0:['sj','xs','bg','xsj','lp','cc'].includes(p.id)?10:p.id==='ce'?14:12};
  }
  return {geometry,properties};
 });
 function bookmark({locations,fit,link,key,layers,selectSheet,view}){
  if((link==='ten'&&key==='hengtang')||(link==='joint'&&key==='hongjia')){
   const river=link==='ten';
   const sheet=rasters[link].sheets.find(s=>s.id===(river?'090':'089'));
   if(!sheet)return false;
   const {input}=layers.entries.get(link);
   input.value=river?47:100;
   input.oninput();
   selectSheet(sheet);
   if(!view)map.setView(river?[30.33413,120.21290]:[30.82298,120.86065],river?16:17,{animate:false});
   return true;
  }
  if(link==='ten'&&key==='gaotan'){
   const pond=observations.find(p=>p.sheet==='101'&&p.name.includes('高潭葫芦形水塘'));
   if(!pond)return false;
   for(const [id,value] of [['u2',100],['ten',50]]){
    layers.show(id);
    const {input}=layers.entries.get(id);
    input.value=value;
    input.oninput();
   }
   selectSheet(rasters.ten.sheets.find(s=>s.id==='101'));
   if(!view)map.setView([...pond.modern].reverse(),17,{animate:false});
   return true;
  }
  if(view)return false;
  if(link==='banks')fit(['ce','ceyard','bridge','bg','bgpark'].map(id=>locations.get(id).getLatLng()));
  else if(link==='port')map.setView(locations.get('sh').getLatLng(),16,{animate:false});
  else return false;
  return true;
 }
 const mileage=[{
  columns:['下行 · 上海北起','上行 · 闸口起'],
  source:'滬杭甬路旅行指南，1933 年，第 2 页',
  href:'https://upload.wikimedia.org/wikipedia/commons/1/1d/NLC511-13056443-69207_滬杭甬路旅行指南.pdf#page=23',
  values:p=>p.guide_km&&[p.guide_km.down??'起点',p.guide_km.up??'起点']
 },{
  columns:['距宁波','距曹娥江'],
  source:'大上海指南，1936 年，第 65–66 页',
  href:'https://upload.wikimedia.org/wikipedia/commons/d/da/NLC511-13056447-69209_大上海指南.pdf#page=91',
  rows:data.yongcao,
  values:p=>[p.ningbo??'起点',p.caoejiang??'起点']
 }];
 return {...shared,shore:null,features,rasters,checks,observations,bookmark,mileage};
}

// Keep the Sujia sheet directory and checks, with the regional maps available in More.
export function prepareSujia({map,data,regional}){
 if(!regional)return data;
 const rasters={...data.rasters},checks={...data.checks};
 addRegionalLayers(map,regional,rasters,checks);
 return {...data,rasters,checks};
}

function addRegionalLayers(map,data,rasters,checks){
 // Keep the actual image dates separate from the release date of the tile service.
 rasters.u2={
  xyz:'https://gis.sinica.edu.tw/hangzhou/file-exists.php?img=airphoto_hangzhou_u2-png-{z}-{x}-{y}',
  bounds:[[30.1713039,120.029864],[30.3528771,120.2481351]],minNativeZoom:12,maxNativeZoom:17};
 rasters.wb={
  xyz:'https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/10/{z}/{y}/{x}',
  bounds:[[30.198,120.132],[30.211,120.158]],minNativeZoom:14,maxNativeZoom:17};
 const references={plan:'现代地形及街道',khf:'1964 年航照',kha:'1964 年航照'};
 for(const [id,overlay] of Object.entries(data.atlas.qiantang)){
  const {src,bounds}=overlay;
  rasters[id]={src,bounds,reference:references[id]};
  checks[id]=overlay.checks.map(p=>({...p,layer:id}));
 }
 const overview=data.atlas.chih;
 rasters.chih={...overview,referenceZoom:12,reference:'项目站位'};
 checks.chih=overview.checks.map(p=>({...p,layer:'chih'}));
 const hc=data.hangcao;
 rasters.hangcao={bounds:hc.bounds,referenceZoom:15,reference:'现代河道',parts:hc.parts};
 checks.hangcao=hc.checks.map(p=>({...p,layer:'hangcao'}));
 const city=data.ningbo;
 rasters.ningpo={src:city.src,bounds:city.bounds,reference:'现代街道和河岸'};
 checks.ningpo=city.checks.map(p=>({...p,layer:'ningpo'}));
 const east=data.atlas.east;
 checks.east=data.eastChecks.map(p=>{
  const sheet=east.find(r=>L.latLngBounds(r.bounds).contains([...p.mapped].reverse()));
  return {...p,layer:'east',sheet:sheet.id,name:sheet.id+' · '+p.name+' · 留出检查'};
 });
 rasters.east={parts:east,sheets:east.map(r=>({
  id:r.id,grid:r.id,name:r.name,corners:r.bounds,observations:checks.east.filter(p=>p.sheet===r.id)
 }))};
 const {origin:[x,y,z],shift:[dx,dy],columns,rows}=data.shanghai;
 const corner=(i,j)=>map.unproject([256*i+dx,256*j+dy],z);
 const parts=[];
 const cols=Array.from({length:columns},(_,k)=>x-4+k).sort((a,b)=>Math.abs(a-x-1)-Math.abs(b-x-1));
 for(const i of cols)for(let j=y;j<y+rows;j++){
  const src='https://gis.sinica.edu.tw/shanghai/file-exists.php?img=Shanghai_10K_1935_3-png-'+z+'-'+i+'-'+j;
  parts.push({src,bounds:[corner(i,j),corner(i+1,j+1)]});
 }
 rasters.port={parts,bounds:[corner(x-4,y),corner(x-4+columns,y+rows)]};
 const names={'ams.webp':'上海西部、杭州','nh51-9.webp':'慈谿 · 甬曹段','nh51-10.webp':'鄞县 · 宁波江北'};
 const ams=[rasters.ams,...data.atlas.ams].filter(Boolean);
 rasters.ams={parts:ams,sheets:ams.map(r=>{
  const id=r.src.split('.')[0];
  return {id,grid:id,name:names[r.src],corners:r.bounds};
 })};
}
