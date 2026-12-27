// Keep Leaflet panes in the same groups and order as the layer list.
// A group's opacity applies once to its composited pixels, including overlaps.
export function layerPanel({map,el,historical,raster,catalog,routeLayers,primaryMaps,activate,inView}){
 const panel=el('layerPanel'), stack=el('layers'), entries=new Map();
 const root=map.getPane('history')||map.createPane('history');
 root.style.zIndex=350;
 root.style.pointerEvents='none';
 const up=el('layerUp'),down=el('layerDown'),group=el('makeGroup'),split=el('splitGroup');
 let current,serial=0,picking=false,muted=false;
 const leaves=()=>[...stack.querySelectorAll('[data-layer]')];
 function shown(block){
  return visible(block)&&(!muted||block.route);
 }
 function visible(block){
  return block.enabled&&(!parent(block)||parent(block).enabled);
 }
 // Hidden or off-screen scans stay in the catalogue, not on the map.
 function syncMap(){
  if(map.getZoom()===undefined)return;
  const bounds=map.getBounds();
  for(const [id,entry] of entries){
   if(entry.block.route)continue;
   if(shown(entry.block)&&inView(id,bounds)){
    entry.layer??=raster(id,'atlas-'+id);
    if(!historical.hasLayer(entry.layer))historical.addLayer(entry.layer);
   }else if(entry.layer&&historical.hasLayer(entry.layer)){
    historical.removeLayer(entry.layer);
   }
  }
 }
 map.on('moveend',syncMap);
 const master=el('allOpacity');
 master.oninput=()=>{
  root.style.opacity=master.value/100;
  root.hidden=master.value==='0';
  el('allPercent').value=master.value+'%';
 };
 master.oninput();
 function list(container=stack){return [...container.children]}
 function folder(block){return block?.querySelector(':scope > .members')}
 function parent(block){return block?.parentElement?.closest('.layerBlock')}
 function refresh(){
  const sync=(container,pane)=>{
   const blocks=list(container);
   blocks.forEach((block,i)=>{
    const part=block.pane;
    if(part.parentNode!==pane)pane.append(part);
    part.style.zIndex=blocks.length-i;
    const items=folder(block);
    const enabled=items?list(items).some(shown):shown(block);
    block.eye.setAttribute('aria-pressed',enabled);
    part.hidden=!enabled||part.style.opacity==='0';
    if(block.route)routeLayers[block.dataset.layer].visibility?.(enabled);
    if(items){
     block.count.textContent=items.childElementCount;
     sync(items,part);
    }
   });
  };
  sync(stack,root);
  syncMap();
  el('modern').setAttribute('aria-pressed',muted);
  el('modern').textContent=muted?'恢复旧图':'仅现代底图';
  panel.classList.toggle('picking',picking);
  const top=leaves();
  group.textContent=picking?'确定编组':'编组';
  group.disabled=picking?top.filter(b=>b.pick.checked).length<2:top.length<2;
  split.textContent=picking?'取消':'解组';
  split.disabled=!picking&&!folder(current)&&!parent(current);
  up.disabled=picking||!(current?.previousElementSibling||parent(current));
  down.disabled=picking||!(current?.nextElementSibling||parent(current));
  el('groupHint').hidden=!picking;
 }
 function select(block){
  if(!block||picking)return;
  // Keep the clicked control still when the preceding citation closes.
  const previousTop=block.getBoundingClientRect().top;
  current?.firstElementChild.classList.remove('chosen');
  current=block;
  block.firstElementChild.classList.add('chosen');
  const delta=block.getBoundingClientRect().top-previousTop;
  if(delta)el('contents').scrollTop+=delta;
  refresh();
  const id=block.dataset.layer||list(folder(block)).find(b=>b.enabled)?.dataset.layer||block.querySelector('[data-layer]').dataset.layer;
  activate(muted?'modern':id);
 }
 function clearEmpty(){
  for(const block of list()){
   if(folder(block)?.childElementCount===0){block.pane.remove();block.remove()}
  }
 }
 function relocate(block,container,before){
  if(!folder(block)&&container!==block.parentNode){
   block.enabled=visible(block);
   const dest=container.closest('.folder');
   if(dest&&!dest.enabled&&block.enabled)enableOnly(dest,block);
  }
  container.insertBefore(block,before);
  clearEmpty();
  select(block);
 }
 function move(step){
  const sibling=step<0?current.previousElementSibling:current.nextElementSibling;
  const holder=parent(current);
  if(sibling)relocate(current,current.parentNode,step<0?sibling:sibling.nextElementSibling);
  else if(holder)relocate(current,stack,step<0?holder:holder.nextElementSibling);
 }
 up.onclick=()=>move(-1);
 down.onclick=()=>move(1);
 function drag(handle,block){
  handle.onpointerdown=e=>{
   if(picking||e.button!==0)return;
   e.preventDefault();
   handle.setPointerCapture(e.pointerId);
   let drop;
   function clear(){
    drop?.row.removeAttribute('data-drop');
    drop=null;
   }
   handle.onpointermove=event=>{
    clear();
    const row=document.elementFromPoint(event.clientX,event.clientY)?.closest('.layerRow');
    if(!row||block.contains(row))return;
    let target=row.parentNode;
    if(folder(block)&&parent(target))target=parent(target);
    const rect=row.getBoundingClientRect(),y=(event.clientY-rect.top)/rect.height;
    const inside=!folder(block)&&folder(target)&&y>.22&&y<.78;
    const pos=inside?'inside':y<.5?'before':'after';
    row.dataset.drop=pos;
    drop={row,target,pos};
   };
   handle.onlostpointercapture=()=>{clear();handle.onpointermove=null};
   handle.onpointerup=()=>{
    if(!drop){select(block);return}
    const {target,pos}=drop;
    clear();
    if(pos==='inside'){
     const items=folder(target);
     target.fold.setAttribute('aria-expanded',true);
     items.hidden=false;
     relocate(block,items,items.firstChild);
    }else relocate(block,target.parentNode,pos==='before'?target:target.nextElementSibling);
   };
  };
 }
 function enableOnly(group,block){
  group.enabled=true;
  for(const child of list(folder(group)))child.enabled=child===block;
 }
 function toggle(block){
  const holder=parent(block);
  const references=folder(block)?list(folder(block)).some(b=>!b.route):!block.route;
  const restoring=muted&&references;
  if(folder(block)){
   const members=list(folder(block));
   const any=members.some(b=>b.enabled);
   block.enabled=restoring||!block.enabled||!any;
   if(!any)for(const child of members)child.enabled=true;
  }else if(holder&&!holder.enabled)enableOnly(holder,block);
  else block.enabled=restoring||!block.enabled;
  if(references)muted=false;
  select(block);
 }
 function cite(id,sheet){
  const link=entries.get(id)?.block.citation;
  if(!link)return;
  const {author,file,date,url,credit}=catalog[id];
  const detail=sheet?.citation;
  const text=detail?file+'·'+detail.title:file;
  link.textContent=[author,text,detail?detail.date:date].join('，');
  // Use the institution's catalogue on every host, including the local service.
  link.href=detail?.url||url;
  if(credit)link.title=credit;
 }
 function create(id,name,pane,value,isGroup=false){
  const block=document.createElement('div');
  block.className='layerBlock';
  block.pane=pane;
  block.enabled=true;
  block.route=Object.hasOwn(routeLayers,id);
  if(!isGroup)block.dataset.layer=id;
  const row=document.createElement('div');
  row.className='layerRow';
  row.innerHTML='<span class="grip" title="拖动排序">⠿</span><input class="pick" type="checkbox">'+
   '<button class="eye" aria-pressed="true"><svg viewBox="0 0 24 24"><path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3"/><path class="slash" d="M3 3L21 21"/></svg></button>'+
   '<button class="layerName"></button><input type="range" min="0" max="100"><output></output><button class="layerAction"></button>';
  block.append(row);
  const [grip,pick,eye,title,input,output,action]=row.children;
  block.pick=pick;
  pick.setAttribute('aria-label','编组选择'+name);
  pick.onchange=refresh;
  drag(grip,block);
  title.textContent=name;
  if(!isGroup)title.id=id;
  title.title='选择'+name;
  title.onclick=()=>{
   if(picking){pick.click();return}
   select(block);
   if(!isGroup)block.scrollIntoView({block:'nearest'});
  };
  eye.title='显示或隐藏'+name;
  eye.setAttribute('aria-label',eye.title);
  block.eye=eye;
  eye.onclick=()=>toggle(block);
  input.id='opacity-'+id;
  input.setAttribute('aria-label',name+'不透明度');
  output.htmlFor.add(input.id);
  input.value=value;
  input.oninput=()=>{
   output.value=input.value+'%';
   pane.style.opacity=input.value/100;
   pane.hidden=input.value==='0'||eye.getAttribute('aria-pressed')==='false';
  };
  input.onpointerdown=input.onfocus=()=>{if(block!==current)select(block)};
  input.oninput();
  if(isGroup){
   block.classList.add('folder');
   block.dataset.group=id;
   block.count=document.createElement('small');
   title.append(block.count);
   const items=document.createElement('div');
   items.className='members';
   block.append(items);
   block.fold=action;
   action.title='展开或折叠'+name;
   action.setAttribute('aria-expanded',true);
   action.onclick=()=>{
    items.hidden=!items.hidden;
    action.setAttribute('aria-expanded',!items.hidden);
    if(items.hidden&&parent(current)===block)select(block);
   };
  }else{
   if(!block.route){
    const link=document.createElement('a');
    link.className='layerSource';
    link.id='source-'+id;
    link.target='_blank';
    link.rel='noopener noreferrer';
    title.setAttribute('aria-describedby',link.id);
    block.citation=link;
    block.append(link);
   }
   action.innerHTML='<svg viewBox="0 0 24 24"><path d="M8 4H4v4m12-4h4v4M4 16v4h4m12-4v4h-4"/><circle cx="12" cy="12" r="3"/></svg>';
   action.title='定位'+name;
   action.onclick=()=>{
    show(id);
    if(block.route)routeLayers[id].locate();
    else el('full').click();
   };
  }
  action.setAttribute('aria-label',action.title);
  return {block,input};
 }
 group.onclick=()=>{
  if(!picking){
   picking=true;
   for(const block of leaves())block.pick.checked=block===current;
   refresh();return;
  }
  picking=false;
  const members=leaves().filter(b=>b.pick.checked);
  const pane=L.DomUtil.create('div','leaflet-pane');
  const {block}=create('group'+(++serial),'组 '+serial,pane,100,true);
  stack.insertBefore(block,parent(members[0])||members[0]);
  for(const child of members)child.enabled=visible(child);
  folder(block).append(...members);
  clearEmpty();
  select(block);
 };
 split.onclick=()=>{
  if(picking){picking=false;refresh();return}
  const block=folder(current)?current:parent(current);
  const members=list(folder(block));
  for(const child of members)child.enabled=visible(child);
  block.before(...members);
  clearEmpty();
  select(members[0]);
 };
 function buildGroup(id,name,ids,enabled,expanded,only){
  if(!ids.length)return;
  const {block}=create(id,name,L.DomUtil.create('div','leaflet-pane'),100,true);
  stack.append(block);
  block.enabled=enabled;
  folder(block).hidden=!expanded;
  block.fold.setAttribute('aria-expanded',expanded);
  for(const key of ids){
   const paneName='atlas-'+key;
   const pane=map.getPane(paneName)||map.createPane(paneName,root);
   const item=create(key,catalog[key].title,pane,only==='mix'&&key==='h7'?100:80);
   if(only&&enabled)item.block.enabled=only==='mix'?['h16','h7'].includes(key):key===only;
   entries.set(key,item);
   cite(key);
   folder(block).append(item.block);
  }
 }
 function clear(){
  historical.clearLayers();
  // The network keeps these panes and their SVG renderers across route switches.
  for(const [id,route] of Object.entries(routeLayers)){
   const pane=map.getPane(id);
   map.getPane('mapPane').append(pane);
   pane.style.zIndex=route.z;
   pane.style.removeProperty('opacity');
   pane.hidden=false;
  }
  root.replaceChildren();
  entries.clear();
  stack.replaceChildren();
  current=null;
  serial=0;
  picking=false;
 }
 function reset(initial){
  clear();
  master.value=100;
  master.oninput();
  const main=primaryMaps.filter(id=>Object.hasOwn(catalog,id));
  const other=Object.keys(catalog).filter(id=>!main.includes(id));
  muted=initial==='modern';
  const only=muted?null:initial;
  const target=only==='mix'?'h16':only||main[0]||other[0];
  const secondary=other.includes(target);
  for(const [id,route] of Object.entries(routeLayers)){
   const item=create(id,route.title,map.getPane(id),route.opacity);
   entries.set(id,item);
   stack.append(item.block);
  }
  buildGroup('primary','重要参考',main,!secondary,!secondary,only);
  buildGroup('other','其他参考',other,secondary,secondary,only);
  select(entries.get(target).block);
 }
 function show(id){
  picking=false;
  const {block}=entries.get(id);
  if(!block.route)muted=false;
  const holder=parent(block);
  if(holder){
   if(!holder.enabled)enableOnly(holder,block);
   folder(holder).hidden=false;
   holder.fold.setAttribute('aria-expanded',true);
  }
  block.enabled=true;
  select(block);
 }
 el('restoreLayers').onclick=()=>reset();
 el('modern').onclick=()=>{
  picking=false;
  muted=!muted;
  select(current);
 };
 return {entries,show,cite,reset,clear(){map.off('moveend',syncMap);clear()}};
}
