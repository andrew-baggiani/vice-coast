# Formats and pipelines

## Run it
`npm install`, then `npm run dev` and open http://localhost:5173. Chrome is needed for the tests.

| Command | What it does |
|---|---|
| `npm test` | A bot plays all 14 jobs. Must print PASS for each. |
| `npm run roads` | Fails if anything solid stands in a lane or a job marker cannot be reached. |
| `npm run soak` | Seven minutes of random play in 12 districts. Fails on script errors, NaN or leaks. |
| `npm run shots`, `npm run bench` | Pictures to look at; handling and crash numbers. |
| `npm run people` / `cars` / `fx` / `voices` | Rebuild characters, vehicles, explosion sheets, recorded lines. |

In a test page `window.G` is the whole game. `G.step(dt)` advances it, `G.travel(x, z)` moves the player, `G.quick = 1` skips scenes, `G.hold = 1` stops the normal loop.

## Module map (`site/js`)
| File | Holds |
|---|---|
| `main.js` | Start-up, quality presets `Q`, the loop, saving |
| `core.js` | Shared maths, noise, `mat()`: every lit material goes through it (fog, street light, indoor light, wide shadow) |
| `world.js` | City builder, roads, collision, surface and facade shaders, signs, terrain |
| `north.js` | Newer districts, pier, airport, keys, and builder helpers `tube`, `loft`, `ball`, `poly`, `cap`, `band` |
| `shops.js` | Walk-in rooms: `room(C, x, z, w, d, f, kind, ...)` and the list `ROOMS` |
| `art.js`, `street.js` | Drawn posters, packaging and billboards; the street furniture that carries them |
| `nature.js` | Palms, trees, grass, knock-over props, distance levels |
| `render.js` | Sky, shadows, reflections, ambient occlusion, bloom, depth of field, grading |
| `humans.js`, `motion.js`, `clips.js`, `folk/` | Characters: loading and faces; animation layers; motion clips; the models |
| `boom.js`, `combat.js`, `guns.js` | Explosions and goo; weapons, lock-on aim, AI fighters; gun models |
| `vehicles.js`, `automodels.js`, `autos.js`, `crumple.js` | Driving physics; car materials; car models; crash damage |
| `player.js`, `ai.js`, `beasts.js` | Miko's moves; townspeople, traffic, police; gators and flamingos |
| `missions.js`, `story.js`, `script.js`, `voice/` | Jobs; scenes, lip-sync and phone calls; all dialogue; recorded lines |
| `cam.js` | Follow, aim, cinematic, kill, photo and stunt cameras, and the shot list `SHOTS` |
| `fun.js` | Rides, clerks, robbery, talking, snacks, arcade, fishing, hoops, benches, photo mode |
| `ui.js`, `audio.js`, `fx.js`, `state.js` | Screen, sound, small particles, the shared `G` object |

## World (metres)
+Z is forward for a character or car, and +X is its left. City blocks: x -315..315, z -1080..360, one road every 90. `RX(i)` for i 0..7 and `RZ(j)` for j -8..8 give the road lines. Beach x 335..392. Causeway along z = -90 to Flamingo Key at (700, -90). Pier at (335..522, -640). Swamp and airport x -1000..-326. Sea level y = -1. `northDist(i, j)` and `SPECIAL` in `north.js` say what each northern block is.

**Surface ids** for `C.box` and friends: 0 paint, 1 paving, 2 grass, 3 metal, 4 wood, 5 roof tile, 6 neon, 7 warm lamp at night, 9 asphalt, 10 dark glass, 11 water, 12 corrugated, 13 concrete, 15 clear panel, 16 LED screen, 17 hedge, 18 railing, 19 mural, 20 chain link, 21 window pane, 22 always-on lamp, 23 checker tile, 24 ceiling tile, 25 arcade carpet. Add 64 for a surface that is indoors.

## Characters
Built by `gen/humans/build.py` from MakeHuman parts, painted and packed to `site/js/folk/*.js` and `site/tex/p/*.webp`. `gen/humans/setup.sh` fetches the sources. A full build takes about seven minutes; `python3 build.py miko,coral` builds two.
- Who exists and what they wear: `cast.py`. Clothes and prints: `wardrobe.py`. Curls and beards: `hair.py`. Texture atlas and levels of detail: `bake.py`. Motion: `clips.py`.
- Skeleton: 22 body bones plus fingers, named as in `clips.js` (`pelvis`, `spine_01` ... `hand_l`, `ball_r`). Four levels of detail, up to 46k triangles for Miko and 9.5k for townspeople.
- Faces: 13 blend shapes used by `express()` and by lip-sync.
- To replace one with a Blender model you need the same bones and the same packed format. `bake.pack()` is the writer, `humans.js` the reader.

## Vehicles, guns, scenery
`gen/cars.py` and `gen/guns.py` sculpt with signed distance fields. `python3 gen/export_glb.py` writes `blender/*.glb`; after editing, `python3 import_glb.py x.glb --car marlin` puts it back. New scenery: `python3 import_glb.py tower.glb --kit lifeguard --at 360,50`.
- Vehicles face +Z, origin on the ground at the centre, mesh `body` plus a light mesh `lod`, wheels separate. `REG` in `crumple.js` cuts panels by position, so keep them roughly where they are.
- Part ids (material name `pNN_label`): 0 paint, 1 glass, 2 black trim, 3 chrome, 4 headlamp, 5 tail lamp, 6 interior, 7 seat, 8 grille, 9 stripe, 10 plate, 11 indicator, 12 rubber, 13 rim, 14 disc, 15 reverse lamp, 16 wood. Guns: 0 body, 1 grip, 2 chrome, 3 glow, 4 trim, 5 muzzle.

## Recipes
- **A job:** append to `MISSIONS` in `missions.js`: `{ id, name, who, kind, at: [x, z], pay, blurb, async run(M) {...} }`. `M` offers `goto, say, talk, scene, cine, race, tail, guard, ride, car, ped, mark, clock, wait, fail`. Add its id to `tools/bot.mjs`.
- **Dialogue:** opening lines go in `INTRO`, closing lines in `OUTRO`, phone calls in `CALL`, all in `script.js`. Then `npm run voices` records what is missing (Kokoro runs offline) and writes `voice/<job>.js` with mouth timing. A line without a recording still shows as a subtitle.
- **A shop:** call `room()` from a block builder. `fun.js` gives it a clerk, a till and a robbery by its `kind`.
- **A poster:** draw it in `art.js`, then `C.art(name, x, y, z, w, h, yaw, { glow, in })`.
- **Something to do:** `this.use(x, z, reach, title, detail, fn)` in `fun.js`.
- **Damage a person:** `target.bullet(amount, dx, dy, dz, by, weapon)`; anything from the player is one hit. `blast(x, y, z, radius, power, by)` hits people, cars, props and animals.

## Budgets, measured 26 December
Phone preset: 0.6 to 1.1 million triangles and 190 to 490 draw calls a frame, all passes included. High: 0.85 to 1.4 million and 270 to 670. These come from a machine with no graphics card, so real frame rates still have to be read on the phone and the PC (Settings, Show frame rate).
