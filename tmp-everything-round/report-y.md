# Section Q, part 1 (2026-12-27, 19:19 to 19:55 UTC)

Code 4d8b1ac0, arena package 126b6386. Local copies only. Looks 102, 104 and the rest of 105 and 106 follow once Dry Dock's file is built.

## The build: every step OK
| Step | Line | Time |
|---|---|---|
| Arena | `ARENA OK, build`: 1,122 meshes, 8,250 landmarks, 5 backdrops, 32 lifts, 0 holes at 4,765 spots | 737 s |
| Hangar | `HANGAR OK, build` | 42 s |
| Flying parts | `Built 54, failed 0` | - |
| Cloaks | `CLOAK ok: 18 of 18 models` | 33 s |
| Weak swap 2 | `WEAK ok: 369 of 369 models` | 208 s |
| Pilots | `PILOT done: 8 of 8 looks` | - |
| Parts list | 1,022 the same, 0 with other meshes | - |

- `everything-q-map.rbxl` 41.4 MB, `everything-q.rbxl` 60.3 MB. The eight plugins are out.
- The far box and the four far-view meshes load in Studio.
- Strays: the same 9 old scripts in ServerStorage as last time (MapBuild, ModulePieces, DockTest).
- `loads.luau` was not run on its own. Skipped so far.
- The job names `mp-weak-swap-2/base.rbxl` as the start. That file already has an arena and the plugin refuses it. I started from `everything-p/map-before.rbxl`.
- `place.luau` stopped at its stand-in for the Spotted sound, which now has a real file. I took those lines out of my copy only. The script on the branch still has them.

## 103 Boulders and lifts: passed, from still pictures and measurements
- Measured all 215 boulders: none is buried, at least 46% of the height of each sticks out.
- 17 measure a gap under one edge. I looked at the four with the biggest: no light shows under them. The other 13 measure 6.3 studs or less and were not looked at one by one.
- Last time's Boulder6 now sits on the ground (e373).
- All 32 lifts are free (e374).
- Not done: the slow flight at the highest graphics level. This was in Edit.

## 105 Crates on the PC: passed so far
| Crate | Show | Slowest frame |
|---|---|---|
| Rustbox | 1.4 s | 25 ms |
| Ten Rustboxes at once | 2.6 s | 51 ms |
| Lockbox | 2.6 s | 35 ms |
| Warden | 2.6 s | 23 ms |
| Doomsday | 2.6 s | 23 ms |
| Contraband | 3.8 s | 32 ms |
| Kingpin | 5.0 s | 46 ms |
| Kingpin, skipped in the middle | 2.2 s | 60 ms |

- The part and the grade's name didn't lie over each other in the pictures (e376, e378, e379; reward screens e377, e382).
- Light, camera, CLIMB IN and Workspace.Terrain were compared after the last one, with the shop closed: all as before, nothing named Bolt or CratePrize left. After four of the others I compared with the reward screen still open: the same.
- Still to do: iPhone 14 upright and sideways, Reduced Motion.

## 106 Sounds: all load
- 89 of 89 IDs loaded within 1 second, with the six that were in review.
- Still to do: the music in a match and its slider.

## 107 Silent menus: passed
- Settings, awards, shop and crate pages opened, more than ten buttons hovered or pressed: no sound started. The same watcher heard every crate sound.
- The "Menu sounds" slider is gone (e375).

## Memory and errors
- 19.7 GB free before opening, 14.5 GB free in Play, my window at most 16.0 GB.
- No red line in the test window's log.
