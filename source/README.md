# Rebuild the interactive story

Use Node.js 24 and npm in this directory. The browser checks and rendering need Google Chrome. The film encoder needs ffmpeg with libx264.

```sh
npm install
node build.mjs
node plate.mjs
node qa.mjs
node render.mjs render
```

Use a scratch copy. The build regenerates the main page and the Apophis experiment. The plate command renders the comparison graphic at 3200 × 2160 from the model table, using the existing rock illustration. The final command regenerates the cover and silent 28-second film. Frames are 1080 × 1920 at 24 fps. The checks open all four pages and exercise the sky chart, position and track shift controls and film. Pass a public site URL ending with a slash to qa.mjs for remote checks.

The illustration is a procedural rock, unrelated to the measured shape or orientation of Apophis. The texture and relief are computed on a distorted ellipsoid with a depth buffer and directional shadows. To rebuild the optional WebP asset with Pillow installed, run the following commands here.

```sh
c++ -std=c++17 -O3 rock.cpp -o ./sky-illustration
./sky-illustration | python -c 'from PIL import Image; import sys; Image.frombytes("RGBA",(1800,1800),sys.stdin.buffer.read()).save("../media/rock.webp",quality=94)'
```

The interactive radar projection in rotation.ts uses the [archived mesh conversion](../apophis/shape/) and [layout table](../apophis/robust/) embedded by the build. The control rotates a three-dimensional orthographic projection about an arbitrary display axis. The horizontal line is a projected miss distance, independent of the illustrated orientation.

DM Sans and Instrument Serif are distributed with their SIL Open Font Licences in the media directory. Data and credits are documented in [the methods](../apophis/#credits).
