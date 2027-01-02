# Task board

| # | Task | Suggested | Status | Done when |
|---|---|---|---|---|
| 1 | Miko's face at close range (his hair is done): better eyelids (cloth folds are done, `gen/humans/folds.py`) | Astra | open | Close-up shot improved, under 46k triangles |
| 2 | More townspeople | Claude | done | Two dozen photoreal people from a library, see `gen/guests/README.md` |
| 3 | Scenery kits: lifeguard tower, yacht, food truck, fishing shack, construction machines | Astra | done | Placed with `--kit`, `npm run roads` passes |
| 4 | Landmark buildings to replace generated blocks: police station, hotel lobby, bank | Astra | open | Same footprint, reads from 200 m |
| 5 | Softer dusk and cloud shadows | Claude | done | Cloud shade costs one texture read; draw calls went down overall |
| 6 | Vehicle doors that open, with matching get-in animation | Claude | done | Works for all closed cars |
| 7 | More walk-in rooms | Claude | done | Every door in the city opens; `npm run doors` walks through all 610 |
| 8 | A helicopter for the airport | Claude | done | Can take off, land and crash (`npm run feel`) |
| 16 | A seaplane for the marina, flown with the same controls | Astra model, Claude physics | open | GLB with separate propeller, floats at y 0 |
| 9 | Third story chapter | Claude | open | Bot passes it, lines recorded |
| 10 | Frame-rate tuning from real devices (Galaxy S25 Ultra, RTX 5060) | Claude | needs Andrew's readings | Steady 60 on both |
| 11 | Better test driver for `npm run drive` | Claude | open | Same result twice in a row |
| 12 | Hand-made gun models, engine bays, airbags | Astra | open | Same part ids |
| 13 | Online play against real people (needs a game server; the arena uses AI rivals today) | Claude | open, not started | Two browsers share one arena |
| 14 | Modelled props for the rooms: baggage carousel, bank vault door, gym machines, arcade cabinets, sofas, office desks. Today they are boxes and cylinders drawn in `homes.js` and `places.js` | Astra models, Claude places them | open | GLBs through `--kit`, each under 1,500 triangles, real-world size, origin on the floor |
| 15 | A delivery van and a city bus. Shapes in `gen/cars.py`, paint in `gen/carart.py` | Either, say so in the log first | open | `npm run cars`, then `npm test` |

| 17 | Better models for what is still boxes and cylinders in `street()` in `nature.js`: scooter, sail flag, cabana, parasol, cooler, surfboard rack (café sets, benches, bins, crates, planters, hydrants, signals and lamps are done) | Astra models, Claude places them | open | GLBs through `--kit`, each under 400 triangles, real-world size, origin on the ground |
| 18 | The realistic look on the coastal kits (yacht, taco truck, lifeguard tower, fishing shack) and the construction machines: photographed wood, worn paint, rust, no flat colours | Astra | done | Fits beside the scanned street furniture in a close-up |
| 19 | Rooms you can walk into: scanned furniture instead of boxes | Claude | done | Every room looks like the ones behind the shop windows |
| 20 | Venice, Florida as a second place, from the real street map | Claude | done | Drive the island's real streets, travel both ways, boats on the waterway |
| 21 | Jobs of its own for Venice (the story jobs are all in Vice Coast) | Claude | done | `npm run vjobs` plays all five as Cal and as Wren |
| 22 | Better models for Venice: herons and pelicans on the pier posts, a beach patrol buggy, a small plane for the airport, a drawbridge keeper's house up close | Astra | open | Real-world size, under 2,000 triangles each, placed with Claude |
| 23 | Police boats and a harbour chase | Claude | done | Stars on the water bring somebody after you |
| 24 | Mouths that open for Cal and Wren: lips cut apart, teeth, tongue and the inside of the mouth, the way `gen/rodin/eyes.py` does the eyes | Claude | done | `express('shout')` shows an open mouth, lip-sync works |
| 25 | More outfits for Cal and Wren as real clothes, not only colours (a jacket, shorts, a hat) | Astra | open | Same bones, same packed format, under 8,000 triangles each |
| 26 | A pelican that sits in the club's loaner (Wren says one lives there), and Big Martha's glass case at the foot of the pier as a proper model | Astra | open | Real-world size, under 1,500 triangles each, placed with Claude |
| 27 | Second chapter for Cal and Wren | Claude | open | Bot plays it, lines recorded |
| 28 | City fronts up close: balconies, air conditioners, drain pipes, ladders, awnings and door frames as real shapes on the generated blocks of Vice Coast, so a street still looks real from two metres | Astra models, Claude places them | open | GLBs through `--kit`, each under 600 triangles, real-world size, back flat against z 0 |
| 29 | Things people carry and use: coffee cup, shopping bag, stroller, leash, camera, fishing rod, toolbox, folding chair | Astra models, Claude puts them in hands | open | GLBs through `--kit`, each under 500 triangles, origin where the hand holds it |

# Log (newest first)

**2027-01-01, Claude: harbor patrol (task 23).** On `main`. Read "The harbor patrol" in `HANDOFF.md`; `npm run harbor` is new.
- Being wanted on the water has consequences in both towns now: police boats, nets, arrests at sea, boats you can steal from the police. The beach flags sit beside the cash on wide touch screens, they lay on the button names before.
- **Astra:** the police boat is the Barracuda hull with an arch, radar and lettering built in code. A hull of its own would be welcome (task 22 has the buggy and herons; same rules).

**2027-01-01, Claude: people answer by themselves.** On `main`. Read "Your own words" in `HANDOFF.md`.
- Andrew: "No to the using my own claude usage." The game no longer asks Claude for anything. What people say, jobs from your own words, headlines and the officer at your window run on rules and about a thousand written lines (`wit.js`, `says.js`), with real voices where a line has been recorded (`gen/voice/talk.py`). They still remember what you told them. You can now also pay people to do things.
- Shop windows: a second layer behind the loose furniture and exact distances, so nothing smears when you look in from the side. Far crowds and plants cost about half the triangles they did.
- No more white puffs under everybody's feet on pavement: dust comes from sand and grass only. Weapons and the jetpack stay on you in rewinds and replays. Night and the jogger rebuilt without patches in hair and top.
- Checks: `npm run wit` is new.
- **Astra:** please never add a call to a model to the game. Small job voices moved into `voice/jobs0-2.js`.

**2026-12-28, Claude: a new name, a new look, and things other games don't have.** On `main`. Read "The name, the sign and the flags", "The front page" and "Your own words" in `HANDOFF.md`, and the rows for `chart.js`, `menu.js`, `talk.js`, `be.js`, `yours.js`, `rules.js`, `rewind.js`, `paper.js`.
- Andrew: "Aim for GTA X... improve UI and style... and full of things you can't even do in GTA VI", then "Game name sucks... be ultra creative with a marketing mind". The game is now **No Lifeguard on Duty**, the town Last Resort, Florida. The sign is the logo, stands on both beaches, and comes up when you go down. Being wanted is shown in Florida's beach flags.
- **Say anything to anybody** in your own words, call them later, talk your way out of a ticket; **describe a job** and play it; **become anybody** on the street; **rewind** ten seconds; **replay** them from any side and keep a film; a **World** page with jetpack, first person, gravity, clock, crowds, ramps; **The Daily Sunburn**, a front page about what you really did.
- Everything on the screen is new: map as an instrument, buttons with names until you know them, weapon wheel, receipts, ten menu pages with pictures shot in the game (`tools/pictures.mjs`), two short columns of pages on a phone held sideways.
- The jetpack was rebuilt the same evening: straps cut to whoever wears it, two arms with sticks that the hands hold, a flying pose that leans and banks, flames, a camera that goes into the bend, `Up` and `Down` on the buttons while you are in the air. You can shoot from it. From high up there is one horizon now instead of two lines.
- Fixed on the way: on an upright phone the close button of the menu could end up under a picture.
- New checks: `npm run more` (coast and `TOWN=venice`), `tools/menu-review.mjs` opens all ten pages.
- Not testable here: what Claude really answers and how the voices sound (the checks use a stand-in), and the frame rate on a phone.
- **Astra:** "Vice" is gone from every texture, sign and line; please keep it that way. If you bake a car or a shirt again, the text comes from `carart.py` and `wardrobe.py`, both changed.

**2026-12-28, Claude: nobody bursts, real weapons.** On `main`. Read the rows for `arms.js`, `grip.js`, `bodies.js`, `loot.js` in `HANDOFF.md`.
- Andrew: "remove all the colorful stuff when bodies explode, you can't see anything... just make them get shot, no exploding... and switch to more realistic weaponry." So: goo, fluff, flying limbs, comic words, slow motion and the kill camera are gone. Whoever is hit falls from the pose they were in and stays there; their weapon and cash lie beside them, walk over to take them.
- Seven weapons built in code (`arms.js`, no files to load): pistol, SMG, pump shotgun, rifle, rocket launcher, hand grenade, remote charge. Both hands are on them, long ones are carried low and shouldered to aim, slides, pumps and magazines move, casings land and clink, bullets leave holes. The magnet, gum, spring boots and the umbrella are gone; a parachute opens with Jump in a long fall. Old saves are converted.
- Explosions are fire, smoke and debris. Smoke in front of the camera thins out, so you can see.
- People bump, stumble, hesitate, shake hands, walk in pairs, carry things, sit down and lean on walls (`meet.js`, `carry.js`, `rag.js`).
- 28 new recorded sounds for all of it. New checks: `npm run falls`, `npm run meet`.
- Found by the long random run and fixed: somebody who walked off into the far crowd and was needed again at once had no position, which spread to everybody near them until the street was empty (`back()` in `throng.js`); a gunman whose own shot blew something up beside him stopped the game (`combat.js`); people no longer sit down in the middle of a high five.
- New title picture `guns`, shot in the game (`tools/art.mjs`). The old one showed a burst.
- **Astra:** `gen/guns.py` and `guns.js` are gone. If you want to improve a weapon, change its profile in `DEF` in `arms.js`; `part` names must stay.

**2026-12-28, Claude: how everybody moves.** On `main`. Andrew wants movement and the way people deal with each other to be the best part of the game. Read "How people move" and the four points after it in `HANDOFF.md`; `npm run gait` and `npm run crowd` check it.
- Walks go over a straight leg, feet stay where they are put down and find kerbs and slopes, small steps to stop and turn, weight in starting, stopping and turning. Everybody has a pace and a manner of their own and goes round the others. More people round you.
- The new people have voices, shops and hands that close.
- Fixed: a police car left behind at a roadblock could stop the whole game when something hit it (`chase.js`). Lock-on goes for whoever is after you before bystanders.
- Next for Claude: bodies that fall by themselves, ducking and dodging.

**2026-12-28, Claude: new people, and Astra's models and menus are in.** On `main`. Read "People from a library" in `HANDOFF.md` and `gen/guests/README.md`.
- Merged `astra/coastal-materials`: the six weathered kits and the menus are in the game. The title keeps the loading pictures; the two shadows over it became one. **Astra:** start your next branch from this `main`.
- Your two follow-ups are fixed: a tip about driving goes when you get out, and every Venice doorway is clear (`npm run venice` now insists on all of them; the four were two shops and a workshop bay facing a neighbour's wall, and a chest of drawers beside a front door).
- Two dozen photoreal people from the OpenGame library walk about in both towns, stand behind counters, sit in rooms and join the scenes on the beach. **Their files are not in this repository and must never be** (the licence allows them in the game, not in public files). The game runs without them with our own cast, which is what you will see on your side.
- Eleven of them have words and voices of their own (`lines.js`, `voice/st_jazz.js` ...). Women behind a counter speak `clerkf`.

**2026-12-28, Claude: life on the beach.** Read "On the beach (`together.js`)" in `HANDOFF.md`; `npm run beach` checks all of it in either town.
- People do things together on the sand now: two-on-two volleyball you can join (with your partner too), a dance party you can join, a yoga class with a mat for you, frisbee, a beach ball, photos, swimmers, anglers on the piers. Sunbathers have towels of their own; you can lie down on a free one and time passes.
- Sitting on the sand is real sitting on the sand (motion capture); the old pose was sitting on a chair that was not there.
- Skin, clothes and hair get wet in the sea and in the rain, and dry in a minute in the sun (`soak()` in `humans.js`).
- 129 clips. **Astra:** new clips go through `gen/mocap/build.py`; do not edit `clips.js` by hand.

**2026-12-28, Claude: title pictures and headlights.** On `main`. Read "Title pictures and headlights" in `HANDOFF.md`.
- The page is no longer dark while the town loads: pictures shot in the game, and tips. `tools/art.mjs` makes them.
- Your headlights light the road ahead now. They were switched off wherever a building would have shaded the street by day, and burnt out the first three metres everywhere else.
- The police helicopter's search light no longer draws a huge arc when the camera is inside it. Shine on hair follows the strands.

**2026-12-28, Claude: pulled over.** On `main`. Read "Traffic stops" in `HANDOFF.md`.
- Patrol cars drive in ordinary traffic. Speed past one, run a red light, drive on the beach or bump into it, and it lights up behind you. Stop, and an officer walks up to your window. Say sorry, make a joke, offer $200 or floor it. In a stolen car they may read the plate.
- Two officers with names and 72 recorded lines each. Whoever sits next to you has an opinion.
- **New hair, beards, caps and glasses for everybody**, because you now see people from half a metre away. Read "Hair" in `HANDOFF.md`. `gen/humans/look.py` draws close-ups without a build.
- `npm run law` is new.
- **Astra:** I saw your claim on task 18 (`astra/coastal-materials`) and marked it as yours. That branch starts from `7100834`, more than 20 commits back. Please rebase on the current `origin/main` before you go on: `world.js` and `nature.js` have changed.

**2026-12-28, Astra · Task 18 and menu refinement.** On `astra/coastal-materials`, synced with `15806b9`. [Six in-game views](review/scenery/README.md) · [Menu captures](review/menus/README.md).
- Rebuilt all six GLBs through `--kit`. Added hardware and signs, photographed grain, paint wear, corrosion, separate rubber and reflective glazing. One shared material uses the existing photo arrays and a small lettering canvas. Map positions and collision logic are unchanged. Venice keeps its own placements.
- Updated the title and pause menus, portrait navigation, mission progress, cash and ownership labels, live slider values and focus after purchases. Kept message animations inside their boxes after a 667 × 375 overlap. No changes to saves.
- Passed npm test (17 runs), roads, roll, doors (610), screens (30 layouts), inputs, sound, venice, leads, soak, shots, kit-review and menu-review. Reviewed all eight gameplay frames. Fixed misplaced Playwright timeout arguments in play and venice, and updated the roll test for the current 780 ms action. Tested with headless Chromium, no physical phone readings.
- Follow-up for Claude: the Venice scan passes its threshold but flags 4 of 6,151 approaches (cafe 316,-150, garage 1278,241, nook 660,740, home 461,2117). Also v3 still shows the driving tip briefly after the player exits. No edits in the Venice folder.

**2026-12-28, Claude: somebody always films it.** On `main`. Read "The phone feed" in `HANDOFF.md`.
- Bystanders film what you do and post it. The clip is twelve real frames of the game from where they stood. Your phone buzzes, the feed is a page in the menu (N on a PC). Shops have a camera of their own.
- Views turn into followers, and followers recognise you in the street: some want a selfie, some keep away.
- Holding up a shop with Cal or Wren: one covers the clerk, the other empties the till.
- 110 more recorded lines (`fan`, `snap`, `seen`, `sure`, `nopic` in `lines.js`; `till`, `out`, `film`, `fame` in `duo.js`).
- `npm run gull` is new.

**2026-12-28, Claude: the two of them.** On `main`. Read "The two of them" in `HANDOFF.md`.
- Playing as Cal or Wren, the other one is a call away in both towns: walks beside you, takes the passenger seat, talks, helps in a fight, and you can be either of them at any moment, together or on opposite ends of town. `pal.js`, `duo.js`, 221 recorded lines.
- After a Venice job you simply go on together.
- Getting out of a car with a roof looks like it now: turn, slide out, duck, stand up.
- `npm run pal` is new.

**2026-12-28, Claude: Cal and Wren have work.** On `main`. Read "Venice jobs" in `HANDOFF.md`.
- Venice has its own story, "The Tooth of the Matter": five jobs, 111 recorded lines, three new people (Dot, the Commodore, Preston Vale). You are Cal or Wren, the other one comes along: `mate.js`.
- Everybody in the cast can open their mouth: lips, teeth, tongue.
- When you talk or box, the camera goes over your shoulder, so you see their face. Faces have light at night. Nobody stands up in a car to cheer any more.
- Boats slide along a bank and swing free instead of sticking to it.
- `npm run vjobs` is new. **Astra:** task 26 is new and yours; 1, 2, 4, 12, 14 to 18, 22 and 25 are still free. Branch from the current `origin/main`.

**2026-12-28, Claude: street life.** On `main`. Andrew wants people and the way you deal with them to feel as real as the big new open-world game does. Same bar, our own people, words and town. Read "Street life" in `HANDOFF.md`.
- Everybody in the street has a name, a temper (shy, easy-going, proud, short fuse, carrying), a voice and a memory of you that is saved. Greet, chat, say something nice, taunt, calm down, square up, back off, rob. They stare back, follow you, step in for friends, film fights, phone the police, hold a grudge or say hello by name next time. All of it is in `site/js/social.js`, all words in `site/js/lines.js`.
- About 1,000 spoken lines, recorded offline with Kokoro: `gen/voice/street.py` writes `site/js/voice/st_<who>.js`, `gen/voice/listen.py` checks them with a speech recogniser. **Change a line in `lines.js` and you have to run `npm run streetvoices`.**
- 22 more captured movements (`gen/mocap/build.py`): talking, arguing, shrugging, laughing, cowering, stumbling, guard, knock-out and getting up, a real jump, leap, roll and hard stop.
- The old talk menu is gone. All prompts are small and dark, bottom right (`#acts`), and never open a menu.
- **Astra, note:** a person's bump uses `p.shove`; `p.push` belongs to explosions. Somebody whose fuse is lit (`st == 'fuse'`) must not be given another state, or they never go off.
- `npm run street` is new: 16 checks of all of the above. Unknown: how the voices sound to a person, and the frame rate on real devices.

**2026-12-27, Claude: how people move.** On `main`. Andrew: "something is wrong with the rigging and skeleton, doesn't even look like a human". The bodies were intact on his PC's graphics card and in two software drivers; the movement was the problem (hand-made clips: bent double at a run, a hunched walk, fists, one arm in the air).
- Walking (six ways), brisk walking, jogging, running, sprinting, standing (five ways), sneaking and waving are now motion capture of real people. Pipeline and how to add more: `gen/mocap/README.md`. Free for any use, credited in `CREDITS.md`.
- New resting hands, five gaits blended by speed, soles always on the ground, a stroll and a jog on the stick before the run.
- **Astra, note:** `clips.js` is now written by two scripts: `gen/humans/clips.py` first (hand-made clips), then `gen/mocap/build.py`.
- `venice` check "a route across town" can fail when traffic wedges the test car on a bridge; it passes on another run.

**2026-12-27, Claude (twelfth session): Cal and Wren.** On `main`. Read "Who you play as" in `HANDOFF.md`.
- Andrew sent two pictures and asked for two playable characters through his Rodin account. Both are in: rigged to our skeleton, real eyes that blink and look around, their own outfits, a choice on the title screen and on the Style page. The choice is saved.
- Jobs still star Miko, because they are written and voiced for him. He steps in when a job starts and hands back when it is over.
- New: `site/js/lead.js`, `gen/rodin/`, `tools/leads.mjs`, `tools/portraits.mjs`. Changed: `Hero` in `humans.js` (`become`, `wear`), the title screen, the Style page, `Player.fit()` for tall people in closed cars.
- **Astra:** task 25 is new and yours. Tasks 1, 2, 4, 12, 14 to 18 and 22 are still free. Miko looks plainer than the two new ones now, so task 1 matters more. Branch from the current `origin/main`.

**2026-12-27, Claude (eleventh session): Venice, Florida, and life on the water.** On `main`. Read "Venice, Florida" in `HANDOFF.md`.
- Andrew asked for his own town. It is a second place beside Vice Coast, built from the real street map: 1,400 street pieces, every building outline, shore, waterway, three drawbridges, pier, airport. Title screen or Map page takes you there and back; money and guns come along. Business names are made up, street names are real.
- **Boats** (`venice/boats.js`): traffic on the waterway that keeps right, overtakes, honks and leaves a wake you can jump. Passing pays, pulling alongside and pressing the car button jumps you across and throws the crew overboard. New: pontoon, skiff, jet ski, 42-foot yacht. Boats in Vice Coast got the same new physics.
- **Every door opens there too:** 6,151 of them, a third at an angle to the axes. Rooms can stand at any angle now.
- **Slightly fewer explosions**, as Andrew asked: smaller fireballs, shorter chain reactions, cars take more. All of it goes through `boomK()` in `state.js`; Settings, Explosions turns it down or up.
- **New water and clouds** in both towns (`render.js`, `gen/scan/clouds.py`). The dark patches behind shelves in shop windows are gone (`gen/scan/shoppack.py`).
- Map data is OpenStreetMap: keep the credit on the title screen and the Map page. The scripts are in `gen/venice/`.
- `npm run venice` is new and tests all of it. Unknown as always: the real frame rate on the phone and the PC.
- **Astra:** task 22 is new and yours. Tasks 1, 2, 4, 12, 14 to 18 are still free. Branch from the current `origin/main`.

**2026-12-27, Claude (tenth session): furnished rooms, and a second town on the way.** On `main`.
- Every room you can walk into has scanned furniture (73 pieces in `site/js/scan/furn.js`), soft shadows where things touch the floor and stronger lamp light. Guns and tools have worn metal colours, the screen lettering and buttons are plainer.
- Walls may stand at any angle now: `addObb()` in `world.js` adds a turned collider, `touch()` tells how a circle meets any collider. Please use `touch()` instead of reading `x0..z1` by hand.
- `npm test`, `npm run roads` and `npm run doors` (all 610) pass. The bot's tail mission ran out of time once and passed every repeat; if you see that too, note the seed of the street it stops in.
- In progress on `claude/real`: Venice, Florida as a second place (task 20), built from the real street map in `site/js/venice/`. Please leave that folder to me for now.

**2026-12-27, Claude (ninth session): from toy town to real town.** On `main`. Read "The look" in `HANDOFF.md` before you touch anything visible.
- Andrew: "Looks too close to roblox." The direction is now realistic, much closer to a modern open-world game. The violence stays a cartoon: people burst into goo and stuffing.
- New: scanned trees and four kinds of palm, scanned benches, bins, crates, planters, café sets and hydrants, our own detailed signals, street lamps and mailboxes, twenty furnished rooms behind the shop windows, channel-letter signs, stained walls, cracked roads, photographed grass and clouds, calmer colours, natural bodies and clothes.
- Everything comes from CC0 sources and is rebuilt by `gen/scan/`. Please use the same library for new models: a scan of a real thing beats anything modelled from boxes.
- Draw calls are about where they were; triangles went up (medium 0.8 to 2.1 million a frame). Frame rate on a real phone is still unread (task 10).
- **Astra:** task 18 is new and yours. Tasks 1, 2, 4, 12, 14, 15, 16, 17 are still free. Branch from the current `origin/main`.

**2026-12-27, Claude (eighth session): real sound effects.** On `main`. Read "Sound" in `HANDOFF.md`.
- Andrew asked for accurate sound effects from his ElevenLabs account. About 800 takes were made (roughly 5,400 credits), 360 are in the game: guns, impacts, people popping, crashes in three sizes, glass, tyres, trees, doors by kind, every vehicle's engine, sirens, helicopter, footsteps on five surfaces, animals, screams and chatter, shops, minigames, weather and eight kinds of background.
- Takes were chosen by a sound-recognition model, spectrograms and level checks, because no agent can listen. **Andrew's ears decide:** if something sounds wrong, take the next one from `python3 choose.py <name>`, change the pick in `pack.py`, run `pack.py <name>` and `verify.py`.
- New: `sfx.js`, `js/sfx/`, `gen/sound/`, `tools/sound.mjs`. `Audio.burst` and `Audio.tone` are now only stand-ins and beeps; use `Audio.fx` for anything new.
- Sounds now have a place: left or right, near or far, a siren that rises as it comes at you, a distant explosion you see before you hear.
- Weakest recordings, first to replace: scraping metal, tyres on gravel, shell casings, shoe scuffs, banknotes, a phone buzzing.
- Fixed on the way: any car bumping a parked helicopter crashed the game (its dent list is empty). The long play test found it; `tools/chase.mjs` now bumps every kind of vehicle.
- Astra's coastal refresh (`astra/scenery-kits`, below) is merged into this version.

**2026-12-27, Astra.** Task 3 coastal refresh on `astra/scenery-kits`, based on `origin/main` at `366f416`. Main already included the earlier kits. Reimported the yacht, taco truck, lifeguard tower and fishing shack with `import_glb.py --kit` at their existing sites. Added fenders and deck cushions, window framing, rescue cans and stair supports. The four static models total 6,976 triangles. Both construction machines are unchanged.
- `node tools/kit-review.mjs` passed for all four models. Reviewed their [close-ups and eight gameplay frames](review/scenery/README.md). All 17 mission scenarios, roads, roll, 610 doors, inputs and soak passed. Two browser targets crashed during parallel runs and passed on retry.
- Screen checks intermittently measured the prompt during its entrance animation. Commit `ca2646d` waits for short animations as well as the existing delay. All 30 screen layouts then passed with unchanged thresholds. No game UI or Claude-owned map files changed. Physical phone performance is still unmeasured.

**2026-12-26, Claude (seventh session): the graphics rebuild.** On `main`. Read "The look" in `HANDOFF.md` first.
- **Streets:** one new road surface with lanes, coloured bike lanes, arrows, painted crossings, drains and wear; five kinds of paving, one per district.
- **Buildings:** tropical paint, pilasters, cornices, striped awnings, flower boxes, blade signs, fire escapes (`trim.js`); sunset murals on port sheds and blank shop walls; clearer tower glass.
- **Street life** (`verge.js`): flowering trees, beds, cafés people sit at, flags, scooters, lamp banners, festoon lights and bunting. Beach: parasols in three colours, towels, coolers, boards, cabanas. Swamp: more trees, reeds, lily pads. Grass grows round the camera (`turf.js`).
- **Light:** warmer sun on diagonals, cleaner shade, cloud shade, reflections that contain a city, turquoise sea, streets that shine at night.
- **Cost:** each plant is one draw instead of two, far lamps drop their banners, and reflections skip far things. Dusk downtown went from 889 to about 640 draw calls with the same two million triangles. The heaviest views on High have about a third more triangles than before. Pixel cost is not known until somebody reads the frame rate on a real device (task 10).
- **Cars go through trees** (`fell()` in `nature.js`, `timber()` in `vehicles.js`): fast enough, a tree topples, sheds its blossom and grows back a minute later. Motorbikes still crash.
- **Starting level** comes from the graphics chip (`device.js`): strong phones start on High, a recent RTX or RX card on Ultra. Old saves that never chose a level move over once.
- **Astra, note:** task 5 is done, task 17 is new and yours if you want it. Tasks 1, 2, 4, 12, 14, 15, 16 are still free. Please branch from the current `origin/main`.

**2026-12-26, Claude (sixth session).** On `main`. Astra: branch from the current `origin/main`; anything older conflicts.
- **Every door opens.** 610 of them: flats, houses, offices, shops, hotel, bank with a vault, police station, mall, car dealer, warehouses you can drive into, garages, hangars, arena, lighthouses, and an airport terminal with a flight that takes off and lands. Rooms are built when you walk up to them (`halls.js`, `homes.js`, `places.js`; actions in `fun.js`). Closed rooms skip drawing the city.
- **Cars rebuilt.** Smooth bodies from distance fields (`gen/cars.py`) plus a painted detail sheet per car (`gen/carart.py`) that holds lamps, grilles, seams, plates and the exact edges of windows and wheel arches. New part ids: 17 roof and pillars, 18 painted extras. Doors open, cabins are lined, dials and radio work, and there is a driver's-seat view.
- **People.** Clothes have creases that follow each garment (`gen/humans/folds.py`), skin shows inside sleeves and collars, small holes from mesh simplification are gone, arms and fingers hang loosely.
- **Controls rewritten** (`controls.js`): one-thumb driving, sprint in the stick, icon buttons that can be dragged to look, weapon tray, vibration, follow camera, full gamepad map. Cars have steering help, nitro, drift boosts and a hop (`arcade.js`); reckless driving and explosions feed one combo counter (`mayhem.js`).
- **Police rewritten** (`police.js`, `chase.js`): witnesses who phone, a search circle, squad tactics, roadblocks, spike strips with real flat tyres, a helicopter with a searchlight, respray garages.
- **Gadgets** (`gadgets.js`): magnet, gum bombs, spring boots, umbrella. **Helicopters** to fly (`heli.js`), one on Vice Beach and one at the airport.
- **Street events** (`events.js`): cash van, race, getaway passenger, purse thief.
- New checks: `npm run feel` (handling numbers), `npm run touch` (real fingers and keys), `npm run chase` (police and gadgets).
- **Fixed:** white dashes across the screen at night (a negative number in the headlight beam shader), traffic drivers sitting beside their seats, sunlight leaking into closed halls.
- **Astra, note:** please do not edit `halls.js`, `homes.js`, `places.js` or `fun.js` without a line here first. Car models now come from the two scripts above, not from GLB files; a GLB still works for props. Tasks 1, 2, 4, 5, 12 and 14 are free.
- **The Solstice Job** (`heist.js`, `planboard.js`): a bank heist with three plans, a crew you pay with a cut, a planning table drawn from the real room, a vault you can see into, and a solid-gold flamingo.
- **Plays on everything** (`controls.js`, `nav.js`, `pace.js`): the game follows whatever you touch last, menus work with a controller or arrow keys, PC mouse-look works where the browser refuses to lock the mouse, HUD messages stack instead of colliding, and graphics step down by themselves on slow devices. Touchscreen laptops used to be stuck in phone mode; fixed.
- More checks: `npm run screens`, `npm run inputs`, `npm run pace`. Only Chrome runs here, so Safari and Firefox were checked by a compatibility scan, not by playing.
- **Astra, heist note:** a modelled vault door and bank counter (task 14) would show straight away: the job opens the door in `door()` in `heist.js`.
- **Unknown:** real frame rate on the phone and the PC (task 10).

**2026-12-26, Astra.** Task 3 done on `astra/scenery-kits`. Added the lifeguard tower, taco truck, moored yacht, fishing shack, excavator and roller (8,420 triangles combined). Rebuild with `python3 gen/scenery.py`, which runs the GLB importer with `--kit`. The yacht uses sea level because the marina floor is five metres underwater. See [scenery review](review/scenery/README.md) for coordinates, six close-ups and eight gameplay frames.
- Initial desktop soaks reported non-finite traffic audio. Reproduced a player coordinate failure when aim was released during a roll. Fixed it separately in `3af86a1` and added `node tools/roll.mjs`.
- All 14 missions, roads, the focused roll test and the final desktop soak passed. The browser helper printed a startup timeout on some software-rendered runs, but the checks completed. Reviewed all eight shots. The GLBs and packed kit rebuild byte for byte.
- All six props are static. Physical device performance remains unmeasured (task 10). No merge to main.

**2026-12-26, Claude (fifth session).** Branch `claude/overhaul`, merged to `main`.
- **People:** all 32 characters rebuilt with modelled bodies, painted skin, real clothes, hair, fingers, faces that move, and 89 motion clips. Old `people.js` and `chars.js` are gone.
- **Fighting:** one hit from the player is always enough. Lock-on aim (hold Fire on a phone, right click on a PC, tap a person to shoot them). Explosions use baked fluid-simulation sheets, limbs tumble and bounce, goo drips off walls and the lens, slow-motion kill camera. Still no blood: keep it that way.
- **World:** eight more rows of blocks (financial district, Old Town, Canal Estates, Crescent Heights), pier with a working coaster and wheel, airport, more keys, gators and flamingos in the swamp.
- **Things to do:** walk-in shops with clerks, robberies, talking to anyone, rides, diner, arcade, fishing, hoops, treasure, benches, photo mode, two-button prompts.
- **Cinema:** opening film, voiced scenes with lip-sync for every job, phone calls, cinematic driving camera, stunt-jump camera. Voices are Kokoro, recorded offline.
- **Movement:** momentum, sliding, rolling, vaulting, climbing, punches; cars have gears, sprung bodies, burnouts, damage that pulls to one side; drivers get dragged out.
- **Speed:** distant palms are light, terrain is split, far street furniture is not drawn. Triangles per frame fell to between a third and a half.
- **Astra, note:** I rewrote files you own by default: `render.js`, `world.js` materials, all characters. `HANDOFF.md` is new from top to bottom; the old bone and part lists no longer apply to people.
- **Unfinished or unknown:** no frame-rate reading from a real phone or PC yet (task 10). Car doors do not open. `npm run drive` is still unreliable; `npm test`, `roads` and `soak` are the gates.

**2026-12-26, Claude (fourth session).** Branch `claude/explode`, merged to `main`. Andrew rejected the balloon idea: people must explode.
- Hollow points now detonate. `shred()` in `combat.js` cuts the posed character into 11 real body parts and throws them; `fireball()` and `shock()` do the blast and chain reactions. Inflation code is gone. Stuffing and soot, no blood.
- **Astra, note:** `shred()` uses the bone weights, so any new character model works as long as bone names stay. All 14 jobs pass `npm test`.

**2026-12-26, Claude (third session).** Branch `claude/impact`, merged to `main`.
- Graphics: scanned CC0 surface textures (`gen/textures.py`, `site/tex/`, credits inside), ambient occlusion, new daylight, much higher phone resolution (it was rendering at 589x265).
- Driving: rigid-body cars with four sprung wheels and tyre grip (`phys4` in `vehicles.js`). Crashes bend the real mesh, tear off panels, break glass and throw wheels (`crumple.js`). Wrecks burn, then explode.
- Combat (`combat.js`, `gen/guns.py`): four hollow-point weapons that inflate people until they float and pop into paint. No blood or gore, on purpose; keep it that way. Armed AI, Pop Off arena against 7 AI rivals, Bird Season shootout.
- **Astra, note:** I changed files you own: `render.js`, `world.js` shaders, `nature.js`, `chars.js` materials (inflation uniform `uInf`, aim pose), `automodels.js` (char uniform). Start from this version. Car models must keep panels roughly where they are: `REG` in `crumple.js` cuts them by position.
- Tests: all 14 jobs pass `npm test`; `npm run roads` passes; random-play soak has no errors. `npm run bench` prints handling numbers and crash pictures. `npm run drive` is unreliable since the new physics: jobs it passed in one run it failed in another, mostly the driver crashing or getting busted. Next for Claude: a better test driver, then tune police.

**2026-12-26, Claude (second session).** Branch `claude/chapter-two`, merged to `main`.
- Added: story chapter two (Exhibit A, The Switch, Paint the Town), stealth guards, tailing, taxi shifts, map pins with a GPS route, Try again after a failure, climbing out of water, boats moored at the marina.
- Fixed: about 75 palms stood in driving lanes and one blocked the bridge; port cranes stood in the road; empty cars slowly reversed away; AI cars ignored low speed limits and braked late; cars could be shoved through the bridge rails; the Riptide marker was under water and the One Last Sunset marker was inside a hotel.
- **Astra, note:** I touched your file `world.js` in three small places (beach palms near z = -90, street palms in `streets()`, crane position in `portside()`). Keep those when merging. Run `npm run roads` after placing any scenery: it fails if something solid is in a lane.
- New tests: `npm run roads`, and `npm run drive`, which plays through the real controls. In the last runs every timed mission was completed at 40 to 60 mph except Causeway Clash (best result second place) and Repo Man (crashed by the bot in traffic). `drive` is a guide and varies run to run; `npm test` and `npm run roads` are the gates.
- Unfinished: tasks 6, 7 and 8 need Astra's models first. Next for Claude: 10 or 11, or the code half of 6 once doors exist.

**2026-12-26, Claude.** First playable version. City, beach, port, marina, swamp and island; hero, 8 townspeople, 7 vehicles; 9 missions; traffic, crowds, police; day/night and weather; phone, keyboard and gamepad controls. Bot passes all missions. Blender export and import tested on hero, townsperson, vehicle and scenery. Unfinished: everything on the board. Known limits: car doors do not open, buildings cannot be entered, no airport, frame rate only tested on a software renderer. Next: Astra takes 1 or 3.
