"""Reference grid math. No online imagery required."""
from math import asinh, atan, sin, cos, tan, degrees, radians, sinh, sqrt, pi
def xyz(lon,lat,z):
 return ((lon+180)/360*2**z,(1-asinh(tan(radians(lat)))/pi)*2**(z-1))
def geo(x,y,z):
 return (x*360/2**z-180,degrees(atan(sinh(pi*(1-y/2**(z-1))))))

def gcj(x,y):
 a=x-105;b=y-35;d=2/3
 h=(-100+2*a+3*b+.2*b*b+.1*a*b+.2*sqrt(abs(a)))
 v=(300+a+2*b+.1*a*a+.1*a*b+.1*sqrt(abs(a)))
 u=(20*sin(6*a*pi)+20*sin(2*a*pi))*d
 h+=u+d*(20*sin(b*pi)+40*sin(b*pi/3)+160*sin(b*pi/12)+320*sin(b*pi/30))
 v+=u+d*(20*sin(a*pi)+40*sin(a*pi/3)+150*sin(a*pi/12)+300*sin(a*pi/30))
 q=1-.00669342162296594323*sin(radians(y))**2
 return x+degrees(v*sqrt(q)/6378245/cos(radians(y))),y+degrees(h*q**1.5/6335552.717)
def wgs(x,y):
 a,b=gcj(x,y);return 2*x-a,2*y-b

def pixel(lon,lat,x,y,z,layer):
    """Approximate WGS84 to unscaled view pixels from its NW corner."""
    if layer=='a':
        lon,lat=gcj(lon,lat)
    u,v=xyz(lon,lat,z)
    return (u-x)*256,(v-y)*256
