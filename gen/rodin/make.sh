#!/bin/sh
# Cal and Wren from their Rodin models to the game. Needs what gen/humans/setup.sh fetches, plus: pip install bpy
# Put the two .glb files into the work folder as cal.glb and wren.glb (they are in the owner's Rodin account; not in this public repo).
set -e; cd "$(dirname "$0")"
python3 start.py   # arrays and pictures
python3 rig.py     # skeleton, body and face laid over the model; which triangle is skin, hair, shirt...
python3 tex.py     # where on the body every texture pixel sits
python3 skin.py    # smudges out, one skin tone, freckles
python3 build.py   # weights, real eyes and lids, rest pose, face shapes, detail levels -> site/js/folk, site/tex/p
