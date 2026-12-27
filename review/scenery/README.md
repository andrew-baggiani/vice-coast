# Scenery review

Run `python3 gen/scenery.py` with NumPy, pygltflib, fast-simplification and scikit-image available. The generator writes each GLB, then calls the existing importer with `--kit` and `--at`. It preserves other entries in `kit.js`. The game loads the packed meshes directly. The six GLBs are editable sources for artists and are not downloaded at runtime.

| Model | Map position (x, z) | Triangles |
| --- | --- | ---: |
| Lifeguard tower | 358, 73 | 1,296 |
| Food truck | 349, 74 | 1,944 |
| Moored yacht | 369, 329 | 2,456 |
| Fishing shack | -504, 56 | 1,280 |
| Excavator | -14, -479 | 1,556 |
| Road roller | 10, -479 | 820 |

Each kit has one placement. All six are static scenery. The yacht is anchored at sea level. The other five use ground height. Collision volumes in `Nature.kit()` follow the same transform as the mesh. Keep those volumes in sync when editing a hull, deck, staircase or machine footprint.

The named close-ups show the installed models. Frames v0 through v7 are the standard gameplay checks. All were rendered with headless Chromium and SwiftShader.


## Coastal placement check

Run `node tools/kit-review.mjs` from the project root to check the four coastal kits and capture one PNG per placement. Set `CHROME` to the browser executable if needed. The check reads the map coordinates from `kit.js`, verifies the rendered instance height and collider, then points the camera at the model. The four coastal placements total 6,976 triangles before additional render passes.
