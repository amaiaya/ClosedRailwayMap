"""Compare vertical profiles in the Jiangsu OSM extract and Esri World Imagery.

The manual z16 pixel readings are used only here, never for registration.
See research/tenk/hd/README.md for coverage, acquisition date and units.
"""
from grid import xyz, geo
import hd
import numpy as np

Z, LEFT, TOP = 16, 54730, 26841

def audit():
    sections = {r['id']:r for r in hd.sections}
    readings = hd.read('imagery_readings.csv')
    assert len(readings)==len(sections) and {p['id'] for p in readings}==set(sections)
    output = []
    for p in readings:
        r = sections[p['id']]
        lon,lat = float(r['lon']),float(r['lat'])
        column = int(p['column'])
        assert abs((xyz(lon,lat,Z)[0]-LEFT)*256-column) <= .5
        assert bool(p['row2'])==(r['feature']=='河心')
        ordinate = np.mean([int(p[k]) for k in ('row1','row2') if p[k]])
        _,sat_lat = geo(LEFT+column/256,TOP+ordinate/256,Z)
        osm = np.sign(lat-sat_lat)*hd.geod.inv(lon,sat_lat,lon,lat)[2]
        residuals = [osm,*(osm+hd.north_error(r,edition,hd.shift_y) for edition in ('20','21'))]
        output.append([p['id'],*np.round(residuals,2)])
    hd.write('imagery_residuals.csv','id osm_north_m h20_north_m h21_north_m',output)
    for groups in ('ABCDE','C','AD'):
        a = np.array([r[1:] for r in output if r[0][0] in groups])
        print(groups,len(a),'OSM H20 H21 north RMS',np.sqrt(np.mean(a*a,axis=0)).round(1),
              'max',np.max(abs(a),axis=0).round(1),'mean',a.mean(axis=0).round(1))

if __name__=='__main__':
    audit()
