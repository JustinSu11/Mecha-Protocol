# Test of the 369 new models and 8 pilot outfits in a local copy

Package c25dde98, copy `weak-swap-test-4.rbxl`, 2026-12-25. Nothing was saved or published online.

## Counts
| | models | meshes | descendants |
|---|---|---|---|
| before | 819 | 6,116 | 18,622 |
| after | 954 | 7,705 | 22,834 |

234 old models moved away, 369 new ones built, 0 failed. The swap took 6 min 41 s, up to `WEAK ok: 369 of 369 models`.
Pilots: 8 of 8 looks, 14 worn meshes each, also in the saved file.

## Looks wrong
- **Dock, page 15: all four test mechs stand above the floor.** Lowest point over the hangar slab: Leg 3.2, QuadLeg 2.3, SpiderLeg 2.5, ArchSpiderLeg 2.3 studs. The visible deck is about 0.3 higher than the slab, so about 2 to 3 studs stay open. The test anchors these mechs, so I can't say if a player's own mech in a dock does the same. No leg is inside a post.
- **Far away, small pieces of the arch legs float** (see `sole-page1-400-studs-with-fix.jpg`): the pistons go with the fine pieces, and their rings stay. Only visible zoomed in.

Nothing else looked wrong on the 18 grid pages, on the pilots or on pages 1 to 14.

## Spider legs that seemed to hover
The models are right. From 250 studs on, the game takes off the fine pieces, and the claw is one of them. Close up, CataclysmArchSpiderLeg stands 0.03 studs above the ground, the same as ColossusArchSpiderLeg.
With commit 4a06fad8 in the copy, all arch spider legs of pages 1 and 4 measure 0.2 (CataclysmArchSpiderLeg 4.8 before), with no LOOK. Both scripts in the copy were exactly the version before the fix.

## LOOK lines
- CataclysmArchSpiderLeg 4.5 to 4.8 and CataclysmArchSpiderLeg2 4.7: the missing claw, gone with the fix.
- ExtinctionDrone, ExtinctionFist, GodFist, SalvageRepairBeam without shots: expected, nothing is near them. The close-ups look right.
- check-models: 36 cloaks, rotors and wings have no model in this copy, and 18 effects wait for them. They aren't part of this package.
- check-models: ForbiddenRailgun misses the bone `Rubble`. That model isn't part of this package either (only 2 and 3 are).
- check-models: the sizes of ForbiddenRailgun and ForbiddenMachineGun, known.

## Errors that name our scripts
One, from the test itself: `PLAY WRONG` for SalvageSeeker and then `WeakPlay:295`. Its test mech stood on hover pads, which this copy no longer has. With JunkLegs instead (changed only in the WeakPlay copy) it was built and fired 78 shots. The other red lines come from my own commands.

## Done differently
- The "before" pictures of the pilots show four pilots each.
- Pictures of whole rows, the seeker, the feet and the far views use my own cameras.
- Waiting bot pilots stand still, because they copy their mech and it is parked. I set running, hits and punches by hand on my client. Arms, legs and head moved, and the outfits stayed on them.

## Not tested
- Bot pilots during a real match.
- The claw fix on the other pages.
- The old arch legs, for comparison.
- Phones and frame rate.

The saved copy contains the claw fix. The test scripts are out of it.
