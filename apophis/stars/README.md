# The third star has a clock of its own

**Zeel Patel · 28 December 2026**

The final star in the [German candidate](https://github.com/Kapersky1337/sky-crossings/tree/v1.0.0/apophis) is **RT Aurigae**, a classical Cepheid. It brightens and fades every 3.73 days. Two published linear timing formulas put the possible crossing near the bright part of its cycle. Monitoring the star before the flyby would test that prediction.

## Two estimates of maximum light

The nominal crossing on 13 April 2029 at 22:13:51.581 UTC has Julian date 2462240.426291. Adding the projected light-time correction from Earth's centre to the Sun of −150.59 seconds gives HJD 2462240.424548 on the UTC scale. For each formula, choose the integer cycle E nearest the crossing and subtract the predicted maximum.

| Linear prediction of maximum, HJD | E | Crossing after model maximum |
|---|---:|---:|
| [AAVSO VSX](vsx_30827.tsv) 2459645.527 + 3.72824 × E | 696 | 61 minutes |
| [Boistel 2023, equation 2](https://arxiv.org/pdf/2303.14781#page=5) 2454153.743 + 3.7282403 × E | 2169 | 185 minutes |

The [VSX convention](https://vsx.aavso.org/vsx/index.php?view=about.faq) uses a maximum for a classical Cepheid. The two estimates can share data. Boistel reports a historical residual standard deviation of 0.188 days, about 4.5 hours, and a systematic trend. That scatter exceeds either time offset. It is a warning about extrapolation, not a 2029 error bar. A long-term timing solution could move maximum to either side of the event. These clocks predict stellar pulsation only. They tell us nothing about whether Apophis will pass directly in front of the star.

## How much light could disappear?

| HIP | Star | Stellar V magnitude | Nominal Apophis V | Fraction of combined light lost |
|---|---|---:|---:|---:|
| 53273 | p¹ Leonis | 5.45, single example | 2.881 | 8.58% |
| 39659 | [BL Cancri](https://vsx.aavso.org/index.php?oid=4893&view=detail.top), also μ¹ Cancri, semiregular variable | 5.97 to 6.04 | 3.629 | 9.79% to 10.38% |
| 30827 | [RT Aurigae](https://vsx.aavso.org/index.php?oid=3774&view=detail.top), also 48 Aurigae | 5.00 to 5.82 | 4.884 | 29.69% to 47.33% |

For complete blockage of a point star and an unchanged asteroid, the fractional loss is `1 / (1 + 10**(0.4 * (V_star - V_asteroid)))`. The ranges span the catalogue brightness extremes with fixed asteroid magnitudes from [the original event table](https://github.com/Kapersky1337/sky-crossings/blob/v1.0.0/apophis/events.csv). They illustrate variability. The original 31% example uses V = 5.75. No event-specific stellar magnitude has been measured. Rotation of Apophis, filter, exposure, incomplete coverage and other light in the aperture can change the observed depth.

## Are there other sources in the camera aperture?

- [AAVSO VSX via CDS VizieR](https://cdsarc.cds.unistra.fr/viz-bin/cat/B/vsx), version 18 October 2026, gives [one match for BL Cnc](vsx_39659.tsv), [one for RT Aur](vsx_30827.tsv) and [none for HIP 53273](vsx_53273.tsv) within 10 arcseconds of the Hipparcos 2 search centres. An empty result does not establish constant brightness.
- The [Gaia DR3](https://www.cosmos.esa.int/web/gaia/dr3) cones of radius 36 arcseconds around those centres returned [11 sources](neighbors.csv). The brightest additional catalogued source is G = 17.35. Bright stars can hide close companions from Gaia. The high RUWE of 6.44 for RT Aur is a warning for its single-star astrometric fit.
- The [Washington Double Star Catalog](https://cdsarc.cds.unistra.fr/viz-bin/cat/B/wds) lists [one observation in 1843 for HIP 53273](wds_53273.tsv), [a 1983 entry with zero observations in the count field for BL Cnc](wds_39659.tsv) and [a 2012 entry for RT Aur](wds_30827.tsv). [Gallenne et al. 2015](https://chara.gsu.edu/files/papers/2015_Gallenne_AA_579_A68.pdf) reported a tentative interferometric companion for RT Aur. These records justify checking unresolved light and motion. They do not establish three physical binaries.

## Replay

Run `python catalog_checks.py` with Python 3.11 or newer and pyerfa 2.0.1.5. The [script](catalog_checks.py) reads archived query responses, checks cross-identifications and calculates the brightness ranges and times above. Its heliocentric correction uses ERFA epv00 and the VSX direction, neglecting the less than 0.022 second light-time difference from the observer to Earth's centre. The assumed TT minus UTC for Earth's position is 69.184 seconds. Use `python catalog_checks.py --refresh` in a scratch copy to query VizieR and Gaia online. Catalogue versions can change.

Credit to AAVSO and VSX contributors, the US Naval Observatory, CDS Strasbourg and the ESA Gaia mission and Data Processing and Analysis Consortium. The inputs are small extracts from the linked catalogues. Their original data terms apply.
