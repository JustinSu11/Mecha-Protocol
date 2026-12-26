# Section O: what update 3 still had open (2026-12-26)

Code: `tmp/everything-round` eabbb489, map from `everything-reh-d.rbxl`, own local file, one client, normal Play. The far boxes use the mesh from a local test folder.

## Yard part (76, 77, 83)

**76 light jumps: none seen.** Compared as still pictures from set distances, not as a filmed drive, so a change that lasts one frame could be missed.
- Level 21: mast at 785 and 815 studs (e240, e241), tower at 738 and 770, the hangar side from 690, 760 and 1,040 (e242 to e244). No piece changes its light.
- Level 3: the same view from 690, 760 and 1,040 (e245, e246). No piece changes its light.
- A player who isn't looking for it would not notice anything in these pairs.
- **New, small:** at level 3 the tower between gates 31 and 32 has black windows at 600 and at 1,100 studs (e247, e248), while the tower between 01 and 02 has lit windows with people, also at 1,000 and 1,150 (e249). So it depends on the tower, not on the distance. At level 21 the windows that I looked at were lit. The cause is not known.
- To see it again: yard, graphics level 3, look at the towers left and right of gate 32.

**77 CLOAK READY: whole, in one line, in the yard on an iPhone 14 sideways** (e251). 75x18 at 301,52, below FIGHT, text fits.
- In the hangar the line isn't there, on the phone (e250) or with a keyboard (e252, same small window). Reason in the code: `readAbility` in `Hud.luau` only answers while the mech is `Armed`, and in the hangar it isn't. The cloak also can't be used there (`Abilities.use`).
- With a keyboard the line never shows, by design: the round dial shows the ability instead (`hasDials` in `Hud.luau`). I didn't look at the dial in a full PC window this time.
- **Small:** in the hangar the phone still shows the buttons CLOAK, FIRE, SPOT and SINK, though the mech isn't armed there (e250).

**83 yardgiant**
- Level 21, open legs at 500 studs: whole (e255). At 760: whole (e254).
- **Not right at level 1, 760 studs:** the body is whole, but under its feet there are only small dark cubes with gaps between them, not legs (e253, compare e254). The giant looks as if it floats over crumbs. Reason in the code: a gear box is 40% of its piece (`SHARE = 0.4` in `FarShape.luau`), so the boxes of thigh, shin and foot don't touch. From behind at the normal camera they pass for thin legs.
- To see it again: `GiveBuild` = `yardgiant`, graphics level 1, walk to the gate, look from the front.

## Match part (78 to 82)

`huge` in `builds.luau` has no weapon, so the game refuses it with "Your mech isn't ready. A mech needs a weapon". I used a copy, `hugegun`: the same 238 parts plus one cannon and two thrusters. Two matches, 15 bots, level 1, `FightSeconds` 200. The first ran until my mech was destroyed after 141 s, the second I ended after 52 s.

**78 whole match**
- Start: the whole giant is there, no hole, nothing missing at the top (e256, e257).

| Own giant | With 60 boxes | Boxes taken out |
|---|---|---|
| Forward, 7 s | 138 studs | 138 studs |
| Sideways 6 s, then jump | 126 studs | 126 studs |
| Turn around | 9.33 s | 9.31 s |

- Nothing jerked backwards during the turns. The thrusters did not lift the giant: with two of them it only got 2 studs higher. So "use thrusters" is not really tested.
- Bots from 1,500 and 2,500 studs: drawn (e258, e259, e260).
- **Not right, the same as in the yard:** the leg boxes of bots don't touch either. A rival looks like a body floating over four to six dark cubes (e258, e259, e260). I looked through a zoomed camera. At normal zoom a bot at 1,500 studs is much smaller, and the gaps are harder to see.
- **Small:** between some body boxes of the giant there is a thin slit that you can see the ground through, from the front at 700 studs (e262). The boxes end 1 stud under their blocks.
- Watching the others after being destroyed: **not possible to test.** With only bots left the match ends at once and the result comes up (e263).

**79 a piece shot off by damage on the server**
- Leg of a far bot: 9 boxes to 6 in the same step. Own leg: 59 to 56 in the same step. Guns and thrusters too.
- **Two body blocks:** not in the same step. The box of a body block stays until the body gets new boxes. That took under half a second for a single block. When blocks break one after the other it can take up to 2 seconds (`AGAIN = 2` in `FarMechs.luau`). A player may see a block for a moment that is already gone.

**80 cloaked far bot: right.** 11 of 11 boxes hidden, and no other piece visible (e261 shows only ground, the bot stands in the middle). The bot got a stand-in for the cloaking part and the real `Cloaking.start`. Its guns were shot off first, because shooting ends the cloak.

**81 what stays behind: right.** After match 1: 24 boxes, all in the three practice mechs that still stand in the yard. Second match start: 90, all in living mechs. After match 2: 82, 60 of them in the own giant in its dock and 22 in the practice mechs. None loose, none in a mech that is gone, and the number doesn't grow.

**82 `PACE OFF`:** no such line in either match, so there was nothing to look at.

## Errors, memory, frames
- No red error in the whole session. Known warnings only: the data stores can't be reached in a local file, so the weekly reward can't be looked up.
- Free memory: 36 GB before, 26.6 GB with the window open, 22.5 GB in Play.
- Studio's memory use rose from about 11.3 to 13.2 GB over the first minutes of Play and then stayed there through the second match. It isn't tied to any memory category. I didn't find the cause. It did not come from my script that holds the graphics level: it also rose with the script off.
- Fight: 54 to 60 frames a second on this PC at level 1.

## Skipped or only partly done
- 76 as a real drive with the camera looking back (still pictures instead).
- 77 the round cloak dial in a full PC window.
- 78 thrusters that really lift, and watching rivals after being destroyed.

## After the test
- `everything-o.rbxl` stays in `D:\projects\mp-test-place` as it was built. The local box mesh, the helper script and the two extra builds were only in the open window and are not saved, so in that file the far boxes are off (`MESH = ""`).
- Nothing was uploaded, saved to Roblox or published, and no purchase window opened.
