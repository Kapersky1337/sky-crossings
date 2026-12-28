"""Optional acquisition of the archived JPL uncertainty table into a new directory."""
from pathlib import Path
import requests

params = dict(format='text', COMMAND="'99942'", OBJ_DATA='NO', MAKE_EPHEM='YES',
              STEP_SIZE="'1 m'", CSV_FORMAT='YES', EPHEM_TYPE='VECTORS', CENTER="'500@399'",
              START_TIME="'2029-04-13 19:00'", STOP_TIME="'2029-04-13 23:15'",
              REF_PLANE='FRAME', OUT_UNITS='KM-S', VEC_TABLE="'2xarp'")
if __name__ == '__main__':
    response = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=params, timeout=90)
    response.raise_for_status()
    text = response.text
    if 'JPL#220' not in text or '$$EOE' not in text:
        raise RuntimeError('Missing data or changed JPL solution. Revisit the entire analysis.')
    with Path('jpl.txt').open('x') as dest:
        dest.write(text)
