"""Recreate H19 tangent inputs without overwriting a subsequent revision."""
from tenk import folder, ll, f, ROOT
import csv
draft=[
 ('B65',160,-6,500,'北斗桥遗址附近北接，跨图边平顺衔接'),
 ('P03',144,101,945,'谢天港西侧第一弯'),
 ('T02',186,192,880,'桥北荡西北侧反弯'),
 ('T03',169.5,311,1050,'沿荡西岸转向南'),
 ('P04',186,377,674,'盛泽进站弯西段'),
 ('T05',226,409,598,'盛泽进站弯东段'),
 ('S5',298,416.5,1500,'029双线段中点，非站房坐标'),
 ('P05',467,434,830,'盛泽站东端外缓弯'),
 ('P06',600,484,1500,'036与037图接边'),
 ('T08',688,512,2100,'史家浜西侧缓转'),
 ('B75',754,543,1300,'史家浜附近按双线带取中'),
 ('T09',907,610,1400,'运河旧桥轴插读'),
 ('P07',958,631,550,'跨河后转向南'),
 ('T11',968,705,1300,'王江泾站北入淡线'),
 ('S6',978,775.5,1600,'王江泾沿用北虹路站区，纵向位置待核'),
 ('T12',989,861,1600,'037残线沿河延伸'),
 ('J01',993,915,1080,'王江泾南淡线末端，接入下睦港方向'),
]
with (folder/'baseline.csv').open(encoding='utf8') as src:
    base=list(csv.reader(src))
output=base[:next(i for i,r in enumerate(base) if r[0]=='B65')]
for key,u,v,r,desc in draft:
    lon,lat=ll(f(u+1j*v))
    output.append([key,f'{lon:.8f}',f'{lat:.8f}',str(r),desc])
output+=base[next(i for i,r in enumerate(base) if r[0]=='J02'):]
with (folder/'hd/baseline.csv').open(encoding='utf8') as src:
    assert list(csv.reader(src))==output
print('H19 tangent points match the archived alignment')
