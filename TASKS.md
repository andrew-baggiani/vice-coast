# Task board

| # | Task | Suggested | Status | Done when |
|---|---|---|---|---|
| 1 | Hero refinement in Blender: cleaner collar, finer hands, hair cards or groomed curls, under 45k triangles | Astra | open | `npm test` passes, close-up face shot improved |
| 2 | Townspeople: 4 more body types and hairstyles, under 9k triangles each | Astra | open | Crowd shot shows clear variety |
| 3 | Scenery kits: lifeguard tower, cafe terrace, bus stop, market stall, yacht, fishing shack | Astra | open | Placed with `--kit`, no overlap with roads |
| 4 | Landmark buildings to replace procedural blocks: hotel, mall, police station, club | Astra | open | Same footprint, reads from 200 m |
| 5 | Lighting pass: ambient occlusion on High and Ultra, softer dusk, cloud shadows | Astra | open | No frame-rate loss on Medium |
| 6 | Vehicle doors that open, with matching get-in animation | Astra models, Claude code | open | Works for all closed cars |
| 7 | Walk-in interiors: Stitch Lab, Gulp & Go | Astra models, Claude code | open | Camera behaves indoors |
| 8 | Airport district | Astra models, Claude code | open | Reachable by road |
| 9 | Second story chapter with Coral, three missions | Claude | open | Bot passes them |
| 10 | Recorded voices for story lines | Claude | open | Subtitles stay in sync |
| 11 | Frame-rate tuning from real devices (Galaxy S25 Ultra, RTX 5060) | Claude | needs Andrew's readings | Steady 60 on both |

# Log (newest first)

**2026-12-26, Claude.** First playable version. City, beach, port, marina, swamp and island; hero, 8 townspeople, 7 vehicles; 9 missions; traffic, crowds, police; day/night and weather; phone, keyboard and gamepad controls. Bot passes all missions. Blender export and import tested on hero, townsperson, vehicle and scenery. Unfinished: everything on the board. Known limits: car doors do not open, buildings cannot be entered, no airport, frame rate only tested on a software renderer. Next: Astra takes 1 or 3.
