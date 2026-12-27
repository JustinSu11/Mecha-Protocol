# Section P: the new arena, hangar and yard in one file, first part (2026-12-27)

Code: `tmp/everything-round` 9a0ebe5d. Own local file, one client. The far boxes use the mesh from a local test folder. The PC looks aren't complete: the window was closed early to make room for Dry Dock. Not one red error in the first round.

## Step 2, the build (all as expected)

- Arena: 715 s, 32 lifts, 12 modules, 8,250 landmarks, 10 wrecks, 0 holes at 4,765 spots, no old ground left (e264, e265).
- Hangar and yard: 41 s (e266).
- Flying 54 of 54, cloaks 18 of 18, newer guns and legs 369 of 369, pilots 8 of 8. 1,026 models afterwards.
- 157 of 157 modules load.
- Saved file: **41.4 MB** for the map alone, 60.3 MB with the code (Roblox takes 100 MB). Studio used 8.7 GB at most.
- 9 modules don't come from the repo: `MapBuild.Terrain`, four in `ModulePieces`, four in `DockTest`. Left in the file.

## Looks on the PC

Free memory: 16.2 GB before Play, 13.1 GB in Play.

| Look | Result |
|---|---|
| 92 yard, first minute | Passed: bright, no black shade, from the door and on the ground (e267, e268). After a match: not seen yet |
| 84 `yardgiant` | Passed. Level 1 at about 760 studs, standing and walking: the legs go from the body to the ground, no slits (e269, e270). Level 21 at 504 studs, standing and walking: no dark bars (e271, e272) |
| 84 bots, level 1 | Two legs at 600 and 1,000 studs and spider legs at 600: the legs hold together (e279 to e281). **Small:** one gun of the two-legged bot floats beside the body with a gap (e279, right side). Still open: `hugegun`, four legs, spider at 1,000 |
| 88 cursor | Passed: free while the chat or INVITE is open, back in the fight view afterwards (e273) |
| 89 GET ALL | Passed: with 400 Scrap for 640 nothing is bought and the heading says YOU NEED 240 MORE SCRAP. With 700 both wheels are bought and 60 is left (e274, e275). **Small:** the open list of missing parts covers part of the search bar and the tiles LIGHT and COMPACT, whose text shines through (e274) |
| 90 lifts on wheels | Lift 32 passed: 3D view on the way and in the fight, and the pictures of the plate and the sand show (e276 to e278). Still open: Spawn08 and the others |
| 94 arena | No hanging hill seen behind the stadium, from inside over gate 07 and from outside (e283, e284). The crushed cars are bright, no black ones, but not held next to the arena's own pictures (e285, e286). Boulders: see below. Signs top left: not seen yet |
| 95 mech without legs | **Not tested.** My helper only weakened the legs, it didn't break them, so e282 and the ZLEGS lines say nothing about this look. It gets repeated |
| 86 | Not started |

**Boulders (94), open question.** Of the 215 pieces named Boulder, 152 stand at most 31 studs out of the ground, 32 between 31 and 60, 31 above 60. All of them stop a mech. The design allows higher ones at the foot of the cliffs. I haven't checked where the 63 higher ones stand, or driven the biggest mech over one.

**Ground missing in one picture (e287), not confirmed.** Around x 17,450 to 17,600, z -2,770 to -2,620 the ground isn't drawn and stones float over a dark hole, still so after about 11 s. The ground is solid there (it answers a ray). I had moved the loading point by script, so this may come from my test. It has to be seen again with a mech that drives there.

## The match

16 squads, 241 s. My mech was kept alive by repairs and destroyed in the end. Most of the time 40 to 60 frames a second at 1920x1080. Longest single frame 175 ms in the fight, 246 ms on the ride. "PAUSED" lines of 0.7 to 2.2 s appear six times in the fight. I moved the camera and the loading point far around, so these numbers aren't a fair speed test.
