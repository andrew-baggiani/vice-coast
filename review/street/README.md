# Vice Coast · Street and beach kits

All six models use one shared material. These are renders of the packed game meshes in studio lighting. Placement in the city belongs to Claude.

| Surfboard rack | Cabana | Cooler |
|---|---|---|
| ![Three shaped boards on teak rails](Boards.jpg) | ![Striped canvas and a shaded daybed](Cabana.jpg) | ![Cooler with a bail handle and two latches](Cooler.jpg) |
| **Sail flag** | **Parasol** | **Scooter** |
| ![Surf club sail](Flag.jpg) | ![Scalloped parasol](Parasol.jpg) | ![Kick scooter](Scooter.jpg) |

## Placement

Import `furnitureGeo` and `furnitureMat` from `site/js/streetFurniture.js`. Use the cached `furnitureGeo(key)` as the source geometry for each instanced batch and `furnitureMat(lite)` for all six. Clone the geometry before changing it. Place the origin on the ground, with +Y up. The flag origin is the pole. The cabana opens toward +Z and the scooter travels toward +Z.

| Kit key | Street key | Width × height × depth in metres | Triangles |
|---|---|---|---:|
| boards | boards | 2.00 × 2.29 × 0.74 | 396 |
| cabana | cabana | 2.40 × 2.94 × 2.40 | 396 |
| cooler | cooler | 0.60 × 0.56 × 0.39 including handle | 376 |
| flag | flag | 0.97 × 3.60 × 0.46 | 388 |
| parasol | optional alternate for umbrella | 2.64 × 2.60 × 2.64 | 396 |
| scooter | scoot | 0.49 × 1.15 × 1.12 | 396 |

## Inspect and rebuild

Run `npm run dev` and open [/t/furniture.html](http://localhost:5173/t/furniture.html). Choose a kit and drag to turn it. Add `?lite` for the smaller texture. Run `node tools/furniture.mjs` to check the six meshes and regenerate these pictures.

Run `python3 gen/street_furniture.py` to rebuild the editable GLBs, packed models and both texture sizes. Alongside the existing GLB tools install `xatlas`, `embreex`, `fonttools[woff]`, Pillow and SciPy. Each GLB carries the surface colours. The generator runs `gen/import_glb.py --kit NAME --unplaced` to collect each geometry without writing a map location. It then unwraps the meshes and bakes the graphics, grain, stains and occlusion into the shared WebP. Keep the generated UVs in `streetKits.js` and the two WebPs together. The bake reuses the project's credited ambientCG photos (layers 3, 5 and 10) and SignA lettering.
