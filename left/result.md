# Weapons on the left side of a mech: UNFINISHED

Test of `origin/fix/upright-specials` (e51b30ed) in a local copy, 2026-12-22, 10:44 to 10:58 PM. Stopped on request during step 7, because the finding about the mount changed the approach. Steps 1 to 5 are done, step 6 mostly, step 7 not.

## Wrong or worth a decision (seen)

1. All 18 weapons of tiers 1 to 6 show their mounting hub (the thick black disc) on the outside on the left of the cube, connected to nothing. They stand upright and touch the cube, but only with what sticks out on their other side: Military and Siege missiles with a tail fin, Riot with the fin and the striped frame at the nose, Street with a thin pipe and pump at the back. On the roof the hub points sideways, to the left of the mech. It also shows in play, from behind the mech (JunkMissile, SiegeMissile). Pictures: `close-missiles-left-side.jpg`, `close-low-left-side-from-above.jpg`, `close-low-left-side-from-front.jpg`.
2. Nothing hangs free or visibly sinks into the cube on the left.
3. The six mirrored ones look right in the grid: hub on the cube, upright, mirror image of the right one from the front. The other twelve of tier 7 and up hang by the half turn, as planned.

## Measured

**Step 2 and 3.** Try package: 54 models, 306 meshes, 0 KEPT, 0 FAILED. Mirrored package: 12 models, 72 meshes, 0 KEPT, 0 FAILED.

**Step 4.** `grid.txt`: 108 lines, none misses the expected values. Lowest gap: SalvageSeeker on the roof, -0.0475. Highest: CataclysmSeeker, 0.19 on the right and on the roof. The gap comes from the box around each mesh and not from its points.

**Step 6, shots.** Mech standing still, the same weapon on both sides, target 420 to 482 studs away. Distance from the tip that players see to where the shot starts on its first frame, in studs. The tip comes from the mesh points. For a missile it is the middle of the glowing block, which is 7 long, so half of it is still inside the tube.

| Weapon | Left | Right | Shots left / right | Server's start, left | Server's start, right |
|---|---|---|---|---|---|
| JunkMissile | 0.03 to 0.05 | 0.03 to 0.04 | 4 / 6 | 4.42 to 5.06 | 1.93 to 3.03 |
| SiegeMissile | 0.06 to 0.07 | 0.06 | 2 / 1 | 4.06 to 4.35 | 1.73 |
| MilitarySeeker | 0.03 to 0.48 | 0.04 to 0.48 | 6 / 6 | 1.03 to 1.52 | 1.25 to 1.55 |
| StreetRepairBeam | 0.23 to 0.29 | 0.25 to 0.29 | 6 / 6 | 0.30 to 0.98 | 0.39 to 1.38 |

- All are under 1 on both sides. For the repair beam only the first beam of each side was measured where it is drawn (0.28 on both). The other five are what `Barrel.tip` says.
- The server's start decides what the shot hits and isn't drawn. For missiles it is farther from the tip on the left, because `Barrel.muzzle` counts from the middle of the block and the model is moved by 2.17 to 2.41 studs.
- With a target only 5 to 24 studs away (mech stuck in junk), SiegeMissile started 0.9 to 3.6 studs from where the tip was one frame earlier, on both sides. The gun swings a lot in that frame, so this doesn't say how far off it looks. Not measured further.

**Step 6, turning.** The joint of each model, read every frame.

- Toward the target: left and right turn as mirror images, such as pitch -6.4 on both and yaw -2.1 / +2.1 degrees for SiegeMissile. Only small angles were checked carefully. Right after a respawn the guns turned up to 128 degrees; they were not watched.
- Back again: 2 to 3 seconds after firing, the place is the same to 0.000 studs on both sides, and the angle to 0.1 degrees. The left one comes back to its moved place (-2.41, -2.17, -0.13 and -0.09 studs) and not to the middle of its block.
- Kick on both sides alike: 2.92 studs for SiegeMissile, 0.88 for MilitarySeeker, none for StreetRepairBeam.
- The whole body sways on hover pads by about 0.6 studs to the side and 0.8 to 1.0 up and down. Left and right sway together.

**Console.** No red errors from steps 1 to 6. Only the known lines of a local place:

    The archive can't reach its data stores: You must publish this place to the web to access DataStore.
    Clans can't reach their data stores: You must publish this place to the web to access DataStore.
    Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened

**Step 7, started only.** The four left models (ColossusSeekerLeft and ForbiddenRepairBeamLeft, both also as Full) were built on the client with meshes of fixed size, without the memory error. The server put `ColossusSeekerLeft` on the left of a mech (roll 180, gap 0.0175) and `ColossusSeeker` on the right.

## Not checked

- Step 7: no picture, and nothing seen of the effects on the left (light, dust, mist), the drum and wolves of ColossusSeeker, or the crystal train of ForbiddenRepairBeam. `play-<ID>.jpg` don't exist.
- Turning far to the side while someone watches, and turning on another player's mech.
- Shots of the other 14 low weapons, of any weapon on the roof, of the mirrored six and of the twelve that hang by the half turn.
- A moving mech, a real match, a phone.
- A repair beam that heals somebody. Only the pale beam that heals nobody was fired.

## How it was tested

- The mech was anchored in the air at a clear spot, because it landed in junk twice.
- `grid.luau`: the copy that ran also collects its lines for the file, and `_G.LeftView` was left out. In the Edit view it set the place of the camera but not its direction, so the pictures were taken through the screenshot tool with the same place, target and FOV 50.
- Two guns of one kind take turns. Short presses fire only the one that is ready first (here the right one, three times in a row), so hold the button to see both.
