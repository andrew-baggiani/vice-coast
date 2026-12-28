# Guests: people from a character library

About two dozen townspeople come from the [OpenGame Game Character Database](https://opengame.io/gcd): one closed skin each, 160,000 to 200,000 triangles, a skeleton with Mixamo's bone names, 4K pictures, a face that does not move. These scripts turn one into a person of this game in about a minute: 15,000 triangles and three lighter levels, our skeleton, eyes that look and blink, a mouth with teeth and a tongue, thirteen face shapes.

## The licence decides what goes where
Their licence ([LICENSE.md](https://github.com/opengamehq/game-character-database/blob/main/LICENSE.md)) allows the characters in our own game, changed or not, sold or free, no credit needed. It does **not** allow passing the files on, changed or not. This repository is public, so:
- the downloads, `site/js/folk/x_*.js`, `site/js/folk/guests.js` and `site/tex/p/x_*` are in `.gitignore`. **Never commit them.**
- the finished game (Andrew's private page) has them. A plain copy of this repository runs without: `humans.js` looks for `folk/guests.js` and carries on with our own cast when it is not there.
- `cast.py` holds names and settings only, which is fine to share.

## Build them on your machine
```
sh gen/humans/setup.sh                                  # the bare body we borrow face shapes from
pip install bpy embreex scikit-image rectpack numba scipy opencv-python pillow
python3.12 -m venv .face && .face/bin/pip install mediapipe==0.10.21   # finds eyes and lips; newer versions come without their models
export GUEST_PY=$PWD/.face/bin/python GUEST_GLB=/somewhere/glb GUEST_WORK=/somewhere/work
python3 gen/guests/fetch.py                             # about 11 MB each
python3 gen/guests/make.py                              # everybody, or name some: make.py soraya-nassar
python3 gen/guests/see.py night                         # draws poses and faces of whoever plays that role
```

## How it works
1. `load.py` reads the file: places, bone weights, joints, pictures.
2. `retopo.py` wraps one closed surface round it (what air can reach), drops whatever nobody can see, lays it onto the real surface and thins it out. Space is stretched round the face and the hands first (`Warp`), which is why they keep more triangles.
3. `faces.py` draws the head from the front and lets a face finder mark 478 points on it. The same points are found on our bare base head, so the two can be laid over each other to about a millimetre.
4. `charts.py` lays out a new texture sheet by body part. The face is one piece and gets four times the pixels. A corner stays free for eyes, teeth and tongue.
5. `sheets.py` moves colour, fine relief and roughness from the original pictures onto that sheet. On the head it only takes what can be seen from somewhere outside (these models have layers underneath), the front view first. Shade and shine painted onto the skin are mostly taken off again (`unlight` in `make.py`), or it glows red in the sun.
6. `fingers.py`: eight of them come with hands in one piece. It finds the fingertips in the outline of the hand, sets the joints along each finger and shares out the pull, so that these hands close round a phone like any other.
7. `make.py` puts it together: which triangle is skin, hair, cloth, leather, metal; face shapes from the base head; real eyes and mouth with the tools in `gen/rodin/`; our rest pose; levels of detail; packing.

## Adding somebody
Add a line to `cast.py`: `role` is an existing townsperson whose place, lines and voice they take, or a new name with `like`. Then `fetch.py`, `make.py <name>`, `see.py <role>`. Check: does the blink close, do the lips meet, is the skin that shows marked as skin (`bare`)? Glasses: `lid=0`. A beard over the lips: `lip=0`. Only adults, and nobody who looks like a character from another game.
