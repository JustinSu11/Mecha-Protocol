# The twelve quadruped legs, in the new look

Claude built these on 2026-12-22, as the first type in [the look Justin approved](../references/mech-look/README.md) the same day. They replace the twelve that Danny's agent made. IDs, sizes, styles and stats stay. The themes come from the names, and the rest is Claude's choice.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](quadlegs.jpg)

**What they share,** from `models/kit/quadleg.py` and `models/kit/shell.py`: a black hip and knee, two pistons, one long blade over the shin that rises above the knee, a cuff in the accent color and a claw foot. Fifth Horseman has a hoof. The shin leans outward now, so the knee joint in `src/shared/LegSkin.luau` has to move from 2 to -1. That comes with the upload, because the old models need the old knee.

| Part | Style | Theme | Photo, all CC BY | Glow | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- | --- |
| Sawhorse, `JunkQuadLeg` | Stander | A scrapped sawmill: saw blades as washers of the knee, patches, and rebar over a gap | [Circular Saws](https://www.flickr.com/photos/filterforge/8675090488) | None | 13,576 | 11 |
| Scaffold Leg, `SalvageQuadLeg` | Hauler | Scaffold tubes with clamps on both sides, planks on the ridge, twin jacks | [scaffolding II](https://www.flickr.com/photos/tupwanders/79324970) | None | 15,374 | 10 |
| Fire Hydrant, `StreetQuadLeg` | Floater | Cast iron with bolted flanges, outlet caps on the knee, jets in shin and foot | [Old school fire hydrant](https://www.flickr.com/photos/joerobb/7170268898) | None | 12,532 | 10 |
| Roadblock, `RiotQuadLeg` | Bulwark | Warning bands, a skirt of concrete barriers and spikes, one lamp | None fetched, from general knowledge | Lamp | 10,926 | 13 |
| Gun Emplacement, `MilitaryQuadLeg` | Bulwark | The knee is the breech of a naval gun. A pillbox slit, and a skirt with spikes | [15inch Naval Guns](https://www.flickr.com/photos/hisgett/6264718602), [A fallen pillbox](https://www.flickr.com/photos/metal213/6691859631) | Slit | 12,898 | 12 |
| Siege Tower, `SiegeQuadLeg` | Stander | Timber under iron straps, arrow slits and a battlement | [The Trebuchet](https://www.flickr.com/photos/acrider/3016019518/) for the timber only | Slits | 11,132 | 11 |
| War Elephant, `WarlordQuadLeg` | Hauler | Two tusks at the knee, ears as long blades, twin pistons | [African Bush Elephants](https://www.flickr.com/photos/keithroper/11392240435) | Seams, tusk tips | 12,430 | 12 |
| Hanging Mountain, `ColossusQuadLeg` | Floater | Rock breaks through the shell, crystals hang under the thigh, a jet in the sole | [Amethyst](https://www.flickr.com/photos/tourist_on_earth/2692608550) | Seams, crystals, jet | 9,804 | 15 |
| Tectonic Leg, `CataclysmQuadLeg` | Bulwark | Two slabs of crust with a jagged line of lava between them, basalt columns around the foot | [Kilauea Volcano](https://www.flickr.com/photos/11304375@N07/2044855541) | Seams, fault | 10,600 | 13 |
| Mammoth Leg, `ExtinctionQuadLeg` | Hauler | Bone plates around a column of ice with ribs frozen in it, long tusks, fur | [Columbian Mammoth](https://www.flickr.com/photos/amanderson/17526650009) | Core, icicles | 15,776 | 11 |
| Floating Temple, `GodQuadLeg` | Floater | White plates around a bright core, nine fluted gold columns as a lantern, a jet | [Temple of Poseidon](https://www.flickr.com/photos/seligmanwaite/3932071644/) | Core, lantern, jet | 12,698 | 12 |
| Fifth Horseman, `ForbiddenQuadLeg` | Stander | A warhorse's black barding, two scythes, one hoof with a burning shoe | None fetched for the hoof, from general knowledge | Core, shoe, nails | 11,010 | 12 |

Together 148,756 triangles. A leg may have 15 meshes.

**The review sheets** show each leg from three quarters, the front, behind, the outside and as wireframe: [Junk to Riot](quadlegs-1.jpg), [Military to Colossus](quadlegs-2.jpg), [Cataclysm to Forbidden](quadlegs-3.jpg).

**Not in the models:** the flames, sparks, floating shards and ground ring of the approved row. Those are each part's own effect, and Danny's agent makes them.

**Checked:** `lune run models` passes all twelve. Every leg stays inside its block of 26 x 44 x 18 studs. All meshes were sorted with `LegSkin.pieceAt`, and each one bends with the piece it was built for. `tests/walk.luau` passed with the moved knee.

**Not done:** nobody has seen them in Studio, on a phone or next to 31 other mechs yet.
