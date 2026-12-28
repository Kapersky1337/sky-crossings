# The part of the asteroid that always blocks a ray

**Zeel Patel · 28 December 2026** · [Rotate the model](https://kapersky1337.github.io/sky-crossings/experiment/#rotation)

The underlying [preliminary radar model](https://doi.org/10.26033/ydyq-5756) contains an inscribed ball of radius **124.15 m** about its uniform-density centre. A line of sight passing closer than this to that centre intersects the model **at every orientation**. All three stars meet that condition at the [corresponding nominal points](../independent/) for the JPL and ESA-derived calculations. The orbital centres and observing locations remain uncertain.

This is a sufficient condition for geometric intersection. A sightline farther out can still cross the body. Diffraction, signal and exposure determine detectability. The simplified disk used in the original search has a 170 m radius.

## Proof and assumptions

1. Use the [checked mesh](CROSSCHECK.md), 2,000 vertices and 3,996 triangles. Check that each directed edge has exactly one oppositely oriented partner and that the Euler characteristic is two. Sum signed tetrahedral volumes from the origin and use their volume-weighted centroids. Assuming constant density shifts the centre by about 5.68 m from the file origin. The enclosed volume corresponds to a sphere 335.8 m across.
2. Translate the vertices to this centroid. The sum of signed solid angles at the origin is 4π, so it is inside under the usual closed-solid interpretation. For every triangular face, find the orthogonal foot from the origin if it lies in the triangle. Also test the closest point on each finite edge, including endpoints. These exhaust the possible nearest points on a triangle. The smallest distances are 124.152 m for a face interior and 124.164 m on an edge. Every point closer than the minimum lies inside. The furthest vertex is 225.557 m away.
3. Rigid rotation about that centre preserves the inner ball. Projecting the ball onto any plane gives a disk of that same radius. A sightline with perpendicular miss b below the radius r therefore has an intersection with length at least 2 √(r² − b²) in the frozen straight-ray geometry. The central region is common to every attitude, including the orientations the interactive slider does not display.

The argument is about this mesh. Apophis may have a different size, shape, internal mass distribution and spin state. The preliminary radar model has no certified lower size bound for the real asteroid. Calculations use double precision. Display digits are for reproducibility. See [Brozović et al. 2018](https://echo.jpl.nasa.gov/asteroids/brozovic.etal.apophis.2018.pdf) and the [spin study by Ďurech et al.](https://doi.org/10.1051/0004-6361/202658974).

## Replay

Run `python geometry.py` and `python crosscheck.py` with the [ray dependencies](../check/requirements.txt). The first computes the bounds. The second compares two numerical representations of the same archive model. See [source notes](CROSSCHECK.md). The original archive download was unavailable. The rendering uses the [SpaceMiningData](https://spaceminingdata.com/apophis/) conversion, data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), translated and projected for this study. The earlier rock illustration in the film and title is artistic.

[Camera layout](../robust/) · [Noisy timing experiment](../radar-calibration/)
