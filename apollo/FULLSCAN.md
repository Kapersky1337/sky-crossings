# Earthrise at 11,300 pixels

**Zeel Patel · 28 December 2026** · [Interactive story](https://kapersky1337.github.io/sky-crossings/apollo/) · [Measurements and file hashes](fullscan.csv) · [Executable check](fullscan.py)

The [online record for AS11-44-6552](https://nssdc.gsfc.nasa.gov/imgcat/html/object_page/a11_h_44_6552.html) lists 60 mm. The [film index](https://an.rsl.wustl.edu/apollo/data/A11/resources/a11photidx.pdf#page=91) gives 250 mm. The high-resolution JPEGs offer a way to check the scale without assigning a nominal width to the whole frame.

The first, featured and last images of the [18-frame Earthrise sequence](https://apollojournals.org/afj/ap11fj/15day4-eagle-checkout.html#0862848) are all 11,300 pixels square. EXIF tags 282 and 283 give 5130.0888 pixels per inch on both axes. Tag 296 specifies inches. If this is the scanning scale of the film, the files span 55.95 mm.

| NASA image, original JPEG | Fitted diameter | Projected disk | Lens estimate |
|---|---:|---:|---:|
| [AS11-44-6547](https://apollojournals.org/afj/ap11fj/photos/44-v/hr/as11-44-6547.jpg) | 1,626.4 px | 8.053 mm | 247.8 mm |
| [AS11-44-6552](https://apollojournals.org/afj/ap11fj/photos/44-v/hr/as11-44-6552.jpg) | 1,634.3 px | 8.092 mm | 249.0 mm |
| [AS11-44-6564](https://apollojournals.org/afj/ap11fj/photos/44-v/hr/as11-44-6564.jpg) | 1,629.8 px | 8.069 mm | 248.3 mm |

The script measures the left sunlit edge of the Earth in the original unrotated scans. Within columns 2200 to 5179 and rows 3600 to 7799, keep the largest connected region where blue exceeds 110 and blue minus red exceeds 10. Take the left edge in rows containing at least 50 retained pixels. Fit a circle by linear least squares. The first Earth is partly hidden behind the Moon. The fit uses its visible arc.

For frame 6552, multiplying 1,634.319 pixels by 25.4 mm per inch and dividing by 5130.0888 gives 8.0918 mm. Divide by twice the tangent of half Earth's angular diameter, using [6703.151 arcseconds from JPL Horizons](angles.csv), for an estimated 249 mm. At the same scan scale a 60 mm lens would give a disk of about 394 pixels.

Three thresholds of 90, 110 and 130 give nine fits spanning 247.6 to 249.2 mm. These are sensitivity checks. This is the same film sequence as the small-image test. The EXIF values can be export settings. They do not certify a physical scanner calibration. Varying the assumed scan scale by 5%, Earth’s angular diameter by 1%, or using the nominal film format affects the precise values. The lens comparison is much more robust than the decimal places suggest.

## Reproduction

Install the [requirements](requirements.txt) and run `python fullscan.py`. This optional step retrieves roughly 65 MB of NASA imagery in memory and compares the result with [fullscan.csv](fullscan.csv). No images are written to disk. To work offline, use `python fullscan.py --local /path/to/files` with copies named hi6547.jpg, hi6552.jpg and hi6564.jpg. Regenerate the result table in a scratch copy with `--write`. Recorded hashes identify the originals used.

Photography by NASA / Johnson Space Center, supplied via the Apollo Flight Journal. External review is pending.
