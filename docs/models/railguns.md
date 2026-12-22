# The twelve railguns, in the new look

Claude rebuilt these on 2026-12-22, as the first weapons in the look of [the twelve legs Justin approved](../references/mech-look/README.md) that day ("all the parts should follow that direction"). They replace the twelve Robocraft blends from 2026-12-21. IDs, names, sizes, styles and stats stay.

![The twelve before and the new twelve](railguns-old-new.jpg)

![The approved legs, and the new railguns with the same camera, light and materials](railguns-next-to-legs.jpg)

**One shape.** `railgun` in `models/kit/railgun.py` holds the whole gun: a long shell with a raised, pointed tail, a shorter one under it, a black frame with pistons and a hose between them, and a round black hub with a ring on both sides. Nothing is bolted onto the shells. The gun is 10 wide, 10 high and 48 deep, with the pivot in the middle and the muzzle at the front. The gap between the rails is at least 2.2 studs high.

**The style changes the machinery:** a Heavy rail has thicker rails and two black capacitors, a Repeater two rows of cells, and a Long rail thinner rails and a scope.

**The grade changes the wear, the cuts and the glow,** as on the legs. Only the colors are each gun's own. They come from the themes the guns had before, and they are Claude's choice.

| Part, with its sheet | Style | Colors | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- |
| [Rebar Rifle](railguns/JunkRailgun.jpg), `JunkRailgun` | Plain | Concrete and rust, mismatched, with missing pieces | None | 11,672 | 14,620 |
| [Girder Gun](railguns/SalvageRailgun.jpg), `SalvageRailgun` | Heavy rail | Harbor crane orange and steel blue | None | 11,173 | 10,194 |
| [Lamp Post](railguns/StreetRailgun.jpg), `StreetRailgun` | Repeater | Park green, cream and sign blue | None | 14,619 | 13,356 |
| [Curfew](railguns/RiotRailgun.jpg), `RiotRailgun` | Long rail | Siren white and signal orange | A thin strip along the rails (blue) | 10,326 | 10,320 |
| [Overwatch](railguns/MilitaryRailgun.jpg), `MilitaryRailgun` | Repeater | Olive and bone | A thin strip along the rails (pale yellow) | 14,064 | 12,046 |
| [Horizon Breach](railguns/SiegeRailgun.jpg), `SiegeRailgun` | Long rail | Forged steel, tarred oak and banner red | A thin strip along the rails (amber) | 9,965 | 11,463 |
| [Decree](railguns/WarlordRailgun.jpg), `WarlordRailgun` | Plain | Near black iron and seal red | Seams, rails (red) | 11,821 | 16,086 |
| [Spine of the Mountain](railguns/ColossusRailgun.jpg), `ColossusRailgun` | Heavy rail | Steam engine green and copper | Seams, rails (teal) | 12,108 | 14,880 |
| [Stormline](railguns/CataclysmRailgun.jpg), `CataclysmRailgun` | Long rail | Deep teal and flare red | Seams, rails (cyan) | 11,875 | 11,920 |
| [Last Light](railguns/ExtinctionRailgun.jpg), `ExtinctionRailgun` | Heavy rail | Bone and dull gold | Bright core, rails (ember orange) | 13,992 | 18,576 |
| [Judgment Bolt](railguns/GodRailgun.jpg), `GodRailgun` | Repeater | White marble and organ gold | Bright core, rails (blue) | 17,198 | 14,334 |
| [Null Lance](railguns/ForbiddenRailgun.jpg), `ForbiddenRailgun` | Plain | Night iron and blood red | Bright core, rails (violet) | 13,203 | 11,910 |

Together 152,016 triangles instead of 159,705.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`, and only the plates of the three rarest float. Rays along the gap between the rails, 2.16 studs high and 1.4 wide, hit nothing on any gun. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet. The glow of the six rarest is the color of [their set](../references/effects/sets.md), and Last Light takes the embers of its set, because the grey vanished against its bone plates, and `src/shared/Auras.luau` puts the aura of that set on them. The pictures here show the guns without it.
