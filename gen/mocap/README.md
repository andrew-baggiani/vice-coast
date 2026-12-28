# Movement captured from real people

The people in the game walk, run, stop, jump, roll, stand, sneak, talk, argue, laugh, stumble, fall and get up with motion capture from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), in the BVH conversion by Bruce Hahne. CMU places no restrictions on its use, commercial use included; the credit is in `CREDITS.md`.

```
git clone --filter=blob:none --no-checkout --depth 1 https://github.com/una-dinosauria/cmu-mocap ~/cmu
cd ~/cmu && git checkout HEAD -- cmu-mocap-index-text.txt data/039/39_01.bvh ...   # only the takes build.py names
CMU=~/cmu/data python3 build.py        # rewrites site/js/clips.js, needs numpy and scipy
```

- `bvh.py` reads a take and works out where every joint is.
- `retarget.py` puts it on the game's skeleton (`Take`): limb by limb, soles flat, palms turned the way they hang.
- `loops.py` cuts it: `stride` averages every step of a take and its mirror image into one clean stride that starts with the left foot furthest forward, `still` finds the calmest stretch of standing, `plant` nails the feet down, `vault` lets a walk go over a nearly straight standing leg (people in a studio keep their knees bent, which looks like sneaking), `tall`, `lower`, `wild`, `gaze` and `floor` correct posture.
- `hands.py` makes the resting hands and the open one.
- `act` in `build.py` cuts one gesture out of a take and turns it to face forward; `loop` makes a gesture that can go on. `air=.35` is for takes where the feet leave the ground. Where a gesture moves the body along (getting up takes .7 m), the clip stays in place and the game moves the person.
- `build.py` is the list: which take becomes which clip. Running it twice gives the same file. `real` in `clips.js` lists the captured clips; the others are the hand-made ones from `gen/humans/clips.py`.

**To add a movement:** find it in the index, check it out, add a line to `build.py`, run it, then look at it on a character before you use it. Speeds are measured from the planted foot, so walking never skates: `animate()` in `site/js/motion.js` turns the ground covered into the phase of the stride.
