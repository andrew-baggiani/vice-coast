# Formats and pipelines

## Run it
`npm install`, then `npm run dev` and open http://localhost:5173. Chrome is needed for `npm test`. Python 3 with `pip install numpy scikit-image fast-simplification pygltflib` is needed for models.

## Two ways to make a model
**A. Sculpt in code.** `gen/people.py` and `gen/cars.py` define shapes as signed distance fields and write `site/js/people.js` and `autos.js`.
**B. Blender.** `python3 gen/export_glb.py` writes every current model to `blender/*.glb`. Edit, export as GLB (+Y up), then:

| Goal | Command (from `gen/`) |
|---|---|
| Replace the hero | `python3 import_glb.py ../blender/hero.glb --hero` |
| Replace a townsperson | `python3 import_glb.py ../blender/npc_3.glb --npc 3` |
| Replace a vehicle | `python3 import_glb.py ../blender/car_marlin.glb --car marlin` |
| Add scenery | `python3 import_glb.py tower.glb --kit lifeguard --at 360,50 --at 360,130,1.57` |

Once a model has been replaced through Blender, do not run `npm run sculpt`: it would overwrite it.

## Conventions
- Metres. In the GLB: +Y up, characters and vehicles face +Z, origin on the ground at the centre.
- Character meshes are named `body` and `head`. Keep bone names and the rest pose: animation is procedural and depends on them. The head mesh excludes the hero's eyes, lids, brows and mouth, which `chars.js` adds.
- Vehicles: mesh `body` plus a light mesh `lod` for traffic. Wheels are separate; leave the arches empty.

**Bones:** hips, spine, chest, neck, head, uarmL/R, farmL/R, handL/R, thighL/R, shinL/R, footL/R, hemF, hemB (the last two swing the open shirt).

**Part ids** (material name `pNN_label`; the game recolours by id)
- People: 0 skin, 1 tee, 2 overshirt, 3 pants, 4 shoe, 5 sole, 6 hair, 7 metal, 8 eye white, 9 pupil, 10 lip, 11 mouth, 12 teeth, 13 trim/hat, 14 iris, 15 lens
- Vehicles: 0 paint, 1 glass, 2 black trim, 3 chrome, 4 headlamp, 5 tail lamp, 6 interior, 7 seat, 8 grille, 9 stripe, 10 plate, 11 indicator, 12 rubber, 13 rim, 14 disc, 15 reverse lamp, 16 wood

**Scenery material ids** (material name `mNN_label`, base colour from the material): 0 paint/stucco, 1 paving, 2 grass, 3 metal, 4 wood planks, 5 roof tile, 6 neon (glows at night), 7 warm lamp (glows at night), 9 asphalt, 10 dark glass, 11 water, 12 corrugated metal, 13 kerb.

## Triangle budgets
Hero 45k (now 86k, a good first optimisation), townsperson 9k (now about 13k), vehicle 32k with an 9k `lod`, one scenery kit 20k across all copies on screen.

## World map (metres)
City blocks: x -315..315, z -360..360, one road every 90. Beach x 335..392. Causeway along z = -90 from x 322 to 646. Island centre (700, -90). Swamp x -640..-326. Sea level y = -1. `RX(i)` and `RZ(j)` in `world.js` give road lines.

## Adding a mission
Append an object to `MISSIONS` in `missions.js`: `{ id, name, who, kind, at:[x,z], pay, blurb, async run(M){...} }`. `M` offers `goto, say, talk, cine, race, tail, guard, ride, car, ped, mark, clock, wait, fail`. Set `need: 'otherId'` to lock it behind another mission. Then add its id to `tools/bot.mjs` and `tools/drive.mjs`, and run `npm run roads` to check the marker is reachable.

## Combat, crashes and textures
- Damage people with `target.bullet(amount, dx, dy, dz, by, weapon)`; 1.0 means they explode. `target.blowUp(by, delay)` does it directly. `new Foe(x, z, { team, gun, skill })` makes an armed AI.
- Weapon parts: 0 body colour, 1 grip, 2 chrome, 3 glow tank, 4 trim, 5 muzzle. Barrel along +Z, origin at the grip.
- `blast(x, y, z, radius, power, by)` hits cars, props and people. `car.explode(by)`, `car.repair()`.
- Surface layers: 0 asphalt, 1 concrete, 2 paving, 3 plaster, 4 brick, 5 planks, 6 grass, 7 sand, 8 roof tile, 9 dirt. Files `tex/tN` (colour) and `tex/nN` (normal), 512 and 1024.
