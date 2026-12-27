# The map of Venice, Florida

These scripts turn pictures of the OpenStreetMap standard map into `site/js/venice/data.js` (streets, buildings,
footways, pools) and `site/tex/venice/land.webp` (what the ground is made of, how far the water is).
You only need them to change the map itself. The game reads the two results and nothing else.

Map data © OpenStreetMap contributors, Open Database License 1.0. The two results are derived from it, so they carry
the same licence and the credit has to stay visible in the game (title screen and Map page).

1. Make a working folder outside this repository with `shots/` in it: screenshots of openstreetmap.org, 1920 x 992,
   zoom 18, at the centres listed at the top of `stitch.py`. Do not commit them.
2. Run these from that folder, in this order: `stitch.py classes.py roads1.py roads2.py net.py net2.py blds.py land.py extra.py pack.py`
   (needs numpy, opencv-python, pillow, scipy).
3. `pack.py` writes into `site/`. Set `SITE=/some/where/` to write somewhere else.

Scale: one map pixel is 0.66842 m. x = (px - 1720) * 0.66842 runs east, z = (py - 1553) * 0.66842 runs south.
0, 0 is the corner of West Venice Avenue and Harbor Drive. Street names are in `names.py`: they were read off the map by eye.
