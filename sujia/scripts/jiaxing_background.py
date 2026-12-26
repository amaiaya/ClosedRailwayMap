"""Optional OSM context for the full pair of historical sheets."""
from pathlib import Path
import argparse
import osm_background as osm

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path,help='Directory with jiangsu.pbf and zhejiang.pbf')
    osm.W,osm.H,osm.LEFT,osm.TOP,osm.SCALE=1600,2100,-13000,-4000,20
    osm.render(osm.extract(parser.parse_args().folder),osm.ROOT/'maps/jiaxing_context.webp')
