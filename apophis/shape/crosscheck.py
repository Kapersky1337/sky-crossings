"""Check the transcription of a radar mesh against another conversion of the same model."""
import argparse
import hashlib
import json
import struct
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from scipy.spatial import cKDTree

from geometry import raw

HERE = Path(__file__).resolve().parent
GALAXY = "https://galaxy-static.galaxy-3d.workers.dev/assets/models/apophis/apophis_shape_1k.glb"
REGISTRY = "https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:gbo.ast-apophis.jpl.radar.shape_model:data/members"
FIELDS = [
    "lidvid", "title", "ops:Data_File_Info.ops:file_ref",
    "ops:Data_File_Info.ops:file_size", "ops:Data_File_Info.ops:md5_checksum",
    "pds:Table_Character.pds:records", "pds:Table_Character.pds:offset",
    "pds:Record_Character.pds:record_length", "pds:Field_Character.pds:field_format",
    "pds:Field_Character.pds:field_location",
]


def registry_subset(snapshot):
    (record,) = (
        item["properties"] for item in snapshot["data"]
        if item["properties"]["lidvid"][0].endswith("apophis_v233s7_obj::1.0")
    )
    return {key: record[key] for key in FIELDS}


def extract(data):
    """Keep only the numerical positions and face indices of the second copy."""
    assert hashlib.sha256(data).hexdigest() == "5d8487516460833e12277c3d82dfb4024b84910bbcf040b6d54b53a085a2438c"
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON")
    meta = json.loads(data[20:20 + n])
    assert meta["meshes"][0]["primitives"][0]["indices"] == 2
    assert meta["meshes"][0]["primitives"][0]["attributes"]["POSITION"] == 0
    start = 28 + n
    vertices, facets = (meta["bufferViews"][i] for i in (0, 2))
    v = np.frombuffer(data, "<f4", 6000, start + vertices["byteOffset"]).reshape(-1, 3)
    f = np.frombuffer(data, "<u2", 11988, start + facets["byteOffset"]).reshape(-1, 3)
    return v, f


def refresh():
    """Recheck the source numbers online without overwriting the frozen data."""
    request = Request(REGISTRY, headers={"Accept": "application/json"})
    with urlopen(request, timeout=45) as response:
        label = registry_subset(json.load(response))
    payload = subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "45", GALAXY])
    v, f = extract(payload)
    return label, v, f


def check(v, f, w, g):
    """Resolve vertex ordering, check triangles, then fit a rigid transform without a scale."""
    _, order = cKDTree(w).query(v)
    assert len(np.unique(order)) == len(v) == len(w)
    assert np.array_equal(order[f], g)
    a = v - v.mean(axis=0)
    b = w[order] - w.mean(axis=0)
    left, _, right = np.linalg.svd(a.T @ b)
    rotation = left @ right
    assert abs(np.linalg.det(rotation) - 1) < 1e-9
    distances = np.linalg.norm(a @ rotation - b, axis=1)
    print(len(v), "matched vertices and", len(f), "matching ordered triangles")
    print("Maximum vertex discrepancy in metres", distances.max())
    print("RMS vertex discrepancy in metres", np.sqrt(np.mean(distances**2)))
    assert distances.max() < 0.00002


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Verify the two online sources.")
    args = parser.parse_args()
    v, f = raw()
    label = json.loads((HERE / "pds-product.json").read_text())
    assert [len(v), len(f)] == list(map(int, label["pds:Table_Character.pds:records"]))
    with np.load(HERE / "galaxy-geometry.npz", allow_pickle=False) as frozen:
        w, g = frozen["vertices_km"], frozen["faces"]
    if args.refresh:
        latest, x, h = refresh()
        assert latest == label
        assert np.array_equal(x, w) and np.array_equal(h, g)
    check(v, f, w.astype(float) * 1000, g)


if __name__ == "__main__":
    main()
