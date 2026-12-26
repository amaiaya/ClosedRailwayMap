"""Static north-up map and Shengze inset for the GitHub README."""
import csv, json
from geometry import build,np,project,ROOT
from shapely.geometry import LineString
from xml.sax.saxutils import escape
def load(p):
    with (ROOT/p).open(encoding='utf8') as f:return list(csv.DictReader(f))
def xy(ll):return np.array(project.transform(*ll.T)).T*np.array([1,-1])
ll,ix,k=build()
pts=xy(ll)
alt,ai,_=build(ROOT/'research/trials/06.csv')
legs=load('research/lengths.csv')
st=load('stations/stations.csv')
C=dict(B='#1274b6',C='#cd760c',D='#b33851')
ink='#132e40'
a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 1190" width="1160" height="1190" font-family="Arial,Microsoft Yahei,Noto Sans CJK SC,sans-serif"><rect width="1160" height="1190" fill="#faf9f4"/>']
def txt(x,y,t,size=18,color=ink,weight=400,anchor='start'):
    a.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(str(t))}</text>')
def path(g,col,w,dash='none',fill='none'):
    g=np.array(LineString(g).simplify(.22).coords)
    v=' '.join('%.1f,%.1f'%(x,y) for x,y in g)
    a.append(f'<polyline stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash}" points="{v}" fill="{fill}"/>')
def pin(x,y,color=ink):
    a.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="white" stroke="{color}" stroke-width="3"/>')
def segment(q):
    j=0
    for r in legs:
        i=ix[r['end']]
        path(q[j:i+1],C[r['grade']],5)
        j=i
def bar(x,y,L,label):
    path([(x,y),(x+L,y)],ink,3)
    txt(x+L/2,y-10,label,15,anchor='middle')
txt(42,63,'苏嘉铁路',40,weight=700)
txt(236,60,'1936   /   吴县 — 嘉兴     ·     历史走向推定',22)
txt(1112,58,'N  ↑',22,anchor='end')
path([(42,91),(1112,91)],'#cad2ce',2)
Q=(pts-pts[0])*.015+[138,148]
segment(Q)
for r in st:
    x,y=Q[ix[r['id']]]
    pin(x,y)
    if r['id']=='S1':dx,dy=38,18
    elif r['id']=='S5':dx,dy=-34,16
    else:dx,dy=26,6
    if r['id']=='S0':dx,dy=0,-22
    if r['id'] in ['S2','S3','S4','S5']:dx=-27
    h='end' if dx<0 else 'start'
    txt(x+dx,y+dy,r['name']+'   '+r['km'],18,ink,600,h)
for w,n,offset in [('N10','尹山南',0),('M05','云龙大桥',0),('B65','北斗桥',0),('B75','75 号桥',0)]:
    x,y=Q[ix[w]]
    path([(x+5,y),(x+53,y)],'#879c98',1.5)
    txt(x+60,y+6,n,16,'#39585c')
bar(55,1085,150,'10 km')
txt(490,151,f'全线 {k[-1]:.3f} km',30,weight=700)
txt(490,193,'点旁数字为文献里程（km）。线色表示走向的证据等级。',18)
for j,(code,label) in enumerate([('B','路基有据'),('C','走廊推定'),('D','位置待核')]):
    x=490+208*j
    path([(x,235),(x+35,235)],C[code],6)
    txt(x+48,242,code+'  '+label,18,C[code],600)
txt(490,306,'盛泽站位置的两种解释',24,weight=700)
a.append('<defs><clipPath id="box"><rect x="488" y="339" width="621" height="523"/></clipPath></defs><rect x="488" y="339" width="621" height="523" fill="#eef2ec"/><g clip-path="url(#box)">')
def T(p):return (p-pts[ix['B65']])*.074+[569,403]
for i,(t,g) in json.loads((ROOT/'maps/osm.json').read_text(encoding='utf8')).items():
    if t.get('name')=='京杭大运河':path(T(xy(np.array(g))),'#9ccbd7',8)
    if t.get('natural')=='water':path(T(xy(np.array(g))),'#b2d5dc',1,'none','#b2d5dc')
qq=T(pts)
segment(qq)
u=T(xy(alt))
path(u[ai['B65']:ai['B75']+1],'#525685',3,'7,6')
for g,j,col in [(qq,ix['S5'],C['D']),(u,ai['S5'],'#525685'),(qq,ix['S6'],ink),(qq,ix['B65'],ink),(qq,ix['B75'],ink)]:
    pin(*g[j],col)
a.append('</g>')
for x,y,label in [(586,397,'北斗桥'),(913,696,'75 号桥'),(931,826,'王江泾'),(711,483,'北岸备选'),(587,602,'桥北荡'),(605,681,'南侧主线')]:
    txt(x,y,label,16,ink,600)
bar(516,832,148,'2 km')
txt(490,915,'采用南侧方案的依据',22,weight=700)
for i,msg in enumerate(['地方文史将车站置于中和桥东岸以北。沿桥北荡南缘取线，','可同时接近文献中的站距、如意桥附近的豆腐港和 75 号桥。','两案的曲线均属推定。局部图仅显示选取的现代水系。']):
    txt(490,957+i*33,msg,18)
path([(42,1120),(1112,1120)],'#cad2ce',2)
txt(42,1159,'苏嘉铁路复原   /   2026.12.26     ·     WGS84     ·     水系与地物参照 © OpenStreetMap contributors, ODbL',16)
(ROOT/'maps/overview.svg').write_text('\n'.join(a+['</svg>'])+'\n',encoding='utf8')
