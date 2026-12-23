# Studio job 6: what a phone gets, 2026-12-22

**Does a phone show any detailed model? No.** 0 `Cover` welds and 0 `FullSkin` models in the whole Workspace, with 32 mechs on screen.

This is Studio on a PC that emulates an iPhone 13 (landscape, view 749 x 388), not a real phone. Local copy, the same 32-mech scene as job 3, a fresh playtest for each run.

| | P-A phone, today | P-B phone, remade | C-A PC, today | C-B PC, remade |
| --- | --- | --- | --- | --- |
| PreferredInput | Touch | Touch | KeyboardAndMouse | KeyboardAndMouse |
| TouchEnabled | true | true | not read | not read |
| Detailed parts (`Cover` / `FullSkin`) | 0 / 0 | 0 / 0 | 0 / 0 | 8 / 0 |
| Triangles, graphics level 21 | 1.25 M | 2.95 M | not read | not read |
| Draw calls | 1100 | 1353 | not read | not read |
| GraphicsMeshParts, 32 mechs | 2.8 MB | 3.3 MB | 2.9 MB | 5.9 MB |
| GraphicsMeshParts, only my own mech | 2.8 MB | 2.8 MB | not read | not read |
| GraphicsTexture, 32 mechs | 17.7 MB | 17.7 MB | 18.2 MB | 18.2 MB |
| Instances, 32 mechs | 338.3 MB | 338.9 MB | 338.8 MB | 338.7 MB |
| Total, 32 mechs | 7542 MB | 7578 MB | 7607 MB | 7676 MB |

Remade parts on the phone at other graphics levels:

| Level | Triangles | Draw calls |
| --- | --- | --- |
| 1 (lowest) | 1.20 M | 585 |
| 10 | 2.46 M | 1155 |
| 21 (highest) | 2.95 M | 1345 |

Today's parts weren't measured at level 1 or 10.

- `RenderFidelity`: Automatic on the five plain and five `Full` meshes, and on all 896 meshes of the 138 models.
- The "only my own mech" row isn't fully empty: the test scene always puts one mech of mine in the arena.
- Total is the memory of Studio itself, not what the game would take on a phone. The emulator doesn't change it.
- Frame rates aren't comparable: other Studio windows kept the processor about 90% busy (21 FPS with today's parts, 24 with the remade ones).
- The scene runs dev 092c56f9 plus the walk fix, as in job 3.
- The graphics level was 21 (Manual) before and is again; no device is picked, as before.
