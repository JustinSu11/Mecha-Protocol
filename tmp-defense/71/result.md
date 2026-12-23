# Package 71: EMP and shields of tier 7 and up

Tested on 2026-12-22 in a local copy: `dev` at d337366a, the real map, daylight, on a PC. 20 models built with 116 meshes: 6 each, only WarlordShield and ExtinctionShield have 5 (plain and Full). No KEPT, no FAILED. **No red script errors.** Ten old plain models were moved to `OldPartModels.BeforeDefense`; none of them had a Full one.

| Part | Result |
|---|---|
| WarlordEmp | **Ok.** To judge: four small yellow lamps hang in the air above the cage, on the model itself and not only in the effect. Its purple waves are faint. The orange light tints the block it stands on. |
| ColossusEmp | **Ok.** The lightning is a solid line. |
| ExtinctionEmp | **Ok.** The bright crystal and the rings keep their shape by day, no white blob. |
| ForbiddenEmp | **Ok.** No white blob, the spiral is easy to see. |
| GodEmp | **One thing to fix.** Short white dashes hang in the air at the left and right, instead of solid arcs. They are the `Thread` bands with `dots = 3` in `RemakeEmps.luau`. The shape is easy to see, but its green light tints the block the most of the ten. |
| WarlordShield | **Ok.** The arrows keep their shafts far away, nothing floats, and no color covers the part. A little pink on the block under it. Fine while walking too, seen with package 72. |
| ColossusShield | **Ok.** Green light on the block under it. |
| CataclysmShield | **Ok.** The big arcs are solid; the thin outer ring is a row of small dots. |
| ExtinctionShield | **Ok.** The darkest of the ten. On the front of a mech its glowing side points down, so little of the glow is seen from there. |
| ForbiddenShield | **Ok.** Fine while walking too, seen with package 72. |

- **Walking and turning:** all ten stay in place, and nothing comes off (WarlordShield and ForbiddenShield are in `72/studio/walking.jpg`).
- **Plain models:** the shapes stay the same when they take over. No dark slivers seen. WarlordEmp, ColossusShield, ExtinctionShield and ForbiddenShield were hidden behind scrap in the far picture, so see `plain-models.jpg` for those.
- **EMP in a fight:** one press of Q with WarlordEmp jammed the two mechs within its 260 studs for 4.2 seconds (measured at 91 and 238 studs), and none of the eight further away.
- **Shield in a fight:** the shields took the damage when mechs bumped into each other: ColossusShield went from 405 to 382, CataclysmShield from 546 to 502. Not tested with a weapon.
- The shield bubbles were made invisible for the pictures.

Pictures in `studio/`: `<ID>.jpg` (Full, close), `<ID>-on-mech.jpg`, `walking.jpg`, `plain-models.jpg`, `far-330.jpg` (330 studs, zoomed in), `emps-40.jpg` and `shields-40.jpg` (two moments and the front), `close.jpg`.
