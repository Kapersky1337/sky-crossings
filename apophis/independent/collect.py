"""Optional data refresh. Run from a new, empty directory. Uses only the standard library."""

from pathlib import Path
from urllib.request import urlopen

ESA = "https://neo.ssa.esa.int/PSDB-portlet/"
MIRIADE = "https://ssp.imcce.fr/webservices/miriade/api/ephemcc.php?"
URLS = {
    "esa500.txt": ESA
    + "ephemerides?des=99942&oc=500&t0=2029-04-13T17:00Z&t1=2029-04-14T02:00Z&ti=1&tiu=minutes",
    "orbit.eq1": ESA + "download?file=99942.eq1",
    "miriade.json": MIRIADE
    + "-name=a:99942&-ep=2029-04-13T20:27:17&-nbd=2&-step=10s&-mime=json&-output=--jd",
    "miriade_elements.csv": MIRIADE
    + "-get=orbital_params&-name=a:99942&-ep=2029-04-13T20:27:17&-mime=json",
}
for code in ("000", "007", "C60", "309"):
    URLS[f"esa{code}.txt"] = (
        ESA
        + f"ephemerides?des=99942&oc={code}&t0=2029-04-13T20:00Z&t1=2029-04-13T22:30Z&ti=5&tiu=minutes"
    )

if __name__ == "__main__":
    if any(Path(name).exists() for name in URLS):
        raise FileExistsError("Use an empty directory for new snapshots.")
    for name, url in URLS.items():
        print(name, url)
        with urlopen(url, timeout=120) as response:
            data = response.read()
        if b"99942" not in data or b"Apophis" not in data and name != "orbit.eq1":
            raise ValueError(f"Unexpected response for {name}")
        with Path(name).open("xb") as stream:
            stream.write(data)
