"""Offline build of investigation layers. Coordinates always use lon,lat."""
import csv
from decimal import Decimal
import json
from collections import defaultdict

import numpy as np
from shapely.geometry import LineString, Point
from pyproj import Transformer, Geod
import maps
import east as historic
import ningbo
import hangcao
from math import atan, degrees, pi, sinh, hypot
from pathlib import Path
from statistics import median
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
grades = json.loads((ROOT.parent/'resources/grades.json').read_text('utf8'))
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
# Local pixel origins are NW tile corners in XYZ, not coordinates in the scan.
origins = {
    'sh': (54883, 26782, 16), 'hz': (27317, 13497, 15), 'cz': (27321, 13492, 15),
    'xs': (109316, 54003, 17), 'sx': (54716, 27033, 16),
    'ce': (54770, 27036, 16), 'yy': (27409, 13512, 15),
    'bg': (109544, 54068, 17), 'cc': (54874, 27042, 16),
    'nb': (219584, 108245, 18),
}
def ll(grid, x, y):
    a, b, z = origins[grid]
    u, v = (a+x/256)/2**z, (b+y/256)/2**z
    return [round(360*u-180, 6), round(degrees(atan(sinh(pi*(1-2*v)))), 6)]

# Four local road ties. Check the outlying junctions separately.
ties = [(365,275,348,284), (481,172,462,183), (310,325,305,326), (548,205,535,208)]
dx, dy = [median(t[i+2]-t[i] for t in ties) for i in (0,1)]
for u,v,x,y in ties + [(255,73,266,107),(177,101,183,133)]:
    print((u,v), round(2.043*hypot(u+dx-x, v+dy-y),1), 'm')

def sh(x,y):
    # The port overlay uses this same street-based translation across all tiles.
    return ll('sh', x+dx, y+dy)

old_line='闸口站场'
crossing='大桥接线'
features = []
def feature(key, name, kind, note, coords, geom='Point'):
    features.append(dict(type='Feature', properties=dict(id=key, name=name, kind=kind, note=note),
                         geometry=dict(type=geom, coordinates=coords)))

def reference(key,name,kind,note,coords,**metadata):
    features.append(dict(type='Feature',properties=dict(key=key,name=name,label=name,kind=kind,note=note,**metadata),
                         geometry=dict(type='Point',coordinates=coords)))

site = sh(386,300)
feature('sh','上海南','站址','黄浦区南车站路穿过瞿溪路与中山南路之间的街块。点取旧股道束与车站路轴线相交处。1937 年 8 月 28 日被炸。',site)
reference('rh','日晖港过河处','推定','今瑞金南路、中山南路附近。港道已填，按旧图读过河位置，暂未确认桥台。',sh(-726,913))
feature('jx','嘉兴','推定','沿用苏嘉项目的嘉兴站推定点。两路接轨道岔尚待工程图核对。',[120.758551,30.765753])
feature('hz','杭州','推定','清泰门内城站，早期站表列杭州。按今城站站场估计，民国站房已毁。',ll('cz',465,407))
reference('qt','钱塘江大桥','桥址','1937 年 9 月铁路开通，12 月炸断。取现桥江中位置，与上虞的曹娥江铁路桥分列。',ll('hz',485,421),variant=crossing)
feature('xs','萧山','站址','萧西路旁的萧山西站一带。1934 年建桥计划图可见萧山县城及接线方案，不能据此确定 1937 年站房。今杭州南站为迁建站。',ll('xs',596,440))
# Centre of the small rectangular symbol immediately below the label, not the text or today's line.
reference('zjt','朱家潭站','图示站位',
          '铁道部杭曹段平面图 K217 与 K218 之间，站名暂读朱家潭。民国方志写作朱家潭，今新塘街道朱家坛村一带。1936、1937 年申报的设站表列吟龙。两者关系及建站、营业情况未证实。点位取图上小矩形，非实测站房。',
          hangcao.ll(hangcao.forward(complex(2459,1070))))
feature('sx','绍兴','推定','《绍兴县志》记绍兴站始建于 1937 年，1955 年重建。按车站路北端站区估计，民国站房位置待核。',ll('sx',551,506))
feature('ce','曹娥','推定','曹娥江西岸，按舜江西路旁货线分岔区粗估。1937 年始建站房位置待查，渡江路北侧后建站房另列参照。',ll('ce',395,265))
reference('ceyard','曹娥后期站房','参照','渡江路北侧。据上虞文物调查图 2.5-4 的红框取点。现存站房建于 1950 年代，未据此移动民国线路。',[120.867719,30.00561])
reference('bridge','曹娥江铁路桥','参照','取今铁路过江处。民国两次建桥中断，1955 年才通车。未确认早期桥墩与现桥的关系。',ll('ce',597,145))
feature('bg','百官','推定','曹娥江东岸，按浙江五万分一图 S3 百官站题注旁的矩形图符定位。1936 年时刻表另列距百官 2.09 公里的曹娥江站，站址未定。',historic.axis[3])
reference('bgpark','百官后期站场','参照','龙山西麓，公园路北侧文化广场。广场对应后来老站用地。1916 年职员录分别列百官和曹娥江，初建站房位置仍待核。',ll('bg',585,651))
for key,name,node,sheet,note in [
    ('wf','五夫',18.5,'S3','五夫镇东南，按站名旁过路线位估计。'),
    ('mz','马渚',31,'S4','镇北山坡外的站场，铁路绕过镇区。'),
    ('zt','丈亭',63.5,'S5','姚江以北，按站名下方加宽的股道估计。'),
    ('yj','叶家',71.5,'S6','按叶家站注记下方的股道取点。'),
    ('ht','洪塘',89.5,'S7','按洪塘聚落北侧铁路线估计，未能确定站房。')]:
    feature(key,name,'推定',note,historic.axis[node])
    features[-1]['properties']['source']='《沪宁沪杭甬铁路史料》第二卷及浙江五万分一图 '+sheet
feature('yy','余姚','推定','浙江五万分一图，余姚城北东西向铁路上的站场符号。图面比例尺有限，站房未定。',historic.axis[48])
feature('cc','慈谿','站址','宁波江北慈城，保黎南路西侧、地铁慈城站以西的老火车站区。战后重建，现存建筑年代需分辨。',ll('cc',632,310))
feature('nb','宁波','站址','江北区大庆南路与新马路交叉口旁。原站楼 2008 年拆除，取 2016 年原址复建的甬曹铁路宁波车站纪念馆。',ll('nb',630,804))

rail = [(386,300),(340,339),(290,382),(249,421),(210,468),(162,514),
        (123,545),(80,572),(13,608),(-91,656),(-192,699),(-351,754),
        (-395,767),(-456,787),(-531,818),(-632,866),(-726,913)]
def segment(key,name,grade,note,points,**metadata):
    coords=[[round(float(x),6),round(float(y),6)] for x,y in points]
    assert LineString(coords).is_simple, key
    feature(key,name,{'B':'图面可辨','C':'走廊推定','D':'待核'}[grade],note,coords,'LineString')
    features[-1]['properties'].update(grade=grade, stroke=grades[grade]['color'], **metadata, **{'stroke-width':4})

# Keep the track observations independent of the water observations.
grid=np.loadtxt(ROOT/'research/axis.txt')
axis=[maps.ll(p).tolist() for p in grid]
corridors=defaultdict(list)
with (ROOT/'research/corridors.csv').open() as f:
    for r in csv.DictReader(f):
        corridors[r['id']].append([float(r['lon']),float(r['lat'])])
def nearest(points,target):
    return min(range(len(points)),key=lambda i:hypot(*(np.array(points[i])-target)))
def cut(group,target):
    a=corridors[group]
    i=nearest(a,target)
    return a[:i+1],a[i:]

# These points identify the marked yard, not a surviving station building.
alignment=LineString(grid)
# Project yard centres onto segments, not just the nearest sampled vertex.
def project_yard(grid_point):
    return alignment.interpolate(alignment.project(Point(grid_point)))
for key,name,grid_point,note in [
    ('sj','松江',[14652,-1912],'联界图 t009 松江县城南缘的股道束，站场西侧接仓桥滩。'),
    ('fj','枫泾',[9372,1531],'按 t054 枫泾镇东南侧的加宽股道取点。'),
    ('js','嘉善',[7108,2416],'t076 嘉善县城图东缘，南字圩北侧的嘉善车站。取站前成束股道中部。')]:
    pos=project_yard(grid_point)
    feature(key,name,'推定',note+' 按图面股道投影，站房待查。',maps.ll(np.array(pos.coords[0])).round(6).tolist())
# A station name needs documentary evidence. Each position has a separate basis.
with (ROOT/'research/stations.csv').open(encoding='utf8') as src:
    for r in csv.DictReader(src):
        feature(r['id'],r['name'],'推定',r['note'],[float(r['lon']),float(r['lat'])])
        features[-1]['properties']['source']=r['source']

segment('sh_track','上海南站至日晖港','B','据 1935 年上海港图读取股道束中部。今中山南路、中山南一路一带，过港位置比站区更不确定。',[sh(*p) for p in rail])
a=corridors['longhua']
segment('rihui','日晖港西接线','D','港图西侧可见线路向西南弯转，到新日支线的接法待查。',
        [sh(*p) for p in [rail[-1],(-808,951),(-857,995),(-889,1048),(-953,1194)]]+[a[0]])
segment('longhua','新龙华至新桥西','C','按新日支线遗线和沪春、沪昆普速走廊推定。龙华一带多次改建，新桥西按图边走向接入。',
        cut('longhua',[121.319571,31.061238])[0]+[axis[0]])
segment('north_entry','上海北经梵王渡、徐家汇至新龙华站区','C',
        '指南列北站进路。中段参照今轨道交通三号线走廊，北站出站及新龙华站区接轨点待核。经上海南的主线里程不重复计入此段。',
        corridors['north_entry'],branch=True,variant='上海北进路')
i=nearest(grid,[14400,-1949])
j=nearest(grid,[9600,1414])
js=project_yard([7108,2416])
k=int(np.searchsorted(np.cumsum(np.linalg.norm(np.diff(grid,axis=0),axis=1)),alignment.project(js)))+1
axis.insert(k,maps.ll(np.array(js.coords[0])).tolist())
for key,title,note,pts in [
    ('songjiang','新桥西至松江城南','t001、002、009、010。沿老城南侧站场，未走松江南部新线。',axis[:i+1]),
    ('shihudang','仓桥滩经石湖荡至枫泾东','t016、017、025、033、034、043、044、045。按旧图过水方向和弯道读线。',axis[i:j+1]),
    ('fengjing','枫泾东至嘉善','t054、055、065、076。嘉善附近对照清绘图 047、046、045，区分铁路和并行道路。',axis[j:k+1]),
    ('jiaxing','嘉善经嘉兴至普明寺','t077、089、090、105、120、121、122。嘉兴段和苏嘉共用塘滙镇、嘉兴县治两幅图。',axis[k:])]:
    segment(key,title,'B','江浙联界图 '+note+' 图上可读走向，水系配准后仍有偏差。',pts)

c=corridors
segment('haining','嘉兴南至海宁','C','普明寺图南缘以南，参照沪昆普速走廊和硖石附近的沪杭铁路旧线记录。', [axis[-1]]+c['xiashi']+c['xiashi_old'])
# Local coordinates on the rectified H20 sheet. Water ties, overlays and
# traced geometry share maps.ll, even when the registration is revised.
# The station markers are estimates within the track bundles, not surveyed buildings.
yards={
    'zk':('闸口','按 1928 年清绘图取沿江站场中部。1934 年建桥计划图标有闸口。1968 年 11 月卫星片可辨站场，1968 至 1970 年间仍有知青列车从此发车。旧站房位置和拆除时间待考。'),
    'lp':('临平','取西茅桥以东图内可见的并行股道。往东缺幅，站房位置待核。'),
    'jq':('笕桥','按机场西侧「筧橋站」字样旁的股道束取点。笕桥曾迁址。'),
    'gsm':('艮山门','图标「艮山站」，取西北岔线与正线汇合处附近的股道束。'),
    'nxq':('南星桥','取「南星站」旁成束股道的中部，站房位置待核。'),
}
hz=defaultdict(list)
for r in maps.read(ROOT/'research/hangzhou.csv'):
    sheet=maps.atlases['ten'].frames[r['sheet']]
    local=np.array([float(r['x']),float(r['y'])])
    assert np.all(local>=0) and np.all(local<=[1200,940])
    pos=maps.ll(maps.hd.origin(sheet['grid'])+local).round(6).tolist()
    hz[r['section']].append(pos)
    key=r['station']
    if key:
        name,note=yards.pop(key)
        feature(key,name,'推定',note,pos)
        features[-1]['properties']['source']='《路政之研究》1920 年第 6 期、浙江清绘图 '+r['sheet']
        if key=='zk':
            features[-1]['properties']['variant']=old_line
            features[-1]['properties']['source']+='、1934 年《建桥计划书》图三、USGS CORONA DS1105-2231DF086 与 DA092、杭州网 2017-03-29'
assert not yards

# Keep joins outside the readable portion of each sheet. The cities' later
# approach tracks are only used in gaps, not to fit the historical maps.
lp,xq,jq,gs,nx,zk=(hz[k] for k in ('linping_town','xingqiao','jianqiao','genshan','nanxing','zhakou'))
segment('linping','海宁至临平东','C','参照沪昆普速走廊，临平镇图东缘以外的接法待核。',
        [c['xiashi_old'][-1]]+cut('linping',[120.361679,30.443096])[0]+lp[:1])
segment('linping_town','临平镇东至镇南','B','清绘图 076 临平镇。沿镇南的铁路向西南转弯，和北侧道路分开。',lp)
segment('linping_gap','临平镇南图间缺口','D','076 南缘与 080 东缘之间缺幅，仅连接两端的股道方向。',lp[-1:]+xq[:1])
segment('xingqiao','临平西经星桥','B','清绘图 080 星桥镇。西茅桥附近有并行股道，向西南沿黑白相间的铁路符号读线。',xq)
gap=cut('linping',[120.264,30.381])[1]
segment('qiaosi','星桥至笕桥北','C','清绘图 080 至 090 之间缺幅，参考后期线路推定。',xq[-1:]+gap[:nearest(gap,[120.250,30.366])+1]+jq[:1])
segment('jianqiao','笕桥镇及机场西侧','B','清绘图 090 笕桥镇。顺图北缘铁路向西南折转，沿机场西侧股道向南。',jq)
segment('jianqiao_gap','笕桥南至尧典桥图东缘','D','090 南缘至 096 东缘缺幅，按两端方向暂接，线形待核。',jq[-1:]+gs[:1])
segment('genshan','尧典桥图东缘经艮山门至城北','B','清绘图 096、101。循铁路西南行，经艮山门转东南，沿贴沙河东侧至图边。西北岔线未计入。',gs)
segment('city','杭州城北至城站','C','清绘图 036051 缺幅。1934 年建桥计划图标示艮山、杭州及沿城东的铁路，站场北端仍按后期走廊推定。',gs[-1:]+cut('city',[120.1838486,30.2556717])[1])
segment('city_south','城站至江干图北部','C','清绘图在城站一带缺幅，按后期进站方向接至江干图。',[c['city'][-1]]+cut('river',[120.172792,30.227829])[0]+nx[:1])
segment('nanxing','江干经南星桥至闸口东','B','清绘图 128 江干、127 闸口。取南星站股道束中部，循江岸向西南。两条线的分开位置仅为绘图接点。',nx)
segment('zhakou','闸口东至闸口站场','B','127 闸口于 1928 年 12 月测图，128 江干于 1929 年 5 月测图。1964 年航照和 1968 年 11 月卫星片均可见沿江股道与过桥线并存。图线绘至站场中部，西侧装卸线未画入。此段不计入主线里程。',nx[-1:]+zk,branch=True,variant=old_line)
segment('river','闸口东经钱塘江大桥至萧山','C','1934 年《建桥计划书》列两套铁路方案。1937 年 9 月铁路桥通车。线位按现桥及后期走廊推定，1968 年卫星片仅供比对北岸弯道与桥轴。《杭州市滨江区志》记载铁路内移至浦沿静江站，桥南经静江向东，不取江边站引出的斜线。民国道岔和曲线半径待核。',
        nx[-1:]+cut('river',[120.150002,30.208615])[1]+[c['xiaoshan'][0]],variant=crossing)
segment('xiaoshan','萧山站东侧','C','旧萧山站东侧按萧萧联络线和萧甬旧线遗迹推定。铁道部杭曹段平面图在北干山东侧的红线偏南，K212 至 K213 间与本线相距约 230 米。1937 年实铺位置待核。',c['xiaoshan'])
segment('east','萧山东接线','D','老线东端到现走廊之间暂按两端方向推定。未绕经今杭州南站。',[c['xiaoshan'][-1],[120.3012,30.16025],[120.3062,30.1595],c['shaoxing'][0]])
west,east=cut('shaoxing',[120.575788,30.016899])
segment('shaoxing','萧山东至绍兴','C','1937 年 1 月《申报》列萧山、吟龙、钱清、柯桥、绍兴，5 月记钱清至柯桥已铺轨。杭曹段平面图 K217 至 K218 间另见朱家潭站题注。与吟龙的关系及两站建成情况待查。钱清转弯和经柯桥的方向可与图对读，实铺线暂按战后走廊推定。',west)
segment('caoe','绍兴至曹娥','C','1937 年 6 月《申报》记皋埠、东关、曹娥一带勘查铁路桥梁。《绍兴县志》列皋埠、陶堰始建于 1937 年。11 月通至曹娥江西岸，战时拆轨。杭曹段平面图在皋埠、陶堰附近的红线较本线偏北约百米，曲线与站场仍按后期走廊推定。',east)
# The next section is a different piece of railway. Do not interpolate.
segment('baiguan','百官镇东至百官站','C','浙江五万分一图 S3 的黑白线沿山脚向镇东南弯。取近镇口的可辨处起算，西岸曹娥站与此处之间留空。',historic.section(1,3))
segment('yiting','百官站经驿亭至余姚城北','B','浙江五万分一图 S3、S4。循铁路符号经驿亭、五夫、湖岸，绕至马渚镇北站场，再转东南入余姚。',historic.section(3,48))
segment('cicheng','余姚城北至慈城','B','浙江五万分一图 S4 至 S6。循姚江北侧铁路符号经丈亭、叶家向东，在慈谿旧城南侧通过。',historic.section(48,82))
segment('zhuangqiao','慈城至庄桥附近','B','浙江五万分一图 S6、S7。城南向东南转弯经洪塘，越过图缝至庄桥西侧。站房位置待查。',historic.section(82,92))
segment('jiangbei','庄桥至湾头西北','B','浙江五万分一图 S7、S8。按铁路符号向东南，止于姚江急弯西北。',historic.section(92,95))
nb = ningbo.points
fork = ningbo.nodes['白沙北岔']
yard = ningbo.nodes['站楼纬线附近']
segment('wantou','湾头接图段','C','浙江五万分一图与 1945 年宁波城市图在湾头有偏移。按两端衔接，不定具体曲线。',[historic.axis[95],nb[0]])
segment('baisha','湾头至白沙北岔','B','1945 年宁波城市图。沿姚江东岸南下，在白沙分出东向货场线。图注为已毁。',nb[:fork+1])
segment('nb_track','白沙北岔至宁波站','B','1945 年宁波城市图。取西侧弧线，经南岔折向西南，至站楼附近。没有沿东向股道去甬江岸。',nb[fork:yard+1])
segment('nb_yard','宁波站场南端','B','1936 年鄞县城厢图预览及 1945 年宁波城市图可见向南延伸的股道。沿后图双股中间画至符号尽头，未计入主线里程。',nb[yard:],branch=True,variant='宁波站场南端')

# The printed columns have distinct orders and repeat the junction in both.
with (ROOT/'research/guide.csv').open(encoding='utf8') as src:
    rows=list(csv.reader(src))[1:]
def column(n):
    distances={}
    for row in rows:
        name,value=row[n:n+2]
        if name in distances and distances[name]!=value:
            raise ValueError(f'同向表内重复站名里程不一致 {name}')
        distances[name]=value
    return distances
down,up=column(0),column(2)
assert down.keys()==up.keys()
order_in_guide=[name for name in down if name!='新龙华']
order_in_guide.insert(order_in_guide.index('梅家弄'),'新龙华')
for f in features:
    p=f['properties']
    if f['geometry']['type']=='Point' and 'id' in p and p['name'] in down:
        name=p['name']
        p['guide_km']={'down':down[name] or None,'up':up[name] or None}
        p['source']='《滬杭甬路旅行指南》书内第 2 页'+('、'+p['source'] if p.get('source') else '')
        if name in ('上海北','梵王渡','徐家汇'):
            p['variant']='上海北进路'
assert set(down)=={f['properties']['name'] for f in features if 'guide_km' in f['properties']}

# A published stop can have a mileage even when its site has not been located.
by_station = {f['properties']['name']:f['properties'] for f in features
              if f['geometry']['type']=='Point' and 'id' in f['properties']}
yongcao = []
with (ROOT/'research/yongcao.csv').open(encoding='utf8') as src:
    for name,nb_km,ce_km in list(csv.reader(src))[1:]:
        assert Decimal(nb_km or '0')+Decimal(ce_km or '0')==Decimal('77.90'),name
        km = dict(ningbo=nb_km or None, caoejiang=ce_km or None)
        point = by_station.get(name)
        yongcao.append(dict(name=name,id=point['id'] if point else None,**km))
        if point:
            point['yongcao_km'] = km
            point['source'] = '《大上海指南》1936 年第 65–66 页（里程）'+('、'+point['source'] if point.get('source') else '')
assert [r['name'] for r in yongcao if r['id'] is None]==['曹娥江']

lines=[f for f in features if f['geometry']['type']=='LineString']
branches=[f for f in lines if f['properties'].get('branch')]
main=[f for f in lines if not f['properties'].get('branch')]
groups=[[]]
for r in main:
    if r['properties']['id']=='baiguan':
        groups.append([])
    pts=r['geometry']['coordinates']
    part=groups[-1]
    if part:
        assert part[-1]==pts[0]
    part.extend(pts[bool(part):])
assert groups[0][-1][0]<120.8734<groups[1][0][0]
project=Transformer.from_crs(4326,32651,always_xy=True).transform
tracks=[LineString([project(*xy) for xy in part]) for part in groups]
for track in tracks:
    assert track.is_simple
all_tracks=tracks+[LineString([project(*xy) for xy in f['geometry']['coordinates']]) for f in branches]
with (ROOT/'research/offsets.csv').open('w',encoding='utf8') as f:
    f.write('id,name,nearest_axis_m\n')
    for r in features:
        if r['geometry']['type']!='Point':continue
        point=Point(*project(*r['geometry']['coordinates']))
        p=r['properties']
        f.write(f"{p.get('id',p.get('key'))},{p['name']},{min(line.distance(point) for line in all_tracks):.1f}\n")
# Measure each polyline on WGS84. There is no connecting leg across the Cao'e.
geod=Geod(ellps='WGS84')
total=0.
for f in main:
    start=total
    total+=geod.geometry_length(LineString(f['geometry']['coordinates']))/1000
    f['properties'].update(start_km=f'{start:.3f}',end_km=f'{total:.3f}')
# Segment totals are kept separate so a branch cannot inflate the through mileage.
with (ROOT/'research/sections.csv').open('w',encoding='utf8',newline='') as f:
    table=csv.writer(f,lineterminator='\n')
    table.writerow(['id','name','grade','role','vertices','km'])
    for line in lines:
        p=line['properties']
        coords=line['geometry']['coordinates']
        km=geod.line_length(*zip(*coords))/1000
        table.writerow([p['id'],p['name'],p['grade'],'支段' if p.get('branch') else '主线',len(coords),f'{km:.3f}'])
def order(f):
    name=f['properties']['name']
    if name in down:
        return (-1,order_in_guide.index(name))
    pt=Point(*project(*f['geometry']['coordinates']))
    i=min(range(len(tracks)),key=lambda n:tracks[n].distance(pt))
    return (i,tracks[i].project(pt))
points=sorted((f for f in features if f['geometry']['type']=='Point'),key=order)
features=points+lines
maps.audit()
gpx=ET.Element('gpx',version='1.1',creator='ClosedRailwayMap',xmlns='http://www.topografix.com/GPX/1/1')
trk=ET.SubElement(gpx,'trk')
ET.SubElement(trk,'name').text='沪杭甬铁路 · 跨年代推定，曹娥江断开'
def append_part(trk,part):
    seg=ET.SubElement(trk,'trkseg')
    for lon,lat in part:
        ET.SubElement(seg,'trkpt',lat=str(lat),lon=str(lon))
for part in groups:
    append_part(trk,part)
for f in branches:
    branch=ET.SubElement(gpx,'trk')
    ET.SubElement(branch,'name').text=f['properties']['name']
    append_part(branch,f['geometry']['coordinates'])
ET.ElementTree(gpx).write(OUT/'huhangyong.gpx',encoding='utf-8',xml_declaration=True)

controls=[dict(sheet=r['sheet'],feature=r['feature'],role=r['role'],
               old=maps.ll(p)[::-1].round(7).tolist(),now=[float(r['lat']),float(r['lon'])])
          for r,p,t in maps.observations]
data = dict(type='FeatureCollection',features=features,yongcao=yongcao,controls=controls,eastChecks=historic.audit(),
            ningbo=ningbo.overlay(),hangcao=hangcao.overlay(),
            shanghai=dict(origin=origins['sh'], shift=[dx,dy], columns=8, rows=5))
raw = json.dumps(data,ensure_ascii=False,indent=2)
(OUT/'huhangyong.geojson').write_text(raw+'\n')
root = ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
doc = ET.SubElement(root,'Document')
ET.SubElement(doc,'name').text='沪杭甬铁路 · 分段复原（跨年代）'
for f in features:
    p,g=f['properties'],f['geometry']
    mark=ET.SubElement(doc,'Placemark')
    ET.SubElement(mark,'name').text=p['name']
    guide=''
    if 'guide_km' in p:
        km=p['guide_km']
        guide='下行（上海北起）'+(km['down']+' km' if km['down'] else '起点')+'，上行（闸口起）'+(km['up']+' km' if km['up'] else '起点')+'。'
    if 'yongcao_km' in p:
        km=p['yongcao_km']
        guide='距宁波 '+(km['ningbo'] or '0.00')+' km，距曹娥江 '+km['caoejiang']+' km。'
    ET.SubElement(mark,'description').text=guide+p['note']+(' 依据 '+p['source']+'。' if p.get('source') else '')+' 位置据历史地图及 © OpenStreetMap contributors 地物估读。'
    coords=g['coordinates']
    if g['type']=='Point':
        coords=[coords]
    else:
        style=ET.SubElement(ET.SubElement(mark,'Style'),'LineStyle')
        col=p['stroke']
        ET.SubElement(style,'color').text='ff'+col[5:]+col[3:5]+col[1:3]
        ET.SubElement(style,'width').text='4'
    geom=ET.SubElement(mark,g['type'])
    if g['type']=='LineString':
        ET.SubElement(geom,'tessellate').text='1'
    ET.SubElement(geom,'coordinates').text=' '.join(f'{x},{y}' for x,y in coords)
if hasattr(ET, 'indent'):
    ET.indent(root)
ET.ElementTree(root).write(OUT/'huhangyong.kml',encoding='utf-8',xml_declaration=True)
