# Independent ray calculation for the German candidate

**Zeel Patel · 28 December 2026**

Can one observer be near all three shadow axes? This check uses a different computational route from direct topocentric sky coordinates. Both routes rely on the same JPL orbit. Agreement is a check on geometry. It does not independently verify that the future asteroid trajectory will follow this path.

**This is a screening result. Do not use the example coordinate or times as station guidance.** A change of orbit, Earth rotation, asteroid shape, or source position may move or remove the overlap.

## Frozen test

The test coordinate is 50.08365° N, 7.26292° E. This point was selected for its nominal alignment. Its extra decimal places permit numerical replay. The earlier zero-height test point was over a kilometre away. At this coordinate, bilinear interpolation of the Copernicus surface gives 377.63 m above the EGM2008 geoid. Adding the local geoid undulation of 48.61 m gives 426.24 m above the WGS84 ellipsoid. Buildings and trees may contribute to a digital surface model.

| 13 April 2029 UTC, nominal | HIP | Star altitude | Sun altitude | Speed across sightline | Central duration for 340 m |
|---|---:|---:|---:|---:|---:|
| 20:27:17.272 | 53273 | 37.24° | −18.34° | 5.684 km/s | 60 ms |
| 21:41:54.823 | 39659 | 40.54° | −25.91° | 7.543 km/s | 45 ms |
| 22:13:51.592 | 30827 | 25.62° | −28.15° | 6.921 km/s | 49 ms |

The entries are nominal times of closest approach to each vacuum ray. A diameter divided by speed gives the illustrative central duration. Actual chords depend on orientation and shape. Light from Apophis still reaches the observer. The star need not disappear visibly to a human observer. Diffraction, finite star size, glare, exposure time, atmospheric transparency and scintillation affect the signal.

| Input and atmospheric scenario | HIP 53273 | HIP 39659 | HIP 30827 |
|---|---:|---:|---:|
| Gaia, vacuum | 6.66 m | 3.06 m | 12.30 m |
| Gaia, 2.3 m zenith excess path | 2.84 m | 0.90 m | 2.82 m |
| Hipparcos re-reduction, vacuum | 16.93 m | 0.28 m | 28.29 m |
| Hipparcos re-reduction, 2.3 m zenith excess path | 13.11 m | 3.68 m | 18.82 m |

Values are absolute perpendicular misses in each star's sky plane at the fixed point. **They are not prediction uncertainties.** HIP 30827 has Gaia RUWE 6.44. A simple astrometric solution may poorly describe this source. Proper motion and parallax differences across releases are real limits. The negative Hipparcos parallax for this source is set to zero in the comparison.

## Ray model

Use cubic Hermite interpolation of one-minute geocentric ICRF geometric states. At TDB time t when the ray meets Apophis, let p be its geocentric position. Propagate the source's ICRF tangent-plane motion from its catalogue epoch, including annual parallax. Correct its unit vector s for terrestrial barycentric translation during the remaining light travel time by normalizing s + vEarth/c. Earth rotation enters separately through the WGS84 station at reception. This translation is essential at short ranges. The observer's common aberration is not applied a second time.

Iterate the arrival time and the epoch of minimum perpendicular distance, including the observatory's rotational velocity. Use ERFA epv00 Earth states and IAU 2006/2000A rotation. Assume TT − UTC = 69.184 s, UT1 − UTC = 0 s and zero polar motion. Future Earth orientation and leap seconds are unresolved. Neglect stellar acceleration, light bending and sub-millisecond timing terms. The optional atmospheric perturbation uses a plane-parallel first-order expansion of Snell's law. A zenith excess path Z shifts the vacuum intercept horizontally away from the star by Z cos(altitude) / sin³(altitude). The chosen 2.3 m illustrates sensitivity. It is not a weather forecast. See [background on lateral refraction](https://opg.optica.org/josaa/abstract.cfm?uri=josaa-41-7-1310).

## What coherent orbit errors could do

This is a **conditional deterministic test**, without an orbit covariance or estimated probability. One six-component initial state error evolves through Earth's point-mass tidal field along the nominal JPL trajectory. It must simultaneously fit all 109 sampled one-minute projected sky ellipses and range intervals at their reported three-sigma scales. A second test also imposes linearized range-rate intervals. These define a hypothetical error set. They do not specify a joint confidence region.

Write the signed misses as b + Jz − Aq. Here q is a freely chosen east/north displacement in a fixed local tangent plane, z the initial orbit perturbation, and A the three projected path normals. Let w span the nullspace of the transpose of A with sum of absolute entries one. The smallest achievable worst absolute miss is exactly |wᵀ(b + Jz)|. The lower bound follows by multiplying the residual by w. Equality follows because setting the three residuals to sign(w) times the signed bound leaves a vector in the column space of A.

We maximize that scalar over coherent perturbations. For each normalized ellipse, 128 directions and their negatives give an outer polygon. The LP dual checks the upper bound numerically. Rescaling a feasible witness into the curved ellipses checks how much the polygon matters. The variational equations use the Earth monopole gradient μ(3uuᵀ − I)/r³ with μ = 398600.435507 km³/s². The nominal path itself comes from JPL. Other perturbation gradients and all higher-order terms are omitted.

| Constraints | Worst change in best attainable miss | Total upper estimate including nominal 1.87 m | Example movement of optimum |
|---|---:|---:|---:|
| Sky ellipses and ranges | 119.199 to 119.208 m | 121.083 m | 22.25 km |
| Also range rates | 109.674 to 109.683 m | 111.557 m | 22.26 km |

**Correction to the optional rate row in v1.0.0.** The earlier constraint differentiated the changing line of sight as well as the range. Projecting the velocity error onto the nominal sightline matches the archived Horizons rate scales to within 0.15% in [validation](../orbit/). This convention is inferred empirically. The [Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html) describes quantity 39 without an explicit derivative. The main sky and range calculation is unchanged.

The order of operations matters. The observer may move **after** the state error is chosen. A fixed station has no such protection. The apparent resilience of the three-way geometry depends on nearby parallel tracks. Moving tens of kilometres may invalidate the plane approximation, encounter sharply different terrain or put the optimum on inaccessible land. The 170 m circular radius is an illustration. Actual projected radii can differ. None of the envelopes accounts for all catalog, shape, surface or timing effects. This analysis makes no assertion that a common usable station exists.

## Replay

From this directory, install the pinned requirements in a clean Python environment and run `python check.py`. Tested on Python 3.14. It needs no network and does not edit the inputs. To re-extract the numerical inputs, run the absolute paths to `download.py` and `sample.py` from a separate scratch directory with requests, tifffile and imagecodecs installed. The first script checks the orbit solution number. A future replacement solution needs a fresh analysis. The table values may change at the sources.

## Data

- [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html), solution 220 for 99942 Apophis, DE441, retrieved 28 December 2026. Geometric vectors refer to the Earth centre. The sky uncertainty query uses a nearby fixed proxy site at 7.262° E, 50.084° N, 450 m. The original angle is measured from increasing right ascension toward increasing declination. [API](https://ssd-api.jpl.nasa.gov/doc/horizons.html).
- [Gaia DR3](https://doi.org/10.1051/0004-6361/202243940) via [GAVO](https://dc.g-vo.org/gaia/q3/cone2/info). Based on data from the European Space Agency's Gaia mission processed by the Gaia Data Processing and Analysis Consortium, with funding from national institutions participating in the Gaia Multilateral Agreement. Reference epoch 2016.0. [Hipparcos re-reduction by F. van Leeuwen](https://doi.org/10.1051/0004-6361:20078357), epoch 1991.25, via [CDS VizieR](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311). Angular coordinates in degrees, parallaxes in mas, proper motions in mas/year. RA motion includes cos(dec).
- [Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), tile N50 E007, and [NGA EGM2008](https://cdn.proj.org/us_nga_egm08_25.tif) via PROJ. Only the local interpolation nodes are retained. Reuse of source data follows their original terms.

[Copernicus attribution](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)

```
produced using Copernicus WorldDEM-30
© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
provided under COPERNICUS by the European Union and ESA; all rights reserved.
```
