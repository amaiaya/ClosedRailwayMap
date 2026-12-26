"""Compare readings in image space only. Run with Python 3.10+ from any directory."""
from pathlib import Path
import csv, math
root = Path(__file__).resolve().parent

def rows(name):
    with (root/name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))

def xy(r, prefix=""):
    return complex(float(r[prefix+"x"]),float(r[prefix+"y"]))

def fit(pairs):
    x,y = zip(*pairs)
    a,b = sum(x)/len(x), sum(y)/len(y)
    k = sum((u-a).conjugate()*(v-b) for u,v in zip(x,y))/sum(abs(u-a)**2 for u in x)
    return k,b-k*a

ties = rows("ties.csv")
pairs = [(xy(r,"js_"),xy(r,"zj_")) for r in ties if r["role"]=="fit"]
k,h = fit(pairs)
# The existing H7 similarity transformation into local zoom-14 coordinates.
s,_ = fit([(xy(r),complex(float(r["u"]),float(r["v"]))) for r in rows("../jiaxing/revised.csv") if r["role"]=="fit"])
m = abs(s)*40075016.686*math.cos(math.radians(30.90))/(256*2**14)
print("m/px", m, "H16 to H7",k,h)
for r in ties:
    print(r["role"],r["feature"],round(abs(k*xy(r,"js_")+h-xy(r,"zj_")),1),"px")
# H7 x=195,y=464 in research/shengze/trace.csv. H16 interpolated across the label.
j,z = 855+610j,815+486j
def gap(p):
    a,b=fit(p)
    return round(abs(a*j+b-z)*m)
print("gap m",gap(pairs),"omit-one",[gap(pairs[:i]+pairs[i+1:]) for i in range(len(pairs))])
print("20 px either way along the obscured section", [round(abs(k*(j+v)+h-z)*m) for v in (-14-14j,14+14j)])
# These centre-line samples are only for a qualitative diagram, in H16 crop pixels.
track = [104+16j,112+97j,119+132j,150+165j,190+201j,267+232j,
         350+255j,415+264j,490+265j,555+262j,600+263j,626+270j,
         671+300j,705+331j,751+383j,780+423j,804+460j,818+502j,
         823+552j,834+588j,j,875+628j,892+651j,901+703j,914+755j]
jrail=[k*p+h for p in track]
zrail=[xy(r)+620+22j for r in rows("../shengze/trace.csv")]
zrail=[p for p in zrail if p.imag>=0]+[886+712j,902+782j]
canal=[816+8j,823+88j,823+175j,818+272j,812+353j,818+420j,z,
       819+532j,839+612j,844+666j,856+712j,871+779j]
blue,red,dark = "#107477","#bd4627","#19334b"
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="930" viewBox="0 0 1240 930">',
     '<rect width="1240" height="930" fill="#faf9f2"/>',
     '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif" fill="'+dark+'">']
def label(x,y,text,size=22,color=dark,bold=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" fill="{color}">{text}</text>')
def pts(p):
    return f"{p.real+28:.1f},{p.imag+110:.1f}"
def line(seq,col,w,more=""):
    path=" ".join(map(pts,seq))
    svg.append(f'<polyline fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" points="{path}" {more}/>')
def dot(p,col,r=9):
    x,y=pts(p).split(",")
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke="#fff" stroke-width="3"/>')
label(50,57,"盛泽至王江泾  ·  两幅五万分一图的过河位置",36,dark,700)
label(50,95,"按水系对齐的图面示意　 /　北向上　 /　未用拟定轨迹配准",20)
line(canal,"#b3d9e7",14)
line([675+419j,738+453j,z,858+500j,925+525j],"#b3d9e7",6)
line([699+687j,792+658j,843+647j],"#b3d9e7",6)
for a,b in pairs:dot(b,"#89979e",6)
line(zrail,blue,6)
line(jrail[:20],red,6)
line(jrail[19:23],red,6,'stroke-dasharray="8 8"')
line(jrail[22:],red,6)
for p,c in [(z,blue),(k*j+h,red)]:dot(p,c,11)
label(65,435,"盛泽镇",26,dark,700)
label(694,851,"王江泾镇",26,dark,700)
label(886,245,"江南运河",21,"#336787")
label(400,200,"浙江图   H7",24,blue,700)
label(275,425,"江苏图   H16",24,red,700)
label(385,238,"在盛泽镇北折向东",19,blue)
label(275,460,"沿镇北缘向东南",19,red)
label(947,600,"浙江图过河处",23,blue,700)
label(947,719,"江苏图推读处",23,red,700)
label(947,753,"虚线处有文字遮挡",19)
label(947,659,"两点相距约 0.9 公里",21)
label(65,652,"读图提示",24,dark,700)
label(65,692,"两幅图在镇北画出的弯道不同。向东到达运河后，",20)
label(65,724,"浙江图先过河，江苏图沿西岸继续南下。",20)
label(65,780,"灰点为配准地物，浅蓝为浙江图水系示意。",18,"#556773")
label(65,810,"距离只能衡量图上分歧，不能确定实桥位置。",18,"#556773")
label(48,905,"图源　中央研究院人社中心 GIS 专题中心 · CCTS　｜　浙江省、江苏省五万分一地形图",17,"#526375")
svg.append("</g></svg>")
(root/"crossing.svg").write_text("\n".join(svg)+"\n",encoding="utf8")
