# The six crates

Request D80 in [HANDOFF.md](../HANDOFF.md). The rules are under [Crates](../DESIGN.md#crates). Danny's agent chose the look on the
[concept sheet](crate-directions.png), so that sheet is step 1 of the Design Spec Method for these models, and this page is step 2.
Claude built all six from it in the kit, as one type.

Build them, with the review pictures:

```
blender --background --factory-startup --python models/kit/case.py -- <out folder>
```

Add `check` at the end to only build and export. Each crate writes two models, because its lid moves when it opens:
`crates/<ID>.glb` is the body, with its origin at the bottom middle, and `crates/<ID>Lid.glb` is the lid, with its origin at
its hinge. The ID is the crate's in the game, such as `Warden`.
The front faces game −Z, like every part.

[Review sheet](crates-sheet.jpg): the six closed in one camera, the same six open, a shuffled 24 × 16 grayscale row on the dark
Contracts plate (left to right: Rustbox, Lockbox, Kingpin, Warden, Doomsday, Contraband) and the closed renders on shop cards.
[Open side views](crates-open-side.jpg) of the three cases that round 2 changed show the lids clear. The transparent renders
for the shop and the rewards are in [crates/](crates/).

## Spec

Sizes are the outside limits in studs, wide × high × deep, counting the handle and feet. The build stops with `CASE FAIL` when
a crate leaves its block. Colors are Primary, Secondary, Accent and Glow. Hardware and Detail are the kit's dark steel.

| Crate | Size | Colors | Pieces | What opens |
| --- | --- | --- | --- | --- |
| Rustbox | 12 × 8 × 8 | `#bd6338` `#ffd390` `#423732` `#98deff` | Folded body on two skids, four dark corner posts, a riveted front plate with a vent and a lit gauge, two latches, three hinge knuckles. The cream lid is chipped at its raised middle. The handle stands on two brackets, with a gap under the grip. | The lid turns up 72° around the back hinge. |
| Lockbox | 11 × 10 × 8 | `#3379bc` `#152e51` `#abd9f3` `#ffffff` | An octagonal case on two skids, bolted clamp pads on both sides, a dark frame round the door, four bolts on the back. The door carries a pale wheel with four spokes and a recessed blue hub. | The door swings out 105° around the hinge on its right. |
| Warden Crate | 12 × 10 × 9 | `#e4e1cb` `#333b50` `#e6972d` `#ffef99` | Two porcelain towers with dark bands, an amber lamp each, on a dark base. The dark block between them stays below their shoulders. The gate is three thick bars with collars and an amber cross bar with its lock. | The gate slides up 6.5 studs between two rails. |
| Doomsday Crate | 10 × 10 × 10 | `#642039` `#271c34` `#ff5c35` `#fff799` | A drum, narrow in the waist, with two thick hot rings and dark end caps, on two skids. A seat sits ahead of the drum with a lit floor and a dark frame round it. The door over it is a stepped plate with a glowing triangle. | The door drops forward 100° around its bottom edge and shows one lit recess. |
| Contraband Crate | 12 × 8 × 9 | `#269a9c` `#0e2640` `#9effe6` `#e5ffff` | A swept shell whose ends taper, with a bolted rib near each end. One heavy strap lies on the shell from the upper left shoulder to the lower right bevel, split at the glowing seam, with a small hexagonal lock where it crosses. | The top shell turns back 70° around a hinge behind the seam. |
| Kingpin Crate | 12 × 10 × 9 | `#663b9b` `#231f40` `#ffc758` `#fff6c0` | A violet vault with gold corner bevels. Its front is a gold crown with three points, the tallest in the middle, and deep valleys. A dark plate, a gold diamond and a glowing diamond lens sit inside it. Three knuckles make a hinge across the back. | The lid turns up 70° around the rear hinge, clear of the body and the corner bevels. |

Every crate has a glowing floor inside, which shows only when it is open, so the opening has light to come out of.

The sizes, swatches and shapes are Danny's agent's. These details are Claude's own choices: the hinge sides and angles, the
skids, the glowing floors, the Lockbox's back bolts, the Contraband's ribs and the Warden gate sliding up.

## Counts

Triangles for body and lid together: Rustbox 3,174, Lockbox 1,688, Warden 2,462, Doomsday 1,926, Contraband 1,284, Kingpin 958.
Each model has at most six meshes, one for each channel it uses.

`lune run models <out folder>` checks them like parts: at most six meshes each, and only the six crates' IDs and their lids.
Justin gave his yes to this route on 2026-12-21.
