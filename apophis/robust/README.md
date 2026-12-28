# How many cameras pass the inner-sphere test?

**Zeel Patel · 28 December 2026** · [Try the test](https://kapersky1337.github.io/sky-crossings/experiment/#rotation)

In a grid of 151 possible locations, **seven** cameras suffice for one camera to intercept all three stellar sightlines for every point along a model slider, at every orientation of the [preliminary radar shape](../shape/). Allow 55 m extra miss on each sightline and the same sufficient test needs **thirteen** cameras. The camera that works may change with the slider. The seven cameras here have different placements from the [earlier 1.8 km example](../network/).

**The slider is a stress test.** The true orbit can lie outside this line. The third [Miriade calculation](../control/) is far outside the close pair at the first sample. The 55 m setting illustrates the scale of a [Bonn comparison](../independent/). It has no confidence level. A terrain model does not establish accessibility or sky visibility. No array has been deployed.

| Cameras | Worst required radius | Margin inside 124.15 m before extra error |
|---|---:|---:|
| 6 | 126.42 m | −2.27 m |
| 7 | 110.52 m | 13.63 m |
| 9 | 88.38 m | 35.77 m |
| 12 | 69.60 m | 54.56 m |
| 13 | 65.57 m | 58.59 m |
| 16 | 56.03 m | 68.13 m |

Negative margin means that the sufficient test fails. It leaves open whether the projected outline extends far enough. The minimum count applies only to the 151-point grid, inner-sphere criterion and specified scenarios.

## A checkable argument

- Join the JPL Gaia and ESA-derived Gaia example positions by a chord in Earth-fixed Cartesian coordinates. At fractions 0/150 to 150/150, take WGS84 longitude and latitude, then replace height with the sum of bilinearly interpolated Copernicus GLO-30 and EGM2008 nodes. Spacing is roughly 14 m. The grid oversamples the elevation product.
- At every site calculate all three signed ray misses for each trajectory in Gaia and Hipparcos 2, in vacuum and with the same [illustrative lateral perturbation](../network/). At one site this gives twelve pairs of signed offsets J and E. Interpolate each as J + s(E − J) with shared s between 0 and 1. This describes a line between projected model outputs. It makes no distributional assumption.
- For radius r, intersect the twelve inequalities −r ≤ J + s(E − J) ≤ r at a site. Each yields an interval. One site must meet all twelve at once. To cover the full slider, start at zero and choose the interval extending furthest among those covering the current boundary. No other covering interval can reach further with this step. Replacing the first interval of an optimal cover by the greedy choice preserves coverage. Induction gives a minimum count.
- Bisect on r. [design.py](design.py) also checks each chosen layout by finding the largest value of the minimum over sites of the maximum absolute offset. Every signed offset decreases with s in these data. A maximum of the piecewise linear envelope occurs at an endpoint or where a positive and a negative branch meet. The second test evaluates all such crossings. Both methods agree within a micrometre numerically. This tolerance describes agreement between algorithms.
- An additional worst-case error of e metres on each projected miss increases the sufficient radius by at most e. The interactive uses this additive bound. At 13 cameras and e = 55 m the resulting radius is about 120.57 m, a margin of just 3.59 m inside the model sphere. Unknown shape, scale or a centre displacement can consume that margin.

## Reproduction

Run `python design.py` to recompute station offsets, solve for each camera count from 5 to 20 and check the published arrays. Run `python design.py --refresh` only in a scratch copy to regenerate [geometries.csv](geometries.csv) and [layouts.json](layouts.json). The CSV begins with grid index, longitude, latitude and ellipsoidal height in metres. Each next group of six columns gives the three JPL misses then the three ESA-derived misses in metres in event order. Groups are Gaia vacuum, Gaia perturbed, Hipparcos vacuum and Hipparcos perturbed. The layout JSON contains the required radius and grid indices.

The archived [terrain nodes](aligned.csv) suffice for offline calculations with [these dependencies](../check/requirements.txt). The optional [terrain download](terrain.py) also uses requests, tifffile and imagecodecs. See the [terrain licence and sources](../check/#data), [orbit comparison](../independent/) and [model credits](../shape/CROSSCHECK.md).

```
produced using Copernicus WorldDEM-30
© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
provided under COPERNICUS by the European Union and ESA; all rights reserved.
```
