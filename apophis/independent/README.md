# Two orbit solutions, two different places

**Zeel Patel · 28 December 2026 · Numerical cross-check**

I reconstructed the local motion of Apophis from [541 directions published by ESA's Near-Earth Object Coordination Centre](esa500.txt). I then tested the three stars previously selected using JPL Horizons. The ESA fit uses no JPL asteroid positions, velocities or ranges. The two solutions produce a close triple in the same part of western Germany, at different model locations.

**Moving the camera matters.** The nominal points below are 2.13 km apart. Each model puts all three shadow axes more than 1.2 km from the other model's point in projection. These are different solutions to an uncertain problem. We have received no confirmation of these candidate occultations from ESA or JPL.

## Matched comparison

Both calculations use Gaia DR3, a rotating WGS84 Earth, vacuum rays and the same time assumptions. Distances in metres are absolute closest separations perpendicular to each line of sight. They are calculated outputs, with no claim of metre-level prediction accuracy.

| Orbit used | Test point | HIP 53273 | HIP 39659 | HIP 30827 |
|---|---|---:|---:|---:|
| JPL 220 | Published Gaia point | 6.7 | 3.1 | 12.3 |
| ESA-derived | Published Gaia point | 1,417 | 1,294 | 1,219 |
| JPL 220 | ESA-derived point | 1,409 | 1,292 | 1,206 |
| ESA-derived | ESA-derived point | 1.0 | 1.0 | 1.0 |
| ESA-derived, Hipparcos 2 instead of Gaia | ESA-derived point | 11.3 | 3.8 | 17.0 |
| ESA-derived, Bonn residual test | ESA-derived point | 55.2 | 50.0 | 49.4 |

The [previous Gaia point](../check/) is 50.08365° N, 7.26292° E, height 426.24 m. The new numerical test point is 50.08798848° N, 7.29189036° E, height 396.635 m. The latter combines a [Copernicus digital surface model](heights.csv) value of 348.011 m and 48.624 m of EGM2008 geoid undulation. Surface height may include trees or buildings. The two points were each selected for favorable alignments. Their separation is neither a confidence interval nor a unique distance between the possible observing regions.

The **original** [Hipparcos-based point](../) at 50.082854° N, 7.264211° E and height 429 m is 2.06 km from the ESA-derived point. With Gaia star inputs at that original point, ESA-derived misses are 1,413, 1,281 and 1,204 m. The different JPL miss distances reported on the main page use direct Horizons observer predictions and Hipparcos stars.

At the ESA-derived point, times of closest approach on 13 April 2029 UTC are 20:27:16.643, 21:41:54.750 and 22:13:51.818. Milliseconds and coordinate decimals permit replay only. The nominal interval is 106 minutes and 35 seconds. At 20:27:17, 21:41:55 and 22:13:52 UTC, the estimated geocentric positions of Apophis in the two solutions differ by 2.727, 2.664 and 2.793 km in three dimensions.

## Tests that could have failed

1. **Recovering range without using JPL.** The ESA table rounds the Earth distance to 0.000 au. [fit.py](fit.py) fits a six-dimensional position and velocity at 21:45 UTC using only angles from 17:00 to 02:00 UTC. Earth gravity supplies the trajectory curvature. A 39,000 km initial scale and a finite difference of the angles seed the nonlinear fit. The RMS residuals east and north are 0.00388 and 0.00298 arcseconds. These are close to the table's rounding precision. They measure reconstruction error against the input predictions, not future orbital accuracy.
2. **Remove the entire event window.** Omit all 151 directions from 20:00 through 22:30 UTC. Refit the other 390, including a fresh initial guess. The omitted directions have RMS residuals of 0.00384 and 0.00337 arcseconds. The three model positions move by 0.38, 0.27 and 0.23 m. The omitted rows come from the same predicted trajectory.
3. **Try four observatories.** The model predicts 124 additional directions from Greenwich, Paris, Bonn and Cerro Paranal. ESA's own tables there differ from the prediction by a combined angular RMS of 0.346 arcseconds. This is tens of metres at event ranges. A single fitted UT1 offset of −0.213 s lowers the RMS to 0.180 arcseconds. Fitting two effective pole angles too gives 0.044 arcseconds but requires a large effective pole shift, and extrapolation from Europe to Chile leaves 0.209 arcseconds in Chile. The discrepancy remains unexplained. None of these fitted orientation adjustments is applied.
4. **Transfer the Bonn discrepancy.** Interpolate the small three-component difference between the Bonn directions from ESA and the model every five minutes. Apply that difference to the predicted angular direction at the test point. This sensitivity test moves the largest model miss to 55 m. It assumes the discrepancy transfers locally. It is neither a bound nor a calibration.
5. **Ask another service.** At 20:27:17 UTC, an [IMCCE/LTE Miriade request](miriade.json) using [ASTORB elements](miriade_elements.csv) and INPOP21a returned a geocentric direction **1.685° away** from the ESA-derived direction. This comparison does not support the closely matched geometry. The origin of the disagreement is unresolved. See the [same-element and time-scale tests](../control/). We did not average these solutions or use the general-service output to determine an observing point.

## How the calculation works

The short-arc integration uses DOP853 in geocentric Cartesian coordinates, a terrestrial monopole with J2 and differential accelerations from the Sun and Moon using ERFA epv00 and moon98. Time intervals are uniform seconds. The pole used for J2 is frozen at the central epoch. We iterate one-way light time, subtracting Earth's barycentric motion during propagation. This treatment assumes astrometric J2000 directions. The receiving observatory rotates with IAU 2006/2000A, TT minus UTC of 69.184 s, UT1 equal to UTC and zero polar motion. We omit relativistic trajectory terms, stellar acceleration, refraction and light bending. The brief fit cannot be extrapolated to other dates.

[crossings.py](crossings.py) propagates catalogue proper motions and annual parallax, with negative parallax set to zero. It iterates closest approach using the relative transverse velocity and solves a local equal-absolute-miss condition for the three events. The station fit is conditional on the chosen surface height. [validate.py](validate.py) checks the frozen location against bilinear terrain samples and reproduces the two-model comparison. It uses JPL vectors only after completing the ESA fit and controls.

The 170 m circular radius in the [main study](../) is illustrative. Neither a site nor a probability is established. Uncertainty includes the future orbit, shape, star astrometry, atmosphere and Earth orientation. The catalogues, target selection and some physical inputs are shared. ESA's [Aegis](https://www.esa.int/el/articles/near-earth-object-coordination-centre) computes its own asteroid orbits and [also uses DE441 planetary data](https://neo.ssa.esa.int/-/neocc-orbit-determination-and-impact-monitoring-software-update). The two systems may use many of the same observations.

## Replay and sources

Run these commands in this directory with Python 3.14.

```sh
python -m pip install -r requirements.txt
python validate.py
```

The replay is offline. [collect.py](collect.py) records exact query URLs for fresh service downloads. [sample.py](sample.py) retrieves local terrain nodes using requests, tifffile and imagecodecs. Run each optional downloader from an empty directory. New orbits may change the numerical results.

- ESA / NEOCC [automated data access](https://neo.ssa.esa.int/computer-access), retrieved 28 December 2026. [Geocentre](esa500.txt), [Greenwich](esa000.txt), [Paris](esa007.txt), [Bonn](esaC60.txt), [Cerro Paranal](esa309.txt). The [equinoctial element file](orbit.eq1) is provided for context only. The fitted trajectory derives from the geocentre table.
- [MPC observatory coordinates](https://minorplanetcenter.net/iau/lists/ObsCodes.html) and [Miriade service documentation](https://ssp.imcce.fr/webservices/miriade/api/ephemcc/).
- JPL Horizons solution 220, [excerpt](jpl_excerpt.csv) from [the geometric vectors](../check/vectors.csv), retrieved 28 December 2026. The [star table](stars.csv) is the same Gaia DR3 and Hipparcos re-reduction input used for the [published Gaia calculation](../check/). See that calculation for catalogue credits and retrieval scripts.
- [Copernicus GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), [licence](https://dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf), and [NGA EGM2008 via PROJ](https://cdn.proj.org/us_nga_egm08_25.tif).

```
produced using Copernicus WorldDEM-30
© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
provided under COPERNICUS by the European Union and ESA; all rights reserved.
```
