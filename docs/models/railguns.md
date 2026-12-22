# The twelve railguns, as a Robocraft blend

Claude rebuilt these on 2026-12-21 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) the same day ("Looks good"). They replace the twelve that Claude made on 2026-12-19 and 2026-12-20 and keep the part ID, size, style and stats. The themes are Claude's choice.

![The twelve before and the new twelve](railguns-old-new.jpg)

**What they share:** 10 wide, 10 high, 48 deep, with the pivot in the middle and the muzzle at the front. A black core with one light strip, the mount from `models/kit/blend.py`, and rails with a lit conductor from `models/kit/railgun.py`. The bearing is on the left and the clutch on the right, as before. The gap between the rails is at least 2.2 studs high. Grades 1 to 3 have no light, so their strips are bare metal or paint. Nothing moves inside the model.

**The style still shows:** a Heavy rail has thick rails and a big block at the back, a Repeater a row of capacitors on each side, and a Long rail thin rails and a scope. The plain ones have two long rails and nothing else on them.

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Rebar Rifle](railguns/JunkRailgun.jpg), `JunkRailgun` | Plain | Two broken concrete beams with bare rebar, and a cage where the concrete is gone | [Composition in rebar](https://www.flickr.com/photos/andrec/6258132507) | None | 14,620 | 28,602 |
| [Girder Gun](railguns/SalvageRailgun.jpg), `SalvageRailgun` | Heavy rail | A harbor crane: two girders, the machine house with its cab, and the counterweights | [Dock Cranes, Seattle Harbour](https://www.flickr.com/photos/sagesolar/6780944644) | None | 10,194 | 25,572 |
| [Lamp Post](railguns/StreetRailgun.jpg), `StreetRailgun` | Repeater | Two cast street lamp posts, and a row of lanterns on each side | [Mungyeong Saejae Street Light](https://www.flickr.com/photos/eekim/5147484077) | None. The glass is painted | 13,356 | 26,590 |
| [Curfew](railguns/RiotRailgun.jpg), `RiotRailgun` | Long rail | A town siren: two stacked white saucers that light up between them | [Siren](https://www.flickr.com/photos/rocknroll_guitar/3345758776) | Strip, between the saucers, rails, scope | 10,320 | 20,916 |
| [Overwatch](railguns/MilitaryRailgun.jpg), `MilitaryRailgun` | Repeater | A searchlight from the war in its yoke, fed by two rows of batteries | [World War 2 carbon arc searchlight](https://www.flickr.com/photos/10746069@N08/1314574914) | Strip, lamp at the back, rails | 12,046 | 24,694 |
| [Horizon Breach](railguns/SiegeRailgun.jpg), `SiegeRailgun` | Long rail | A trebuchet: long timbers, two A-frames with an axle, and a crate of rocks | [The Trebuchet](https://www.flickr.com/photos/acrider/3016019518/) | Strip, under the rocks, rails, scope | 11,463 | 17,730 |
| [Decree](railguns/WarlordRailgun.jpg), `WarlordRailgun` | Plain | An old iron hand press with its screw, its platen and a block of type | [Historic printing press](https://www.flickr.com/photos/shankaronline/7637695618) | Strip, type, rear plate, rails | 16,086 | 20,504 |
| [Spine of the Mountain](railguns/ColossusRailgun.jpg), `ColossusRailgun` | Heavy rail | A steam engine on the back, and two real railway rails with their sleepers | [Chinese Steam Locomotive](https://www.flickr.com/photos/mrgarethm/14123854585) | Strip, headlamp, firebox, rails | 14,880 | 19,942 |
| [Stormline](railguns/CataclysmRailgun.jpg), `CataclysmRailgun` | Long rail | A fishing boat that a storm threw ashore, with the storm still inside | [Salen boat wrecks - Mull](https://www.flickr.com/photos/beresfordphoto/16977501408) | Strip, inside the hull, rails, scope | 11,920 | 26,882 |
| [Last Light](railguns/ExtinctionRailgun.jpg), `ExtinctionRailgun` | Heavy rail | A black and gold ammonite with a light in its eye, and two straight shells | [Ammonite](https://www.flickr.com/photos/filterforge/8638909965) | Strip, the eye, rails | 18,576 | 22,716 |
| [Judgment Bolt](railguns/GodRailgun.jpg), `GodRailgun` | Repeater | A church organ: rows of pipes that rise to the middle, and four trumpets | [Trinity Church organ](https://www.flickr.com/photos/billdamon/11376167716) | Strip, behind the pipes, rose window, rails | 14,334 | 28,626 |
| [Null Lance](railguns/ForbiddenRailgun.jpg), `ForbiddenRailgun` | Plain | An armillary sphere, with a hole of nothing where the earth should be | [Orrery Full View](https://www.flickr.com/photos/stewdean/9652962529) | Strip, ring around the ball, rails | 11,910 | 19,500 |

Together 159,705 triangles instead of 282,274.

**Counts and joints:**

- **Rebar Rifle:** 2 beams, 4 clamps, 4 bars at the muzzle, 6 bars and 4 stirrups in the cage, 1 block. The beams grip the core. The cage runs from the mount to the block.
- **Girder Gun:** 2 girders with 5 ribs each, 1 cab with 3 windows, 4 weights, 2 stays, 1 hook. The girders bolt to the front of the mount, the house behind it.
- **Lamp Post:** 2 posts, 8 lanterns, 2 bracket arms, 1 sign on both sides. The lanterns hang on the bracket arms behind the mount.
- **Curfew:** 2 saucers with 8 bolts each, 14 bars, 2 rails with 3 bands each, 1 scope. The saucers sit on the end of the core.
- **Overwatch:** 1 drum, 5 shutter slats, 6 batteries with 4 raised caps, 2 rails with 2 jackets each. The drum stands in the yoke, the batteries on racks behind the mount.
- **Horizon Breach:** 2 timbers with 3 iron bands and 2 lashings each, 2 A-frames, 1 axle, 5 rocks, 1 scope. The crate sits on the end of the core.
- **Decree:** 2 long columns, 4 short ones, 1 screw with 6 turns, 1 bar, 28 pieces of type. The long columns run through the press and on as the rails.
- **Spine of the Mountain:** 2 rails, 8 sleepers, 6 wheels, 2 rods, 1 chimney, 2 domes, 1 headlamp. The boiler bolts to the mount. Its door faces the player.
- **Stormline:** 12 rows of planks, 3 torn, 10 half ribs, 1 broken mast, 2 spars with 3 bands each, 1 scope. The planks sit on the ribs, the ribs on the keel and the core.
- **Last Light:** 1 spiral of 3 turns, 2 straight shells with 9 chambers and a thick root each, 5 stones. The spiral grows out of the stone at the end of the core.
- **Judgment Bolt:** 14 standing pipes, 4 trumpet pipes, 4 marble bands, 1 rose window with 8 spokes. The pipes stand on the walnut case behind the mount.
- **Null Lance:** 5 rings, 1 axis, 1 black ball, 2 blades with 12 marks on each side. A fork from the mount holds the sphere at both sides.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`. The gap between the rails was measured in the exported files. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
