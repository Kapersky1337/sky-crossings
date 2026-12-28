# Did the radar shape survive conversion?

Yes, to the resolution of this transcription test. Two public conversions of the same preliminary model have **2,000 corresponding vertices and 3,996 identical ordered triangles** after matching the vertex indices. The largest vertex discrepancy after rigid alignment is 0.0000154 m. The RMS is 0.0000063 m. These small numbers measure agreement between digital copies. They say nothing about the accuracy of the radar observations or the physical shape in 2029.

## What was checked

[NASA PDS](https://sbn.psi.edu/pds/resource/apophis_shape.html) archives the preliminary Brozović et al. (2018) radar shape, Model B. The [PDS registry](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:gbo.ast-apophis.jpl.radar.shape_model:data/members) identifies the source as apophis_v233s7.obj, with coordinates in kilometres. The [frozen metadata](pds-product.json) record the expected number of vertex and triangle rows. The original archive server was inaccessible during this check. We could verify the metadata only. Neither conversion is being represented as the original file.

1. [Space Mining Data](https://spaceminingdata.com/apophis/) supplies a [binary conversion](https://spaceminingdata.com/assets/shapes3d/apophis-shape.glb?v=8f9e1761cb0b) with positions in metres. The embedded model name matches the PDS filename. [geometry.py](geometry.py) reads this file.
2. [Adrian Guichard's Galaxy credits](https://galaxy.adrianguichard.dev/sources/) identify a separate [full-resolution conversion](https://galaxy-static.galaxy-3d.workers.dev/assets/models/apophis/apophis_shape_1k.glb) of the same file. [galaxy-geometry.npz](galaxy-geometry.npz) retains only that model's position and index data. The source's rendering settings, colours and normals are omitted.
3. [crosscheck.py](crosscheck.py) converts kilometres to metres, obtains a one-to-one nearest-neighbour assignment and checks every ordered triangle. It estimates the translation and proper rotation by centering the two vertex clouds and solving the orthogonal Procrustes problem. The rotation must have determinant +1. There is no fitted scale.

Run `python crosscheck.py` offline with NumPy and SciPy. The optional `python crosscheck.py --refresh` needs curl and verifies the PDS metadata and the second conversion against their online sources. Both checks passed on 28 December 2026.

Model credit goes to NASA JPL Goldstone and Arecibo radar, Brozović et al. (2018). Archive citation is K. J. Lawrence and L. A. M. Benner (2026), [Radar shape model of asteroid (99942) Apophis V1.0](https://doi.org/10.26033/ydyq-5756), NASA Planetary Data System, urn:nasa:pds:gbo.ast-apophis.jpl.radar.shape_model::1.0. This analysis makes no claim of endorsement.
