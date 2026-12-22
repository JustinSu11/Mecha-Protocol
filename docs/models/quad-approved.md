# Quadrupeds rebuilt from the approved row

Use [the new twelve](../references/mech-look/twelve-legs.jpg) and [the four approved grades](../references/mech-look/rarity-row.jpg). This review replaces the recommendations in [the first review](quad-review188.md), which covered the rejected models. Keep this second silhouette and its uncluttered faces across the family.

## Seven checks

1. **Outline.** The high point above the knee, the gap under the thigh and three splayed toes read as a bent leg even in the dark grades. The sideways stance now matches the row.
2. **Machine.** The exposed round knee and paired piston rods follow the load from the hip into the long shin. The exported knee cap lines up with the proposed pivot to within 0.05 studs. The hip and ankle still need the movement check below.
3. **Detail.** The long blade, split armor, small bolted joint and edge wear give the three scales. Keep clean spans between seams. Retire the earlier suggestions for projecting clamps, teeth, tusks and columns.
4. **Scale.** The foot is small against the blade and the two rods are slender against the thigh. Keeping the same proportions and uniformly scaling the shape preserves that relationship.
5. **Character.** The different finishes carry the themes. Grade neighbors are easiest to confuse where both paint and aura have similar values. The comparisons below are the ones to watch in motion.
6. **Originality.** The approved project row supplies the geometry. The palette and worn panels tie it to the yard. No borrowed emblems or external model pieces are needed.
7. **Consistency.** All twelve share the same stance, bearing and cuff. The next cross-family test pairs a crawler with this leg in the same paint. A blind comparison still needs a second family.

## Grade comparisons

| Pair | Read in the new sheet |
| --- | --- |
| Sawhorse and Scaffold Leg | The missing panel and contrasting patch separate the rust-and-blue leg from the cleaner yellow shell. |
| Fire Hydrant and Roadblock | The red body and brass bearing stand apart from the pale body with an orange cuff. |
| Gun Emplacement and Siege Tower | Olive and slate separate them. The pale and red bearing centers are a useful second cue up close. |
| War Elephant and Hanging Mountain | The warm ember trail and cool green plume both leave the knee visible. |
| Tectonic Leg and Mammoth Leg | The dark cracked shell gives way to bright open seams and the first ground ring. Check Tectonic against War Elephant too, since both run hot red. |
| Floating Temple and Fifth Horseman | The blue-white flame and gold edge contrast with pale green smoke over dark armor. Compare Temple with Mammoth on phone where both lose their rings and shards. |

## Export and pivot check

Rebuilt the twelve scripts from c73c1ab with Blender 4.5.18 and checked the GLBs with `lune run models`. All passed. In Y-up coordinates the cap center on the shin is (−2.14, 7.88, 0). The center of the bounds of the claw vertices within 0.11 studs of the floor is (14.53, −21.47, 0).

The proposed [joint change](https://github.com/JustinSu11/Mecha-Protocol/pull/806) at eeb32be puts the hip at (−20, 0) and ankle at (13, −11.7). Applying the kit’s uniform transform to HIP and ANKLE gives (−17.19, 0) and (12.19, −13.62). The hip pivot is at the block edge. The difference may be deliberate. Check whether the bearing swings away from the mount or the ankle slides during a deep bend before changing any geometry. A 45° rotation around the proposed hip moves the bearing center about 2.15 studs relative to a rotation about the bearing itself.

The reference flames are rendered. Wait for the paired mesh and joint swap to check four War Elephants and four Floating Temples walking, turning, jumping and landing. Compare their light from 250 studs on desktop and phone. The new set rule is pending, so hold additional effects.
