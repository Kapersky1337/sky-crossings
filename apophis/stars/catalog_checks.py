"""Replay the archived star checks. Use --refresh in a scratch copy to query online."""
import csv
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import erfa

BASE = Path(__file__).resolve().parent
# Search centres from Hipparcos 2, in degrees. The offsets are small against the search radii.
TARGETS = {
    53273: (163.43233694, -2.12924122, '3801987483727106432'),
    39659: (121.57666471, 22.63551150, '680089968037163392'),
    30827: (97.14203611, 30.49306995, '3435571660360952704'),
}
# Nominal V of Apophis from the German rows of Sky Crossings v1.0.0 apophis/events.csv.
APOPHIS = {53273: 2.881, 39659: 3.629, 30827: 4.884}


def sources():
    """Return the original cone queries. VSX and WDS use arcseconds, Gaia uses degrees."""
    vizier = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?'
    cones = []
    for hip, (x, y, _) in TARGETS.items():
        for name, radius in [('wds', 60), ('vsx', 10)]:
            yield f'{name}_{hip}.tsv', vizier + urlencode({
                '-source': f'B/{name}/{name}', '-c': f'{x} {y:+}', '-c.rs': radius,
                '-out.max': 10, '-out': '**', '-out.add': '_r',
            })
        cones.append(f"(1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{x},{y},0.01)))")
    query = ('SELECT source_id,ra,dec,phot_g_mean_mag,phot_variable_flag,non_single_star,'
             'duplicated_source,ruwe,parallax,pmra,pmdec FROM gaiadr3.gaia_source WHERE ('
             + ' OR '.join(cones) + ') ORDER BY phot_g_mean_mag')
    yield 'neighbors.csv', 'https://gea.esac.esa.int/tap-server/tap/sync?' + urlencode({
        'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': query,
    })


def refresh():
    results = {}
    for file, url in sources():
        with urlopen(url, timeout=60) as response:
            body = response.read()
        expected = b'source_id,ra,dec' if file.endswith('.csv') else b'#Table'
        if expected not in body or b'#ERROR' in body:
            raise ValueError(f'Unexpected response for {file}')
        results[file] = body
    for file, body in results.items():
        (BASE / file).write_bytes(body)


def rows(file):
    text = (BASE / file).read_text()
    if '#Table' not in text or '#ERROR' in text:
        raise ValueError(f'Invalid VizieR reply for {file}')
    lines = [s for s in text.splitlines() if s and not s.startswith('#')]
    if not lines:
        return []
    keys = lines[0].split('\t')
    return [dict(zip(keys, map(str.strip, line.split('\t')), strict=True)) for line in lines[3:]]


def drop(m_star, m_asteroid):
    return 100 / (1 + 10 ** (0.4 * (m_star - m_asteroid)))


def heliocentric_time(star):
    # Geocentric approximation. HJD uses the UTC scale here, with TT for the solar ephemeris.
    instant = datetime(2029, 4, 13, 22, 13, 51, 581000, tzinfo=timezone.utc)
    jd = 2440587.5 + instant.timestamp() / 86400
    x, y = [math.radians(float(star[k])) for k in ('RAJ2000', 'DEJ2000')]
    earth = erfa.epv00(2462239.5, jd - 2462239.5 + 69.184 / 86400)[0]['p']
    correction = (earth @ erfa.s2c(x, y)) * 149597870.7 / 299792.458
    print(f'JD UTC {jd:.6f}, heliocentric correction {correction:.2f} s')
    return jd + correction / 86400


def replay():
    stars = {hip: rows(f'vsx_{hip}.tsv') for hip in TARGETS}
    assert not stars[53273]
    assert [entry['OID'] for entry in stars[39659]] == ['4893']
    assert [entry['OID'] for entry in stars[30827]] == ['3774']
    print('HIP 53273, V 5.45 single-brightness example', f'{drop(5.45, APOPHIS[53273]):.2f}%')
    for hip in (39659, 30827):
        rec = stars[hip][0]
        assert rec['n_min'] == rec['n_max'] == 'V'
        faint, bright = float(rec['min']), float(rec['max'])
        lo, hi = [drop(m, APOPHIS[hip]) for m in [faint, bright]]
        print(f"HIP {hip}, {rec['Name']}, V {bright:.2f} to {faint:.2f}, {lo:.2f}% to {hi:.2f}%")
    for hip in TARGETS:
        for item in rows(f'wds_{hip}.tsv'):
            print(f"HIP {hip}, WDS {item['WDS']}, last year {item['Obs2']}, Nobs {item['Nobs']}")
    with (BASE / 'neighbors.csv').open() as file:
        gaia = list(csv.DictReader(file))
    bright_ids = {g['source_id'] for g in gaia if float(g['phot_g_mean_mag']) < 17}
    assert bright_ids == {v[2] for v in TARGETS.values()}
    other = [float(g['phot_g_mean_mag']) for g in gaia if g['source_id'] not in bright_ids]
    print(f'Gaia DR3 rows {len(gaia)}, brightest additional source G {min(other):.2f}')
    rt = stars[30827][0]
    hjd = heliocentric_time(rt)
    print(f'HJD UTC {hjd:.6f}')
    for name, epoch, period in [
        ('VSX', float(rt['Epoch']), float(rt['Period'])),
        ('Boistel 2023 Eq. 2', 2454153.743, 3.7282403),
    ]:
        cycles = (hjd - epoch) / period
        maximum = epoch + round(cycles) * period
        print(f'{name}, cycle {round(cycles)}, phase {cycles % 1:.5f}, '
              f'{(hjd - maximum) * 1440:.1f} min after model maximum')


if __name__ == '__main__':
    if sys.argv[1:] == ['--refresh']:
        refresh()
    elif sys.argv[1:]:
        raise SystemExit('Usage: python catalog_checks.py [--refresh]')
    replay()
