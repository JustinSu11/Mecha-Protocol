# The twelve railguns, in the new look

Claude rebuilt these on 2026-12-22, as the first weapons in [the look Justin approved](../references/mech-look/README.md) the same day. They replace the twelve Robocraft blends from 2026-12-21. IDs, sizes, styles, stats and themes stay. How each theme looks is Claude's choice.

![The twelve before and the new twelve](railguns-old-new.jpg)

**What they share,** from `gun` in `models/kit/railgun.py` and `models/kit/shell.py`: two long armor shells from tail to muzzle over a black frame, a round black hub on both sides, and a lit conductor under each rail. They are 10 wide, 10 high and 48 deep, with the pivot in the middle and the muzzle at the front. The gap between the rails is at least 2.2 studs high. The only bright color is a band near the muzzle and the ring of the hub.

**What the grade adds:** Junk has patches and gaps, and the chips get fewer up to Siege. From Warlord to Cataclysm the shells are dark and their seams glow. From Extinction up the plates float off a bright core.

**The style still shows:** a Heavy rail has thick rails and a big block at the back, a Repeater a row of cells on each side, and a Long rail thin rails and a scope.

Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Rebar Rifle](railguns/JunkRailgun.jpg), `JunkRailgun` | Plain | Concrete and rust, held together by rebar that bridges every gap and sticks out at the muzzle | [Composition in rebar](https://www.flickr.com/photos/andrec/6258132507) | None | 16,808 | 14,620 |
| [Girder Gun](railguns/SalvageRailgun.jpg), `SalvageRailgun` | Heavy rail | A harbor crane: lattice girders along both thick rails, the cab on the side and a stack of counterweights | [Dock Cranes, Seattle Harbour](https://www.flickr.com/photos/sagesolar/6780944644) | None | 8,236 | 10,194 |
| [Lamp Post](railguns/StreetRailgun.jpg), `StreetRailgun` | Repeater | Cast iron in park green, with a row of lanterns under a bracket arm on each side and a street sign on the rail | [Mungyeong Saejae Street Light](https://www.flickr.com/photos/eekim/5147484077) | None. The glass is painted | 9,540 | 13,356 |
| [Curfew](railguns/RiotRailgun.jpg), `RiotRailgun` | Long rail | A town siren: two stacked white saucers with one light between them | [Siren](https://www.flickr.com/photos/rocknroll_guitar/3345758776) | Between the saucers, rails, scope | 8,146 | 10,320 |
| [Overwatch](railguns/MilitaryRailgun.jpg), `MilitaryRailgun` | Repeater | Clean olive steel with a big searchlight in its yoke, fed by a row of batteries on each side | [World War 2 carbon arc searchlight](https://www.flickr.com/photos/10746069@N08/1314574914) | Lamp at the back, rails | 8,460 | 12,046 |
| [Horizon Breach](railguns/SiegeRailgun.jpg), `SiegeRailgun` | Long rail | A trebuchet: long steel shells on an axle between two oak A-frames, with a crate of rocks as the counterweight | [The Trebuchet](https://www.flickr.com/photos/acrider/3016019518/) | Under the rocks, rails, scope | 7,067 | 11,463 |
| [Decree](railguns/WarlordRailgun.jpg), `WarlordRailgun` | Plain | An iron hand press: its screw and columns stand open at the back, and the block of type is still red hot | [Historic printing press](https://www.flickr.com/photos/shankaronline/7637695618) | Seams, type, rear plate, rails | 13,350 | 16,086 |
| [Spine of the Mountain](railguns/ColossusRailgun.jpg), `ColossusRailgun` | Heavy rail | A mountain steam engine on its wheels, with sleepers along the thick upper rail like a spine | [Chinese Steam Locomotive](https://www.flickr.com/photos/mrgarethm/14123854585) | Seams, hoops, headlamp, firebox, rails | 12,304 | 14,880 |
| [Stormline](railguns/CataclysmRailgun.jpg), `CataclysmRailgun` | Long rail | A fishing boat that a storm threw ashore. The hull is torn open, and the storm still glows between its ribs | [Salen boat wrecks - Mull](https://www.flickr.com/photos/beresfordphoto/16977501408) | Seams, inside the hull, rails, scope | 9,190 | 11,920 |
| [Last Light](railguns/ExtinctionRailgun.jpg), `ExtinctionRailgun` | Heavy rail | A black and gold ammonite with the last light in its middle, and plates of bone that float around that light | [Ammonite](https://www.flickr.com/photos/filterforge/8638909965) | Core, the eye, rails | 13,636 | 18,576 |
| [Judgment Bolt](railguns/GodRailgun.jpg), `GodRailgun` | Repeater | A church organ: a row of gold pipes on each side of floating white plates, and a rose window | [Trinity Church organ](https://www.flickr.com/photos/billdamon/11376167716) | Core, rose window, rails | 9,764 | 14,334 |
| [Null Lance](railguns/ForbiddenRailgun.jpg), `ForbiddenRailgun` | Plain | An armillary sphere with a hole of nothing where the earth should be, and plates that float away from its light | [Orrery Full View](https://www.flickr.com/photos/stewdean/9652962529) | Core, ring around the ball, rails | 10,828 | 11,910 |

Together 127,329 triangles instead of 159,705.

**Counts and joints:**

- **Rebar Rifle:** 2 patched shells, 9 rebar rods along the cage, 8 hoops, 6 rods over the gaps, 4 rods at the muzzle, 2 clamps, 2 patches. The rebar over the gaps goes into the shells on both sides.
- **Girder Gun:** 2 lattice girders with 8 struts each, 4 weights with 4 rods, 1 cab with 3 windows, 1 hook, 2 bands. The girders are pinned to the upper shell. The weights hang on four rods at the end of the frame.
- **Lamp Post:** 6 lanterns, 2 bracket arms, 2 signs, 4 cast rings. The lanterns hang on the bracket arms.
- **Curfew:** 2 saucers with 8 bolts each, 14 bars around the light, 1 scope, 4 warning bands. The saucers sit on the end of the frame.
- **Overwatch:** 1 drum with 5 shutter slats, 1 yoke, 6 batteries, 2 bands. The drum stands in the yoke. The batteries stand beside the frame.
- **Horizon Breach:** 2 A-frames, 1 axle, 1 crate of 16 boards with 4 irons, 5 rocks, 1 scope, 2 bands. The crate sits on the end of the frame.
- **Decree:** 1 screw with 6 turns, 4 columns, 1 press bar, 28 pieces of type, 2 side blades, 2 bands. The columns run from the crown to the block of type.
- **Spine of the Mountain:** 5 sleepers, 6 wheels, 1 chimney, 2 domes, 1 headlamp, 4 glowing hoops, 2 bands. The boiler bolts to the end of the frame. Its door faces the player.
- **Stormline:** 12 rows of planks, 3 torn, 10 half ribs, 1 broken mast, 1 scope, 2 bands. The planks sit on the ribs, the ribs on the keel and the frame.
- **Last Light:** 10 floating plates, 1 spiral of 3 turns, 2 tusks, 1 band. The ammonite sits on the end of the frame. The plates float off a bright core on purpose.
- **Judgment Bolt:** 10 floating plates, 10 pipes, 2 gold wings, 1 window with 8 spokes. The pipes stand on two marble shelves beside the frame.
- **Null Lance:** 10 floating plates, 5 rings, 1 axis, 1 black ball, 4 scythe blades. A fork from the hub holds the sphere at both sides.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`. Rays along the gap between the rails, 2.16 studs high and 1.4 wide, hit nothing on any gun. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not in the models:** the auras of the six rarest.

**Not done:** nobody has seen them in Studio or on a phone yet.
