"""Optional extraction of terrain and geoid nodes. Requires requests, tifffile and imagecodecs."""

import csv
import io
from pathlib import Path

import requests
import tifffile

SOURCES = {
    "DSM": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N50_00_E007_00_DEM/Copernicus_DSM_COG_10_N50_00_E007_00_DEM.tif",
    "EGM2008": "https://cdn.proj.org/us_nga_egm08_25.tif",
}
LON, LAT = 7.29189036, 50.08798848


def get(url, start, size):
    r = requests.get(
        url, headers={"Range": f"bytes={start}-{start + size - 1}"}, timeout=120
    )
    r.raise_for_status()
    assert r.status_code == 206 and len(r.content) == size
    return r.content


def extract(label, url):
    with tifffile.TiffFile(io.BytesIO(get(url, 0, 65536))) as f:
        p = f.pages[0]
        assert int(p.geotiff_tags["GTRasterTypeGeoKey"]) == 2
        dx, dy, _ = p.tags["ModelPixelScaleTag"].value
        _, _, _, x0, y0, _ = p.tags["ModelTiepointTag"].value
        h = p.tilelength
        assert p.tilewidth == h
        j = int((LON - x0) / dx)
        i = int((y0 - LAT) / dy)
        index = (i // h) * ((p.shape[1] + h - 1) // h) + j // h
        data = get(url, p.dataoffsets[index], p.databytecounts[index])
        pixels = p.decode(data, index)[0][0, :, :, 0]
        for ii in [i, i + 1]:
            for jj in [j, j + 1]:
                assert ii // h == i // h and jj // h == j // h
                yield [
                    label,
                    ii,
                    jj,
                    x0 + jj * dx,
                    y0 - ii * dy,
                    float(pixels[ii % h, jj % h]),
                ]


if __name__ == "__main__":
    with Path("heights.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["field", "row", "column", "lon", "lat", "metres"])
        for name, src in SOURCES.items():
            writer.writerows(extract(name, src))
