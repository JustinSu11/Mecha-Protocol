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
