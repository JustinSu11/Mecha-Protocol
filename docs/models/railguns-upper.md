# The seven upper railguns

Claude made these on 2026-12-20 for D56 and D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**All seven:** 10 wide, 10 high, 48 deep, with the pivot in the middle and the muzzle at the front. The bearing is on the left and the clutch on the right, as on the [lower railguns](railguns-lower.md). The gap between the rails is at least 2.2 studs high. Only the bolt of Stormline and the black sheet of Null Lance stand in it. Nothing moves inside the model.

**Shared meshes:** the guns of one style have the same `Secondary` and the same `Hardware`. Those hold the frame, the rails, the mount, the pistons and what shows the style, such as the capacitors or the scope. The armor, the trim and the glow are each gun's own. So the seven need 36 different meshes instead of 42, and six of the 36 are personal lights. `base()` in `models/kit/railgun.py` makes the shared part, so don't add anything else to those two channels.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Horizon Breach, `SiegeRailgun` | Long rail | Trusses like a bridge on both rails, and a counterweight of three slabs | A small light behind bars on each side | 17,730 | 8,468 |
| Decree, `WarlordRailgun` | Plain | A seal on each side of the breech with two ribbons, axe blades at the muzzle, and a crown at the back | The seal, wax red | 20,504 | 8,884 |
| Spine of the Mountain, `ColossusRailgun` | Heavy rail | Capacitors in cast frames, armored rails, and vertebrae along the top | The vertebrae, pale blue | 19,942 | 13,962 |
| Stormline, `CataclysmRailgun` | Long rail | Cracked plates, insulators, and a bolt that stays between the rails | The bolt, white. It forks near the muzzle | 26,882 | 16,288 |
| Last Light, `ExtinctionRailgun` | Heavy rail | Rails like jaws with four tusks, and ribs over the breech | A low sun, half sunk into the breech, orange | 22,716 | 16,988 |
| Judgment Bolt, `GodRailgun` | Repeater | Capacitors behind columns, gold blades, and a scale on each side | Both pans of the scales, gold | 28,626 | 19,558 |
| Null Lance, `ForbiddenRailgun` | Plain | Slate blades of different lengths, and a black sheet in the rear of the gap | A violet edge along each rail | 19,500 | 9,720 |

Checked by the build script: the size, the meshes and loose pieces. Not checked: `lune run models`, and how they look in Studio.

![All seven from the front right](railguns-upper-quarter.jpg)

![All seven from the left](railguns-upper-left.jpg)

![All seven from the front](railguns-upper-front.jpg)

![All seven from the back](railguns-upper-back.jpg)

**The line-up:** [eight guns in the same gray](railguns-upper-lineup.jpg), in a mixed order. The [key](railguns-upper-lineup-key.md) is in its own file.
