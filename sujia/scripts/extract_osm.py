import osmium as o,sys,json
p=sys.argv[1]; f=open(p+'.jsonl','w')
def inside(l):
 return l.valid() and 120.58<l.lon<120.81 and 30.73<l.lat<31.36
for a in o.FileProcessor(p+'.pbf').with_locations('flex_mem').with_filter(o.filter.EntityFilter(o.osm.NODE|o.osm.WAY)).with_filter(o.filter.KeyFilter('name','railway','highway','waterway','water','natural','bridge')):
 if a.is_way():
  if not a.nodes or not (inside(a.nodes[0].location) or inside(a.nodes[-1].location) or inside(a.nodes[len(a.nodes)//2].location)):continue
  g=[(n.lon,n.lat) for n in a.nodes if n.location.valid()]
 else:
  if not inside(a.location):continue
  g=[(a.lon,a.lat)]
 print(json.dumps([a.id,{k:v for k,v in a.tags if k in ['name','ref','railway','waterway','highway','water','natural','bridge','usage','place','building','historic','amenity','landuse','service']},g],ensure_ascii=False),file=f)
