# Seven cameras and a test of the first shadow

**Zeel Patel · 28 December 2026** · [Interactive experiment](https://kapersky1337.github.io/sky-crossings/experiment/)

Two calculations put the same three potential Apophis occultations near one another in western Germany. Their [selected locations](../independent/) differ by 2.13 km. This experiment asks two separate questions.

1. Could one of seven stationary cameras intercept all three shadows in a simple family of cases between the two predictions?
2. If a different, denser observing team measured the first shadow's centre and timing, would those two numbers help forecast the other two shadow positions?

## Seven virtual cameras

I sampled 25 points on a northeast line through the original [Gaia test point](../check/). The seven shown in the interactive, A to G, are steps 0 through 6 in [stations.csv](stations.csv). Each successive point adds 300 m at a bearing of 45° in the original tangent plane before projecting back to WGS84 and sampling surface height. Each camera keeps its location and changes direction twice. This 1.8 km array was selected after seeing the two solutions. G is a workable model point in one scenario, distinct from the optimized ESA location.

At each camera I recomputed the three signed misses using both trajectories. For each event the slider uses (1 − s) J + s E, where J and E are the JPL and ESA-derived offsets and s runs from zero to one. The three offsets share the same s. For a disk of radius R the permitted interval is the intersection of the three conditions |(1 − s) J + s E| ≤ R. We merge the seven resulting intervals, using closed endpoints for the limiting-radius calculation. A grazing contact of zero duration yields no measurable dip. The interactive requires positive chord length.

| Stars and atmosphere | Smallest radius covering the line | Fraction covered at radius 125 m | At 150 m | At 170 m |
|---|---:|---:|---:|---:|
| Gaia, vacuum | 153.0 m | 86.7% | 99.4% | 100% |
| Gaia, 2.3 m example zenith delay | 149.6 m | 89.1% | 100% | 100% |
| Hipparcos 2, vacuum | 157.5 m | 83.5% | 97.2% | 100% |
| Hipparcos 2, example delay | 153.5 m | 85.9% | 99.2% | 100% |

**These fractions measure slider length. They have no probabilistic interpretation.** This line is a transparent stress test. It does not span the orbit uncertainty, include every ephemeris, or model a collection of actual orbits. The public calculator uses Gaia in vacuum. Its worst transition is near s = 0.867. At 150 m radius that transition fails. At 170 m removing any of these seven points opens a gap on this grid. No global optimum is claimed. For the optional atmospheric scenarios I apply the small local lateral shift computed in the JPL calculation to both geometries.

## Can the first event help?

A direct comparison at G gives cross-track differences of about −1,410, −1,291 and −1,207 m, ESA fit minus JPL. Midtime differences are about −350, −17 and +149 ms. In this test the ESA fit plays the role of a hypothetical observation. The only ESA values supplied to the update are the first two measurements, signed offset and midtime at the first star. Neither later value enters the estimator. All events enter the underlying ESA trajectory fit. The [separate time holdout](../independent/) tests that trajectory. This is an after-the-fact model comparison, with shared star positions.

For the first event let d be the change in signed centre in metres and t the change in midtime in milliseconds. The [orbit calculation](../orbit/) gives update coefficients for independent zero-mean errors with RMS 20 m and 10 ms. Applying its fixed gain gives the following corrections in metres.

| Later star | Correction to JPL | Residual at G with exact synthetic inputs | Orbit RMS with noisy inputs |
|---|---|---:|---:|
| Mu¹ Cancri | 0.87780 d + 0.14884 t | −1.04 m | 18.31 m |
| RT Aurigae | 0.79143 d + 0.26198 t | +0.79 m | 18.26 m |

The small residuals describe how the two models move together. They do not establish metre accuracy. The later **timing** residuals are still about −14 and −21 ms. Changing the comparison catalogue to Hipparcos 2 while retaining JPL with Gaia changes the later spatial residuals to roughly +11 and −7 m. Direct ESA observatory comparisons show differences of tens of metres. The first model disagreement is large relative to the reconstructed JPL scales. There is no evidence that either solution brackets the true trajectory. The [Miriade control](../independent/) illustrates why that matters.

The projected covariance is evaluated at A and the same first-event gain is applied along the line. The small atmospheric shift in the earlier ray code changes the mean offsets and leaves its derivatives fixed. Under an alternative assumption of **hard** errors bounded by 20 m and 10 ms at G, summing the absolute propagated errors with the exact-input residuals gives 20.1 and 19.3 m as conservative rounded-up bounds in this specific comparison. RMS errors alone give no hard bounds.

**Two different observing tasks.** There are about 75 and 107 minutes after the first event to react. In this model the seven sites provide only one or two first-star chords. They do not reliably locate the centre of mass. A [separate 49-camera simulation](../calibration/) tests a hypothetical way to estimate it and shows how an asymmetric or displaced silhouette can defeat the assumption. No equipment, permissions, clear sightlines, weather, rapid data reduction or signal quality have been established.

## Reproduce

Run the root [replay](../../replay.py), or run `python test_line.py` followed by `python experiment.py` here in a scratch copy with the [pinned packages](../check/requirements.txt). The first writes the station table. The second checks interval coverage and the cross-model update and writes [lab.json](lab.json). Inputs include the [ESA fit](../independent/), [JPL vectors and star positions](../check/), [joint model covariance](../orbit/joint.csv) and [surface and geoid samples](nodes.csv).

The optional `sample_stations.py` refreshes terrain inputs using requests, tifffile and imagecodecs. It reuses the source URLs and raster extraction in [sample.py](../check/sample.py). See [credits](../check/#data) for the Copernicus GLO-30 and NGA EGM2008 products and licence.

```
produced using Copernicus WorldDEM-30
© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
provided under COPERNICUS by the European Union and ESA; all rights reserved.
```
