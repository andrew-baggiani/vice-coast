# Formats and pipelines

## Run it
`npm install`, then `npm run dev` and open http://localhost:5173. Chrome is needed for the tests.

| Command | What it does |
|---|---|
| `npm test` | A bot plays all 15 jobs, the heist in three versions. Must print PASS for each. |
| `npm run roads` | Fails if anything solid stands in a lane or a job marker cannot be reached. |
| `npm run doors` | Walks in and out of every door (610 of them, about eight minutes). `node tools/doors.mjs 200 garage` checks one kind. |
| `npm run venice` | The same for the second town, about ten minutes: traffic, bridges, boats, boarding, jobs list, all 6,151 doorways checked and 40 of them walked through. `node tools/venice.mjs 40 boat` runs only the checks with that word in their name. |
| `npm run vjobs` | Plays the five Venice jobs with the controls a player has, then gives each one up and tries again. `WHO=wren npm run vjobs` plays as Wren, `node tools/vjobs.mjs pier` one job, `SCENES=1 PICS=folder` also plays the conversations and takes a picture of every line. |
| `npm run street` | Every situation with people in the street, 16 checks. `TOWN=venice` for the other town. |
| `npm run pal` | Cal and Wren together in the open world, 20 checks: calling, walking side by side, corners, cars, bikes, swapping near and far, fights, shoot-outs, jobs, saving. `TOWN=venice` for the other town, `node tools/pal.mjs swap` runs only the checks with that word in their name. |
| `npm run gull` | The phone feed, 12 checks: jumps, fights and robberies filmed and posted, the page, selfies, being recognised, saving. `TOWN=venice` for the other town. |
| `node tools/art.mjs pair` | Shoots a title picture in the game, sideways and upright (`pair`, `boom`, `chase`, `pier`). `TRY=/tmp` writes PNGs there to look at first. |
| `npm run law` | Traffic stops, 19 checks: what the patrols notice, pulling over, all four answers, a stolen car, driving off, blowing something up in the middle of it, your partner beside you, a job starting. `TOWN=venice` for the other town. |
| `npm run leads` | Half a minute with Miko, Cal and Wren: the choice on the title screen, outfits, standing, driving, holding guns, blinking, a job that borrows Miko, blowing up, saving, no connection |
| `npm run gait` | How you walk: feet that stay where they are put down, knees, stopping, turning round, kerbs, passing somebody. `WHO=wren npm run gait` for her. |
| `npm run falls` | Bodies: hit by a car, knocked out, thrown by a blast, against a wall; ducking, dodging, limping, killing time. `TOWN=venice` for the other town. |
| `npm run meet` | What people do with each other: handshakes with you and among themselves, high fives, couples hand in hand, taking a seat. |
| `npm run crowd` | The crowd between drawn and real: busy streets, nobody jumps when they become real, aiming and explosions reach people far off, shots scare them. `TOWN=venice` for the other town. |
| `npm run guests` | The people from the library: everybody loads, has a voice, a job and hands that close. Needs their files (see "People from a library"). |
| `npm run roll` | A quick check that rolling while aiming does not break the player. |
| `npm run screens` | Lays the HUD and every menu out on 30 screen sizes, from a small phone to 4K. Fails on anything cut off, overlapping or too small to tap. |
| `npm run inputs` | Plays with a made-up controller, then keyboard, mouse and fingers: menus, hints, driving, switching between them. |
| `npm run pace` | Tests the smoothness governor against made-up devices. No browser needed. |
| `npm run soak` | Seven minutes of random play in 12 districts. Fails on script errors, NaN or leaks. |
| `npm run shots`, `npm run bench` | Pictures to look at; handling and crash numbers. |
| `npm run people` / `cars` / `fx` / `voices` | Rebuild characters, vehicles, explosion sheets, recorded lines. |

**If something trips, the game goes on.** Every part of a frame runs in a net (`part()` in `state.js`, the list `PARTS` in `main.js`): an error in one leaves the others running and is reported once, and a car or person that keeps tripping is taken out. `G.step(dt)` in the tests has no net, so mistakes still show.

In a test page `window.G` is the whole game. `G.step(dt)` advances it, `G.travel(x, z)` moves the player, `G.quick = 1` skips scenes, `G.hold = 1` stops the normal loop.

## Module map (`site/js`)
| File | Holds |
|---|---|
| `main.js` | Start-up, quality presets `Q`, the loop, saving |
| `core.js` | Shared maths, noise, `mat()`: every lit material goes through it (fog, street light, indoor light, wide shadow) |
| `world.js` | City builder, roads, collision, surface and facade shaders, signs, terrain |
| `north.js` | Newer districts, pier, airport, keys, and builder helpers `tube`, `loft`, `ball`, `poly`, `cap`, `band` |
| `halls.js` | Every building you can enter. Builds the room when you come near, removes it when you leave, moves the door, keeps cars and people from passing through what is left of the building |
| `homes.js`, `places.js` | What is in the rooms: homes, offices, hotels, church, clinic and so on; then warehouses, garages, hangars, airport, arena, mall, dealer, police, bank, shacks, lighthouse. Each is one function in `PLANS` |
| `shops.js` | The older built-in shops, and the furniture helpers all rooms use |
| `throng.js` | The far crowd: hundreds of walkers, seated people and drivers drawn from baked poses |
| `art.js`, `street.js` | Drawn posters, packaging and billboards; the street furniture that carries them |
| `trim.js` | What goes on building fronts: pilasters, cornices, striped awnings, flower boxes, blade signs, fire escapes |
| `verge.js` | Street life: flowering trees, beds, cafés, flags, scooters, festoon lights, bunting; beach gear; swamp plants. Runs last, with its own random numbers, and only uses free spots away from doors |
| `scan.js`, `scan/` | Scanned street furniture: one material, one pair of sheets |
| `flora.js` | Scanned trees and palms, near and far versions |
| `turf.js` | Blades of grass round the camera on lawns and in the marsh (one draw). `city.land` records what is paved and what is lawn; `C.box` and `C.cyl` fill it in |
| `nature.js` | Palms, trees, knock-over props, distance levels |
| `device.js` | Picks the starting graphics level from the name of the graphics chip. After a visit that died while loading it starts a level lower and remembers that |
| `render.js` | Sky, shadows, reflections, ambient occlusion, bloom, depth of field, grading |
| `humans.js`, `motion.js`, `clips.js`, `folk/` | Characters: loading and faces; animation layers; motion clips; the models |
| `lead.js` | Who you play as (`G.lead`): picking, outfits, lending the body to Miko for his jobs |
| `boom.js`, `combat.js` | Explosions (fire, smoke, debris, scorch marks and bullet holes); weapons, lock-on aim, AI fighters. `Ped.takeDown(by, velocity, options)` is the one way anybody goes down |
| `arms.js`, `grip.js` | The weapons themselves, built in code from side profiles in millimetres (`arm(kind)`), and how a body holds, aims, fires, pumps and reloads them (`hold`, `drop`, `place`) |
| `bodies.js`, `loot.js` | Whoever is shot stays lying there (`G.bodies`, eight on a phone, sixteen elsewhere); the weapon and the cash they drop (`G.loot`) |
| `vehicles.js`, `automodels.js`, `autos.js`, `crumple.js` | Driving physics with steering help (`aid`), flat tyres (`puncture`); car materials, painted detail, dials and doors; car models; crash damage |
| `arcade.js`, `mayhem.js` | What makes driving fun: nitro, drift boost, hop, air tricks, near misses; the combo counter that pays for all of it (`G.mayhem.add(name, points)`) |
| `heli.js`, `helimesh.js` | Helicopter: model (`gen/heli.py`), painted livery and windows, flight, the police autopilot |
| `controls.js`, `nav.js` | All input: keyboard, mouse, controller, touch buttons and icons, weapon tray, vibration. Everything lands in `G.input`. Whatever was used last sets `G.ui.how` (`touch`, `keys` or `pad`). `nav.js` moves the highlight in menus for controllers and arrow keys |
| `pace.js` | Keeps it smooth: lowers resolution, then the graphics level, undoes both if they did not help. Caps 120 Hz phones at 60 |
| `police.js`, `chase.js` | Witnesses, sight, search circle, patrol car tactics; roadblocks, spike strips, helicopter unit, respray garages, helipads |
| `gadgets.js` | Hand grenades, remote charges, the parachute |
| `events.js` | Street events in free roam: cash van, race, getaway passenger, purse thief. Add one as a method returning `{ step(dt, e), off(), items }` and list it in `update()` |
| `heist.js`, `planboard.js` | The Solstice Job and its planning table. Plans, crew and their cuts are the three lists at the top of `planboard.js` |
| `tips.js` | One-time hints, worded for touch, keys and controller |
| `player.js`, `ai.js`, `beasts.js` | The player's moves; townspeople and traffic; gators and flamingos |
| `mate.js` | The body of the other half of the pair: walks beside you or in your footsteps, goes round to the passenger door, sits down, gets out, jumps from boat to boat, draws a gun when it matters. Used by the Venice jobs and by `pal.js` |
| `pal.js`, `duo.js` | Cal and Wren in the open world (`G.pal`): calling the other one over, being together, changing who you are near and far, what they remark on; everything they say to each other (see "The two of them") |
| `gull.js`, `posts.js` | Gullible, the phone feed (`G.gull`): who films you, the clip, the post, fame, selfies; what people write there (see "The phone feed") |
| `title.js` | The loading screen: pictures and tips until the town is ready. A plain script, not a module, so it runs before everything else |
| `law.js` | Police on an ordinary day (`G.law`): patrol cars in traffic, what they pull you over for, the officer at your window and your four answers (see "Traffic stops"). `police.js` is still the chase once you have stars |
| `together.js` | What people do together on the beach (`G.scenes`): volleyball you can join, a dance you can join, frisbee, beach ball, a yoga class, photos, swimmers, anglers (see "On the beach") |
| `social.js`, `lines.js` | Street life: who people are, what they do about you, fist fights, robbery, memory; everything they and the three leads say (see "Street life") |
| `missions.js`, `story.js`, `script.js`, `voice/` | Jobs; scenes, lip-sync and phone calls; all dialogue; recorded lines |
| `cam.js` | Follow, aim, cinematic, kill, photo and stunt cameras, and the shot list `SHOTS` |
| `fun.js` | Rides, clerks, till robbery, snacks, arcade, fishing, hoops, benches, photo mode |
| `ui.js`, `fx.js`, `state.js` | What lies over the picture while you play (words, prompts, money, weapon, dial, the receipt after a job); small particles and the markers in the world; the shared `G` object |
| `chart.js`, `venice/map.js` | The map. Both towns paint any piece of themselves at any size (`coast()`, `paint()`), so there is no stored picture: the instrument in the corner (`corner()`), the map page you can drag and zoom (`page()`), and `spots()`, the places people and jobs can name |
| `menu.js` | The pages of the menu. `TABS` is the rail, `PAGE` has one function per page that returns HTML, `tap()` answers every button by its `data-` name |
| `talk.js` | Saying anything to anybody in your own words (see "Your own words") |
| `be.js` | Being anybody: their body (`Hero.wearBody`), name and words are yours, your old body stays as a townsperson with `sid: 'self'` |
| `wit.js`, `says.js` | What people answer: the listening and the lines |
| `harbor.js` | Police boats, nets, boarding on the coast (see "The harbor patrol") |
| `yours.js` | A job from your own description: `wit.js` turns the sentence into steps, `write()` checks them, `DO` plays them |
| `rules.js` | The World page: jetpack, first person, gravity (`G.grav`), time, crowds, traffic, police, ramps you put down. The jetpack model is `DEF.jetpack` in `arms.js`; `harness()` there cuts its straps to whoever wears it (any body with skin weights). The flying pose is `hang()` in `motion.js` (`a.jet` how much, `a.tilt` forward, `a.bank` sideways), the hands are put on the sticks by `sticks()` |
| `rewind.js` | Time running backwards for ten seconds. `G.rew.F` holds fifteen frames a second. `show()` plays them forwards from any side (`G.film`) and can record that as a video |
| `paper.js` | The Daily Sunburn: notes what you do, takes a photo when it matters, prints the front page |
| `signart.js` | The beach sign as triangles, made by `gen/ui/sign_mesh.py` |
| `audio.js`, `sfx.js`, `sfx/` | Sound: what plays when, the sample player, the packed recordings (see "Sound") |

## Venice, Florida (`site/js/venice/`)
The second place, 3.6 by 4.8 km, built from the real map: 1,400 street pieces, every building outline, the shore, the Intracoastal Waterway and its three drawbridges. `place.js` says which town is loaded (`VENICE`); `?town=venice` opens it, `goTown(t)` switches and reloads. Both towns share one save, one player and every system; only the world differs. When you change a shared file, test both.
- **Coordinates:** x east, z south, 0, 0 is West Venice Avenue at Harbor Drive. Ground is flat at 0, sea at -1. `land.js` answers what is where: `shore(x, z)` metres to the water (minus = in it), `kind(x, z)`, `road(x, z)` metres to the nearest road edge, `terrain`, `deckAt` for bridges.
- **Real or made up:** street names, shape and places are real. Business names are invented, and that rule stays: the restaurant at the pier is The Salty Tooth.
| File | Holds |
|---|---|
| `data.js`, `land.js`, `net.js` | The packed map, the ground, the street network. Rebuild the map with `gen/venice/` |
| `town.js`, `yard.js`, `shops.js`, `rooms.js` | Buildings: a plain shell always, details and rooms near the player; porch, garage, drive, pool, dock, paths; main street; small room plans |
| `ground.js`, `verge.js`, `plants.js` | Ground shader maps, seawalls, pavements, road paint; street signs, wires, parked cars; planting |
| `bridges.js`, `sights.js` | Drawbridges that open for tall boats; pier, pavilion, depot, gazebo, airport |
| `streets.js`, `map.js`, `things.js` | Traffic, lights, walkers, routes; the paper map and place names; shark teeth, bridge button, list on the Jobs page |
| `jobs.js` | Five jobs for Cal and Wren, "The Tooth of the Matter", with all their dialogue (see "Venice jobs") |
| `boats.js`, `hulls.js` | Boat traffic on the waterway, wakes, overtaking points, jumping across to take a boat, races, delivery of your own boat; the hulls (`gen/boats.py`) |
- **`G.city.under(x, z, margin)`** is the building over a spot, or null. Ask it before you put somebody or something "outside".
- **Rooms at any angle:** a record in `C.halls` may have any `q` (quarter turns, so 0.5 is 45 degrees). `h.turn` is true when it is not square to the axes. Use `within(R, P, margin)` from `shops.js`, never `Math.abs(P.x - R.x)`, to ask whether someone is inside. `C.obb()` adds a turned wall.
- **Boats** are entries in `CARS` with `boat: 1`: `hull`, `crew` (seats), `cam`, `turn`, `lean`. The route down the waterway is `RAW` in `boats.js`; a boat's place on it is one number, metres from the inlet (`at(s)`, `nearest(x, z)`).
- **How big the bangs are:** `boomK()` in `state.js`. Andrew asked for slightly less, so everything passes through it: fireballs, chain reactions, damage to cars. Settings, Explosions has Small, Normal and Huge.

## World (metres)
+Z is forward for a character or car, and +X is its left. City blocks: x -315..315, z -1080..360, one road every 90. `RX(i)` for i 0..7 and `RZ(j)` for j -8..8 give the road lines. Beach x 335..392. Causeway along z = -90 to Flamingo Key at (700, -90). Pier at (335..522, -640). Swamp and airport x -1000..-326. Sea level y = -1. `northDist(i, j)` and `SPECIAL` in `north.js` say what each northern block is.

**Surface ids** for `C.box` and friends: 0 paint, 1 paving, 2 grass, 3 metal, 4 wood, 5 roof tile, 6 neon, 7 warm lamp at night, 9 asphalt, 10 dark glass, 11 water, 12 corrugated, 13 concrete, 15 clear panel, 16 LED screen, 17 hedge, 18 railing, 19 mural, 20 chain link, 21 window pane, 22 always-on lamp, 23 checker tile, 24 ceiling tile, 25 arcade carpet, 26 wave paving, 27 herringbone brick, 28 granite with bands, 29 tiles with teal diamonds, 30 striped canvas (the box colour with cream), 31 flowers, 32 lamp-post banner, 33 sunset mural for a 10 m wall, 34 the same for a 4 m wall, 35 soil in tree pits, 36 poured concrete pavement with stains, 37 plain awning canvas, 38 standing-seam metal roof, 39 shingles, 41 brick pavers. Add 64 for a surface that is indoors.

## The look
**Direction since 27 December: realistic.** Andrew said the city looked "too close to Roblox". So: photographed or scanned surfaces and objects, faded paint, stains, clutter, natural trees and bodies, real shop fittings. No flat-coloured boxes, no candy colours, no thick outlines or toy proportions. Only the violence stays a cartoon.
- **Scans.** `gen/scan/` turns CC0 scans (Poly Haven, ambientCG) into game assets and writes them to `site/js/scan/` and `site/tex/scan/`. `get.sh <repo> <path>` fetches a scan from the public mirrors at github.com/zuujis-cc0; needs `pip install bpy OpenEXR` and `SCAN_LIB` pointing at the folder that holds them (`z/<repo>/...`). One script per kind: `trees.py`, `palms.py`, `props.py` (street furniture; `gear.py` holds our own detailed models such as signals, bins and loungers), `shops.py` + `shoppack.py` (rooms behind windows), `sheets.py` (grass blades, wall stains), `clouds.py`, `furn.py` (furniture for the rooms, writes `site/js/scan/furn.js` and `site/tex/scan/furn_*.webp` by itself). Then `pack.py`.
- **Using a scan:** `scanGeo('bench', { x, y, z, a, s })` from `scan.js` gives the geometry, `scanMat(lite)` the one material they all share, `scanSet([...])` joins several. Put a new prop in `D` in `street()` in `nature.js`; wall-mounted things go in `C.inst.deco`.
- **Rooms** use `T.put('sofaA', dx, y, dz, turn, scale)` from `tools()` in `shops.js`; `T.fitted(...)` stretches a piece into a given width, height and depth. The names are the keys of `P` in `gen/scan/furn.py`; both return false when a piece is missing, and the older box version is drawn instead. `contact()` in `scan.js` lays a soft shadow under everything that stands on the floor. Without that shadow furniture floats.
- **Trees** are a trunk and limbs from the scan plus cards that carry its own leaves, and pictures of the whole tree from eight sides when far (`flora.js`). `nature.js` picks palms per district.
- **Shop windows** show rendered rooms with depth, so shelves and counters shift as you walk past (`room()` in the facade shader). Twenty rooms in `tex/scan/shops.webp`: 0 clothes, 1 bar, 2 sneakers, 3 pawn shop, 4 bakery, 5 books, 6 barber, 7 hardware, 8 corner shop, 9 gallery, 10 furniture, 11 restaurant, 12 pharmacy, 13 surf, 14 office, 15 for lease, 16 to 19 homes.
- **Signs** are channel letters with depth (`buildSigns()` in `world.js`, fonts SignA to SignF in `css/fonts.css`).
- **Paint fades.** `faded()` in `world.js` takes strength out of every city colour, pinks and violets most. Lamps, neon and prints are exempt (`GLOW`). Cars go through `tame()` in `automodels.js`. Write colours as you would mix them new; the game ages them.
- **Wear.** Layer 10 of the wall textures holds drips, splash marks and rust, laid under ledges and at the foot of walls. Roads have cracks and patches, lane paint wears off.
- **Bodies** have natural proportions (`SOFT` in `gen/humans/cast.py`), cloth is dyed with natural dyes (`nat()`).
- **Light.** `K` in `render.js` lists colours by sun height. The sun travels on diagonals (`real`), so streets always have a lit side and a shaded side. What cars and windows mirror is a second version of the sky (`#define ENV`) with a street and a ring of buildings in it.
- **Shade.** `mat()` in `core.js` takes most of the blue out of shaded daylight and adds the shade of passing clouds (`cloudSh`).
- **Water** is one shader, `ocean()` in `render.js`: four layers of a small wind sea (`waves()`), the mirror picture smeared upwards, sun sparkle, a waterline that comes and goes. Inland water is dark (`bay`), the gulf is clear.
- **Clouds** are a photographed sky; `clouds.py` fills in their shaded middles, otherwise they look like rings.
- **Shine.** `U.uWet` is how wet the ground looks. `G.R.wet` is how wet it is. Streets shine every night like a film set; only `G.R.wet` changes grip, spray and tyre noise.
- **Roads** are one shader, `ground` in `world.js`: lanes, bike lanes, arrows, crossings, tar, drains. `U.uDist` holds one colour per block; its alpha says whether crossings are painted by artists (1), junctions get a yellow box (.6) or neither (0).
- **District style:** pavement in `slab()`, road colours in `bakeMaps()`, tree kinds in `WHICH` in `verge.js`, wall colours where each district calls `mid()`.
- **Plants are one draw each.** The trunk takes its colour from the bark corner of the leaf sheet (`join`, `BARK`, `PATCH` in `nature.js`). A new tree is a colour triple in `BLOOM` or a new pair of shapes for `lodPut`.
- **Mirrors.** The reflection pass skips still things beyond `reflFar` in `mirrorCull()`, because the slanted clipping plane switches off three's own check.

## Sound
Effects are recordings made in ElevenLabs; the radio is still synthesised in `audio.js`; voices are Kokoro.
- **Files:** seven banks in `js/sfx/` (`guns`, `moves`, `cars`, `engines`, `places`, `people`, `air`), 161 sounds, 360 recordings, 5.6 MB. They load in the background after the player presses start. Until a sound is there, `audio.js` plays its old computer-made version, and once all banks are in, those old machines are switched off.
- **Playing one:** `Audio.fx(name, loudness, { x, z, ref, r, at, jit, gap, lp })`. With `x, z` it gets quieter, duller and later with distance and comes from the right side; `ref` is the distance at which it is half as loud, `r` speed and pitch, `gap` the shortest time between two. Each call picks another recording than last time. In slow motion everything drops in pitch.
- **Something that lasts:** call `Audio.hold(name, loudness, { id, x, z, ref, r })` every frame. It fades out by itself when you stop calling. Loops only (`p` in the bank).
- **Events** (`crash`, `prop`, `gun`, `hit`, `blam`, `boom`, `door`, `person`, `step`, `horn`, `siren`, `rotor` ...) are at the bottom of `audio.js` and decide which recordings make up an event. A person blowing up is a bang, a splat, four drops and now and then a squeaky toy.
- **Engines** (`motor()` in `sfx.js`): 3 or 4 loops per engine at known firing rates (`hz`). The two nearest are mixed and both tuned to the same rate, so gear changes and revs slide without a jump. `MOTOR` has idle and top rate per engine, `KIND` says which vehicle uses which.
- **Levels:** quiet street about -30 dB, driving -22, a shot -20, an explosion -12 at its loudest. The limiter in `init()` catches the rest.
- **Adding a sound:** write a short plain prompt ending in "realistic recording" (that helped most), 2 to 3 seconds, prompt influence .85, several takes with both sound models. Save the finished run's status as JSON and add the names to `names.py`, then `fetch.py` downloads, `pick.py` ranks the full takes by what an open sound-recognition model hears (`targets.py` says what it should hear), `choose.py` ranks them again after trimming to game length (a take can be right as a whole and wrong in its first second; trust this one), and `pack.py` trims, levels and writes the banks. `verify.py` listens to the packed result: of 290 single recordings 224 are clearly recognised, 53 plausible, 13 not (shell casings, scraping metal, shoe scuffs, banknotes, phone buzz, gravel). Then `npm run sound`; `node tools/sound.mjs folder` also records real gameplay as wav files.
- **Layering:** a pick may be two takes, `hit_metal:MGcal+can:PAPhE@.09*.45` = the second .09 s later at 45%. A clean hit plus the ring or slop after it is often much truer than either alone (bin lid .03 to .86, splat .41 to 1.0).
- **Not in the repo:** the loose recordings. ElevenLabs allows the sounds inside the game but not as separate files, so they stay in Andrew's account (the flow with the lists "Vice Coast - ...").

## Characters
Built by `gen/humans/build.py` from MakeHuman parts, painted and packed to `site/js/folk/*.js` and `site/tex/p/*.webp`. `gen/humans/setup.sh` fetches the sources. A full build takes about seven minutes; `python3 build.py miko,coral` builds two.
- Who exists and what they wear: `cast.py`. Clothes, prints, caps and glasses: `wardrobe.py`. Hair and beards: `hair.py` (see "Hair" below). Texture atlas and levels of detail: `bake.py`. Motion: `clips.py`.
- **`python3 look.py bigman,cop1 out.png`** draws close-ups from three sides in half a minute each, without a build or a browser. It uses the packed textures and the triangles you see up close, so what looks wrong there looks wrong in the game. Work with it, then run `build.py`.
- **Hair.** Nothing is a ready-made wig any more. Every style is a rounded body that sits on the measured skull (`hair.mop`, `hair.fall`) with patches of real curls or locks laid over it (`hair.tuck`), which also make the outline. In `cast.py`: `short()` men's cuts combed to the side, front or back, also under a hat (`hat=True`, `hat='brim'`); `cropped()`, `afro()`, `ringlets()`, `bob()` for curls; `shag()` grown out; `long()` bobs, fringes and long hair, combed from the parting (`part`, `bottom`, `under`, `bangs`, `wave`); `pony()`; `bun()`; `beard()` with or without a moustache. `bright()` gives all of them the same brightness, so a dye looks the same on hair and beard. The pictures of curls and locks are drawn by `curlset`, `lockset`, `ringset`.
- Caps (`W.cap`: `plain`, `captain`, `visor`) and glasses (`W.shades`) are built around rays shot at the head, so nothing pokes through. Hair, caps and glasses are marked `keep`: they are never simplified up close.
- Skeleton: 22 body bones plus fingers, named as in `clips.js` (`pelvis`, `spine_01` ... `hand_l`, `ball_r`). Four levels of detail: up close 28k triangles for Miko, 23 to 29k for story characters, 11 to 17k for townspeople, then 10k, 6k and 3.3k and less further away. Creases are painted per garment by `gen/humans/folds.py`; garments under 4,300 triangles are never simplified up close.
- Creases, hems and the skin inside sleeves come from `folds.py`, worked out on the body, so every new garment gets them without extra work.
- Faces: 13 blend shapes used by `express()` and by lip-sync.
- **How people move.** Walking, running, sprinting, stopping, jumping, rolling, standing, sneaking, talking, arguing, laughing, being knocked down and getting up are motion capture of real people, put on the skeleton by `gen/mocap/` (read its README before adding a movement). `clips.js` lists them under `real`; the other clips are hand-made. `animate()` in `motion.js` blends the two of five forward gaits nearest to the speed (`GAIT`, `AT`) and turns distance into stride, so feet do not skate; a last step puts every sole on the ground because legs differ. Everyone has a way of standing and walking: `STAND` and `STRIDE` in `humans.js`, `a.stance` and `a.sWalk` on a body. Stick below half is a stroll, then a jog, then a run (`player.js`).
- **Feet (`feet.js`).** `sense()` measures what a body really does (speed, how it speeds up, brakes and turns), `feet()` holds every planted foot where it was put down, in the world, until the stride lifts it; standing, stopping and turning on the spot take small steps instead of sliding. Each foot finds the height and slope under it, so kerbs, stairs and banks work, and the hips follow. It is on (`a.feet`) for you and for people within 24 m, costs about 20 microseconds a person, and stays out of the way of any clip that moves the feet itself: list clips that stand on both feet under `stand` in `motion.js`, or they will not be planted.
- **Weight.** You have momentum (`carry()` in `player.js`): it takes a moment to get going and to stop, a full turn at a run is a pivot, and the trunk leans with it. `vault()` in `gen/mocap/loops.py` makes walks go over a nearly straight standing leg; the studio recordings had bent knees that looked like sneaking.
- **Everybody has a manner.** `WAY` in `humans.js` gives each character a walk, a pace and how much they sway, swagger, stoop or hold their arms; `wayOf()` varies it a little per person. New person: add a line there.
- **Round each other.** `way()` in `ai.js` looks ahead, picks a side early and turns the shoulder in when it gets narrow. Turning is limited everywhere: never set `p.h` on somebody the player can see, give them a direction (`th`) and let them turn.
- **Falling (`rag.js`).** Nobody plays a falling clip any more. `new Rag(body, velocity, { spin, at })` turns the pose somebody is in, with the speed every limb has, into 21 points held together by sticks and joint limits; `step(dt)` lets it fall, slide off cars and stop at walls, `pose()` turns it back into a pose. `rise()` gets up from exactly the way it lies: `getup` or `rise` from the back, `getupF` from the front, the body moving along the ground the way the recording did. Who falls: `Ped` in states `fly`, `down` and `ko` within 46 m (at most 12 at once, 7 on phones; further away the old tumble), and you. `WALLS.n` counts them and must come back to 0.
- **From one pose into another:** `from(R, a, seconds)` in `motion.js` before you change state. The next movement then starts from the way they are now. Sitting down and rising use it, with `gl_` on a Ped for the way between the seat and their feet.
- **Fright (`ai.js`).** `G.crowd.heard(x, z)` is a shot or a bang: people close by run, others further off `startle()`: duck, look round, then run, film or go on, each as they are. For half a minute nobody strolls into that street (`hot()`). Running away is `run(direction, seconds, speed)`. A car coming at somebody makes them leap aside; stop for somebody and they thank you, stop only just and they tell you off. Whoever was hit by a car limps (`a.limp`), and so do you with little health left.
- **With each other (`meet.js`, `G.meet`).** `shake(p, q)` and `five(p, q)` work between any two bodies, you included: both sides are recordings of two people, and `a.hold` leads the two hands to one point. You shake hands by greeting somebody who likes you. Walkers who come towards each other sometimes stop, shake hands and talk, or slap hands in passing. Two people with the same `two` walk side by side (`G.crowd.beside`), and three in five pairs hold hands.
- **What they carry (`carry.js`, `G.carry`).** Cups, bags, ice cream, surfboards, umbrellas in the rain (the far crowd's are one instanced mesh). The same person has the same thing every time. Frightened people drop it. New thing: a shape in `KIND`, a hand and a place in `HOW`, a share in `pick()`.
- Hands and feet reach for things with `reach()` in `motion.js`: `wheelGrip(S)` puts hands on a steering wheel, `seatAt(S)` says where a driver sits. Set `hip`, `fig`, `seat` and `dash` in `CARS` for a new car.
- To replace one with a Blender model you need the same bones and the same packed format. `bake.pack()` is the writer, `humans.js` the reader.

### Who you play as: Miko, Cal and Wren
- `G.player.hero` is one object whoever you are. `become('wren')` swaps the mesh, the material and the rest joints and keeps everything else, so guns, seats, clips and cameras need to know nothing about it. `hero.who` is the body on screen, `G.lead.who` the one the player picked. Use `await G.lead.pick(name)`; it loads what is needed, saves, and says so if there is no connection.
- **Last Resort's jobs are Miko's**, Venice's are for Cal and Wren (`duo: 1`: whoever of the two you picked plays, the other comes along; Miko players get Cal). `Missions.start` calls `lead.lend()`, `Run.go` calls `lead.back()` once the job, the phone call and the Try again offer are over. Jobs with `free: 1` (taxi) leave you as you are.
- **Another person to play as:** a kit in `folk/`, `<name>_a` and `<name>_n` pictures at 1024 and 2048 in `tex/p/`, a line in `LEADS` (`rest` is the resting face, `f` a narrower stance, `sit` scales a tall figure in closed cars), a line in `WARDROBE` in `lead.js`, then `npm run portraits` for the small picture and `npm run leads`.
- **Outfits** for Cal and Wren repaint the picture where that part's triangles lie (`wear()` in `humans.js`), so any colour works, folds and prints stay.
- **From a Rodin model to the game** (`gen/rodin/`, `sh make.sh`, two and a half minutes, needs `gen/humans/setup.sh` and `pip install bpy`): Rodin gives one closed skin with painted eyes and no skeleton. `who.py` holds the joints measured on the model, `rig.py` lays our base body and face over it and takes weights and face shapes from there, then undoes the arms-out pose. `skin.py` paints out smudges on the unrolled head and brings hands, arms and face to one tone. `eyes.py` cuts the lids open and puts in eyeballs, a wet rim, lashes and lids that close along the ball. `build.py` rounds the mesh for close-ups (42k and 46k triangles), makes three lighter levels and packs it. `pose.py cal` draws test poses without starting the game.
- The two `.glb` files and the pictures they came from are Andrew's and are not in this public repo. They are in his Rodin account ("Assets", both private).
- `mouth.py` cuts the lips apart and puts in teeth, tongue and the inside of the mouth. Everybody else in the cast got the same from `gen/humans/build.py`.

### People from a library ("guests", `gen/guests/`)
Two dozen of the townspeople in the finished game come from the OpenGame character library: closed, photoreal skins that we turn into people of this game. Read `gen/guests/README.md` first. **Their files may be in the game but not in this public repository**: `folk/x_*.js`, `folk/guests.js` and `tex/p/x_*` are ignored by git, and must stay out of every commit, branch and pull request.
- `humans.js` looks for `folk/guests.js` at the start (`invite()`). It is a list `{ role: { sex, dyes, like, town, sand, role } }`. A guest with the name of one of our own people (suit, night, worker, clerk ...) takes their place; a new name (jazz, fed, boxer, fisher, baller, reporter, nurse, roadcrew, marta, chef, velvet) joins the crowd; `role: 'cop'` or `'swat'` joins the police; `town: 'venice'` lives only there. Without the file our own cast plays every part and nothing else changes, so **the game has to work both ways**: move the file aside and run `npm run street` once in a while.
- `sandy(w)`: may be sent to the beach scenes and sunbathing (`sand: 0` keeps coats and suits off the sand). `force(hot)`: who comes for you, tactical officers from three and a half stars. `keeper(kind, n)`: who stands behind the counter of which shop, always the same person in the same shop. `regular(kind, n)`: who sits or stands about in which kind of room.
- Each new name has its own words in `lines.js` and its own voice in `voice/st_<name>.js`. Whoever keeps a shop speaks the shopkeeper's lines (`clerk`, or `clerkf` for women).
- They cannot change clothes (`dyes` has one entry, unused now that nobody bursts).

### Street life (`social.js`)
Andrew wants meeting people to work the way the best open-world games do it: no menu, everything in passing, everybody different. Our own people, words and town; nothing taken from another game.
- **Prompts.** `focus()` picks the one person you would be talking to (near, in front, in sight), `options()` gives two choices for the situation: Greet / Taunt, then Chat, Compliment, Say goodbye; Calm down / Provoke once somebody is angry; Rob / Let go at gunpoint. `offer()` hands them to `G.near`, so keys, controller and the two buttons on a phone work like any other prompt. Holding aim with empty hands near somebody turns to them (`hold`) instead of drawing. It works from a stopped car too.
- **Who they are.** `soul(p)`: name, voice, temper (`shy`, `easy`, `proud`, `hot`, `packing`; the odds per character are `MIX` in `lines.js`), `like` from -1 to 1 and `heat` right now. Somebody from the far crowd has an id (`sid`, block and number) and is the same person every time. Whoever you had dealings with is remembered (`mem`, 48 people, saved as `folk`), comes by again near where you met (`again()`), and greets you or not. The pause page lists them.
- **What they do.** A person busy with you is in state `soc`; `p.so.k` is one of `face`, `tense`, `square`, `fight`, `held`, `lurk`, `watch`, and `go_<k>()` drives them once a frame. `take(p, k)` starts one, `done(p)` sends them back to their day. `ko()` and `out()` are falling and getting up. New behaviour: write `go_name()` and call `take(p, 'name')`.
- **On their own account** (`update()`, five times a second): being stared at, followed, listened in on, bumped into, seeing a gun, meeting somebody they know. Two people talking take turns (`pair()`), nobody walks through anybody (`part()`), walkers step aside (`aside()`), and people look where there is something to look at (`gaze()`).
- **Fists:** when somebody squares up, Fire brings up your fists instead of a gun. Losing puts you on the ground, it never kills you. Bystanders film; some call the police.
- **Words and voices.** `lines.js` has 40 lines for each of 19 kinds of people and 33 to 35 for each lead, by occasion; `fits()` keeps "good morning" out of the evening. `gen/voice/street.py` records what is new or changed with Kokoro (about two and a half minutes of computing for one minute of speech), one file per character, loaded when somebody with that voice is near. `gen/voice/listen.py` has a speech recogniser check every line. `Audio.say(b64, who)` plays a line from where the person stands. Subtitles: `G.ui.heard()`.
- During a job nobody starts anything: only bumps, robberies and fear.
- `npm run street` plays every situation.

### The two of them (`pal.js`)
- `G.pal.st`: `away` (somewhere in town), `coming`, `with`, `going` (you said goodbye), `there` (you walked past where they were). `act()` is the button: T, the face under the map, D-pad down. Away it offers Call and Switch, together it swaps at once.
- **Being the other one.** Together: `swap()` changes `G.lead` and puts the other one where you stood, in a car they take the wheel. Apart: `far()` lifts the camera over the town and comes down where they are. `pos` keeps where each of them was left, per town, in the save.
- `keep()`: after a job in Venice the partner of the job (`M.mate`) becomes this one and nobody disappears. During Miko's jobs they step aside and come back.
- `guide()` in `mate.js` answers with a direction and a speed every frame: beside you when there is room, along your own trail when a corner is in between, `near_()` as the last resort when out of reach.
- **Words.** `DUO` in `duo.js` holds remarks by occasion (`tell('crash', 7)`: at most every 7 seconds), `TALK` conversations, tagged for the car, on foot, at night, one town. Change a line and run `cd gen/voice && python3 street.py duo && python3 listen.py duo`.
- Getting out of a car with a roof is `climbOut()` in `motion.js`, for you and for them.

### The phone feed (`gull.js`)
- **Nothing in it is staged.** `G.gull.shoot(kind, at, o)` looks for a witness: somebody within 46 m who can see it, else the dashcam of a car driving that way. If there is nobody, there is no clip. `frame()` puts a camera where their phone is, twelve times within two seconds, and `R.peep()` in `render.js` draws the scene once, small (234x416), and reads it back without stalling. `wrap_()` joins the frames into one sheet (4x3, about 200 KB), which the page plays with a CSS animation.
- Kinds are in `KIND` (how soon it is news again, how many views, how much the picture shows, how long). Called from `social.js` (fight, mug), `fun.js` (till: the shop's own camera) and `update()` (jump, sand, chase) and by events (crash, boom). A new one: a line in `KIND`, captions in `SAYS`, comments in `BACK`, and a call.
- Whoever films holds a phone in both hands (`a.film`) and follows you (`go_film` in `social.js`). If they are shot while filming, the phone drops and the last frames are from the pavement.
- **Fame** is `fans` on a logarithmic scale. `known()` lets passers-by recognise you: they ask for a selfie (`go_fan`), or keep their distance. `selfie()` puts both shoulder to shoulder, turns them to the lens (`P.eyes`, `so.eye`), stretches out an arm (`a.hold`) and posts what the phone sees. Cal or Wren gets into the picture if they are with you.
- The last eight posts are kept in the browser under their own key, `vicecoast_gull`; if there is no room, older ones lose their picture.
- Nothing is filmed during a job.
- Robbing a shop with Cal or Wren beside you: `loot()` in `pal.js`. You keep the clerk covered, they empty the till in half the time and lead the way out.

### Traffic stops (`law.js`)
- **Patrols.** `beat()` turns an ordinary traffic car nearby into a patrol car now and then (two at most, white on the minimap). They drive like everybody else and only see what is in front of them and not behind a building.
- **What for.** `watch()`: more than 60 mph, a red light (Last Resort), driving on the beach. Bumping into the patrol car itself counts too. Never during a job, with stars, or in a tank.
- **A stop** is `s.k`: `tail` (lights behind you; slow down and stop, or keep going and you have a star), `walk` (the officer gets out and comes round to your side; `door()` finds the way round the cars), `talk`, `back`. In a stolen car they may read the plate first: `plate`.
- **Four answers** (`ask()`): say sorry (usually a warning, else a fine), make a joke (works or doubles the fine), offer $200 (one of the two officers takes it, and it can go wrong), or floor it. The odds are in `talk()`. Tests set `G.law.pick` and `G.law.dice`.
- The two officers are people like the others: `cop1` is Pruitt, `cop2` is Salgado, 72 lines each in `lines.js`, also when you meet them on foot. If Cal or Wren sits next to you they have an opinion (`law`, `lawok`, `lawno` in `duo.js`).
- `SHOTS.law` has the cameras. Cars with a roof are filmed from outside, because the roof is in the way inside.

### The front page (`paper.js`)
- `G.paper.saw(kind, sentence, {w, now, out, one})` is all it takes to make something news. The sentence is plain and true; it is what the headline is written from. `NEWS` says how big a kind is and when the picture is best, `HEAD` and `SUBS` are the drawer of ready headlines.
- `take()` looks for the best free angle round you and lets `R.peep(cam, 1080, 1080, 1)` draw one large picture; the lens is shifted so that you stand in the upper half and the headline below. `print()` sets the page on a canvas, 1080 x 1350; `fit()` tries every way to break the headline and takes the block that fills its room best.
- The headline comes out of the drawer, filled in with what happened; `sub()` adds what else you did on the way, and Again takes the next idea. After going down, an arrest, a job or something big, a note on the screen offers it; in photo mode the button is "Front page".
- Everything on it is made to be shared: the name of the game is at the bottom of every page.

### Your own words (`wit.js`, `says.js`, `talk.js`, `yours.js`)
Andrew does not want the game to use his Claude usage, ever. **Nothing in the game may call a model** (`claude.use('sample')`, `claude.use('tts')`) or anything else that costs somebody something. Everything people answer is written down in the game; `npm run more` fails if a page asks.
- **`wit.js` listens.** `plain()` evens out spelling and slang, then `answer(t, s, o, c)` goes down a list of things people mean, the serious ones first, until one fits. It returns `say` (the words), `vo` (their pieces for the recordings, `null` where somebody mumbles), `act`/`arg`/`acts` (what they do), `feel` and `fact` (what they remember). To teach it something new: a pattern in the right place and a line in `tools/wit.mjs`. Groups of people get respect, politics a shrug, and talk of hurting oneself a real number to call, without jokes.
- **`says.js` is what they say.** `SELF` is each kind of person (job, home, family, a secret, what they ask), `SAY` is what anybody might say by occasion, with `{n}`, `{you}`, `{x}` as blanks. Put at least one whole sentence without `{x}` or `{you}` in every line, because only those can be recorded.
- **Voices:** `gen/voice/talk.py render` records what `voiced()` lists (Kokoro, offline, free), `talk.py pack` puts three kinds of people into one WebM file. `talk.js` asks for just the part it needs. No recording: they mumble, as before.
- `talk.js`: `scene()` is what whoever answers knows, `think()` asks `wit.js` (checks replace it), `act()` does what they decided, `call()` and `hung()` are phone calls, `plead()` is the officer at your window.
- **Jobs.** `job()` in `wit.js` turns a sentence into steps, `write()` in `yours.js` checks every field, `DO` plays them. A new kind of step: a row in `ACT_`, its case in `step()`, its player in `DO`. The last twelve are kept in the browser (`vicecoast_yours`).
- `npm run wit` talks to everybody about everything, thirteen thousand answers in a second, without a browser. `npm run more` does it in the street.
- One version of the published game may hold **512 files**. That is why small voice files share (`gen/voice/bind.py`) and menu pictures sit on sheets.

### The harbor patrol (`harbor.js`)
- Wanted on the water (`G.harbor.on`: in a boat, or swimming) brings boats instead of cars, in both towns. What they know and how you lose them is `police.js`: the boats only add `see` and `close`.
- `steer()` tries a fan of headings and takes the one nearest to the goal with water ahead, so it needs no map; where there is a channel (`G.boats.route`) `way()` follows it. `hunt()`: one on each side leaning in, the third gets in front and brakes. They shoot from 2.6.
- `setNet()` strings floats across your way: hop over it (being airborne within 0.4 s counts), or go through the gap between the yellow buoys. Otherwise the propeller drags for four seconds.
- You can board a police boat in either town (Venice: `venice/boats.js`, the coast: `board()` here) or sink it. `npm run harbor` checks all of it.

### On the beach (`together.js`)
- **A Scene owns a few ordinary pedestrians** in state `follow`. Each frame it tells every one of them where to go and which way to face (`guide()` returns `[heading, speed]`; `go()` turns the last two metres into side steps). `p.gm` holds what the game needs to know about a person, `p.scn` keeps the crowd from sending them home. Greet, scare, rob or hit one of them and they leave the scene like anybody else (`loose()` takes every trace of it off them); once they are calm they come back.
- **Places** are in `G.city.scenes`, made while the town is built: `sands()` in `world.js`, `beach()` in `venice/sights.js`, the piers in `sands()` and `things()` in `venice/town.js`. `C.spot(kind, x, z, angle)` adds one, `C.taken(x, z)` tells whether a spot is reserved, `clearSand()` removes what stood there. A scene starts within 80 m, out of sight if it can, and ends beyond 98 m; one to four at a time, depending on the graphics level. Not at night (except the party and the anglers), in the rain, during a job or a chase.
- **Volleyball.** `send()` throws the ball so that it clears the net and lands where it says; `pick()` sends whoever is nearest; `touch()` decides what happens when it arrives (up, set, smash); `point()` counts. Arms are `hands()` on top of the clips `set` and `pitch`; `jump()` lifts a smasher. You join by taking somebody's place (`join()`, `mine()`): run to the ring, the touch is automatic, and how close to the right moment you press Smash decides how hard it is. `G.camc.court` is the camera behind your own half. First to five, $80 and up.
- **The party** has a dance per person (`MOVES`), all stretched to whole beats of 112 a minute, and its own music written note by note through `Audio.bus()`, which has a place in the world. Joining keeps you busy until you move.
- **Yoga** is one 21 second recording (`yoga`), everybody a little behind the teacher. One mat is free: "Take a mat".
- **Sunbathers** (`C.rests` from `rest()` in `verge.js`): the ones further away are drawn in batches by `throng.js`, whoever is close is a real pedestrian (`tan`). `o.own` marks a towel or lounger as taken. "Lie down" on a free one is `lie()` in `fun.js`: the clock runs faster until you move.
- **Wet.** `soak()` in `humans.js` keeps how wet somebody is and up to what height. The two numbers travel in an unused corner of the bone texture (places 1008 and 1009), so the whole crowd still shares one material; the shader darkens cloth and hair and makes skin shine below that line. `p.roof` keeps rain off indoors and in closed cars.
- Dances, yoga and throws are motion capture: `groove()` in `gen/mocap/build.py` finds the stretch of a take that loops best. Lines are in `SAND` in `lines.js`.
- `npm run beach` checks all of it; `TOWN=venice npm run beach` for the other town.

### Venice jobs (`venice/jobs.js`)
- Five in a row, each opens the next (`need`): `martha` chase over the opening drawbridge, `cup` boat race, `yacht` board a moving yacht and beat the leak, `night` sneak past four guards, `pier` hold the pier. After the last one: a sunset, fireworks, and the yacht is yours.
- Written for both leads: `pal(M, { Cal: '...', Wren: '...' })` is a line for whoever came along, `you()` for whoever you are. A line for a third person is `M.say('Vale', '...')`. `chat(M, f)` talks while you keep driving.
- `prep()` sets the hour and the weather. It runs behind the black screen, before the first line.
- **Scenes** (`scene()` in `story.js`) take up to four people: `with` is who stands opposite, `M.mate` stands beside you, `also: { Vale: ped }` brings more, `at: [x, z, y]` moves the spot, `pre()` runs in the dark. The street waits while they talk. `post(x, z)` finds a place off the road with room for a camera and never indoors.
- Voices: `python3 gen/voice/make.py martha`, then `python3 gen/voice/make.py --check martha` has a speech recogniser listen to them.
- **Cameras for people:** when you talk or box, `G.social.wq` is the other person and `cam.js` goes over the shoulder. At night `light()` in `cam.js` gives people, and only people, a soft light (`uKey` in `core.js`).

## The name, the sign and the flags
- **The game is called No Lifeguard on Duty** (28 December 2026, before that Vice Coast), the town is Last Resort, Florida, its paper is The Daily Sunburn, the beach in front is Mañana Beach. Tagline: Swim at your own risk. "Vice" must not turn up anywhere a player can see or hear it.
- **The sign is the logo.** `gen/ui/sign.py` draws what is printed on it (`print.svg`) and the flat mark for the screen (`mark.svg`, inline in `index.html` as `.lgc`). `sign_wear.py` ages it: chips, rust, sun. `sign_render.py` builds the sheet with real holes in Blender (Cycles) and renders `tex/title/sign.webp`, transparent, so the picture behind shows through the bullet holes. `sign_mesh.py` turns the same drawing into 630 triangles for the signs on both beaches (`warn` in `nature.js`), which can be driven over like everything else. Order: sign.py, `rsvg-convert` print.svg and ink.svg to PNG, sign_wear.py, sign_render.py, sign_mesh.py.
- **How badly you are wanted** is shown in Florida's beach warning flags (`FLAGS`, `HOIST` in `ui.js`): yellow, red, double red, double red and purple, and two square ones with a black middle for a hurricane. No stars.
- **Going down** shows the mark (`G.ui.lights()`), an arrest says "Beach closed".

## Title pictures and headlights
- **Loading screen** (`title.js`, `#art` in `game.css`): three pictures per town, 1600x900 and 900x1600, fading into each other until `main.js` calls `artOff()`. All of them are real frames of the game: a scene in `tools/art.mjs` places people, cars and camera with the game's own code. A new one: add a scene there, run it, add its name to `L` in `title.js`. Keep the bottom left free for the lettering (upright: the lower third).
- **Your headlights** are the only spot light in the game. `core.js` replaces three.js' cone with the pattern of real lamps (two pools, even brightness on the road from 5 to 30 m) and keeps lamp light apart from sunlight (`spD_`, `spS_`), because the sun's far shadows used to switch the headlights off in every shaded street. Other cars use a painted beam on the road (`beamMat`).

## Vehicles, guns, scenery
`gen/cars.py` and `gen/guns.py` sculpt with signed distance fields. `python3 gen/export_glb.py` writes `blender/*.glb`; after editing, `python3 import_glb.py x.glb --car marlin` puts it back. New scenery: `python3 import_glb.py tower.glb --kit lifeguard --at 360,50`.
- **Cars have two halves.** `cars.py` makes the shape: a smooth body (part 0), roof and pillars (17), painted extras such as mirrors (18), glass, wheel arches and trim. It has no window or wheel openings. `carart.py` paints lamps, grille, seams, badges, plate and the outline of the windows from four sides into `site/tex/cars/<kind>.webp`, and the shader cuts the openings per pixel. So outlines stay sharp on the light traffic models too. Run both after changing a shape: `npm run cars` (two minutes).
- To restyle a car, edit its function at the bottom of `carart.py`: `lamp`, `tail`, `grille`, `line`, `fill`, `text`. Everything is in metres on the car.
- Vehicles face +Z, origin on the ground at the centre, mesh `body` plus a light mesh `lod`, wheels separate. `REG` in `crumple.js` cuts panels by position, so keep them roughly where they are.
- Part ids (material name `pNN_label`): 0 paint, 1 glass, 2 black trim, 3 chrome, 4 headlamp, 5 tail lamp, 6 interior, 7 seat, 8 grille, 9 stripe, 10 plate, 11 indicator, 12 rubber, 13 rim, 14 disc, 15 reverse lamp, 16 wood, 17 roof and pillars, 18 painted extras. Guns: 0 body, 1 grip, 2 chrome, 3 glow, 4 trim, 5 muzzle.

## Recipes
- **A job:** append to `MISSIONS` in `missions.js`: `{ id, name, who, kind, at: [x, z], pay, blurb, async run(M) {...} }`. `M` offers `goto, say, talk, scene, cine, race, tail, guard, ride, car, ped, mark, clock, wait, fail`. Add its id to `tools/bot.mjs`. Venice jobs go in `venice/jobs.js` and get a driver in `tools/vjobs.mjs`.
- **Dialogue:** opening lines go in `INTRO`, closing lines in `OUTRO`, phone calls in `CALL`, all in `script.js`. Then `npm run voices` records what is missing (Kokoro runs offline) and writes `voice/<job>.js` with mouth timing. A line without a recording still shows as a subtitle.
- **A building you can enter:** when you build it, push a record to `C.halls`: `{ x, z, w, d, y1, H, q, bays, bw, win, door: [x, z], seed, kind, name }`. `q` is the side the door is on: 0 faces +z, 1 +x, 2 -z, 3 -x. `win: [0, 0]` means no windows. `C.wall(..., { door: [side], hall: 'kind' })` does it for you.
- **A new kind of room:** add its size to `PLAN_W` and `PLAN_D`, its colours to `LOOK`, its door to `DOORS`, and a function to `PLANS` in `places.js`. In there `T.g` is a box, `T.cy` a cylinder, `T.hit` something solid, `R.act` things to do, `R.cast` people, `R.seats` chairs, `R.bay` a parked car. Then add the action to `bigRoom()` in `fun.js` and run `npm run doors`.
- **A shop on the old plan:** call `room()` from a block builder. `fun.js` gives it a clerk, a till and a robbery by its `kind`.
- **A street prop that can be knocked over:** one entry in `D` in `street()` in `nature.js` (`[radius, mass, () => { boxes and cylinders }]`), then `C.prop(name, x, z, yaw)` or `prop()` in `verge.js`, which finds a free spot. If people can sit on it, add it to `SEATS` in `ai.js`.
- **A poster:** draw it in `art.js`, then `C.art(name, x, y, z, w, h, yaw, { glow, in })`.
- **Something to do:** `this.use(x, z, reach, title, detail, fn)` in `fun.js`.
- **A crime:** `G.police.crime(amount, 'What happened')`. Under 1.15 it only counts if a witness finishes the phone call; pass a third argument of 1 to skip that.
- **Text that names a button:** never write a key into a string. Use `G.ui.say(touch, keys, pad)`; `{A}`, `{B}`, `{X}`, `{Y}` in the pad text turn into the right symbol for Xbox, PlayStation or Switch.
- **The look of the screen:** `css/game.css` starts with the idea and the few colours: a boat's instruments and a chart, letters like Florida road signs, one signal colour (`--hot`) for what matters now, sea green for you and yours. Words that have not changed for a while step back (`.quiet`). Menu pictures come from `node tools/pictures.mjs`, the name of the game from `gen/ui/sign.py`.
- **Anything new on screen:** messages go inside `#msg` in `index.html`, which stacks them. A new overlay with buttons goes in `ROOTS` in `nav.js`. Then add it to `SC` in `tools/screens.mjs` and run `npm run screens`.
- **A touch button:** one line in `PADS` and one icon in `ICON` (`controls.js`), its place in `game.css` as `#pad .b-name`. Hold buttons set `G.input`, tap buttons call `action()` in `ui.js`.
- **A sound:** see "Sound". For something you can already hear in the game, `Audio.fx('name', .5, { x, z })` is all it takes; `npm run sound` fails if the name does not exist.
- **A weapon:** an entry in `GUNS` (`combat.js`), its model in `DEF` in `arms.js` (part names `slide`, `mag`, `pump`, `rocket`, `pin`, `led` move by themselves), its hand positions `butt`, `fore`, `hand` in the same place, its reload time in `TIME` in `grip.js`. Something you throw or place gets `tool: 1` and its behaviour in `use()` in `gadgets.js`. Ids: pistol, smg, shotgun, rifle, launcher, grenade, charge, fists; old saves are converted by `OLD`.
- **Damage a person:** `target.bullet(amount, dx, dy, dz, by, weapon)`; anything from the player is one hit. `blast(x, y, z, radius, power, by)` hits people, cars, props and animals.

## Budgets, measured 26 December
- **Files:** the page that Andrew plays from may hold 512 files in one version, and the 63 library files count too. Today it is 506. Put small new files together (menu pictures: `gen/ui/cards.py`; sounds and voices are packed by scene already).
Measured over 38 viewpoints after the graphics rebuild, all passes included. Medium: 0.4 to 1.9 million triangles and 80 to 720 draw calls a frame. High: 0.5 to 2.8 million and 90 to 980. Draw calls are where they were before the rebuild; triangles are up by about a third at worst. Loading takes about 15% longer. Closed rooms skip the city outside (`peek()` in `halls.js`). Car sheets take about 110 MB of graphics memory on High and 27 MB on a phone. These come from a machine with no graphics card, so real frame rates still have to be read on the phone and the PC (Settings, Show frame rate).
