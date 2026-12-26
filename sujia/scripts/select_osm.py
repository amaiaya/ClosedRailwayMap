"""Create the local derivative used by audit.py, with the two extract_osm.py JSONL files in cwd."""
import json,sys
from geometry import ROOT
ids={322898479,499001241,651959751,766517130,1002143684,1002838580,1109708736,1109711844,1110081086,1110081088,1180252797,1324086666,1491251085,1491251095,1546883826,1063367700,347401105,148701483}
result={}
for p in ['jiangsu','zhejiang']:
    for s in open(p+'.jsonl',encoding='utf8'):
        i,t,g=json.loads(s)
        if len(g)<2:continue
        n=t.get('name','')
        x,y=g[len(g)//2]
        if (i in ids or (n in ('东环路','东环快速路','京沪线') and 31.26<y<31.343 and x<120.66)
            or (n in ('沪昆线','东方路') and 30.758<y<30.806 and .745<x-120<.78)
            or n in ('京杭大运河','中和桥','盛泽大道','如意路','如意新村','北环东路','盛虹小区','干将东路','尹山大桥','环湖路如意桥')):
            result[i]=[t,g]
assert ids<=result.keys()
(ROOT/'maps/osm.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n',encoding='utf8')
