from paths import *
import requests
def hip2():
    text=(base/'input/hip2.tsv').read_text()
    rows=csv.DictReader(io.StringIO('HIP\t'+text.split('\nHIP\t')[1]),delimiter='\t')
    return {int(r['HIP']):r for r in rows if r['HIP'].strip().isdigit()}
def propagate(hip):
    r=hip2()[hip]
    ra,de=np.array([float(r[k]) for k in ['RArad','DErad']])*RAD
    axes=np.array([direction(ra+np.pi/2,0),direction(ra,de+np.pi/2)])
    pm=np.array([float(r[k]) for k in ['pmRA','pmDE']])
    y=(JD+.88-2451545)/365.25+8.75
    vec=direction(ra,de)+RAD/3600000*(y*pm@axes-max(0,float(r['Plx']))*earth(75000))
    return vec/norm(vec)
def gaia():
    sources=[]
    for hip,r in hip2().items():
        a,d=[float(r[k]) for k in ['RArad','DErad']]
        sources.append('(1=CONTAINS(POINT(\'ICRS\',ra,dec),CIRCLE(\'ICRS\',%s,%s,0.01)))'%(a,d))
    q='SELECT source_id, ra, dec, parallax, pmra, pmdec, ra_error,dec_error,pmra_error,pmdec_error,ruwe,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<9 AND ('+' OR '.join(sources)+')'
    res=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},timeout=40)
    print(res.status_code,len(res.content),res.text[:215])
    if res.ok:(base/'input/gaia.csv').write_text(res.text)
if __name__=='__main__':gaia()
