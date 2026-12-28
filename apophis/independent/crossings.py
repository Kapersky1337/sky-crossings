"""Predict signed closest distances for three stars, under one common station convention."""

import csv

import erfa
import numpy as np
from scipy.linalg import null_space
from scipy.optimize import root

from fit import AU, JD, OMEGA, C, D, K, integrate, norm, solve, unit

__all__ = ["fit_site", "integrate", "solve", "station"]

with (D / "stars.csv").open() as stream:
    rows = list(csv.DictReader(stream))
assert [r["hip"] for r in rows] == ["53273", "39659", "30827"]
seeds = np.array(
    [20 * 3600 + 27 * 60 + 17, 21 * 3600 + 41 * 60 + 55, 22 * 3600 + 13 * 60 + 52],
    float,
)
h0 = 429
lon0, lat0 = 7.264210719390464, 50.08285358831889


def star_direction(gaia=True):
    if gaia:
        keys = "ra dec parallax pmra pmdec"
        epoch = 2016
    else:
        keys = "hip_ra hip_dec hip_plx hip_pmra hip_pmde"
        epoch = 1991.25
    a, d, plx, px, py = np.array(
        [[row[k] for row in rows] for k in keys.split()], float
    )
    a, d = np.deg2rad([a, d])
    u = np.array([np.cos(a) * np.cos(d), np.sin(a) * np.cos(d), np.sin(d)]).T
    e = unit(np.cross([0, 0, 1], u))
    n = np.cross(u, e)
    _, earth = erfa.epv00(JD, (seeds + 69.184) / 86400)
    dt = (JD - 2451545.0 + (seeds + 69.184) / 86400) / 365.25 + 2000 - epoch
    return unit(
        u
        + K
        / 1e3
        * (
            dt[:, None] * (e * px[:, None] + n * py[:, None])
            - earth["p"] * np.maximum(plx, 0.0)[:, None]
        )
    )


def station(state, lon, lat, h, gaia=True, offset=None):
    """Return signed misses in metres and event times. Optional offset is a directional sensitivity test."""
    a, d = np.deg2rad([lon, lat])
    site = erfa.gd2gc(1, a, d, h) * 1e-3
    unitstar = star_direction(gaia)
    time = seeds.copy()
    for _ in range(4):
        rot = erfa.c2t06a(JD, (time + 69.184) / 86400, JD, time / 86400, 0, 0)
        pos = rot.transpose(0, 2, 1) @ site
        _, earth = erfa.epv00(JD, (time + 69.184) / 86400)
        vel = earth["v"] * (AU / 86400)
        dt = 0
        for _ in range(4):
            arc = state(time - dt)
            v = arc[:, :3] - pos - vel * np.asarray(dt)[..., None]
            dt = norm(v) / C
        if offset is not None:
            v += norm(v)[:, None] * offset(time)
        speed = arc[:, 3:] - rot.transpose(0, 2, 1) @ np.cross([0, 0, OMEGA], site)
        normal = unit(np.cross(unitstar, speed))
        along = np.cross(normal, unitstar)
        correction = (v * along).sum(1) / (speed * along).sum(1)
        time -= correction
    assert max(abs(correction)) < 1e-7
    b = (v * normal).sum(1) * 1000
    return b, time


def fit_site(state, h, gaia=True):
    # Solve the local equal-absolute-miss branch. No claim of global optimality.
    def ab(q):
        return np.array([lon0, lat0]) + q / np.array([71600.0, 111200.0])

    def scores(q):
        return station(state, *ab(q), h, gaia)[0]

    normals = (np.array([scores(dq) for dq in np.eye(2)]) - scores([0.0, 0.0])).T
    signs = np.sign(null_space(normals.T)[:, 0])
    sol = root(lambda x: scores(x[:2]) - x[2] * signs, np.zeros(3))
    assert np.max(abs(sol.fun)) < 1.0e-3
    site = ab(sol.x[:2])
    return site, station(state, *site, h, gaia)
