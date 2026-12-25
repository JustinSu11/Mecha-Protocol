# How the yard looks

The yard is the round place in the middle of the hangar, where everyone waits until the match starts ([giant-bay.md](giant-bay.md#the-yard)). Justin approved its look on 2026-12-24 ("Yes, use it", on the picture below). It takes the pictures, the colors and the rules of [hangar-look.md](hangar-look.md), so bays and yard look like one place. Everything below is Claude's choice unless it says otherwise.

![The gates from the yard, the way out of a dock, and the stage, rendered in Blender](yard-look.jpg)

In the picture the screens show a painted fight and sample text. In the game the pieces only carry dark glass so far, and the code that shows something on it is **not built yet**. The picture also has stairs at the stage. They are left out, because pilots stay on the deck and stairs would lead nowhere.

## References

| Taken from | What for |
| --- | --- |
| [MechWarrior 5: Solaris Showdown](https://store.steampowered.com/app/2782050) | An arena for mechs as a show: floodlights over the walls, signs, screens |
| [The screens over the ice in Little Caesars Arena](https://www.sportsvideo.org/2017/07/21/little-caesars-arena-taps-daktronics-to-design-seamless-centerhung-display/) | One block of screens in the middle that every seat can see, with a strip for text below |
| [The markings of an airfield](https://www.faa.gov/Air_traffic/publications/aim_html/chap2_section_3.html) | A yellow line that leads the way, two unbroken and two broken lines where a vehicle leaves its place, white edges on the road |
| [DESIGN.md](../DESIGN.md) | The hangar is the prison block around the yard, so guards watch it from towers |

## Rules

1. **The gates are the skyline.** Every gate has a white frame with orange clamps, armor beside it, and its number on a sign 206 studs wide. Guard towers and floodlights take turns on the piers between the gates, 16 of each. They take the place of the watch towers, the fence and the power works that stood on the old roof, which go to `HangarLeftovers`.
2. **A plain part behind every model.** No model is solid. Mechs stop at the plain parts of [giant_yard.luau](../../models/map/giant_yard.luau), which become unseen. A model that is taller than a stud needs one, and [a test](../../tests/yardLook.luau) fails without it. Crash barriers are the only exception, because mechs step over them.
3. **Nothing on the ground is a stud high,** because mechs stand on the plain floor under it. The painted lines lie 0.4 to 0.7 studs over the ground, so they don't flicker from the far side.
4. **The paint tells mechs where to go:** the number of the bay on the ground in front of its gate, a yellow line from there to the road, white rings around the yard, and a road with yellow and black edges.
5. **What hangs over a gate can vanish.** The beam with the sign, the digits and the roof carry the tag `Overhead`, so the game can hide them for a pilot whose mech is taller than the gate. The towers don't.
6. **The stage is the middle.** It has eight sides and four screens of 520 by 292 studs, which look at bays 1, 9, 17 and 25. Below each one is a strip for text of 460 by 34 studs, named `StageStrip`.
7. **Real mechs are the targets.** The game builds them in the painted rings beside the round targets.
8. **Shadows only out in the yard.** The sun has to shine over the gates into the bays, so nothing on them throws a shadow.
9. **The screens show the lobby's top performers.** Justin decided on 2026-12-24 that not every mech gets up there, only "top performers in the lobby based off of their stats". Three pilots who aren't in a match take turns of 12 seconds, the best K/D first. Whoever has fewer than 5 fights comes after the others, and nobody gets there without having destroyed a mech. The mech turns around once, with its pilot's name and stats beside it ([mechs.jpg](../screens/yard/mechs.jpg)). The strips say when the next match starts and how many pilots are in ([strip.jpg](../screens/yard/strip.jpg)). While a fight is on, the screens show its scores instead ([scores.jpg](../screens/yard/scores.jpg)): the five best squads, each with a line as long as its score, and a destroyed squad crossed out. The strips then say how long the fight still lasts and how many mechs are left. The final scores stay until the results close. That K/D decides, the three, the 5 fights, the 12 seconds, the five squads and the strips are Claude's choices. Once matches run on their own servers, the hangar's server doesn't know their scores, so the top performers stay on the screens until those servers send them.

## Files

- [yard_kit.py](../../models/map/yard_kit.py) models the pieces, and its `layout()` says where each one goes. `python yard_kit.py -- <folder>` writes a `.glb` for each piece, and `yard_pieces.luau`.
- [yard_look.luau](../../models/map/yard_look.luau) puts them in front of the plain parts in Studio. `giant_ring.luau` calls it once the yard stands. [look_kit.luau](../../models/map/look_kit.luau) has what it shares with the bays.
- [bay_textures.py](../../models/map/bay_textures.py) draws the ground (`yard`). All other pictures are those of the bays.
- [YardShow.luau](../../src/server/YardShow.luau) picks the top performers, and [YardScreens.luau](../../src/client/YardScreens.luau) draws them on each device. A screen only gets a `Turn` from [the shared module](../../src/shared/YardShow.luau), so its source can change.
- [yard_far.py](../../models/map/yard_far.py) makes the backdrop for weak phones and takes its picture.
- [bay_upload.py](../../models/map/bay_upload.py) packs the meshes together with those of the bays.

## Numbers

The yard has 847 pieces and about 551,000 triangles in 53 different meshes, the largest with under 5,000. It stood in Studio for the first time on 2026-12-24, in a local copy. Its frame rate is **not measured yet**.

## Weak phones

Roblox draws nothing whose box is more than [500 studs away at graphics level 1, 800 at level 2, 1,200 at level 3 and 1,600 at level 4](https://topofgames.org/news/roblox-raises-minimum-draw-distance-to-500-studs-across-all-devices). Terrain is cut off the same way. In Studio on 2026-12-24 the yard was an empty blue plain at level 1, with only the big screens in it. A mesh part can't be larger than 2,048 studs, so the trick of the bays (large meshes whose box is always around the camera) doesn't reach across a yard of 6,400.

So [yard_far.py](../../models/map/yard_far.py) makes a far backdrop: the fronts, the halls behind them, the stage, the targets and the ground as the simplest shapes there are, 1,202 triangles in three meshes. A `SpecialMesh` has no such size limit. A speck in two corners makes the box of each one as wide as the whole hangar, so it is drawn on every device.

- **One picture for all of it.** The script photographs the real pieces, straight on and without light, so far and near look alike.
- **It hides just inside the plain parts,** on every graphics level. After changing a size of the bays or the yard, render the yard with the backdrop in pink and look for pink.
- **What hangs over a mech is a piece of its own,** with the tag `Overhead`.
- **The digits over the gates are ten meshes of the same kind,** cut out along their outline, because Roblox ignores the holes in the picture of a `SpecialMesh`. Every device shows these, near and far. Before that, the signs were blank from 500 studs on at level 1. Text on a part didn't show from there either (both tried in Studio on 2026-12-25).
- **Mechs that are too far away still vanish.** No backdrop can fix that.

The trick was tried in Studio on 2026-12-24 with a mesh of the lift, blown up to 6,400 studs. At level 1 it is drawn in all eight directions while the camera is inside its box, and not at all once the box starts 700 studs over the camera. The backdrop itself was seen there on 2026-12-25, at levels 1 and 3: a closed ring without holes, and the far bays look like the real ones. On smooth plastic its ground mirrored the sun with a hard edge to the near ground, so it is plaster now. The big screens show their text and mech from about 1,050 studs at level 1, and are black from 4,070. The ten digits show over every gate in sight at levels 1, 3 and the highest. **No real phone has shown any of this yet.**
