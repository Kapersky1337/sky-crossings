# Can a first crossing provide a signed offset?

**Zeel Patel · Synthetic calibration test**

A lone brief dip cannot generally distinguish which side of the shadow crossed the observer. In the [seven-site experiment](../network/), the first star supplies only one or two usable chords across our sampled disk scenarios. The following question requires a separate, denser line of cameras.

Could first-star timings recover a **signed** centre to 20 m RMS and a midtime to 10 ms RMS, as assumed by the [forecast experiment](../orbit/)? They can in some idealized simulations. Shifting the silhouette relative to the centre of mass defeats both targets.

| Synthetic silhouette | Usable chords out of 49 | Signed offset RMS | Midtime RMS | Signed offset bias |
|---|---:|---:|---:|---:|
| Disk | 7 to 9 | 3.87 m | 0.61 ms | +0.05 m |
| Tilted ellipse | 6 to 8 | 4.34 m | 0.76 ms | −0.001 m |
| Asymmetric outline | 6 to 8 | 17.53 m | 3.73 ms | −16.63 m |
| Displaced ellipse | 6 to 8 | 30.33 m | 10.58 ms | +30.02 m |

The asymmetric case's 95th percentile absolute offset error reaches 26.49 m. Its systematic bias violates the forecast's unbiased-noise assumption even though its RMS passes both targets. The displaced case illustrates an ambiguity that more precise timings alone cannot resolve.

## Experiment

- Start from [modelled offsets](../network/stations.csv) at steps −1 through 7. Subdivide each of eight nominal 300 m intervals into six, giving 49 virtual cameras over 2.4 km. Interpolate projected offsets and timing differences between the existing terrain samples. These 50 m subdivisions have no individual terrain, access or horizon checks.
- Sample 121 evenly spaced mixtures of the two ephemeris reconstructions including both endpoints. These are deterministic tests along one line through model space. Each mixture receives 128 timing realizations with seed 20290413. The 15,488 trials per case carry no orbit probabilities.
- Give each ingress and egress an independent 2 ms Gaussian timing error and add a 1 ms Gaussian clock error shared by both contacts at each station, independently across stations. Assume every chord with a **true** duration of at least 20 ms is detected and all shorter ones are ignored. This optimistic selection assumes a common time reference and perfect knowledge of station geometry. No photon, exposure, cadence, diffraction, weather or acquisition model establishes those precision levels.
- Denote the interpolated signed miss by b in metres and the interpolated time shift by t in milliseconds. Use v = 5.684 m/ms, the first event's approximate transverse speed. Set z = (b + dy)/B. Inside |z| ≤ 1, the half-chord is A √(1 − z²) (1 + asym z), with midpoint t + (shear z + bend z² − dx)/v. The disk uses A = B = 170 m. The ellipse uses A = 155 m, B = 145 m and shear = 70 m. The asymmetric variant adds asym = 0.22 and bend = 45 m. The displaced ellipse instead adds 60 m along and 30 m across. Other parameters are zero. These are constructed stress cases. They are unrelated to a measured shape or predicted orientation of Apophis.
- Use the two times relative to the JPL model at each camera to estimate the half-chord and midpoint. Fit squared half-chord versus the JPL signed miss with a quadratic. Its vertex gives the negative of the estimated offset. Evaluate a linear fit to the midpoints at that vertex. Compare both estimates with the synthetic centre-of-mass shifts at step 0. Reject fewer than five chords, reversed contacts, a non-concave fit or an extrapolated vertex. The estimator receives no true shape, mixture or trial offset.
- No trial in the table was rejected. The seven-site disk comparison failed the five-chord criterion in every trial. Raising individual contact noise to 5 ms rejected 115 of 15,488 ellipse trials. Among accepted trials its RMS errors were 13.67 m and 1.83 ms. The noiseless ellipse control had both errors below 0.01 in their respective units.

Run `python recover.py` here with NumPy. The [script](recover.py) also propagates recovered offsets through the fixed forecast gain on the same one-dimensional mixture family. Those residuals omit other orbit directions and cannot substitute for the broader covariance forecast. Evidence from actual instruments and an independent shape constraint would be needed to establish field performance.
