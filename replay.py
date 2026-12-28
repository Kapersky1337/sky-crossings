"""Run all numerical checks from the small archived inputs in an isolated copy."""
from pathlib import Path
import csv,json,sys,subprocess,shutil,tempfile,os
if not __debug__:raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parent
os.environ['OPENBLAS_NUM_THREADS']='1'
def check(work):
    def run(file):
        path=work/file
        print('Running',file,flush=True)
        subprocess.run([sys.executable,path.name],cwd=path.parent,check=True)
    def read(file):
        with (work/file).open() as f:return list(csv.DictReader(f))
    for path in ['apophis/report.py','apophis/sky.py','apophis/direct.py','apophis/check/check.py',
                 'apophis/stars/catalog_checks.py','apophis/independent/validate.py',
                 'apophis/control/control.py','apophis/orbit/validation.py','apophis/network/test_line.py',
                 'apophis/network/experiment.py','apophis/calibration/recover.py',
                 'apophis/shape/geometry.py','apophis/shape/crosscheck.py',
                 'apophis/robust/design.py','apophis/radar-calibration/shadow.py',
                 'apollo/replay.py','fireball/stereo.py']:
        run(path)
    events=read('apophis/events.csv')
    assert len(events)==8
    for row,expected in zip(events[:3],[(53273,45.0,57.7),(39659,17.5,44.8),(30827,41.9,47.6)]):
        assert int(row['hip'])==expected[0]
        assert abs(abs(float(row['direct_signed_m']))-expected[1])<1.
        assert abs(float(row['chord_ms'])-expected[2])<.3
    assert max(float(r['major_km']) for r in events[:3])>2.58
    assert 6394<float(events[2]['sec'])-float(events[0]['sec'])<6395
    assert max(float(r['max_miss_m']) for r in read('apophis/sensitivity.csv') if r['case']=='Germany')<21.
    assert len(json.loads((work/'apophis/sky.json').read_text()))==131
    burst=next(r for r in read('fireball/solutions.csv') if r['selection']=='main')
    assert abs(float(burst['path_gap'])-20.4005)<.001
    assert abs(float(burst['usg_gap'])-1.8349)<.001
    assert len(read('fireball/rays.csv'))==439
    print('PASS | Apophis, Apollo 11 and Washington fireball')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        dst=Path(tmp)/'sky'
        for sub in ['apophis','apollo','fireball']:
            shutil.copytree(root/sub,dst/sub,ignore=shutil.ignore_patterns('__pycache__','.venv'))
        check(dst)
