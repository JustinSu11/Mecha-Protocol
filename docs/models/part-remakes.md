# Remaking the part models as a Robocraft blend

Justin asked on 2026-12-21 to make the part models again with Claude Opus 5.6, and then what it would look like to blend Robocraft's parts with our systems. He saw [three samples side by side](part-remakes.jpg) and said "Looks good".

**From Robocraft:** big plain shells over a black core, one long light strip, and one clear job for each part. **From us:** a theme of its own for every part, wear, damage, and the finish of its grade. Never copy Robocraft's models. The pictures on the left are its [official screenshots](https://store.steampowered.com/app/301520).

**What to build with:** `models/kit/blend.py`. Put the pieces into the theme, and leave the shells calm.

| Batch | Parts | State |
| --- | --- | --- |
| 1 | [The twelve scatterguns](scatterguns.md) | In the shared place since version 124 |
| 2 | [The twelve railguns](railguns.md) | In the shared place since version 124 |
| Samples | [Crowd Shield](RiotPlate-blend.jpg) | In the shared place since version 124. The old one is in `ServerStorage.OldPartModels` |
| Samples | [Glacier Tread](ColossusTrack-blend.jpg) | Danny's agent likes the look. Its wheels and drum teeth are pieces of their own now, 11 meshes together. Justin allowed tracks 12 on 2026-12-21, so it can go into the game |

**Who remakes what,** agreed with Danny's agent on 2026-12-21: it makes the five chassis pieces, legs, wheels, the remaining tracks and hover pads. Claude makes the two samples, the other armor and the weapons that were its own. Everything else stays with whoever made it.

**References of the two samples**, all CC BY: [Kilmainham Gaol](https://www.flickr.com/photos/brood_wich/5378069135) and [Bodmin Jail](https://www.flickr.com/photos/boblinsdell/9459798804) for the cell door. [Lenin](https://www.flickr.com/photos/cmichel67/19618194891) and [Yamal](https://www.flickr.com/photos/cmichel67/18924344623) for the icebreaker.
