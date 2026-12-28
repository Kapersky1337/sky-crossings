# One timestamp, two different skies

**Zeel Patel · 28 December 2026**

At **20:27:17 UTC on 13 April 2029**, two public services return geocentric directions for Apophis separated by **1.68288°**. The difference persists when the six orbital elements printed by one service are entered into the other. I set aside this third prediction for the station calculation. The cause is unresolved.

## Control experiment

Use the centre of Earth, astrometric equatorial coordinates referred to J2000, and the same labelled UTC second. The time is a sample near the first event. From Earth's centre Apophis appears in a different direction than from a camera in Germany.

| Calculation | Right ascension in degrees | Declination in degrees | Separation from JPL nominal |
|---|---:|---:|---:|
| [Horizons nominal orbit 220](jnom.txt) | 162.808324 | +3.752662 | reference |
| [Horizons with printed ASTORB elements](jast.txt) | 162.799310 | +3.759260 | 0.01115° |
| [Miriade with ASTORB](ast.json) | 164.317108 | +3.001944 | 1.68288° |
| [Miriade with MPCORB](mpc.json) | 164.065578 | +3.093217 | 1.41771° |

The separation **between the two ASTORB runs** is 1.69387°. The test matches the printed orbital elements to their available precision. It does not equate the full internal states, epoch conventions, integration settings or physical models of the two services. Even the 0.01115° difference between Horizons runs matters for a shadow a few hundred metres wide.

- **Input orbit.** Miriade supplied [six ASTORB elements](miriade_elements.csv) at 26 December 2026 from [its orbital parameters endpoint](https://ssp.imcce.fr/webservices/miriade/api/ephemcc.php?-get=orbital_params&-name=a%3A99942&-oscelem=astorb&-mime=text%2Fcsv). The [Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) accepts user elements. I supplied mean anomaly, argument of perihelion, ascending node, inclination, eccentricity and semimajor axis as printed. I used the same numeric Julian date 2461400.5, labelled TDT by [Miriade](https://ssp.imcce.fr/webservices/miriade/api/ephemcc/) and TDB by Horizons, and the Horizons J2000 ecliptic convention. No additional nongravitational parameters were supplied in that control. JPL's nominal orbit does include such parameters.
- **Timing.** [Calendar input](iso.json) and [Julian date input](ast.json) return the same Miriade angles to the displayed precision. A [separate TT run](tt.json) using UTC plus 69.184 seconds differs from Miriade's UTC run by 35.16 arcseconds. Future UTC offsets are uncertain. This tests one offset assumption.
- **Physical model.** The [Miriade guide](https://ssp.imcce.fr/webservices/miriade/howto/ephemcc/) describes numerical N-body integration including post-Newtonian effects. The archived response states INPOP21a and relativistic perturbations enabled. Repeating with [DE430](de430.json) shifts the direction by 1.71 arcseconds. Horizons identifies DE441 and SB441-N16. The material reviewed does not establish a complete matching list of forces for the two integrations.
- **Earlier dates.** In the [100-day sample](mseq.json) and the [Horizons control](jast.txt), the direction differences are 0.015 arcseconds on 26 December 2026 and 12.63 arcseconds on 5 March 2029. Multiplying directions by their reported ranges gives vector separations of about 12 km and 1,679 km, respectively. These are differences between reported direction and range combinations. They do not measure a ground-track shift or a simultaneous physical state error.

These tests show why substituting a second catalogue or changing the date format is insufficient. They do not identify a faulty service, establish the true orbit, or support an average of the predictions. [Miriade's guidance](https://ssp.imcce.fr/webservices/miriade/#user_support) cautions that displayed precision can exceed positional accuracy. A detailed comparison would require the providers to check the initialization, force models, time scales and intermediate states.

## Replay

Run `python control.py` here with Python 3.11 or newer. The [offline script](control.py) reads the archived replies, converts hours of right ascension to degrees and takes twice the arcsine of half the chord between unit directions. It checks times, centres, source labels and the primary separations.

To inspect the online requests, see [refresh.py](refresh.py). To repeat them, copy that script and miriade_elements.csv to an otherwise empty directory and run `python refresh.py`. The Horizons control uses the archived input. Miriade's live catalogues and nominal solutions can change. Check the epoch and elements before interpreting new results.

This research has made use of LTE's Miriade VO tool. Other sources include Lowell Observatory ASTORB, the Minor Planet Center MPCORB and NASA/JPL Solar System Dynamics Horizons.
