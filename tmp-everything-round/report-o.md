# Dress rehearsal: new arena, new hangar and the newest code in one file

Local copy `everything-reh-d.rbxl` in Studio, 2026-12-26, 00:31 to 00:57 UTC. Input by script only. Nothing saved to Roblox, uploaded or published, no purchase window opened. First match with bef610d0. Everything after it with the two scripts of 04952091 (Client.FarMechs, Shared.FarShape) and a local mesh address.

## Not right

1. **The big round build (`huge`, 200 x 190 x 220) loses its top at level 1.** From 638 studs the upper half is gone and the front has a hole. It has 26 boxes. At the highest level it is whole. e227, e228. The cross is complete (e229).
2. **The yardgiant's legs under its feet are missing at level 1, and at level 2 when zoomed out.** Only a dark stub shows per foot, so it seems to float a little. Its body, arms and feet are complete. e208, e209, e212. Levels 3 and 4 show the legs (e210, e211).
3. **One PACE OFF line, not watched live.** 00:53:22, bot with thrusters at 15674, 112, -4830, terrain on top at 265. Checked afterwards: that spot is on a steep cliff, and open air is 4 studs away. No hole was found. Whether the bot was stuck there is not known.

## Passed

- **Match:** 7:00, to the results and back to the hangar by itself. e231, e232.
- **After the match:** 32 of 32 lift frames at their places, none marked Worn, no lift platform left, only the own mech in the hangar. Nearest arena part is 8,260 studs from the hangar's middle.
- **Lifts:** 16 of 16 exactly on their frames in the first run. Own lift from above: no slab in the air. e230.
- **Giant at level 1 with 04952091:** whole body with both arms, in the arena and in the yard. e204, e208, e212. Before: e213 (12 boxes), e214 (no boxes).
- **JunkLeg2, JunkScattergun2, JunkSpiderLeg2, JunkTrack at 500 studs, highest level, real colors:** no box can be seen, also not zoomed in. e221 to e226. JunkScattergun itself was not in this match, only JunkScattergun2. The four bots were moved next to the player and held still by script.
- **Seeker and rotor:** no box showed, from one side (bef610d0).
- **60, long line, iPhone 7 and 14 sideways:** "TAKE PARTS OFF: 2,500 POWER AT MOST" is whole in two lines and covers no button. iPhone 7: 260,52, 150 x 36. iPhone 14: 280,52, 193 x 36. `TextFits` true on both. e233, e234. Gone without the limit, e235.
- **62, a new player's first fight, PC:** stood still for 60 s under fire. Most tilt 0.1 degrees, moved 0.9 studs. The mech lost up to 7 of 10 parts at once and got them back. Then the fight was won. e236 to e238.
- **63, yard, levels 1 to 4:** see the table.

## 63, yard

| Mech | Camera | Middle | Nearest | Farthest | Level 1 | Level 2 | Level 3 | Level 4 |
|---|---|---|---|---|---|---|---|---|
| Walker | start | 212 | 166 | 266 | all | all | all | all |
| Walker | far | 355 | 309 | 405 | all | all | all | all |
| yardgiant | start | 602 | 498 | 763 | all, partly boxes | all | all | all |
| yardgiant | far | 985 | 884 | 1,124 | boxes, legs missing | boxes, legs missing | all | all |

"All" means everything that is in the picture: at the start camera the giant's lower legs are below the edge. Its start camera was pushed in by the hangar behind it. Pictures: e196 to e211.

## Cost of the boxes

- bef610d0, 3 mechs, 34 boxes, level 1: 69 draw calls with, 24 with the boxes taken out.
- 04952091, 4 mechs, 48 boxes, level 1: 20 draw calls with, 19 with the boxes made invisible. Render CPU 4.3 and 4.5 ms, heartbeat 2.7 and 2.8 ms, 60 frames a second both.
- The two were measured in different ways and places, so don't compare them with each other.
- In the fights: 59 to 60 frames a second, slowest 1% 25 to 32 ms after the first 20 seconds. Studio used up to 13.4 GB.

## Seen on the side

- A bot stood at height -388 at 18755, -5630. That is a wide pit with a flat floor at -452, not a hole. It drove on.
- Orange yard target at levels 1 and 2: its legs show only as small stubs from about 700 studs.
- With the giant, 38 FarBox parts stay in the hangar after the match: 20 are its own. The other 18 were not traced.

## Red lines

None from the game. One came from the tester's own helper script (ZTest).

## Not tried

- "CLOAK READY" in one line without the limit (60): the line did not show in the hangar, so it was not seen in this run. It was whole in the yard on 2026-12-25.
- Walking after a leg is shot off (62): the target shot parts off, but no lost leg was recorded. A leg taken off by script left the mech upright and as fast as before, about 220 studs a second. e239.
- A real cloaking part on a far mech: only the attribute `Cloaked` was set. All boxes were hidden by value, no usable picture.
- Turning and jumping with and without boxes, and bots at exactly 1,500 and 2,500 studs with the new boxes.
