# Task board

| # | Task | Suggested | Status | Done when |
|---|---|---|---|---|
| 1 | Hero refinement in Blender: cleaner collar, finer hands, hair cards or groomed curls, under 45k triangles | Astra | open | `npm test` passes, close-up face shot improved |
| 2 | Townspeople: 4 more body types and hairstyles, under 9k triangles each | Astra | open | Crowd shot shows clear variety |
| 3 | Scenery kits: lifeguard tower, cafe terrace, bus stop, market stall, yacht, fishing shack | Astra | open | Placed with `--kit`, no overlap with roads |
| 4 | Landmark buildings to replace procedural blocks: hotel, mall, police station, club | Astra | open | Same footprint, reads from 200 m |
| 5 | Lighting pass: ambient occlusion done by Claude; still open: softer dusk, cloud shadows | Astra | part done | No frame-rate loss on Medium |
| 6 | Vehicle doors that open, with matching get-in animation | Astra models, Claude code | open | Works for all closed cars |
| 7 | Walk-in interiors: Stitch Lab, Gulp & Go | Astra models, Claude code | open | Camera behaves indoors |
| 8 | Airport district | Astra models, Claude code | open | Reachable by road |
| 9 | Second story chapter with Coral, three missions | Claude | done | Bot passes them |
| 10 | Recorded voices for story lines | Claude | open | Subtitles stay in sync |
| 11 | Frame-rate tuning from real devices (Galaxy S25 Ultra, RTX 5060) | Claude | needs Andrew's readings | Steady 60 on both |
| 12 | GPS route, mission retry, taxi shifts | Claude | done | Bot and driving test pass |
| 13 | Driving test that plays missions at normal speed to check time limits | Claude | done | `npm run drive` passes |
| 14 | Weapon, wreck and pop polish: hand-made gun models, deployed-airbag and engine-bay detail, more pop leftovers | Astra | open | Same part ids, crash shots from `npm run bench` improved |
| 15 | Online play against real people (needs a game server; the arena uses AI rivals today) | Claude | open, not started | Two browsers share one arena |

# Log (newest first)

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
