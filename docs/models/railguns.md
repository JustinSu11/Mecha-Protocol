# The twelve railguns

**Rebuilt since 2026-12-24.** [The rebuilt guns and legs](rebuilt.md) shows which ones look different now.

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
| [Stormline](railguns/CataclysmRailgun.jpg), `CataclysmRailgun` | Long rail | An open turbine sits behind the hub, and the two long rails bow outward like a tuning fork. | Seams | 19,261 |
| [Last Light](railguns/ExtinctionRailgun.jpg), `ExtinctionRailgun` | Heavy rail | The upper rail arches like the back of an animal, and black fangs close in on the muzzle. | Core | 21,226 |
| [Judgment Bolt](railguns/GodRailgun.jpg), `GodRailgun` | Repeater | Marble plates that float in steps, and two pairs of golden wings swept back from the hub. | Core | 15,422 |
| [Null Lance](railguns/ForbiddenRailgun.jpg), `ForbiddenRailgun` | Plain | Four thin rails around an empty middle, and a tail that splits in two. | Core | 19,594 |

Together 180,104 triangles.

**Effects:** Justin approved [this picture](railguns-effects.jpg) of them. Current jumps between the rails, and a shot is a thick beam in the color of its set, with rings and a burst at the muzzle (`src/client/Rails.luau`). From Warlord up, the effect of [its set](../references/effects/sets.md) burns along the back. Keep the gap between the rails clear, because the current runs through it.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`, and only plates that float on purpose don't. Claude compared the twelve in plain grey and changed the ones that shared a body.

**In Studio:** the twelve are in the shared place. Two were tried on a mech, and Danny's agent looked at the beams and the current of all twelve (D204). Nobody has seen them on a phone yet.

## Two more designs in each grade

Justin asked for several designs per rarity on 2026-12-22 and saw all 36 in one picture: "Railguns look good". They have the size, style and stats of the first design of their grade. Names, colors and sets are Claude's choice.

![All three designs of each grade](railguns-three-designs.jpg)

| Part, with its sheet | Set | Design | Triangles |
| --- | --- | --- | --- |
| [Tank Shocker](railguns/JunkRailgun2.jpg), `JunkRailgun2` | None | Two crooked rails strapped to an old round tank. | 13,571 |
| [Four Pipe](railguns/JunkRailgun3.jpg), `JunkRailgun3` | None | Four thin pipes around the gap, held by mismatched plates, with a leaning wedge as the back. | 7,149 |
| [Twin Cell](railguns/SalvageRailgun2.jpg), `SalvageRailgun2` | None | Two fat round capacitors lie side by side, and the rails taper to a flat point. | 12,390 |
| [Lattice Rail](railguns/SalvageRailgun3.jpg), `SalvageRailgun3` | None | One finned drum of a capacitor with a heavy lid, behind two slim lattice rails. | 10,428 |
| [Long Fingers](railguns/StreetRailgun2.jpg), `StreetRailgun2` | None | Five cells spread out behind the hub like an open hand, held by two flat bars. | 10,061 |
| [Bow Runner](railguns/StreetRailgun3.jpg), `StreetRailgun3` | None | A high arched back like a bow, with a row of tubes hanging under it. | 9,537 |
| [Flat Edge](railguns/RiotRailgun2.jpg), `RiotRailgun2` | None | A tall, narrow slab like the side of a knife, with a big sight on its flank. | 4,710 |
| [Star Vane](railguns/RiotRailgun3.jpg), `RiotRailgun3` | None | A round shaft with a star of long cooling vanes, wide jaws at the muzzle and the sight underneath. | 10,213 |
| [Revolver Rail](railguns/MilitaryRailgun2.jpg), `MilitaryRailgun2` | None | Six cells sit in a ring behind the hub like the chambers of a revolver. | 11,514 |
| [Tray Rail](railguns/MilitaryRailgun3.jpg), `MilitaryRailgun3` | None | Square blocks that step down from the breech to the muzzle, with cells standing in an armored tray. | 7,855 |
| [Telescope Rail](railguns/SiegeRailgun2.jpg), `SiegeRailgun2` | None | Two round rails like telescopes, with a thick ring at every step and a sight on a tall mast. | 10,123 |
| [Bridge Rail](railguns/SiegeRailgun3.jpg), `SiegeRailgun3` | None | Open trusses run the whole length to one heavy weight at the far end. | 13,543 |
| [Hook Pincer](railguns/WarlordRailgun2.jpg), `WarlordRailgun2` | Beastmaster | Two rails that open like pincers and close again at the tips, under a ridge of hooks. | 12,925 |
| [Hooded Tusk](railguns/WarlordRailgun3.jpg), `WarlordRailgun3` | Elephant Guard | One long lower rail curves up past the muzzle, under four overlapping hoods. | 11,046 |
| [Storm Column](railguns/ColossusRailgun2.jpg), `ColossusRailgun2` | Thunderhead | A column of huge discs behind the hub, and two forked prongs in front. | 14,857 |
| [Four Towers](railguns/ColossusRailgun3.jpg), `ColossusRailgun3` | Titan | Four square towers of capacitors around the hub, and one thick beam on each side of the gap. | 9,235 |
| [Cracked Rail](railguns/CataclysmRailgun2.jpg), `CataclysmRailgun2` | Faultline | Both rails crack into slabs that jump up and down, with fire in the breaks. | 5,698 |
| [Quake Screw](railguns/CataclysmRailgun3.jpg), `CataclysmRailgun3` | Earthquake | A thick screw winds around the back, and two flat rails run out like the tines of a fork. | 20,069 |
| [Ice Needles](railguns/ExtinctionRailgun2.jpg), `ExtinctionRailgun2` | Ice Age | A burst of ice needles at the back, and two long needles as rails. | 11,802 |
| [Comet Trail](railguns/ExtinctionRailgun3.jpg), `ExtinctionRailgun3` | Meteor | A burning boulder breaks apart behind the hub, and the rails trail out of it like a comet. | 19,678 |
| [Eight Rays](railguns/GodRailgun2.jpg), `GodRailgun2` | Sunrise | Eight cells stand like rays around a golden ring behind the hub. | 20,767 |
| [Verdict Blade](railguns/GodRailgun3.jpg), `GodRailgun3` | Final Judgment | A cross guard at the hub, a split blade in front, and cells down the grip. | 6,348 |
| [Missing Pieces](railguns/ForbiddenRailgun2.jpg), `ForbiddenRailgun2` | Forbidden Knowledge | The rails come apart into cubes that hang in the air, as if part of the gun were missing. | 7,917 |
| [Stopped Clock](railguns/ForbiddenRailgun3.jpg), `ForbiddenRailgun3` | Zero Hour | A broken black wheel stands around the rails, and four hooks reach through it to the muzzle. | 19,485 |

**Stormline changed too:** Danny's agent asked for its scope to stand clear of the spine (D204), so its upper rail is flatter and the scope is higher.

**Checked:** `lune run models` passes all 25. Pieces only float where that is the design. Claude compared all 36 in plain grey.

**Not done:** nobody has seen these on a phone yet.
