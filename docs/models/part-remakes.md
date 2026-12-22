# Remaking the part models as a Robocraft blend

**Replaced on 2026-12-22.** New and remade parts follow [the new look](../references/mech-look/README.md) instead, and nothing new starts in this blend. The parts below still go into the game, and get remade one type at a time.

Justin asked on 2026-12-21 to make the part models again with Claude Opus 5.6, and then what it would look like to blend Robocraft's parts with our systems. He saw [three samples side by side](part-remakes.jpg) and said "Looks good".

**From Robocraft:** big plain shells over a black core, one long light strip, and one clear job for each part. **From us:** a theme of its own for every part, wear, damage, and the finish of its grade. Never copy Robocraft's models. The pictures on the left are its [official screenshots](https://store.steampowered.com/app/301520).

**What to build with:** `models/kit/blend.py`. Put the pieces into the theme, and leave the shells calm.

| Batch | Parts | State |
| --- | --- | --- |
| 1 | [The twelve scatterguns](scatterguns.md) | In the shared place since version 124. All twelve get replaced by the new look below |
| 2 | [The twelve railguns](railguns.md) | In the shared place since version 124. Overwatch and Last Light changed after the review, and are in since version 141. All twelve get replaced by the new look below |
| 3 | [The twelve splash launchers](launchers.md) | In the shared place since version 141. Version 137 is the backup, and the old ones are in `ServerStorage.OldPartModels` |
| 4 | [The mortars](mortars.md) | 36 in the new look, three designs in each grade, in the shared place since version 219. Version 217 is the backup, and the twelve old ones are in `ServerStorage.OldPartModels.BeforeMortars36` |
| 5 | [The twelve flak guns](flak.md) | In the shared place since version 141. Version 137 is the backup, and the old ones are in `ServerStorage.OldPartModels` |
| 6 | [Seven plates](plates.md), [eight ram plates](rams.md) and [eight shields](shields.md) | In the shared place since version 141. Version 137 is the backup, and the old ones are in `ServerStorage.OldPartModels` |
| 7 | [Eight seekers](seekers.md) and [eight repair beams](repair-beams.md) | In the shared place since version 143. Version 137 is the backup, and the old ones are in `ServerStorage.OldPartModels` |
| New look | [The twelve quadruped legs](quadlegs.md) | Built on 2026-12-22, not in the shared place yet |
| New look | [The twelve railguns](railguns.md) | Built again on 2026-12-22 with twelve designs, not in the shared place yet |
| New look | [The twelve shotguns](scatterguns.md) | Built on 2026-12-22 with twelve designs, not in the shared place yet |
| Samples | [Crowd Shield](RiotPlate-blend.jpg) | In the shared place since version 124. The old one is in `ServerStorage.OldPartModels` |
| Samples | [Glacier Tread](ColossusTrack-blend.jpg) | In the shared place since version 125, and version 124 is the backup. Danny's agent likes the look. Wheels and drum teeth turn in Studio: driving 68.4 studs rolled the wheels 68.1 and 68.4. Not tried: rough ground, phones and 32 mechs |

**Who remakes what,** agreed with Danny's agent on 2026-12-21: it makes the five chassis pieces, legs, wheels, the remaining tracks and hover pads. Claude makes the two samples, the other armor and the weapons that were its own. Everything else stays with whoever made it.

**References of the two samples**, all CC BY: [Kilmainham Gaol](https://www.flickr.com/photos/brood_wich/5378069135) and [Bodmin Jail](https://www.flickr.com/photos/boblinsdell/9459798804) for the cell door. [Lenin](https://www.flickr.com/photos/cmichel67/19618194891) and [Yamal](https://www.flickr.com/photos/cmichel67/18924344623) for the icebreaker.
