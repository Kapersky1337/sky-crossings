# Sky Crossings

**Zeel Patel · 28 December 2026**

[Interactive atlas](https://kapersky1337.github.io/sky-crossings/) · [28-second film](https://kapersky1337.github.io/sky-crossings/media/three-blinks.mp4) · [Numerical replay](https://github.com/Kapersky1337/sky-crossings/actions/workflows/replay.yml)

![One asteroid. Three blinks?](media/cover.jpg)

### Could a single camera catch three stars dimming?

On 13 April 2029 UTC, three predicted stellar occultation tracks for Apophis pass close together in western Germany. A camera would need to change aim twice in 107 minutes. From one fixed model location, a direct Horizons calculation gives cross-track separations of **45, 17 and 42 metres** in the plane perpendicular to each star. The orbit uncertainty is much larger. This is a candidate to recompute as the flyby approaches. There is no confirmed observing site.

[Move the camera](https://kapersky1337.github.io/sky-crossings/#test) · [How the prediction works](apophis/) · [A second calculation and an orbit stress test](apophis/check/)

### Can the first shadow predict the next two?

[Try the new experiment](https://kapersky1337.github.io/sky-crossings/experiment/). A [fit to ESA directions](apophis/independent/) reproduces the triple at a different location. The [first-event test](apophis/network/) explores whether a network could narrow the later forecasts. Read the [orbit analysis](apophis/orbit/), [star checks](apophis/stars/) and [priority search](apophis/priority.md). An independent observer has yet to confirm it.

### Test every rotation of one radar model

[Turn the radar shape](https://kapersky1337.github.io/sky-crossings/experiment/#rotation). An [inner sphere](apophis/shape/) gives a sufficient geometric condition for any spin orientation. Explore a [second camera layout](apophis/robust/) along the two model points and [137,325 paired timing simulations](apophis/radar-calibration/). All conclusions depend on the model and assumed geometry.

### Two more checks anyone can inspect

- [Earth is the ruler](https://kapersky1337.github.io/sky-crossings/apollo/). An Apollo 11 Earthrise scan puts a 60 mm catalogue entry to the test. The flight index says 250 mm. Scaling the Earth image with the high-resolution file metadata gives about 249 mm. [Sources](apollo/) and [full scan check](apollo/FULLSCAN.md).
- [One fireball, two tracks](https://kapersky1337.github.io/sky-crossings/fireball/). Two GOES instruments put the Washington flash of 14 August 2026 about 20.4 km from a published trajectory segment. The sources use different measurement and modelling choices. [Stereo reconstruction](fireball/).

## Replay

With Python 3.14 in a fresh virtual environment, run these commands in the repository root.

```sh
python -m pip install -r apophis/requirements.txt -r apollo/requirements.txt
python replay.py
```

The replay uses a temporary copy, regenerates the three event calculations, checks a second geometric solution and runs the Apollo and fireball tests. The Apollo preview fits, time-series samples, spacecraft ephemerides and fireball group data are included. The optional 11,300-pixel Apollo analysis needs the full scans. Each section explains its data acquisition and limits. [Visual source and build instructions](source/).

These are self-published analyses. Outside review is pending. Credit the named survey, mission, archive and catalogue teams for the underlying observations. Zeel Patel directed the project. AI tools supported computation, research and drafting. No participating institution has endorsed the work. Corrections and independent reproductions are welcome in [Issues](https://github.com/Kapersky1337/sky-crossings/issues).
