# Can the first shadow predict the next two?

**Zeel Patel · 28 December 2026 · Conditional calculation**

During the 2029 Apophis flyby, the three candidate shadow tracks in western Germany should shift together if the asteroid's orbit changes slightly. This suggests a test. Could observers measure the first crossing, then predict the next two more accurately while there is still time to respond?

**The strongest result concerns the orbit contribution alone.** In this model a network measuring the first shadow's signed centre to 20 m RMS and midtime to 10 ms RMS would reduce the orbital component of the two later cross-track forecast errors from hundreds of metres to about 18 m RMS each. The measurement precisions are hypothetical. The asteroid has yet to pass. Today's orbit uncertainty has not changed.

| First-event information | Mu¹ Cancri, projected RMS | 48 Aurigae, projected RMS |
|---|---:|---:|
| None | 377 m | 338 m |
| Midtime only, 10 ms | 372 m | 335 m |
| Signed centre only, 20 m | 28 m | 43 m |
| Both | 18.3 m | 18.3 m |

**A timestamp alone has little leverage.** A usable update would require recovering a signed offset of the centre of mass from several well-timed chords or comparable observations and a shape model. A single dip can leave an ambiguity about which side of the asteroid passed the telescope. The centre of the silhouette can also differ from the centre of mass. The model allows independent, zero-mean measurement errors. Shape bias, correlated station or timing errors, astrometry, terrain, orientation of Earth, local weather, cadence and signal quality could dominate. This is a sensitivity study, with no confirmation that these precision targets or a usable observing site are achievable.

## Evidence for shared motion

The [fixed-site ray calculation](../check/) supplies the three line directions at Gaia positions with a 2.3 m example zenith delay. Use its frozen test point and orientation assumptions. These distances are perpendicular to the star ray and asteroid motion. They are not widths measured along the ground.

| HIP | Orbit RMS across track | Orbit RMS in time | Correlation of signed miss with first |
|---|---:|---:|---:|
| 53273 | 434 m | 150 ms | 1 |
| 39659 | 377 m | 37 ms | 0.9982 |
| 30827 | 338 m | 95 ms | 0.9931 |

The second and third signed misses have correlation 0.9983. For an observer allowed to reposition after an orbit revision, the linear tangent-plane optimum moves along principal axes with model scales of 415 and 575 m. The signed residual after optimal relocation has nominal value −1.87 m and orbit RMS about 7.14 m. This is the signed scalar whose absolute value equals the smallest achievable worst miss in the [linear calculation](../check/). It does not measure the uncertainty of an actual camera location. A scale computed from a fitted covariance and a worst case over a separate constraint set answer different questions.

## Reconstruction

The [archived JPL Horizons table](jpl.txt) contains 256 one-minute epochs from 19:00 to 23:15 TDB on 13 April 2029. Each includes 24 formal one-sigma projections of position and velocity across four frames. Some projections repeat. These are deterministic summaries of one orbit solution, never independent observations. We reconstruct an approximate local covariance that reproduces those projections. JPL did not provide the fitted matrix or endorse the forecast.

1. Start with six state perturbations at 21:20 TDB in ICRF, scaled in km and 0.0001 km/s. Transport them forward and backward using the Earth monopole tidal matrix along the archived geometric trajectory. The integration models changes to the nominal state. It omits other gradients, including oblateness, the Moon and the Sun. Use each vector table's own axes for projections. The JPL state vectors from the basic and uncertainty-enabled requests differ in position by as much as 3.224 m over the common interval. The ray calculation retains the original nominal states.
2. For each projected unit direction and epoch, form a row h of the transported perturbations, divided by its reported sigma. Fit h C hᵀ close to one using the XYZ, ACN and RTN projections every three minutes from 20:18 through 22:30 TDB inclusive. The 45-epoch design has rank 21, the number of distinct entries in a symmetric six-state covariance. The unconstrained matrix has small negative eigenvalues. Refit with C = G Gᵀ to ensure nonnegative variances. The solution is effectively rank three. Small modes are poorly resolved. The additional uncertainty tests below avoid depending on a unique fitted matrix.
3. At the three ray epochs, project position perturbations onto each signed cross-track normal and onto the negative direction of motion divided by projected speed. This gives the rows of J for miss in m and time in ms. A positive time offset means a later crossing. [joint.csv](joint.csv) holds J C Jᵀ, without headers. Its order is the three misses in the table above followed by their three time offsets. [covariance.csv](covariance.csv) is the upper-left block in m². Tiny negative eigenvalues can arise from decimal rounding of the exported matrices.
4. For covariance V = J C Jᵀ and selector H of the first signed miss and time, take R = diag(20², 10²) in m² and ms². Predict offsets from the first observed residuals with gain K = V Hᵀ (H V Hᵀ + R)⁻¹. The later miss estimates use rows (0.8778, 0.1488) and (0.7914, 0.2620) acting on metres and milliseconds. Subtract K H V from V for the linear prediction error covariance. This uses second moments only. Interpreting it as a conditional Gaussian covariance would require additional assumptions about the distributions and how measurements are selected.

## Attempts to break the result

- **Held-out directions and times.** The maximum relative error over all 6,144 projected vector scales is 0.0085%, including the unused plane-of-sky frame. The [109 observer rows](../check/ellipses.csv) were also withheld. Predicted ellipse axes and range sigmas agree within 0.011%. The largest absolute correlation on the reported ellipse axes is below 0.00006. Agreement tests the calculation against further outputs of the same orbit.
- **Radial velocity.** The online [Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html) describes quantity 39 as radial velocity uncertainty without an explicit Jacobian. Projection of the velocity perturbation onto the line of sight reproduces it within 0.15%. Including the motion of the line of sight yields ratios from 1.44 to 12.07 times the published scales. This empirical check informs the optional rate test in the ray calculation. Neither interpretation enters the covariance fit.
- **Time and frame subsets.** Five alternate fits change each later forecast RMS by less than 0.01 m. These use all minutes, only times before 20:25, only times after 22:20, every second minute near the events with POS replacing ACN, and every fifth minute. The late window extrapolates one projected scale with a 1.43% error despite its similar forecast. Close agreement on this statistic does not ensure all components were recovered.
- **Nonlinear dynamics.** Reintegrate the differential point-mass gravitational attraction of Earth about the JPL trajectory for both signs of three times each of the three largest principal scales in the scaled state coordinates. Recompute the six perturbed sets of rays. The largest difference from the linear approximation is under 0.013 m and 0.018 ms on these samples. These are internal approximation errors, unrelated to the precision of the physical prediction.
- **Alternative covariances.** Hold the predictor fixed. Vary the entire six-state covariance over all positive semidefinite matrices whose projected sigmas agree with every archived vector scale to within the stated tolerance. The following are numerical upper bounds for the resulting RMS errors, rounded up. Measurement noise and geometry assumptions stay fixed.

| Allowed relative scale difference | Second forecast RMS | Third forecast RMS | Signed relocation residual RMS |
|---|---:|---:|---:|
| 0.01% | 18.37 m | 18.41 m | 7.15 m |
| 0.1% | 18.91 m | 19.67 m | 7.16 m |
| 1% | 23.58 m | 29.42 m | 7.29 m |

Each projected variance is linear in the 21 covariance entries. The [validation code](validation.py) uses a linear program to express a target variance as a weighted sum of those projections, dropping the positive semidefinite constraint in the search to allow a larger set. For positive weights it takes the squared upper tolerance, for negative weights the squared lower tolerance. It bounds any coefficient mismatch using the XYZ component limits at 21:20 and the Cauchy-Schwarz inequality on physical covariance entries. Finally it adds the independent measurement noise variance propagated by the fixed gain. This is a numerical dual check, not an interval-arithmetic proof. The tolerance tests vary the covariance within one dynamical model. They cannot bound errors outside that model.

## Replay and source

Use the [ray environment](../check/requirements.txt). In this directory run `python validation.py` to check the saved matrices and all stress tests without network access. Run `python local.py` to regenerate the matrices. For an alternate checkout set `APOPHIS_CHECK` to the path of the ray calculation directory. To request a fresh table, run the absolute path to [fetch.py](fetch.py) from a new scratch directory with requests installed. Recheck everything when the solution changes.

NASA/JPL Solar System Dynamics, [Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html), Apophis 99942, JPL solution 220, Earth centre, DE441, geometric ICRF, VEC_TABLE 2xarp. Retrieved 28 December 2026. The table footer defines each frame and unit. [Horizons statistical limitations](https://ssd.jpl.nasa.gov/horizons/manual.html) apply, especially around close encounters. Stellar, rotation and elevation provenance are in the [ray calculation](../check/).
