"""Compare frozen geocentric astrometric directions. Python 3.11+, standard library only."""
import csv
import json
from datetime import datetime
from math import asin, copysign, cos, degrees, dist, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AU = 149597870.7


def vector(ra, dec, radius):
    a, d = radians(ra), radians(dec)
    return (cos(a) * cos(d), sin(a) * cos(d), sin(d)), radius * AU


def sexagesimal(value):
    first, minutes, seconds = map(float, value.split(':'))
    return copysign(abs(first) + minutes / 60 + seconds / 3600, first)


def horizons(label):
    text = (ROOT / (label + '.txt')).read_text()
    assert 'SB441-N16' in text and 'DE441' in text
    assert ('JPL#220' if label == 'jnom' else 'USER-ELEMENTS') in text
    lines = text.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
    return [(datetime.strptime(row[0].strip(), '%Y-%b-%d %H:%M:%S.%f'),
             vector(*map(float, row[3:6]))) for row in csv.reader(lines)]


def miriade(label):
    doc = json.loads((ROOT / (label + '.json')).read_text())
    eph = doc['ephemeris']
    assert doc['sso']['num'] == 99942
    assert doc['sso']['parameters']['source'] == ('MPCORB' if label == 'mpc' else 'ASTORB')
    assert eph['planetary_theory'] == ('DE430' if label == 'de430' else 'INPOP21a')
    assert eph['time_scale'] == ('TT' if label == 'tt' else 'UTC')
    assert eph['reference_frame'] == dict(type='astrometric J2000', plane='equator', center='geocenter')
    assert doc['unit']['RA'] == 'h' and doc['unit']['DEC'] == 'deg'
    return [(datetime.fromisoformat(row['Date']),
             vector(15*sexagesimal(row['RA']), sexagesimal(row['DEC']), row['Dobs']))
            for row in doc['data']]


def compare(name, first, second, offset=0):
    ta, (a, r) = first
    tb, (b, s) = second
    assert abs((ta - tb).total_seconds() - offset) < 0.001
    angle = degrees(2 * asin(dist(a, b) / 2))
    # This is a separation of reported direction-times-range vectors, not a path displacement.
    difference = dist([x * r for x in a], [x * s for x in b])
    print(f'{name:30s} {angle:12.8f} deg  {angle*3600:10.3f} arcsec  {difference:9.2f} km')
    return angle


def main():
    jnom, jast = horizons('jnom'), horizons('jast')
    a = miriade('ast')[0]
    assert a[0] == datetime(2029, 4, 13, 20, 27, 17)
    assert 1.682 < compare('Miriade ASTORB / JPL nominal', a, jnom[-1]) < 1.684
    assert 0.011 < compare('JPL ASTORB / JPL nominal', jast[-1], jnom[-1]) < 0.012
    assert 1.693 < compare('Miriade ASTORB / JPL ASTORB', a, jast[-1]) < 1.695
    compare('Miriade MPCORB / JPL nominal', miriade('mpc')[0], jnom[-1])
    assert compare('ISO / JD', miriade('iso')[0], a) < 1e-8
    compare('TT test / UTC', miriade('tt')[0], a, 69.184)
    compare('DE430 / INPOP21a', miriade('de430')[0], a)
    print('Earlier Miriade ASTORB / JPL ASTORB comparison')
    for row, ref in zip(miriade('mseq'), jast[:-1], strict=True):
        compare(row[0].date().isoformat(), row, ref)


if __name__ == '__main__':
    main()
