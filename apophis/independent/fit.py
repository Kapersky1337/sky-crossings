"""Infer the short geocentric state from ESA directions alone. Times in UTC seconds after 2029-04-13 00:00."""

from pathlib import Path

import erfa
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

D = Path(__file__).parent
JD = 2462239.5
AU = 149597870.7
C = 299792.458
K = np.pi / 648000
CENTRE = 21 * 3600 + 45 * 60
OMEGA = 7.292115e-5


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / norm(x)[..., None]


def read(path):
    rows = [s for s in path.read_text().splitlines() if "Apr 2029" in s]
    t = np.array([float(s[20:32]) for s in rows])
    time = np.round((t - 62239) * 1440) * 60
    assert np.max(abs((t - 62239) * 86400 - time)) < 0.1
    assert all(s[49] in "+-" for s in rows)
    a = (
        15
        * K
        * np.array([np.array(s[33:48].split(), float) @ [3600, 60, 1] for s in rows])
    )
    d = K * np.array(
        [
            (1 if s[49] == "+" else -1)
            * (np.array(s[50:62].split(), float) @ [3600, 60, 1])
            for s in rows
        ]
    )
    return time, np.array([np.cos(a) * np.cos(d), np.sin(a) * np.cos(d), np.sin(d)]).T


t, s = read(D / "esa500.txt")
assert np.array_equal(t, np.arange(17 * 3600, 26 * 3600 + 1, 60))
e = unit(np.cross([0, 0, 1], s))
n = np.cross(s, e)
soltime = (t + 69.184) / 86400
sun, earth = erfa.epv00(JD, soltime)
earthvel = earth["v"] * (AU / 86400)
to_sun = CubicSpline(t, -sun["p"] * AU)
to_moon = CubicSpline(t, erfa.moon98(JD, soltime)["p"] * AU)
pole = erfa.c2i06a(JD, (CENTRE + 69.184) / 86400)[2]
GM = 398600.4355
J2 = 0.00108263


def gravity(t, z):
    r = z[:3]
    r2 = r @ r
    c = r @ pole
    a = -(GM / r2**1.5) * (
        r + 1.5 * J2 * 6378.137**2 / r2 * ((1 - 5 * c * c / r2) * r + 2 * c * pole)
    )
    for m, body in [(4902.8, to_moon), (132712440042, to_sun)]:
        b = body(t)
        p = b - r
        a += m * (p / (p @ p) ** 1.5 - b / (b @ b) ** 1.5)
    return np.r_[z[3:], a]


def integrate(z):
    # Scaled velocity parameters keep angular sensitivity near that of position.
    scale = np.array([1.0, 1.0, 1.0, 1e-4, 1e-4, 1e-4])

    def arc(end):
        solution = solve_ivp(
            gravity,
            (CENTRE, end),
            z * scale,
            method="DOP853",
            dense_output=True,
            rtol=2e-12,
            atol=1e-13,
        )
        if not solution.success:
            raise RuntimeError(solution.message)
        return solution.sol

    first, last = arc(t.min() - 5), arc(t.max() + 5)

    def state(epoch):
        epoch = np.atleast_1d(epoch)
        early = epoch < CENTRE
        out = np.empty((len(epoch), 6))
        if early.any():
            out[early] = first(epoch[early]).T
        if (~early).any():
            out[~early] = last(epoch[~early]).T
        return out

    return state


def directions(state, t, vel, station=None):
    # First-order barycentric translation of Earth over down-leg light time.
    if station is None:
        station = np.zeros(3)
    delay = 0.0
    for _ in range(4):
        v = state(t - delay)[:, :3] - station - vel * np.asarray(delay)[..., None]
        delay = norm(v) / C
    return unit(v)


def residual(z):
    u = directions(integrate(z), t, earthvel) - s
    return np.array([(u * ax).sum(axis=1) / K for ax in [e, n]])


def solve(select=None, guess=None):
    if select is None:
        select = np.ones_like(t, dtype=bool)
    # Use only the selected directions even for the initial guess.
    i = (
        np.argmin(
            abs(t[1:-1] - CENTRE) + 1.0e6 * (~(select[1:-1] & select[2:] & select[:-2]))
        )
        + 1
    )
    if guess is None:
        guess = np.r_[s[i] * 39000, (s[i + 1] - s[i - 1]) / 120 * 39000 * 1e4]
        if t[i] != CENTRE:
            guess[:3] += guess[3:] * 1e-4 * (CENTRE - t[i])
    fit = least_squares(
        lambda z: residual(z)[:, select].ravel(),
        guess,
        diff_step=1.0e-7,
        ftol=1e-10,
        xtol=1.0e-12,
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x
