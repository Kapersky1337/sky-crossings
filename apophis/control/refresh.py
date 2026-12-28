"""Optional remote queries in a new empty directory. Save archived responses separately."""
import csv
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

MIRI = 'https://ssp.imcce.fr/webservices/miriade/api/ephemcc.php?'
JPL = 'https://ssd.jpl.nasa.gov/api/horizons.api?'
JD = 2462240.3522801
START = 2461400.5


def elements():
    with open('miriade_elements.csv') as source:
        reader = csv.reader(source, skipinitialspace=True)
        next(reader)
        row = next(reader)
    if row[0] != '99942' or row[11] != '2026-12-26':
        raise ValueError('ASTORB epoch changed. Update the experiment before re-running.')
    return dict(zip(('MA', 'W', 'OM', 'IN', 'EC', 'A'), row[12:18], strict=True))


def horizon(params):
    # Compare the exact civil second and a set of earlier checkpoints.
    times = [START + 100*n for n in range(9)] + [2462239.5 + 73637 / 86400]
    common = dict(EPHEM_TYPE='OBSERVER', CENTER='500@399',
                  TLIST=' '.join(str(t) for t in times), REF_SYSTEM='ICRF',
                  QUANTITIES='1,20', CSV_FORMAT='YES', ANG_FORMAT='DEG',
                  TIME_DIGITS='FRACSEC', EXTRA_PREC='YES')
    return JPL + urlencode({'format': 'text'} | {key: f"'{val}'" for key, val in (common | params).items()})


def miriade(**params):
    opt = dict(name='a:99942', observer='500', ep=JD, step='10s', nbd=2,
               tscale='UTC', tcoor=1, teph=1, mime='json', oscelem='astorb')
    return MIRI + urlencode({'-' + key: val for key, val in (opt | params).items()})


def queries():
    yield 'jnom.txt', horizon(dict(COMMAND='99942;'))
    yield 'jast.txt', horizon(dict(COMMAND=';', OBJECT='ASTORB99942', EPOCH=START, ECLIP='J2000', **elements()))
    yield 'ast.json', miriade()
    yield 'iso.json', miriade(ep='2029-04-13T20:27:17')
    yield 'mpc.json', miriade(oscelem='mpcorb')
    yield 'tt.json', miriade(tscale='TT', ep=JD + 69.184/86400)
    yield 'de430.json', miriade(theory='DE430')
    yield 'mseq.json', miriade(ep=START, step='100d', nbd=9)


def save(file, url):
    if Path(file).exists():
        raise FileExistsError(f'Run in an empty directory to preserve {file}')
    with urlopen(url, timeout=60) as response:
        raw = response.read()
    if ('$$SOE' if file.endswith('.txt') else '"data"') not in raw.decode():
        raise ValueError(f'Unexpected response in {file}')
    Path(file).write_bytes(raw)


if __name__ == '__main__':
    for file, url in queries():
        save(file, url)
