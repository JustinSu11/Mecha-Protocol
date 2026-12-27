# Upload the first arena's new far view: 4 models and 1 picture

What a phone at the lowest graphics sees of the first arena from far away. The joint test of 2026-12-27 found that the fallen giant looked like crumpled
foil there, and that boulders hung in the air. The arena's package (`tmp/arena-place`) needs these five new IDs before it can be packed again.
**Upload only with Justin's own typed yes for these uploads. It changes nothing in any place: no edit, no save, no publish.** This branch is never merged.

| File | Name of the asset |
|---|---|
| `MechaWrecks.rbxmx` (plugin, uploads all four) | `FarGround`, `FarLandmarks`, `FarGiant1`, `FarGiant2` |
| `pictures/FarGiantColor.png`, 2048 x 2048 | `FarGiantColor` |

About 5 minutes. The steps are those of [the arena's last upload](https://github.com/JustinSu11/Mecha-Protocol/blob/tmp/arena-upload/tmp-arena-upload/JOB.md):

1. Copy `MechaWrecks.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins` and open the shared place in a window of your own. The plugin starts by itself and prints
   `MESH <name> <asset ID>` four times, then `MECHA WRECKS DONE, 0 failed`.
2. Upload the picture once with the Studio connector's `upload_image`, from a small web server on 127.0.0.1. If the tool shrinks it, say so.
3. Close the window **without saving**, and take the plugin out of the folder.
4. Put the five IDs into `models/assets.json` on `tmp/arena-place`. `FarGround` and `FarLandmarks` had older IDs, which don't fit any more, so that commit has
   none for them. Then `lune run tmp-arena-place/make.luau tmp-arena-place/land <plugin.rbxmx>` packs the arena again. It stops and names what is missing.
