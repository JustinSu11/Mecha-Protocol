# Armor and shield review

D194 · ee5fa94 · December 22, 2026

I compared the finished and front views of the [seven plates](plates.md), [eight ram plates](rams.md) and [eight shields](shields.md). All 23 fresh exports passed the model check. I would keep 21 as drawn. The two changes below address style recognition.

1. **Outline**. Road Sign's clipped corners, Car Door's broken window and the arch on Blast Door separate the plate silhouettes. The V of Snowplow and the central sword on Judgment read as plows. Road Grader has a deep blade, but Gate Crusher needs more mass at the bottom to read Heavy. The four dark panels on Riot Screen and the hexagonal face of Rampart both read as Big shields.
2. **Machine**. Bull Bar has two visible supports, Mine Plow exposes the springs above its teeth, and the shocks between the two halves of Continent Splitter sell the Braced style. Crowd Breaker's spikes attach through a thick plate. Every shield has a base. The hanger under Satellite Dish makes the tilt believable.
3. **Detail**. The frame, broad panels and little catches on Garage Door show three scales. The grille on Field Plate leaves space around its lamps. Aegis keeps the snakes inside one clean rim and Event Horizon breaks its outer tiles into large shapes. No unwanted creases jump out at this scale.
4. **Scale**. The handles, bolts and brackets set a consistent scale across the rows. Microwave is the most literal prop. Its large pivot and reinforced surround keep it legible as equipment.
5. **Character**. The road sign and Aegis are easy to pick out as standard armor. Light and Thick have clear profiles. The two Cloaked plates differ enough that I would teach that property with the same fade on both. Subwoofer's speaker reads clearly against Microwave. Sanctuary and Untouchable keep distinct fan and bell shapes even when the lights are off. Radar Dome needs a lighter profile.
6. **Originality**. The sword and scales, globe fault and two feather rows translate their themes into actual hardware. Keep the slant of the scales and the different heights of the pans.
7. **Consistency**. The repeated dark backs, wide bevels and restrained glowing seams hold these three families together. I would keep this common construction.

## Changes for Claude

- **Gate Crusher, 1 and 5**. The horns read as a ram, but the outline looks like a flat plaque next to Road Grader. Give it a projecting lower battering edge about one stud deep within the current envelope. Keep both horn tips visible.
- **Radar Dome, 5**. The full sphere reads heavier than the standard shields. Expose a narrower neck by raising the lower lip of the dome half a stud. Keep the circular top and illuminated hatch.

## Five changes from the last review

The five revised sheets pass all seven. Grenadier exposes the narrow tube. Firebloom has the wide petal flare from the side. Hailfire has two fins above the bars. Fireworks Stand has a stepped bank of rockets instead of the lighthouse silhouette. Empty Sky has air between its shorter shroud and sight.

## Seekers and repair beams

I reviewed the [eight seekers](seekers.md) and [eight repair beams](repair-beams.md) at 5e67e02. All sixteen exports passed. Fifteen pass all seven visual checks. One detail request for Wolfpack follows.

1. **Outline**. Bounty Hunter and Fate carry the side eye of a standard seeker. Long Shadow and Fathom have clearly exposed antenna rods above long muzzles. The two Swarms need a closer look in profile. The wide round face of Falconer and the faceted eye on Plague of Locusts read at a glance.
2. **Machine**. The seeker bearings carry both the forward mass and large rear props. The winch on Lifeline lines up with the three guides. Heart of the Mountain and Last Rites hold their emitter cores between thick prongs.
3. **Detail**. The three rows of green facets, the perforated nest, the single paper poster and the six pips each sit on a simpler shell. Phoenix Thread leaves clean space around the busy tapered rings. Keep the tank end of Field Medic plain.
4. **Scale**. The rods, retaining bands and spool ends look substantial next to the shared mount. The very narrow front coil of Long Shadow is supported by a full hoop.
5. **Character**. The two closed tanks on Field Medic and Aqua Vitae read as Pulse. The open mouths of Blacksmith and Lazarus distinguish Surge. The descending ring sizes on Lifeline and Phoenix Thread sell Long beam. **Wolfpack, 1 and 5**. From the side its muzzle reads as one large eye like Falconer. Stagger two outer rows by 0.4 studs while keeping the middle muzzle at 10, so the Swarm pattern shows in profile like Carrion Swarm.
6. **Originality**. The diver, nest, revolver and dice are distinct mechanical choices. The way the peacock, winch and copper still use their own moving highlights keeps them recognizable beyond a paint change.
7. **Consistency**. Keep the shared pivot and double shell. The tracker eye and mender tank do enough to distinguish the families.

## Eighteen replacement wakes

[Script-free model](../../models/effects/PartWakes.rbxm) · [Lune generator](../../models/effects/build_wakes.luau) · [Movement descriptions](../references/effects/parts.md)

Run `lune run models/effects/build_wakes` from the repository root. The package contains a Parts folder. For an asset pass, replace only the Wake attachment under the eighteen matching IDs in ReplicatedStorage.GradeEffects.Parts. Keep any other attachments. In particular, retain Impact on GodSeeker and GodRepairBeam from GodThemes. Apply these Wake attachments after older packages. These offsets belong to the remade models.

| Part | Close beams | Movement |
| --- | ---: | --- |
| Aegis | 4 | White streaks across both eyes |
| Event Horizon | 8 | A wave of heat follows the curved rim from the bead |
| Judgment | 4 | Two pulses in the blade alternate between the pans |
| Continent Splitter | 8 | Four stages of heat rise along each cut |
| Sanctuary | 11 | Highlights travel outward on eleven outer feathers |
| Untouchable | 6 | A rotating trail follows the skirt beneath a double heartbeat |
| Bounty Hunter | 4 | Fire follows the top poster |
| Long Shadow | 3 | Rear blade catches a delayed glint |
| Plague of Locusts | 9 | Three rows of facets pulse outward |
| Carrion Swarm | 6 | A red flash hops around the inner chambers |
| Fathom | 4 | The helmet vents through its four ports |
| Fate | 7 | The six tilted pips count down to one |
| Lifeline | 5 | Five flashes travel along the rope |
| Heart of the Mountain | 4 | Opposed crystal facets pulse |
| Phoenix Thread | 9 | Fire converges on the needle |
| Last Rites | 3 | White and blue tips flicker between the petals |
| Aqua Vitae | 5 | The safe catches two drops as the cap vents |
| Lazarus | 7 | Eyes, seams and mouth brighten in sequence |

Private Studio on blank stands, without the meshes, showed [107 moving beams at full detail](../screens/solo-134/Full185.jpg) and [36 at reduced detail](../screens/solo-134/Lite185.jpg) across all eighteen test copies. Row order follows the table. Each active beam changed width over a third of a second. The narrow glints rely on the neon underneath, so check the assembled weapons before judging overall brightness.

The existing Cycle driver handles every animation. Each keeps two beams at reduced detail. No lights, additional textures, scripts or per-part frame connections are in the asset. I sampled both modes at 60 Hz for three seconds in Lune. All full-detail beams changed width, the other beams stayed still in reduced mode, and the loop closed without position or width drift. Final registration on the imported meshes still needs an asset pass.

## Export results

```text
ok   parts/ForbiddenPlate.glb: 3294 triangles, 5 meshes
ok   parts/ForbiddenRamPlate.glb: 7470 triangles, 6 meshes
ok   parts/ForbiddenShield.glb: 18154 triangles, 5 meshes
ok   parts/GodPlate.glb: 11418 triangles, 5 meshes
ok   parts/GodRamPlate.glb: 5302 triangles, 6 meshes
ok   parts/GodShield.glb: 10702 triangles, 5 meshes
ok   parts/JunkPlate.glb: 2690 triangles, 5 meshes
ok   parts/JunkRamPlate.glb: 6614 triangles, 5 meshes
ok   parts/JunkShield.glb: 4692 triangles, 5 meshes
ok   parts/MilitaryPlate.glb: 4320 triangles, 6 meshes
ok   parts/MilitaryRamPlate.glb: 9084 triangles, 6 meshes
ok   parts/MilitaryShield.glb: 6252 triangles, 6 meshes
ok   parts/RiotRamPlate.glb: 9033 triangles, 6 meshes
ok   parts/RiotShield.glb: 5498 triangles, 6 meshes
ok   parts/SalvagePlate.glb: 2305 triangles, 5 meshes
ok   parts/SalvageRamPlate.glb: 7578 triangles, 5 meshes
ok   parts/SalvageShield.glb: 8066 triangles, 4 meshes
ok   parts/SiegePlate.glb: 4110 triangles, 6 meshes
ok   parts/SiegeRamPlate.glb: 8250 triangles, 6 meshes
ok   parts/SiegeShield.glb: 6874 triangles, 6 meshes
ok   parts/StreetPlate.glb: 4724 triangles, 5 meshes
ok   parts/StreetRamPlate.glb: 4954 triangles, 5 meshes
ok   parts/StreetShield.glb: 6974 triangles, 5 meshes

23 models checked, 0 over a limit or unusable.

ok   parts/CataclysmRepairBeam.glb: 13230 triangles, 6 meshes
ok   parts/CataclysmSeeker.glb: 11494 triangles, 6 meshes
ok   parts/ColossusRepairBeam.glb: 8992 triangles, 6 meshes
ok   parts/ColossusSeeker.glb: 9816 triangles, 6 meshes
ok   parts/ExtinctionRepairBeam.glb: 12426 triangles, 6 meshes
ok   parts/ExtinctionSeeker.glb: 12212 triangles, 6 meshes
ok   parts/ForbiddenRepairBeam.glb: 15076 triangles, 6 meshes
ok   parts/ForbiddenSeeker.glb: 13392 triangles, 6 meshes
ok   parts/GodRepairBeam.glb: 11614 triangles, 6 meshes
ok   parts/GodSeeker.glb: 11926 triangles, 6 meshes
ok   parts/MilitaryRepairBeam.glb: 10102 triangles, 6 meshes
ok   parts/MilitarySeeker.glb: 12148 triangles, 6 meshes
ok   parts/SiegeRepairBeam.glb: 10034 triangles, 6 meshes
ok   parts/SiegeSeeker.glb: 9346 triangles, 6 meshes
ok   parts/WarlordRepairBeam.glb: 22064 triangles, 6 meshes
ok   parts/WarlordSeeker.glb: 10466 triangles, 6 meshes

16 models checked, 0 over a limit or unusable.
```
