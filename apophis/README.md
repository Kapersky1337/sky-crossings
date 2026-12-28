# One asteroid. Three blinks?

**Zeel Patel · 28 December 2026 · Exploratory prediction**

**Update · 28 December 2026** · A [separate fit to ESA directions](independent/) finds a similar arrangement at a different point. Test a [seven-camera line](network/), inspect the [forecast model](orbit/) and [calibration failures](calibration/), read about [stellar variability](stars/) and check [earlier work](priority.md). A [third service gives a conflicting direction](control/). These are calculations by the same project. External confirmation is pending.

[Interactive test](https://kapersky1337.github.io/sky-crossings/#test) · [Eight events](events.csv) · [Alternative fits](sensitivity.csv) · [Second implementation and orbit test](check/)

**Radar model update** · [Turn the preliminary shape](https://kapersky1337.github.io/sky-crossings/experiment/#rotation), [check the inner sphere](shape/), [test the new layout](robust/) and [compare timing methods](radar-calibration/). This uses two conversions of the same radar product. The first seven-camera experiment below uses a circular disk.

A single model location in western Germany lies inside three nominal shadow bands on the night of the [safe 2029 Apophis flyby](https://science.nasa.gov/solar-system/asteroids/apophis-facts/). A camera must turn between events. Apophis stays luminous even if it blocks the entire star. What a high-speed instrument could record is a dip in their combined light.

| Star | 13 April UTC | Star altitude | Sun altitude | Direct miss | Nominal chord | Approximate fraction of combined light lost |
|---|---|---:|---:|---:|---:|---:|
| HIP 53273 | 20:27:17 | 37.2° | −18.3° | 45 m | 58 ms | 9% |
| Mu¹ Cancri · HIP 39659 | 21:41:55 | 40.5° | −25.9° | 17 m | 45 ms | 10% |
| 48 Aurigae · HIP 30827 | 22:13:52 | 25.6° | −28.2° | 42 m | 48 ms | 31% |

The intervals add up to 106 minutes and 34 seconds. All figures are predictions. No occultations have been observed for this future flyby. Coordinates in the tables are computational inputs, unsuitable for choosing where to set up a telescope. A trip based on these numbers alone would be premature.

## What could break this?

- The nominal radius is 170 m. The JPL sky-plane 3σ semiaxes project to **0.84 to 2.58 km** at the three events. Each axis is measured across the sightline and is not a ground corridor. An orbit revision could move the pattern, change the overlap or remove it. There is no estimate of the probability of three occultations at one site.
- A [second implementation](check/) propagates a shared perturbation across all three events using the linearised terrestrial gravity gradient. In this simplified calculation, the best attainable maximum miss stays below 122 m, provided the observer can relocate after the orbit changes. One solution moves the optimum 22.25 km. Projection, terrain, atmosphere, asteroid shape and the allowed perturbation set all limit the calculation. It gives no assurance for a fixed site.
- The Hipparcos and Gaia fits agree on the pattern. Gaia's RUWE for 48 Aurigae is 6.44. Its single-star fit deserves particular caution. The two catalogues do not resolve all photocentre motion. The star screen is exploratory and the targets were selected after the search.
- The nominal durations assume a circular 340 m silhouette, straight relative motion and point sources. The fractional flux loss is `1 / (1 + 10**(0.4 * (m_star - m_asteroid)))`. A complete blockage is assumed. The numbers depend on bandpass, rotation, blending, exposure, diffraction and observing conditions. They are illustrative.
- Both calculations use JPL orbit 220. A separate numerical implementation checks the geometry. No external observer or orbit team has yet verified the result.

## Where the candidate came from

[discover.py](discover.py) uses [HYG v4.1](https://github.com/astronexus/HYG-Database/tree/main/hyg/CURRENT) and the geocentric JPL observer table for 29 hours starting 13 April 2029 at 00:00 UTC. A 20-second cone search with a 6,390 km Earth radius returned 464 candidate catalogue rows with magnitudes above zero through 6.5. Four-second ray samples, star altitude at least 10°, Sun altitude at most −8°, and longitude cuts to avoid the date line left 420 track segments. A planar search refined 887 candidate pair intersections and looked for a third nearby path. The procedure can miss tangencies and double-count close stellar systems. Those counts describe a search, not verified occultations.

The examples selected for checking were a triple over land, a second triple over water north of Scotland, and a pair of brighter targets in Western Australia. The first offshore event is in twilight. All candidate calculations use light travel time and a rotating Earth. The illustrations in the film are deliberately schematic.

## From orbit to camera

1. [paths.py](paths.py) reads JPL Horizons solution 220 with DE441, queried on 28 December 2026. It interpolates [one-minute geocentric astrometric positions and ranges](input/geocenter.txt) in Cartesian ICRF coordinates. The JPL astrometric positions already account for down-leg light time. Use the change in reception time between the geocentre and observer to shift Earth's barycentric position. The velocity comes from ERFA epv00. Rotate with IAU 2006/2000A on WGS84. The first solver assumes UT1 equals UTC, TT minus UTC of 69.184 seconds and zero polar motion.
2. [catalogs.py](catalogs.py) propagates [Hipparcos 2](input/hip2.tsv) from 1991.25, including proper motion and annual parallax. Negative catalogue parallax is set to zero. The [Gaia](input/gaia.csv) sensitivity calculation uses epoch 2016 and falls back to Hipparcos when proper motion is absent. HYG is a third screening choice. We ignore perspective acceleration. The proper motions and Earth position in this solver use a representative time on the event date.
3. [solve.py](solve.py) varies east, north and event times to minimise the largest distance between the nominal asteroid centre and the relevant line of sight. The German test input is 50.082854° N, 7.264211° E at 429 m WGS84 ellipsoidal height. [Terrain samples](input/terrain.csv) near that solution give 380 m plus about 49 m of geoid separation. Elevations are approximate. The second implementation independently samples GLO-30 and EGM2008 near the Gaia fit. No survey of a real camera location is implied.
4. [direct.py](direct.py) checks those coordinates with JPL's observer service using three samples 0.15 s apart per event. Inspect the [German](input/site0.txt), [offshore](input/site1.txt) and [Australian](input/site2.txt) replies. The JPL terrestrial orientation model and our predicted rotation need not match. The discrepancy of tens of metres matters for a 340 m object. Millisecond and coordinate digits permit replay, not millisecond forecasts.
5. [report.py](report.py) forms the normal to the star direction and asteroid velocity. Its dot product with the asteroid vector is the signed closest offset. Moving a virtual camera by E and N metres subtracts the east and north components of that normal times E and N. For an absolute offset b below 170 m, the chord is twice the square root of (170² − b²). Divide by the transverse speed for duration. The simulator assumes a flat tangent plane and fixed orientation. The shift slider perturbs only one event to teach sensitivity. It is not a propagated orbital state.
6. The [sky chart](input/sky.txt) uses a one-minute topocentric Horizons series in ICRF with an HYG star background. Its equatorial chart uses a simple cylindrical projection. The marker positions and symbol sizes are illustrative. The precision calculations use the vectors and catalogues above.

## Replay and provenance

Run the [root replay](../replay.py) for the offline analysis. To repeat the broader source search use `python apophis/discover.py path/to/hygdata_v41.csv` with the downloaded [HYG CSV](https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv). SHA256 of the input was `d9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd`. The eight selected rows are included. Use `sky.py --stars path/to/hygdata_v41.csv` to regenerate the chart background.

Online queries can change. In a scratch copy, run probe.py to refresh the geocentre, direct.py --fetch for site checks, and sky.py --fetch for the German sky track. The Hipparcos query is preserved in its header. The Gaia query is in catalogs.py. The regular replay uses the archived responses.

## Credits

- [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) and NASA/JPL Solar System Dynamics. [Hipparcos new reduction, van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357) via CDS VizieR I/311.
- Data from the European Space Agency [Gaia](https://www.cosmos.esa.int/gaia) mission, processed by the Gaia Data Processing and Analysis Consortium with funding from national institutions participating in the Gaia Multilateral Agreement. [Gaia DR3](https://doi.org/10.1051/0004-6361/202243940).
- [HYG Database v4.1](https://github.com/astronexus/HYG-Database) by David Nash and contributors. Extracted stellar coordinates, visual magnitudes and reduced background table. HYG adaptations, the Apophis visualisation, comparison graphic and film are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Credit Zeel Patel for the comparative work and the source teams for their data.
- [Open-Meteo elevation API](https://open-meteo.com/en/docs/elevation-api) using Copernicus GLO-90. [EGM96](https://cdn.proj.org/us_nga_egm96_15.tif) by NGA via PROJ. See the [Copernicus notice](check/#data) for the independent GLO-30 calculation.
