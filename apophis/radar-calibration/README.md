# What if we can recognize the outline?

**Zeel Patel · First-star timing simulation**

For one preliminary radar shape, perfect timing still left the simple [chord fit](../calibration/) with **17.72 m RMS error** across the projected track. At 119 of 512 sampled orientations, its RMS exceeded 20 m. The shape of the shadow matters even if the clocks are perfect.

In a second test, four estimators saw the same noisy contact times. Fitting a template of the projected asteroid instead of a quadratic recovered much more of the offset in this simulation. The strongest case gives the estimator the same shape and orientation used to generate its inputs. That deliberately optimistic control measures what prior knowledge would be worth. No observation has established such knowledge for the 2029 crossing.

| Estimator, with timing noise | Accepted / 139,264 | Offset RMS | Time RMS | 95th absolute offset error |
|---|---:|---:|---:|---:|
| Quadratic chord fit | 138,557 | 18.71 m | 1.55 ms | 38.92 m |
| Correct projected template | 139,264 | 3.30 m | 0.60 ms | 6.70 m |
| Template rotated 10° in the sky | 139,264 | 5.93 m | 0.74 ms | 11.81 m |
| Template tilted 30° about the motion axis | 138,032 | 11.48 m | 1.30 ms | 22.23 m |

The rows use accepted trials only. Restricting the comparison to 137,325 trials accepted by all four gives offset RMS values of 18.75, 3.29, 5.94 and 11.50 m. Even with the correct template four simulated offsets missed by over 20 m. With timing noise, 130 of the quadratic fit's 512 orientation groups had accepted-trial offset RMS above 20 m. The counts describe a stress test. They have no interpretation as 2029 observing probabilities.

## Geometry and controls

1. Use the [preliminary radar mesh](../shape/), 2,000 vertices and 3,996 triangles. Shift its origin to the volume centroid. **Treating that point as the centre of mass assumes uniform density.** The experiment cannot determine any actual displacement between the two. The [displaced ellipse test](../calibration/) shows why this matters.
2. Draw 512 rotations using normalized four-component independent standard Gaussian samples with NumPy seed 20290413. The distribution covers general orientations, without using a spin state or its uncertainties. Freeze each orientation for a single event. The x axis follows the projected velocity and y is the signed cross-track direction. Ignore variation in orientation and velocity across the line.
3. Use the [49-camera virtual line](../calibration/), with 17 equally spaced mixtures including both model endpoints. For each ray intersect the projected triangle mesh with the horizontal line at minus the signed miss. Count directed silhouette edge crossings to find the covered intervals, preserving concavity. Ignore 649 multi-interval rays and chords shorter than 20 ms. There were 6 to 11 usable chords per case. The script checks both extremes against an all-edge search on 1,088 sampled rays.
4. Relative to each station's nominal time, the contacts at projected x limits are the model time shift minus x divided by 5.684 m/ms. The noiseless quadratic fit accepted 8,679 of 8,704 cases. Then run 16 timing realizations per case with independent 2 ms RMS Gaussian contact errors plus a 1 ms RMS Gaussian station clock offset shared by the two contacts. The simulation assumes detection based on true durations before noise. It ignores photon statistics, finite exposure, diffraction, finite star size, weather, obstructions and loss of synchronization.
5. Apply the [quadratic estimator](../calibration/recover.py) to the detected chords. For each template use a separate least-squares fit. Search whole-metre signed offsets within the enclosing radius, using a quarter-metre lookup grid for projected contact geometry. Require one continuous model chord at every retained station and fit a common time shift by averaging its contact residuals. Select the offset with the smallest sum of squared residuals. A template with no admissible offset yields no estimate. The template fit ignores non-detections. Evaluate all methods against the imposed shift at the reference station.

The 10° and 30° perturbations are examples around different axes. They do not bound errors from uncertain spin, mass distribution, viewing geometry or the preliminary shape itself. The synthetic timings do not independently narrow the orbit.

## Replay

Run `python shadow.py` using the [pinned environment](../check/requirements.txt). No network access is needed. The [script](shadow.py) reads the shared mesh and calibration code.

Source model by K. J. Lawrence and L. A. M. Benner, [NASA PDS radar shape model V1.0](https://doi.org/10.26033/ydyq-5756), based on [Brozović et al.](https://echo.jpl.nasa.gov/asteroids/brozovic.etal.apophis.2018.pdf). This calculation uses the [SpaceMiningData glTF conversion](https://spaceminingdata.com/apophis/) in metres.
