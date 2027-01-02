# The Other Side: the second Forbidden shield

A round, cracked mirror in a wreath of thorns shows a moon over northern lights (`ForbiddenShield2`, set Nightmare). When the shield goes down, the mirror breaks apart and each shard shows a sky of its own. Justin approved the shape and this idea on 2026-12-22. It is a showpiece: see [Showpieces](../design/parts.md#showpieces).

![Above: the approved preview, the full model, the light model. Below: the same three while the shield is down. Only the full model breaks. All in a browser scene](other-mirror.jpg)

**Size:** 14 wide, 14 high and 14 deep, like the other shields. It lies flat on whatever carries it. The outer thorns are shorter than in the preview, because they have to stay inside this block.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The moon and the northern lights on the shards | `#dcf6e2` | 5,135 | 4,999 |
| `Secondary` | The skies behind them and on the back: northern lights, stars, a storm, a sunset, a day with a planet | `#ffffff` | 11,393 | none |
| `Accent` | The wreath of thorns | `#4c5355` | 408 | 408 |
| `Hardware` | The six claws and the housing, which is a dark shade | `#4c5355` | 1,692 | 1,692 |
| `Detail` | The silver edges of the shards, their green sides, and bolts | `#b4ffa0` | 1,012 | 1,012 |
| `Glow` | The ring of light, and the light that winds into the housing | `#8ce058` | 2,222 | 2,222 |

**Two models:** every mech carries the light one, with 10,333 triangles and no bones. The closest few show the full one, with 21,862. Only the full one breaks, so from further away a mirror looks whole even without a shield.

**No textures.** The skies are colors of points (`models/kit/skies.py`), and the glass is cut finer where a sky has more detail. So the northern lights stand still, and in the preview they moved.

**Compared again on 2026-12-22,** after Justin said that parts lost detail on the way into the game: the thorns had become thin and black, the claws round, and the seams, stars and northern lights dull. The wreath and the claws are cut steel plates again.

**No eclipse,** since 2026-12-22. Justin didn't like the black disc in the broken shards, which looked like a black hole. Those shards show northern lights up close instead, like the ones in the whole mirror: tall green rays, a [pink lower edge](https://www.skyatnightmagazine.com/space-science/what-causes-different-shapes-colours-aurora) and violet at the top (Claude's choice). The approved preview at the left still has the eclipse. Justin approved the change, and it is in the shared place since version 280 (backup 279).

**Bones:** 25 that move: 19 shards and six pieces of the wreath. `src/shared/OtherMirror.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the shards float a tenth of a stud in place, dark smoke creeps out from under the wreath, and a few motes rise. The mirror breaks when the mech's `Shield` is 0 in a fight. The shards then hang in front of it and only float. With the shield, the mirror is whole again.

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/otherMirror.luau`.

**Seen in Studio** on 2026-12-22, in a local copy with 32 mechs at about 60 FPS on a PC: the sky lines up over all shards, they float and drift apart when the shield goes down, a little dark smoke shows around the edge, and the cloak hides everything at once. The ring looks a little more yellow than in the preview.

**Not checked:** a phone, and the wireframe view.
