# Test of the first 100 rebuilt guns and legs, 2026-12-24

Local copy only (`alpha-test43.rbxl`, 779 models). Nothing was uploaded, and the copy was not published.

| Step | Models | Meshes | Descendants |
|---|---|---|---|
| Before the swap | 779 | 5529 | 19100 |
| After the swap | 783 | 5592 | 19230 |
| After done.luau | 783 | 5592 | 19230 |

- 104 of 104 models built. 400 grid lines, none failed, none without a model.
- Play: all 58 guns fired from all three sides with their own model. All 42 legs walked 336 studs or more in the first round. Largest foot gap 3.4 studs (JunkQuadLeg2, limit 4). No PLAY STOP or PLAY WRONG, and no red error that names our scripts.
- None of the 927 new mesh IDs is among the 16 assets that failed to load.

## What looked off
- Guns on a roof float above the block, scatterguns most: SiegeScattergun2 2.7 studs, RiotScattergun2 2.56, SalvageScattergun2 2.26, JunkScattergun3 2.13. Visible up close (play-2-close, play-8-dock-QuadLeg). The old SiegeScattergun2 measured about 3.3.
- In play-6-close-JunkQuadLeg2, the two-legged mech in the background seems to have a gap between body and legs. Up close it is joined (play-6-close-JunkLeg2-*). Cause not confirmed; the dark hip piece probably isn't drawn at that distance.
- Lowest points in the docks are 2.3 to 2.4 studs above the slab, about 2.1 above the dock floor, for the three mechs measured in detail; the fourth (JunkLeg) printed 2.3. The similar height points to placement rather than the models. Not confirmed.

## LOOK lines
- 8 in the play test, all on page 8: JunkScattergun ×3, JunkQuadLeg, JunkMortar ×3, JunkSpiderLeg with `model=NONE`. The pictures show all of these models. When I looked, the client held only the mech near the camera, so the line was probably printed before they loaded.
- check-models: the two known sizes, one ForbiddenRailgun effect without its "bone Rubble" piece, and 36 effects that wait for a full model. None of these is in this batch.

## About the test scripts
- grid.luau uses a 10 stud cube, JunkFrame is 20. Printed gaps are 5 too big; the numbers above are corrected.
- `tilt` is 0 to 3, JOB.md expects about 15. MechDrive only lays mechs on wheels or tracks along a slope, so 15 looks like a wrong expectation for legs.
- `muzzle` was printed only for scatterguns (-0.4 to 0.0). Not measured for railguns, launchers and mortars.
- The wide camera shows no mechs (play-far-camera-no-mechs), although they are in view. Studio ran at quality level 1; that is the likely cause. I took closer pictures of each row instead. Page 1 has only part of its front row.

## My changes to the copy
- Removed 14 Alpha scripts. 5 game scripts differ from dev: PlayerData, Builder, BuilderStage, Pilot, BuildEdit.
- All test scripts are out again.

## Side effect in other windows
- My WeakSwap plugin also loaded in other Studio windows. In the shared place it ran its upload-only step: 0 uploads, and that step changes nothing in the place.
- In the flying-parts test it took over the shared trigger and built these 104 models instead of the rotors and wings. That window was restarted at 15:10 UTC and builds the right parts now.

## Not tested
Terrain, real fights, frame rate, phones, flicker, the builder.
