"""Check the ESA fit on withheld intervals, four observatories, two catalogues and JPL."""

import csv
import json

import erfa
import numpy as np
from scipy.interpolate import CubicHermiteSpline, CubicSpline
from scipy.optimize import least_squares

from crossings import fit_site, h0, lat0, lon0, seeds, station
from fit import AU, JD, D, K, directions, integrate, norm, read, residual, solve, t

# MPC observatory code, east longitude, rho cos phi', rho sin phi'.
SITES = {
    "000": (0, 0.62411, 0.77873),
    "007": (2.33675, 0.659470, 0.749223),
    "C60": (7.06926, 0.634261, 0.770545),
    "309": (289.59569, 0.909943, -0.414336),
}
LON, LAT = 7.29189036, 50.08798848


def height(field):
    with (D / "heights.csv").open() as stream:
        rows = [row for row in csv.DictReader(stream) if row["field"] == field]
    x, y, z = [np.array([float(r[k]) for r in rows]) for k in ("lon", "lat", "metres")]
    assert x.min() <= LON <= x.max() and y.min() <= LAT <= y.max()
    w = (1 - abs(x - LON) / np.ptp(x)) * (1 - abs(y - LAT) / np.ptp(y))
    assert abs(w.sum() - 1) < 1e-9
    return w @ z


def station_test(state, code):
    utc, sky = read(D / f"esa{code}.txt")
    assert np.array_equal(utc, np.arange(72000, 81001, 300))
    lon, x, z = SITES[code]
    a = np.deg2rad(lon)
    origin = 6378.137 * np.array([x * np.cos(a), x * np.sin(a), z])
    _, earth = erfa.epv00(JD, (utc + 69.184) / 86400)
    vel = earth["v"] * (AU / 86400)

    def error(eop):
        dut, xp, yp = eop
        rot = erfa.c2t06a(
            JD, (utc + 69.184) / 86400, JD, (utc + dut) / 86400, xp * K, yp * K
        )
        pos = rot.transpose(0, 2, 1) @ origin
        return directions(state, utc, vel, pos) - sky

    return utc, error


def diagnostic(state, site):
    tests = [station_test(state, c)[1] for c in SITES]

    def f(eop, subset=tests):
        return np.array([fn(eop) for fn in subset]) / K

    def show(eop):
        rms = np.sqrt((f(eop) ** 2).sum(2).mean(1))
        print(
            "orientation",
            eop,
            "RMS arcsec by site",
            rms,
            "all",
            np.sqrt((rms**2).mean()),
        )
        return rms

    def fit(subset):
        return least_squares(
            lambda eop: f(eop, subset).ravel(), [-0.1, 0.2, 0.25], diff_step=1e-3
        ).x

    # Purely diagnostic. Do not substitute the fitted angles in the station predictions.
    base = show(np.zeros(3))
    assert np.all((base > 0.3) & (base < 0.4))
    dut = least_squares(lambda x: f([x[0], 0.0, 0.0]).ravel(), [-0.1], diff_step=1e-3)
    show([float(dut.x[0]), 0, 0])
    show(fit(tests))
    print("Fit only European stations, test on Chile")
    show(fit(tests[:3]))
    utc, error = station_test(state, "C60")
    # Carry only the small angular difference from Bonn. This is an alternative convention test.
    offset = CubicSpline(utc, -error(np.zeros(3)), extrapolate=False)
    b, epoch = station(state, *site, offset=offset)
    print("Bonn residual transfer, signed metres", b, "UTC seconds", epoch)
    assert max(abs(b)) < 100


def jpl(path):
    v = np.loadtxt(path, delimiter=",", skiprows=1)
    time = np.rint((v[:, 0] - JD) * 1440) * 60
    assert abs((v[:, 0] - JD) * 86400 - time).max() < 0.00006
    orbit = CubicHermiteSpline(time, v[:, 1:4], v[:, 4:7], extrapolate=False)

    def state(t):
        tau = t + 69.184 + erfa.dtdb(JD, (t + 69.184) / 86400, 0.0, 0.0, 0.0, 0.0)
        # The frozen excerpt includes consecutive minute rows bracketing each event.
        i = np.searchsorted(time, tau)
        assert (time[i] - time[i - 1] == 60).all()
        return np.column_stack((orbit(tau), orbit(tau, 1)))

    return state


def third_source(state):
    # Do not average nominal ephemerides with incompatible inputs.
    info = json.loads((D / "miriade.json").read_text())
    assert info["sso"]["parameters"]["source"] == "ASTORB"
    first = info["data"][0]
    utc = np.array([float(seeds[0])])
    assert abs((first["Date"] - JD) * 86400 - utc.item()) < 0.001
    ra, dec = (
        K * (np.array(first[k].split(":"), float) @ [3600, 60, 1])
        for k in ("RA", "DEC")
    )
    ray = np.array(
        [np.cos(15 * ra) * np.cos(dec), np.sin(15 * ra) * np.cos(dec), np.sin(dec)]
    )
    _, earth = erfa.epv00(JD, (utc + 69.184) / 86400)
    fitted = directions(state, utc, earth["v"] * AU / 86400)[0]
    angle = np.rad2deg(np.arccos(fitted @ ray))
    print("Miriade ASTORB geocentric angular difference at 20:27:17 in degrees", angle)
    assert 1 < angle < 3


def main():
    dsm = height("DSM")
    egm = height("EGM2008")
    site = [LON, LAT, dsm + egm]
    print("Sampled longitude, latitude and height", site, "DSM", dsm, "EGM", egm)
    z = solve()
    state = integrate(z)
    print("Fitted 21:45 state, km and km/s", state(78300))
    select = (t < 20 * 3600) | (t > 22.5 * 3600)
    alt = solve(select)
    for name, x, mask in [("all", z, slice(None)), ("held out", alt, ~select)]:
        rms = np.sqrt((residual(x)[:, mask] ** 2).mean(1))
        print(name, "direction RMS in arcsec", rms)
        assert max(rms) < 0.006
    distance = 1000 * norm((state(seeds) - integrate(alt)(seeds))[:, :3])
    print("Holdout change, m", distance)
    assert max(distance) < 1
    for name, loc in [("Original", [lon0, lat0, h0]), ("ESA site", site)]:
        for cat in [True, False]:
            b, utc = station(state, *loc, gaia=cat)
            print(
                name, "Gaia" if cat else "Hip2", "signed metres", b, "UTC seconds", utc
            )
            if loc == site:
                assert max(abs(b)) < (2 if cat else 25)
            else:
                assert min(abs(b)) > 1100
    best = fit_site(state, site[2])[0]
    assert max(abs(best - [LON, LAT])) < 1e-6
    diagnostic(state, site)
    third_source(state)
    # This JPL excerpt enters only after the ESA work is complete.
    path = D / "jpl_excerpt.csv"
    horizon = jpl(path)
    print(
        "ESA vs JPL 3D separation in km", norm((state(seeds) - horizon(seeds))[:, :3])
    )
    for loc in [[lon0, lat0, h0], site]:
        print("JPL signed misses in m at", loc, station(horizon, *loc)[0])
    old = [7.26292, 50.08365, 426.24]
    print("ESA signed misses at published Gaia test location", station(state, *old)[0])
    print("Matched JPL test", station(horizon, *old)[0])

    def xyz(loc):
        return erfa.gd2gc(1, *np.deg2rad(loc[:2]), loc[2])

    print(
        "Sampled station separations, metres",
        norm(xyz(site) - xyz(old)),
        norm(xyz(site) - xyz([lon0, lat0, h0])),
    )
    assert max(abs(station(horizon, *old)[0])) < 13


if __name__ == "__main__":
    main()
