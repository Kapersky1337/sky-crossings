"""Optional online step. Use the source and pixel decoding of the original check."""
from pathlib import Path
import csv
import functools
import sys

import erfa
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'check'))
import check as ray
import sample

sample.get = functools.lru_cache(maxsize=12)(sample.get)


def samples():
    a,d = np.deg2rad([ray.LON,ray.LAT])
    p0 = erfa.gd2gc(1,a,d,ray.height('DSM')+ray.height('EGM2008'))
    p1 = erfa.gd2gc(1,*np.deg2rad([7.29189036,50.08798848]),396.635)
    for step in range(151):
        p = p0 + (step/150)*(p1-p0)
        lon,lat,_ = erfa.gc2gd(1,p)
        sample.LON,sample.LAT = np.rad2deg([lon,lat])
        for layer,url in sample.SOURCES.items():
            for node in sample.extract(layer,url):
                yield [step, sample.LON, sample.LAT, *node]


if __name__ == '__main__':
    data = list(samples())
    with (HERE/'aligned.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('step,station_lon,station_lat,field,row,column,lon,lat,metres'.split(','))
        w.writerows(data)
