# Spider legs

**Claude built all 24 spider legs on 2026-12-22. [Look at them here](spiderlegs.md).** What follows is the older plan.

**Changed on 2026-12-22:** Justin chose [Mech Revolution's spider legs](../references/mech-look/README.md#spider-legs) as the base. So the joint layout below, with its second knee, no longer applies. The paint table still does.

This is the next family for Danny after the [approved quadrupeds](../references/mech-look/README.md). Keep the long tapered shell, black articulated frame, paired rods and small cuff from the approved row. The crawler needs two visible bends and a narrow point of contact to distinguish its stride from the quadruped. Keep the second knee exposed through the seam between the two lower shells.

## Joint layout

Build in the resting pose in [LegSkin.SHAPES](../../src/shared/LegSkin.luau), with the same four moving pieces the client already recognizes. These points are in block space, right and up, with zero depth. Use the corresponding X and Z values in Blender.

| Piece | From | To | What moves with it |
| --- | --- | --- | --- |
| Thigh | −15, 0 | 3, 14 | Hip bearing, short upper shell and paired pistons |
| Mid | 3, 14 | 10, −1 | Upper knee bearing and long blade that rises above the knee |
| Shin | 10, −1 | 12.4, −16 | Second bearing, lower armor and cuff |
| Foot | 12.4, −16 | 13, −20 | Ankle collar and single claw |

Use the shared kit’s shell, plating and chip functions. Keep the bearing circles round. If the full blade needs more space, propose a coordinated block and pivot change before swapping meshes. Hold all new effects for the set rule. The theme comes through paint and finish. The older accessory descriptions in the effects list are outside this geometry pass.

## Starting paint

These are proposed swatches in primary, secondary and accent order. All use dark steel for exposed joints. Keep wear on edges and use the grade cuts in the kit.

| Part | Source and material | Paint |
| --- | --- | --- |
| Rebar Crawler | Weathered reinforcing steel and old formwork | `#6f4836` `#6a7565` `#c48b49` |
| Rake Crawler | Worn orchard rake with chipped enamel and bare tines | `#527358` `#898879` `#e2af58` |
| Alley Crawler | City drain cleaner in blue municipal enamel | `#326586` `#53606a` `#e9d79c` |
| Picket Crawler | Riveted crowd barrier with reflective yellow trim | `#414759` `#737e89` `#e6bb43` |
| Recon Crawler | Desert survey optics in matte sand and graphite | `#a79372` `#514f48` `#a5d2ce` |
| Trench Crawler | Excavator bucket in worn oxide primer and steel | `#874c34` `#625f5b` `#dbb570` |
| Warband Crawler | Burnished parade armor with a red lacquer finish | `#602532` `#37303a` `#c49d5e` |
| Goliath Crawler | Shipyard gantry in navy paint and brushed zinc | `#253b52` `#71818e` `#da8235` |
| Plague Crawler | Chemical scrubber in dark ceramic and chartreuse enamel | `#30352b` `#635f42` `#b8cf42` |
| Last Swarm | Amber insect wing cases over smoked titanium | `#9b5b24` `#44302b` `#ffd681` |
| Seraph Crawler | Pearl porcelain with a cool silver edge | `#d6e1e7` `#76849f` `#af8ce1` |
| Nightmare Crawler | Black glass and deep red surgical enamel | `#191625` `#49374f` `#f14b58` |

## Acceptance checks

Render the four anchor grades under the approved row with the same camera and lights. Compare Colossus with Hanging Mountain in default and identical player paint. Check the two knees in silhouette from the side and at 250 studs. Check ground contact and clearance as three neighboring legs fan out, then repeat the climb after removing a leg. Validate all exports with the model checker before handing off the family.
