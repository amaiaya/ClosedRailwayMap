"""Common coordinates for Jiaxing historical maps."""
import csv,math
from shapely.geometry import LineString, Point
from geometry import ROOT,build,project,geod,np
J=ROOT/'research/jiaxing'
def read(file):
    with (J/file).open(encoding='utf8') as f:return list(csv.DictReader(f))
def write(file,header,rows):
    with (J/file).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
def geo(z):
    lon=(13685+z.real/256)*360/16384-180
    lat=math.degrees(math.atan(math.sinh(math.pi*(1-(6712+z.imag/256)/8192))))
    return np.array([lon,lat])
def err(a,b):return geod.inv(*geo(a),*geo(b))[-1]
def shape(ll):return LineString(np.array(project.transform(*ll.T)).T)
def dist(line,point):return line.distance(Point(*project.transform(*point)))
