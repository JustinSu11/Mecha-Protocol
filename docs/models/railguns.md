# The twelve railguns

Claude built these on 2026-12-22, in [the approved look](../references/mech-look/README.md). They replace the first set from the same day, where all twelve shared one body. Justin wants different designs instead of copies, and asked for real effects, because the first ones only glowed. IDs, names, sizes, styles and stats stay.

![The twelve in color](railguns-color.jpg)

![The same twelve in plain grey](railguns-grey.jpg)

**What they share:** 10 wide, 10 high and 48 deep, with the pivot in the middle and the muzzle at the front. Two rails with a gap between them, a black frame with pistons, and a round black hub with a ring on both sides. `models/kit/railgun.py` has the shared pieces. The style shows in the machinery: big capacitors on a Heavy rail, rows of cells on a Repeater, a scope on a Long rail.

**What each one has for itself:** its shells, its tail, its muzzle and the machinery behind the hub.

| Part, with its sheet | Style | Design | Glow | Triangles |
| --- | --- | --- | --- | --- |
| [Rebar Rifle](railguns/JunkRailgun.jpg), `JunkRailgun` | Plain | Two rails that never matched. The lower one is a long beam, and scrap braces hold them together. | None | 12,800 |
| [Girder Gun](railguns/SalvageRailgun.jpg), `SalvageRailgun` | Heavy rail | A capacitor block as big as a truck engine, with two short, square girders in front. | None | 11,117 |
| [Lamp Post](railguns/StreetRailgun.jpg), `StreetRailgun` | Repeater | Slim round rails with collars, and a row of four tall cells standing on its back. | None | 14,295 |
| [Curfew](railguns/RiotRailgun.jpg), `RiotRailgun` | Long rail | A needle. Both rails are as thin as they can be, with two fins on the tail and a long scope. | Strips | 10,648 |
| [Overwatch](railguns/MilitaryRailgun.jpg), `MilitaryRailgun` | Repeater | A flat olive hood over the breech, square armored cheeks on the rails, and two rows of cells along the side. | Strips | 13,118 |
| [Horizon Breach](railguns/SiegeRailgun.jpg), `SiegeRailgun` | Long rail | Long flat beams locked together by four heavy clamps, with a scope as long as the breech. | Strips | 13,378 |
| [Decree](railguns/WarlordRailgun.jpg), `WarlordRailgun` | Plain | Near black iron with red light in its seams, a raised tail and a red blade along each side. | Seams | 11,849 |
| [Spine of the Mountain](railguns/ColossusRailgun.jpg), `ColossusRailgun` | Heavy rail | A row of thick vertebrae down its back, two huge coils behind the hub, and a hammer for a muzzle. | Seams | 17,879 |
| [Stormline](railguns/CataclysmRailgun.jpg), `CataclysmRailgun` | Long rail | An open turbine sits behind the hub, and the two long rails bow outward like a tuning fork. | Seams | 18,778 |
| [Last Light](railguns/ExtinctionRailgun.jpg), `ExtinctionRailgun` | Heavy rail | The upper rail arches like the back of an animal, and black fangs close in on the muzzle. | Core | 21,226 |
| [Judgment Bolt](railguns/GodRailgun.jpg), `GodRailgun` | Repeater | Marble plates that float in steps, and two pairs of golden wings swept back from the hub. | Core | 15,422 |
| [Null Lance](railguns/ForbiddenRailgun.jpg), `ForbiddenRailgun` | Plain | Four thin rails around an empty middle, and a tail that splits in two. | Core | 19,594 |

Together 180,104 triangles.

**Effects:** Justin approved [this picture](railguns-effects.jpg) of them. Current jumps between the rails, and a shot is a thick beam in the color of its set, with rings and a burst at the muzzle (`src/client/Rails.luau`). From Warlord up, the effect of [its set](../references/effects/sets.md) burns along the back. Keep the gap between the rails clear, because the current runs through it.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`, and only plates that float on purpose don't. Claude compared the twelve in plain grey and changed the ones that shared a body.

**Not done:** nobody has seen them in Studio or on a phone yet.
