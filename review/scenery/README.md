# Scenery review

Run `python3 gen/scenery.py` with NumPy, pygltflib, fast-simplification and scikit-image available. The generator writes each GLB, then calls the existing importer with `--kit` and `--at`. It preserves other entries in `kit.js`. The game loads the packed meshes directly. The six GLBs are editable sources for artists and are not downloaded at runtime.

| Model | Map position (x, z) | Triangles |
| --- | --- | ---: |
| Lifeguard tower | 358, 73 | 1,412 |
| Food truck | 349, 74 | 2,932 |
| Moored yacht | 369, 329 | 2,844 |
| Fishing shack | -504, 56 | 1,420 |
| Excavator | -14, -479 | 2,244 |
| Road roller | 10, -479 | 1,340 |

Each kit has one placement in Vice Coast. Venice supplies its own placement list. All six are static scenery. The yacht is anchored at sea level. The other five use ground height. Collision volumes in `Nature.kit()` follow the same transform as the mesh. Keep those volumes in sync when editing a hull, deck, staircase or machine footprint.

## Coastal materials · task 18

The six named pictures show the installed models under the same clear afternoon light. Run `node tools/kit-review.mjs` to reproduce the PNG captures and check placements, collision, surface attributes and shader errors. Set `CHROME` to a local Chromium executable if needed. The v0–v7 pictures in this folder show the standard gameplay checks from the same branch.

| Beach | Marina and backwater | Construction |
|---|---|---|
| ![Rescue tower](lifeguard.jpg) | ![Marisol](yacht.jpg) | ![Excavator](excavator.jpg) |
| ![Costa Tacos](foodtruck.jpg) | ![Bait shop](fishshack.jpg) | ![Roller](roller.jpg) |

The GLBs hold geometry and base colours. The game applies the finish in `site/js/coastal.js`. The shared material uses existing ambientCG paint, wood, normal and stain layers (3, 5, 10) credited in `site/tex/CREDITS.txt`. It uses a single canvas for lettering, 1024 × 512 or 512 × 256 in lite mode. The lettering coordinates are calculated in model space. If you move a receiving panel, update its plane and offsets in `stamp()` and check the close-ups. Rubber uses a private shader value derived from the tyre colour. The global surface table is unchanged.
