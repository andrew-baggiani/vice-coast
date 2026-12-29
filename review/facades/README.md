# Last Resort wall fixtures

The six GLBs contain the geometry and base colours. The baking script adds a shared texture with ambient occlusion, grain, stains, oxidised copper, grille slots and fabric seams. It reuses ambientCG layers 3, 5 and 10 from the [existing texture credits](../../site/tex/CREDITS.txt). The storefront, window reflections and lights are exclusive to the test scene.

## Rebuild and review

The bake and viewer were recovered after a workspace outage and still need a verification run. Use the repository's Python dependencies plus NumPy, SciPy, scikit-image, fast-simplification, pygltflib, Pillow, xatlas and embreex.

1. Run `node gen/facades.mjs` to rebuild the six GLBs if their geometry changes.
2. Run `python3 gen/facade_bake.py` to import them with `--kit NAME --unplaced` and write `site/js/facades.js` and `site/tex/facades.webp`.
3. Run `node tools/facades.mjs` to check geometry and save the street view plus six close-ups here. Run `npm run dev` and visit [the viewer](http://localhost:5173/t/facades.html) to drag around each fixture.
4. Check and commit the generated runtime files and JPEGs before integrating.

## Placement

Measurements are metres. The origin is centred horizontally at the lowest point's height against the wall. Rotate around Y so local +Z points into the street. Claude handles live placement and any gameplay or collisions.

| Fixture | Width × height × projection | Triangles | Alignment |
| --- | --- | ---: | --- |
| Balcony | 3.38 × 1.837 × 1.18 | 596 | Subtract 0.733 from the upstairs threshold height. Allow space below for the corbels. |
| Condenser | 0.985 × 0.985 × 0.485 | 578 | Support brackets are included. Keep clear of door swings. |
| Downpipe | 0.255 × 3.164 × 0.475 | 592 | Leave a gap above the pavement. Top sleeve centres 0.376 out from the wall under a gutter. |
| Ladder | 0.688 × 3 × 0.261 | 552 | Stack every 3 metres for continuous 0.30 rung spacing. |
| Awning | 3.15 × 0.811 × 1.112 | 540 | Set clearance at the scalloped hem. Supports sit near ±1.475 horizontally. |
| Portal | 1.97 × 3.02 × 0.287 | 576 | Align to the sill. Keep the door inside a 1.22 × 2.438 opening. |

After the bake, import `facadeGeo(name)` and `facadeMat()` from `./facades.js`. Instance each type per visible block. Both geometry and material are cached. Leave shared resources intact when unloading individual buildings.
