# Parts remade from the parts guide

On 2026-12-22 Justin asked for the current parts to be made again from scratch with the [part direction guide](../references/part-direction/README.md), without looking at the old ones. They approved these six the same day: "A lot better, go ahead". On 2026-12-23 they decided that [grades 1 to 6 look like their name](../DESIGN.md#part-grades), without themes and effects, so Water Heater, Turbo Fan and Longbow below get made again and don't go into the game. The game models and everything below are Claude's work and choices.

![Approved preview, the game model up close, and the plain game model, from the same cameras](remakes.jpg)

| Part | Design | What moves | Triangles, on every mech / up close |
| --- | --- | --- | --- |
| Water Heater, `JunkThruster` | A gas water heater on its side, torn open | Only fire, sparks and steam | 9,107 / 45,089 |
| Turbo Fan, `StreetHoverPad` | A truck turbocharger laid flat | Its wheel spins, marked `Fan` | 9,171 / 50,909 |
| Longbow, `MilitaryCannon` | A gun whose recoil two spring bows catch | The barrel and the strings slide half a stud, like a breath | 9,130 / 38,329 |
| Skullcracker, `WarlordRamPlate` | The brow armor of a war elephant around a cracked boss | Nothing. The heat in the cracks swells and sinks | 9,111 / 61,535 |
| Solar Flare, `CataclysmEmp` | A small sun between the magnets of a reactor | Burnt tiles circle, and loops of plasma turn with them | 8,996 / 65,126 |
| Sun Disc, `GodWheel` | White stones float around a golden sun wheel | The gold blades breathe. The arm stays still while the wheel rolls | 9,014 / 67,323 |

Each has 6 meshes. The [Studio notes on the parts made from scratch](from-scratch.md#their-effects-in-the-game) apply here too: two models for each part, point colors instead of textures, and glows that start paler or pinker than they should look by day.

## How they are built

- `models/kit/remake.py` makes the preview and the game model from one script. A part is made of nodes with more colors than a game model may have meshes. `MESHES` in each script says which nodes and colors go into which mesh, and the points keep the colors.
- **Pieces that move** get a mesh of their own with a name the game knows: `.Fan` spins on a hover pad, `.Fork` stays still on a wheel, and `.Slide` and `.HaloA` belong to the part's scene.
- **It has to fit its block.** `finish` squeezes a part that is too big and prints by how much. A wheel that turns is squeezed the same on both of its axes (`round`), or it would wobble like an egg.
- **`ornament` nodes** only show close up. Without that, the plain wheel spent its triangles on trims and its hub fell apart.
- `SHADES` in a script gives a glow its bright and dark places, such as the clouds on the sun.

## Their effects

`src/shared/RemakeScenes.luau` has one scene for each, `src/shared/SceneTools.luau` has what the scenes share, and `src/client/ShowpiecePlayer.luau` plays them. `tests/remakeScenes.luau` plays them with the real client code.

**Different from the preview:**

- The Turbo Fan and the Longbow are 7 to 12% smaller, and the Skullcracker is 12% flatter, because the previews were bigger than their blocks. The Sun Disc is about a quarter narrower. From the side it looks the same.
- The pattern on the sun and the light behind the wheel don't flow, because point colors can't. The stones of the Sun Disc don't breathe one by one, and the small fan in the snout of the Turbo Fan stands still.
- The edges of the burnt tiles are copper and don't glow, because the glow is one mesh that stands still.
- While the tiles of the Solar Flare circle, they pass up to about a stud in front of the faces of its block.

**The other movement parts** went through the review loop that Justin asked for on 2026-12-22 ("a loop that will review and approve the part remakes"), and follow the same rules. Their ideas are in the first lines of each script in `models/parts/`.

**The guns and blades** went through the same loop. 43 of them passed on 2026-12-22: 10 cannons, 11 machine guns, 11 flak guns and 11 blades. They keep their name, grade and job, and each has an idea of its own, which its script in `models/parts/` names.

![The game models of the 43 guns and blades up close, with their effects, in the browser](remade-guns.jpg)

- Their effects are in the `Remake...` files for cannons, machine guns, flak guns, blades and the two Forbidden guns in `src/shared/`.
- **Two parts reach past their block:** the ring of World-Breaker (`ForbiddenCannon`) by up to 3.8 studs, and the masks of Endless Scream (`ForbiddenMachineGun`) by up to 3.2. Pressed into the block, they lost their outline. This is Claude's choice.
- **What stands still in the game:** the saw chain of the Sawmill and the chain of darts of the Arrow Storm, because each part has 6 meshes and a piece may not jump back.

**The punching arms** of grade 7 to 12 are the fists of those grades, remade as whole arms with a shoulder, an elbow and a hand. Justin approved the Meteor arm (`ExtinctionFist`) on 2026-12-22, and the review loop passed the other five.

- An arm has 10 to 15 meshes, named after the piece they bend with, such as `Primary.Fore`. `build.py` also writes `<ID>Left` and `<ID>LeftFull`, the mirror image for the left side of a mech.
- **The effect bends too.** `hangs` in a scene says on which piece something sits, and `ShowpieceKit.mirror` turns the scene around for the left arm.
- **Not done:** no arm was seen in Studio yet, and the frame rate with 32 mechs with two arms each isn't measured.

The [ram plates, shields, EMP and blink parts](remakes-defense.md) have a page of their own.

**Seen in Studio by day, in a local copy:** the first six and eleven more. Belts, wheels, fans, flames and shots work. Gold looks like mustard, pale steam and thin air can't be seen, and lamps that take turns have to go dark themselves (`tint` of a scene). **Not done:** a phone, and the frame rate with 32 mechs in these parts.

A scene only plays once the part's `Full` model is in the place, so an old model never gets a new effect.
