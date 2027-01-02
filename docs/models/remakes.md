# Parts remade from the parts guide

On 2026-12-22 Justin asked for the current parts to be made again from scratch with the [part direction guide](../references/part-direction/README.md), without looking at the old ones. They approved these six the same day: "A lot better, go ahead". On 2026-12-23 they decided that [grades 1 to 6 look like their name](../design/parts.md#part-grades), without themes and effects, so Water Heater and Turbo Fan below get made again and don't go into the game. The first Longbow is gone, and [its new version](#guns-and-blades-of-grades-1-to-6) is a plain army cannon. The game models and everything below are Claude's work and choices.

![Approved preview, the game model up close, and the plain game model, from the same cameras](remakes.jpg)

| Part | Design | What moves | Triangles, on every mech / up close |
| --- | --- | --- | --- |
| Water Heater, `JunkThruster` | A gas water heater on its side, torn open | Only fire, sparks and steam | 9,107 / 45,089 |
| Turbo Fan, `StreetHoverPad` | A truck turbocharger laid flat | Its wheel spins, marked `Fan` | 9,171 / 50,909 |
| Skullcracker, `WarlordRamPlate` | The brow armor of a war elephant around a cracked boss | Nothing. The heat in the cracks swells and sinks | 9,111 / 61,535 |
| Solar Flare, `CataclysmEmp` | A small sun between the magnets of a reactor | Burnt tiles circle, and loops of plasma turn with them | 8,996 / 65,126 |
| Sun Disc, `GodWheel` | White stones float around a golden sun wheel | The gold blades breathe. The arm stays still while the wheel rolls | 9,014 / 67,323 |

Each has 6 meshes. The picture still shows the first Longbow. The [Studio notes on the parts made from scratch](from-scratch.md#their-effects-in-the-game) apply here too: two models for each part, point colors instead of textures, and glows that start paler or pinker than they should look by day.

## How they are built

- `models/kit/remake.py` makes the preview and the game model from one script. A part is made of nodes with more colors than a game model may have meshes. `MESHES` in each script says which nodes and colors go into which mesh, and the points keep the colors.
- **Pieces that move** get a mesh of their own with a name the game knows: `.Fan` spins on a hover pad, `.Fork` stays still on a wheel, and names such as `.Slide` and `.HaloA` belong to the part's scene.
- **It has to fit its block.** `finish` squeezes a part that is too big and prints by how much. A wheel that turns is squeezed the same on both of its axes (`round`), or it would wobble like an egg.
- **`ornament` nodes** only show close up. Without that, the plain wheel spent its triangles on trims and its hub fell apart.
- `SHADES` in a script gives a glow its bright and dark places, such as the clouds on the sun.

## Their effects

`src/shared/RemakeScenes.luau` has one scene for each, `src/shared/SceneTools.luau` has what the scenes share, and `src/client/ShowpiecePlayer.luau` plays them. `tests/remakeScenes.luau` plays them with the real client code.

**Different from the preview:**

- The Turbo Fan is about a tenth smaller, and the Skullcracker is 12% flatter, because the previews were bigger than their blocks. The Sun Disc is about a quarter narrower. From the side it looks the same.
- The pattern on the sun and the light behind the wheel don't flow, because point colors can't. The stones of the Sun Disc don't breathe one by one, and the small fan in the snout of the Turbo Fan stands still.
- The edges of the burnt tiles are copper and don't glow, because the glow is one mesh that stands still.
- While the tiles of the Solar Flare circle, they pass up to about a stud in front of the faces of its block.

**The other movement parts** went through the review loop that Justin asked for on 2026-12-22 ("a loop that will review and approve the part remakes"), and follow the same rules. Their ideas are in the first lines of each script in `models/parts/`.

**The guns and blades from grade 7 up** went through the same loop. There are 22: six machine guns, six blades, and five each of the cannons and flak guns. They keep their name, grade and job, and each has an idea of its own, which its script in `models/parts/` names.

![The game models of the 22 guns and blades from grade 7 up, with their effects, in the browser](remade-guns.jpg)

- Their effects are in the `Remake...` files for cannons, machine guns, flak guns, blades and the three Forbidden weapons in `src/shared/`.
- **Two parts reach past their block:** the ring of World-Breaker (`ForbiddenCannon`) by up to 3.8 studs, and the masks of Endless Scream (`ForbiddenMachineGun`) by up to 3.2. Pressed into the block, they lost their outline. This is Claude's choice.
- Reality Cutter (`ForbiddenBlade`) had no model before. It is the Zero Hour blade that Justin saw on 2026-12-22 as "A sword at the very moment it breaks", built again for its block: the stopped clock now lies flat around the root of the blade.
- **Seen in Studio by day, in a local copy:** all of them. They shoot from the end of the barrel, hit, and turn with the mech.

## Guns and blades of grades 1 to 6

![The 24 game models of grades 1 to 6: a row for each grade from Junk to Siege, with its cannon, machine gun, flak gun and blade](remade-guns-low.jpg)

No themes and no effects: Justin decided on 2026-12-23 that these [look like their grade's name](../design/parts.md#part-grades), and approved the look on a sample of missile launchers and thrusters. Each script uses the colors and the signature pieces of its grade from `models/kit/tier_junk.py` to `tier_siege.py`. The first versions had themes, such as a crossbow as a cannon, and are gone.

A type has the same outline in all six grades, so that players know it at once. Only the material, the way of joining, the thickness and the wear change. The outlines are Claude's choice:

| Type | Outline |
| --- | --- |
| `Cannon` | One long, thick barrel over more than half of the length with a muzzle brake, a wide armored receiver at the back, two recoil cylinders beside the barrel |
| `MachineGun` | A bundle of thin barrels held by two discs, a slim receiver, a drum or box of ammunition with a belt that shows |
| `Flak` | Two short, thick barrels side by side that end in wide flash cones, a clip of big shells above and below |
| `Blade` | One long, solid cutting edge of bare steel, brighter than the rest, a thick back, a clamp at the root |

Each has one model of 8,961 to 9,034 triangles in 5 meshes, for close up and for far away. **Seen in Studio by day, in a local copy:** all of them. They face forward, fit their block, shoot from the end of the barrel and hit.

## Weapons on the left of a mech

Cannons, machine guns, flak guns, missile launchers, seekers and repair beams are held on one side only, so on the left of a mech they would hang upside down. A script with `LEFT = True` also writes `<ID>Left` and, from grade 7 up, `<ID>LeftFull`: the mirror image, which the game shows there. `readable` in `models/kit/kit.py` keeps numbers the right way round. All of grades 1 to 6 have it, the ten above that look wrong upside down, and all 12 wings (`Barrel.isMirrored`). Until a mirror image is in the place, that weapon hangs there as before. The first set was mirrored from the uploaded models themselves, not built again, because the kit had changed since: small Siege rivets lost their black washer.

## Punching arms

![The game models of the twelve arms: grades 1 to 6 on top, 7 to 12 below with their effects](remade-arms.jpg)

These are the fists of all twelve grades, remade as whole arms with a shoulder, an elbow and a hand. Justin approved the Meteor arm (`ExtinctionFist`) on 2026-12-22, and the review loop passed the others. The arms of grades 1 to 6 look like their grade's name and have no effect, like the guns above. All six share one outline: a drum with a pauldron at the shoulder, a slim upper arm, a forearm that gets much wider toward the wrist, and a huge fist with four fingers and a thumb.

- An arm has 7 meshes in grades 1 to 6 and 10 to 15 above, named after the piece they bend with, such as `Primary.Fore`. `build.py` also writes the mirror image for the left side of a mech.
- **The effect bends too.** `hangs` in a scene says on which piece something sits, and `ShowpieceKit.mirror` turns the scene around for the left arm.
- **Seen in Studio by day, in a local copy:** all twelve. They punch and hit from both sides, and the pieces and glows stay together while they bend. Earthshaker and Final Blow reach up to 1.5 studs past their block.
- **Not done:** night, a phone, and a target that moves. The frame rate with 32 mechs with two arms each is in PR 893.

The [ram plates, shields, EMP and blink parts](remakes-defense.md) have a page of their own. The [cloaking parts](cloaks.md) have one, too.

**Seen in Studio by day, in a local copy:** the first six and eleven more. Belts, wheels, fans, flames and shots work. Gold looks like mustard, pale steam and thin air can't be seen, and lamps that take turns have to go dark themselves (`tint` of a scene). **Not done:** a phone, and the frame rate with 32 mechs in these parts.

A scene only plays once the part's `Full` model is in the place, so an old model never gets a new effect.
