# How mechs look

On 2026-12-22 Justin pointed at the Roblox game Mech Revolution: that is how mechs should look, without its prebuilt mechs, and with rarity showing on the parts through auras and other effects. Claude showed one leg in four grades, and Justin said that row is exactly what they want:

![One leg as Junk, Military, Warlord and God](rarity-row.jpg)

These are test renders in Blender, not models from the game.

Later that day Claude built all twelve quadruped legs from that row. Justin said they are good, and that **all the parts should follow that direction**:

![The twelve legs, Junk at the top left to Forbidden at the bottom right](twelve-legs.jpg)

So this is the look for every type of part, not only legs. The flames and rings here are rendered, too.

**Where to look:** the [store page](https://www.roblox.com/games/110794672790515/Mech-Revolution) and the [developer's demo](https://www.youtube.com/watch?v=pxA_pkeiqNA), with a white mech at 3:48 and a dark green one at 2:56. Take the kind of shapes from it. Never copy a mech, name or marking.

## Every part

This list is Claude's reading of the game and of the row.

- **Long shells.** One or a few long, tapered armor shells give the outline. On a leg, the shin is one blade that rises above the knee.
- **Black joints.** Round hubs, pistons and struts are dark metal and stay visible between the shells.
- **Low and wide.** Legs reach out sideways and the body hangs low between them.
- **Two colors and one accent.** The accent is a band or a small mark, never a third big area.
- **Calm surfaces.** Detail sits at the joints and seams.
- **A theme of its own** for every part, as before. It shows in the colors, the materials and the glow. Don't bolt objects such as tusks or saw blades onto the shells: Justin turned down legs that had them on 2026-12-22.
- **The approved shape stays whole.** Scale it evenly, and change the block to fit it, never the other way around.

## Spider legs

Justin on 2026-12-22: use Mech Revolution as the base for the spider legs, because it has good ones. Look at the white mech from the front in the first picture of the [store page](https://www.roblox.com/games/110794672790515/Mech-Revolution), and from close by in the [demo at 3:48](https://www.youtube.com/watch?v=pxA_pkeiqNA&t=228s). Claude's reading of them:

- **One knee.** A short, arched thigh goes up and out to a black round knee. There is no second knee.
- **One long blade** covers the whole lower leg. It starts in a point well above the knee, swells just below it and curves down to the ankle.
- **A black, round ankle** between two small colored plates, far outside the body.
- **The body hangs low** between the knees.

Claude's sample has these, with one sharp tip as the foot, so its outline differs from the quadruped leg, which had three claws until Justin asked for a pointed foot there too. Justin approved it the same day, together with a second one, a thin high arch, and wants both in every grade:

![Claude's sample as Junk, Military, Warlord and God](spider-sample.jpg)

[All 24 of them](../../models/spiderlegs.md), twelve of each shape, have a design of their own.

## Twelve different designs in every type

Justin said on 2026-12-22 that the legs of one type need a lot of different designs, so they don't look copied and pasted. Then Claude showed twelve plain legs, and Justin said **yes, all the parts should follow this direction**. So this goes for every type of part:

![Twelve plain legs in plain grey, each with its own thigh, knee and shin](twelve-designs-grey.jpg)

- **Types share the shells, the joints and the finish, never the outline.** Justin turned down the first plain legs because they looked like the quadruped leg made straight.
- **The twelve of a type share the joints and the job, never the design.** Give each its own main shapes: where the weight sits, how the shells are cut, what the joint guards look like. New colors on the same shape aren't enough.
- **Check it in grey.** Render all twelve in one flat grey, without effects. If two of them can be mixed up, change one (Claude's way to check).
- **Still nothing bolted on.** The design comes from the shells and the machinery themselves.

## What the grade adds

The row shows grades 1, 5, 7 and 11. The steps between them are Claude's choice.

| Grades | Shells | Light and aura |
| --- | --- | --- |
| Junk | Mismatched colors, patches, missing pieces, many chips | None, or a loose spark |
| Salvage, Street | Fewer patches and chips with each grade | None, or a loose spark |
| Riot, Military, Siege | Whole, clean steel, a few chips on edges | One small light |
| Warlord, Colossus, Cataclysm | Dark, cut into segments | The seams glow, with a light aura and embers |
| Extinction, God, Forbidden | Plates float off a bright core, nearly no wear | Full aura, floating shards, sparks and a ring on the ground |

The ring belongs to legs, because a gun can sit anywhere on a mech (Claude's choice). The aura never hides the shape, and parts of one [set](../effects/sets.md) share it.

## What to build with

`models/kit/shell.py` has the shells, the seams, the floating plates and the chips. Use it for every new or remade part, so both agents' parts match.
