"""Rebuild the H20 alignment from digitized tangent intersections."""
import argparse
import csv
from hd import ROOT, ll, xy, read

def alignment():
    base = read('baseline.csv')
    original = {r['id']:r for r in base}
    data = base[:list(original).index('B65')]
    for row in read('tangents.csv'):
        if row['sheet']:
            lon,lat = ll(xy(row))
            assert 0 <= float(row['x']) <= 1200 and -12 <= float(row["y"]) <= 940
            x,y = f'{lon:.8f}', f'{lat:.8f}'
        else:
            assert row['id'] in ('J02','J03')
            x,y = (original[row['id']][key] for key in ('lon','lat'))
        data.append(dict(id=row['id'],lon=x,lat=y,radius_m=row['radius_m'],reason=row['reason']))
    return data

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='replace research/alignment.csv')
    file = ROOT/'research/alignment.csv'
    rows = alignment()
    if parser.parse_args().write:
        with file.open('w',encoding='utf8',newline='') as dest:
            w = csv.DictWriter(dest,list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    with file.open(encoding='utf8') as src:
        assert list(csv.DictReader(src)) == rows
    print('H20 tangent points match alignment.csv')
