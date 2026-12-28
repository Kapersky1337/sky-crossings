# Earth is the ruler

**Zeel Patel · 28 December 2026** · [Interactive comparison](https://kapersky1337.github.io/sky-crossings/apollo/) · [All archive entries](catalog.csv) · [Measurements](fits.csv)

Two NASA records disagree about the lens used for Apollo 11 Earthrise photograph AS11-44-6552. The [NSSDC image record](https://nssdc.gsfc.nasa.gov/imgcat/html/object_page/a11_h_44_6552.html) says 60 mm. NASA's [Hasselblad film index, PDF page 91](https://an.rsl.wustl.edu/apollo/data/A11/resources/a11photidx.pdf#page=91) gives 250 mm. Earth's apparent size provides a check that does not depend on reading the ditto marks in the film log.

[Full-resolution check](FULLSCAN.md) · [Nine fits](fullscan.csv)

## A camera check using the Earth

1. Collect all 18 consecutive Earthrise exposures, AS11-44-6547 through 6564, from the [Apollo Flight Journal](https://apollojournals.org/afj/ap11fj/15day4-eagle-checkout.html#0862848). At 086:28:48 in the onboard transcript the astronauts discuss the 250. The editors connect this sequence to that conversation. The [Lunar Surface Journal](https://www.nasa.gov/wp-content/uploads/static/history/alsj/a11/images11.html#6549) discusses the orientation of Australia as a timing clue.
2. Ask JPL Horizons for Earth's angular diameter from the Moon's centre at 04:05 UTC on 20 July. The result is 6703.151 arcseconds. The time is a proxy. The camera was on the orbiting spacecraft. [Queries, times and angles](angles.csv) include adjacent five-minute samples and a second epoch near rendezvous on 21 July.
3. Identify the bright outer edge on the 450 × 450 pixel previews. In columns 0 through 207 retain the largest connected region with blue greater than 110 and blue minus red greater than 10, on an 8-bit scale. Take the leftmost pixel of every row with at least three retained pixels. Fit a circle to that limb by linear least squares. This avoids treating the day-night boundary as the edge of Earth. For the differently oriented check frame 6642, rotate the coordinate system and isolate the region above the lunar horizon. The overlay in the interactive viewer rotates the first sequence 90° for display.
4. For an approximately centred object with angular diameter θ and a rectilinear lens of focal length f, its diameter on film is 2 f tan(θ/2). Divide by the assumed image width of 55 mm and multiply by 450 to predict pixels. The 70 mm number refers to film stock. The 55 mm format is a nominal assumption based on the [Apollo electric Hasselblad diagram, figure 4-11](https://ntrs.nasa.gov/api/citations/19700005062/downloads/19700005062%20Analysis%20of%20Apollo%208%20Photography%20and%20Visual%20Observations.pdf#page=120). This provides a scale estimate and leaves the specific scan calibration uncertain. The [Apollo 11 press kit, page 79](https://assets.science.nasa.gov/content/dam/science/psd/solar/2023/09/a/Apollo_11.pdf#page=83) lists lens options.

| Frame | Fitted disk | Implied focal length | Film index |
|---|---:|---:|---:|
| 6552 | 65.09 px | 244.8 mm | 250 mm |
| [LPI copy of 6552](https://www.lpi.usra.edu/resources/apollo/frame/?AS11-44-6552) | 65.83 px | 247.5 mm | 250 mm |
| [6642, rendezvous](https://nssdc.gsfc.nasa.gov/imgcat/html/object_page/a11_h_44_6642.html) | 22.68 px | 83.5 mm | [80 mm](https://an.rsl.wustl.edu/apollo/data/A11/resources/a11photidx.pdf#page=97) |

A 60 mm lens would project 15.95 px at the first epoch. A 250 mm lens gives 66.48 px. For 60 mm to fit frame 6552, a crop would need to retain just 13.48 mm of film width, roughly a quarter of the nominal frame. Such a crop could defeat the inference. The series includes thin borders and consistent framing, but the physical film was not inspected.

All 18 primary fits range from 64.641 to 65.317 px. They share a camera, processing and subject. These are correlated observations. At alternative brightness thresholds of 90 and 130, 6552 ranges from 65.07 to 65.43 px across the three tests. Frame 6549 at threshold 90 is a poor fit (73.0 px with a residual above one pixel), showing that the segmentation can fail. Keeping all 6552 fits and varying the effective film width from 50 to 60 mm and the angle by 1% gives roughly 220 to 271 mm. These are sensitivity scenarios. No confidence interval or precision lens calibration is implied.

## Same exposure or different pictures?

The [comparison](matches.csv) uses the two linked NSSDC GIFs as queries. Match SIFT features with a 0.72 nearest-neighbour ratio, then fit a rotation, translation and common scale with a 1.4-pixel RANSAC tolerance. Among the 18 candidates, frame 6552 has 297 inliers. The next highest, 6553, has 158. Within the five-frame window panorama 5454 through 5458, the corresponding NSSDC scan matches 5458 most strongly, with 377 inliers against 182 for 5457. These counts support the frame labels. They do not identify the lens or date by themselves.

### Portability of the frame identification

OpenCV 5.1 on macOS ARM and Linux x86 agreed on both winning frames and both runners-up. The 6552 inlier counts were 297 versus 158 on macOS and 306 versus 166 on Linux. Both gave 377 versus 182 for 5458. The reference CSV preserves the macOS counts. Feature extraction and robust fitting are sensitive to CPU builds. The replay reports all count differences, checks candidate counts for every frame, requires the same two leading frames in order, and tests for a winning margin over 1.7 times the runner-up and an inlier fraction above 80%. The image hashes and Earth-diameter measurements still require exact matches.

## How common is the discrepancy?

[Mission page one](https://nssdc.gsfc.nasa.gov/imgcat/html/mission_page/EM_Apollo_11_page1.html) and [page two](https://nssdc.gsfc.nasa.gov/imgcat/html/mission_page/EM_Apollo_11_page2.html) link to 19 unique Apollo 11 Hasselblad frame IDs. All list 60 mm under the field of view label. The digitised [film index](https://an.rsl.wustl.edu/apollo/data/A11/resources/a11photidx.pdf) agrees on 12 and differs on seven. Frame 6552 is an additional record outside that list. The expanded sample contains eight differences among 20 records. The index values in [catalog.csv](catalog.csv) were read manually from the listed PDF pages. The pattern alone cannot identify how the online field was populated.

## A second discrepancy in the landing sequence

The [5458 record](https://nssdc.gsfc.nasa.gov/imgcat/html/object_page/a11_h_37_5458.html) describes an image during descent and lists 04:15 UT on 20 July. Its own text places landing at 20:18 UT. The [film index on PDF page 44](https://an.rsl.wustl.edu/apollo/data/A11/resources/a11photidx.pdf#page=44) groups 5458 with the window photography at Tranquility Base. The [Lunar Surface Journal](https://www.nasa.gov/wp-content/uploads/static/history/alsj/a11/images11.html#5454-58) identifies it as the last of five images from Buzz Aldrin's window after landing. Separately, the NASA media API records for [5437](https://images-api.nasa.gov/search?nasa_id=as11-37-5437) and [5458](https://images-api.nasa.gov/search?nasa_id=as11-37-5458) give 1959 in the date_created field, although their captions identify 1969. The [date extract](dates.csv) also illustrates why media creation fields should not be assumed to be shutter dates.

## Reproduction and credits

Run in this folder using Python 3.14 and a fresh environment.

```sh
python3 -m pip install -r requirements.txt
python3 replay.py
python3 replay.py --live
```

The first run verifies the image checksums, exposure matches and measured values. The optional live check revisits catalogue membership, focal-length fields, media dates and Horizons output. Internet access is necessary only for that last command. The script checks fixed results from an Apple silicon Mac. If computer vision libraries on another system produce different feature counts, use `--write` in a scratch copy to regenerate both result tables for comparison. The index PDF can be verified by SHA-256 `147bd13911c12acf8685272690e10fc765a51ab5d3bb21296011ede70b1fa93c`.

The measurements and comparison are credited to Zeel Patel. NASA Johnson Space Center photographs are supplied through the Apollo Flight Journal, NASA Goddard NSSDC and the Lunar and Planetary Institute. See the [complete file manifest](files.csv) for source URLs and hashes. Credit the underlying photography to NASA. The compiled comparison is independent. No claim of first discovery, confirmation by NASA or endorsement is made. [NASA media guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/).
