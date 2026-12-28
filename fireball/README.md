# One fireball, two tracks

**Zeel Patel · 28 December 2026 · Washington, USA**

[Interactive investigation](https://kapersky1337.github.io/sky-crossings/fireball/) · [Reconstruction](solutions.csv) · [Individual lines of sight](rays.csv) · [NOAA input files and checksums](sources.csv)

At about 07:48:36 UTC on 14 August 2026, two GOES weather satellites recorded the same bright burst over Washington. Using their separate views, I estimate a main pulse position of 47.709° N, 119.394° W, about **31.5 km high**. This is a stereo estimate of where the light came from. It cannot pinpoint a meteorite.

| Comparison | Distance |
|---|---:|
| Closest separation between the two fitted lines of sight | 0.68 km |
| Main pulse midpoint to CNEOS peak brightness location | 1.83 km |
| Main pulse midpoint to the nearest point anywhere on the Skyfalls segment | 20.40 km |
| Earlier pulse midpoint to the same segment | 20.77 km |

**The 0.68 km distance measures internal agreement. It is not the accuracy of the result.** Nominal orbit positions, assumed cloud surface, shared navigation errors and finite detector footprints all matter.

## What was already known

The [NASA Skyfalls report](https://fireballs.ndc.nasa.gov/skyfalls/events/20260814-074833/) gives a 14.6 km/s speed, a start at 47.412° N, 119.412° W, 77.9 km, and an end at 47.850° N, 119.408° W, 45.5 km. It combines witnesses, cameras and GLM observations. The [NASA JPL CNEOS record](https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2026-08-14&date-max=2026-08-14T23:59:59&vel-comp=true) reports a US government sensor peak at 47.7° N, 119.4° W, 30 km, with entry velocity components 5.2, 22.3 and 0.2 km/s. The [API documentation](https://ssd-api.jpl.nasa.gov/doc/fireball.html) defines those components. The undocumented scalar field is unused.

[A previous paper](https://arxiv.org/abs/2609.06745) already discusses the disagreement between the measured starting speed and the 22.9 km/s vector length. This analysis instead tests the geometry using the underlying GLM group records. The satellite observations overlap with inputs used by Skyfalls. Their reanalysis is not independent field verification. The US government sensor record is a separate published comparison with limited provenance. No external review is implied.

## How to check

From this directory, run `python3 stereo.py`. The geometry uses only Python's standard library, the archived JPL snapshot and [selected NOAA records](groups.csv). It rewrites the results and asserts the key quantities. For a full replay of the NetCDF extraction, install [these packages](requirements.txt) then run `python3 extract.py` followed by `python3 stereo.py`. The extraction verifies all input checksums. [fetch.py](fetch.py) retrieves missing input files from [NOAA's public archive](https://registry.opendata.aws/noaa-goes/). A fresh JPL query may return a revised catalog.

1. In the public archive, select each satellite's 20-second GLM-L2-LCFA file containing 07:48:36. Take group centres within two seconds, two degrees of latitude and three degrees of longitude of the published CNEOS record. The wide window uses CNEOS to find the observations. Its position is never fitted to the rays. Accept group quality code 0. Retain parent flash flags for sensitivity checks. The resulting 317 GOES-18 and 122 GOES-19 records include adjacent samples viewing the same pixels.
2. Use energy-weighted group coordinates in the main burst between 07:48:36.400 and 36.800, with 185 and 104 measurements. The earlier window extends from 35.670 to 36.050. These windows were selected after viewing the light curves. Times use group offsets relative to the file epoch. All output offsets are relative to the CNEOS second. Angles are degrees, distances kilometres and energies femtojoules.
3. GLM geolocates light on an assumed lightning surface. Project the GRS80 geodetic latitude and longitude radially onto a spheroid with equatorial and polar radii 6392.137 and 6362.755 km. This follows the revision 1 convention in [glmtools](https://github.com/deeplycloudy/glmtools/blob/master/glmtools/io/lightning_ellipse.py). See [Virts and Koshak on GLM geolocation](https://journals.ametsoc.org/view/journals/atot/37/9/jtechD190100.xml). Construct each viewing line from that point toward the satellite at its file's nominal longitude and height. Minimise squared distance between the two lines, retaining the midpoint of closest approach. Positions use Earth-centred Cartesian geometry.
4. Join the two Skyfalls positions by a straight three-dimensional chord. Project the midpoint onto the chord and clamp to the endpoints. Also minimise the distance from each viewing line separately to the full segment. Comparing the whole segment avoids assuming that peak brightness is the endpoint. Published altitudes are used as ellipsoid heights without a geoid correction. CNEOS refers to the geoid and the Skyfalls reference is unclear. Such reference differences are small on this scale. The chord need not describe all luminous fragments.

## Attempts to break it

The [solutions table](solutions.csv) includes alternative windows, orbital longitude shifts of 0.1°, the launch-era cloud surface, and a uniform shift of 3 km each way in the nominal cloud surface. The last two shifts give 17.9 and 22.9 km from the Skyfalls segment. Some groups belong to flashes flagged for exceeding the constituent count limit. Removing all flagged parent flashes leaves a distance of 21.7 km. The brightest individual groups give 20.2 km. Nine [50 ms intervals](frames.csv) containing observations from both satellites give 19.7 to 21.7 km. Among [439 individual group rays](rays.csv), the smallest nominal distance to the segment is 16.08 km. None of these measurements is an independent trial or a confidence interval.

For a cross-check I selected the [seven CNEOS records](controls.csv) with reported heights between 20° and 60° N, 70° and 130° W from 8 April 2025 to 4 October 2026 inclusive. These limits were selected after the Washington case. I used the brightest accepted group per satellite. Washington and three other events had both views. In the other three paired cases the midpoint-to-CNEOS distances were 3.4, 5.8 and 7.1 km. Three additional events had only one view. This small group cannot calibrate an uncertainty distribution.

A resolution would require the original astrometric camera fits, exact satellite navigation and detector footprints, and clarification of which luminous portion each trajectory refers to. There is no assertion that a particular team is wrong. No new impact, recovered meteorite, definitive speed or fall zone is claimed.

Data courtesy of NOAA GOES-R GLM, NASA JPL CNEOS and NASA Skyfalls. The new geometry and visualisation are an independent project by Zeel Patel with computational and drafting assistance from AI tools. No institutional endorsement.
