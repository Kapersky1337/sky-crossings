"""Optional refresh. Run in a new scratch directory. Requires requests."""
from pathlib import Path
import csv
import io

import requests

HIP_IDS = ['53273', '39659', '30827']
GAIA_IDS = ['3801987483727106432', '680089968037163392', '3435571660360952704']
GAIA_FIELDS = 'source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,ruwe,ra_error,dec_error,pmra_error,pmdec_error'


def save(filename, names, rows):
    with Path(filename).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(names.split(','))
        w.writerows(rows)


def horizons(text, orbit):
    if 'JPL#220' not in text:
        raise RuntimeError('Orbit revision changed. Check the new solution before use.')
    block = text.split('$$SOE')[1].split('$$EOE')[0]
    rows = [[v.strip() for v in row] for row in csv.reader(io.StringIO(block.strip()))]
    if orbit:
        save('vectors.csv', 'jd_tdb,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s',
             [[row[j] for j in [0,2,3,4,5,6,7]] for row in rows])
    else:
        header = 'utc,ra_hms,dec_dms,apmag,range_au,major_as,minor_as,theta_deg,range_3s_km,rate_3s_km_s'
        save('ellipses.csv', header, [[row[j] for j in [0,3,4,7,9,16,17,18,21,22]] for row in rows])


def stellar(gaia, hip):
    g = {row['source_id']: row for row in csv.DictReader(io.StringIO(gaia))}
    h = {v[0]:v[1:] for s in hip.splitlines() if len(v:=s.split())==6 and v[0].isdigit()}
    save('stars.csv', 'hip,' + GAIA_FIELDS + ',hip_ra,hip_dec,hip_plx,hip_pmra,hip_pmde',
         [[k, *[g[i][f] for f in GAIA_FIELDS.split(',')], *h[k]] for k,i in zip(HIP_IDS,GAIA_IDS,strict=True)])


def query(url, params):
    response = requests.get(url, params=params, timeout=90)
    response.raise_for_status()
    return response.text


if __name__ == '__main__':
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api'
    common = dict(format='text', COMMAND="'99942'", OBJ_DATA='NO', MAKE_EPHEM='YES',
                  STEP_SIZE="'1 m'", CSV_FORMAT='YES')
    horizons(query(url, dict(**common, EPHEM_TYPE='VECTORS', CENTER="'500@399'",
             START_TIME="'2029-04-13 12:00'", STOP_TIME="'2029-04-14 00:00'",
             REF_PLANE='FRAME', OUT_UNITS='KM-S', VEC_TABLE='2')), True)
    horizons(query(url, dict(**common, EPHEM_TYPE='OBSERVER', CENTER="'coord@399'",
             COORD_TYPE="'GEODETIC'", SITE_COORD="'7.262,50.084,0.450'",
             START_TIME="'2029-04-13 20:27:00'", STOP_TIME="'2029-04-13 22:15:00'",
             QUANTITIES="'1,4,9,20,23,24,36,37,38,39,40'")), False)
    q = 'SELECT ' + GAIA_FIELDS + ' FROM gaia.dr3lite WHERE source_id IN (' + ','.join(GAIA_IDS) + ')'
    gaia = query('https://dc.g-vo.org/tap/sync', dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q))
    hip = query('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',
                {'-source':'I/311/hip2','-out':'HIP,RArad,DErad,Plx,pmRA,pmDE','HIP':','.join(HIP_IDS)})
    stellar(gaia,hip)
