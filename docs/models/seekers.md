# Eight seekers, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the eight seekers from 2026-12-20 and keep the part ID, size, style and stats. The themes are Claude's choice. Fathom keeps the diving helmet that Justin approved.

![Before and after](seekers-old-new.jpg)

**What they share:** 8 wide, 8 high, 20 deep, with the pivot in the middle. The bearing is on the left, where the gun mounts, and the clutch on the right. The barrel lies on the middle line and ends 10 studs in front of the pivot. A black core with one light strip, two calm shells and the mount come from `models/kit/seeker.py`. The mount fills the sides in the middle, so the theme goes behind it, in front of it and on top.

| Style | What shows it |
| --- | --- |
| Seeker | One barrel, and an eye on an arm beside it at 2.55 right and 2.45 up |
| Wide eye | A round eye as big as the gun, with the barrel through its middle like a pupil |
| Swarm | A honeycomb of 19 small muzzles. The middle one is the `Muzzle` |
| Long leash | A long barrel under an antenna with four rods |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Falconer](seekers/SiegeSeeker.jpg), `SiegeSeeker` | Wide eye | The eye of a hawk as big as the gun, with its brow, its beak and the straps it was tied with | [Falcon](https://www.flickr.com/photos/reemul/6018780316) | Strip, iris | 9,346 | 12,814 |
| [Wolfpack](seekers/MilitarySeeker.jpg), `MilitarySeeker` | Swarm | A dispatch rider's motorcycle, and its big headlamp is full of muzzles | [BMW Motorcycle](https://www.flickr.com/photos/telemax/3312154530) | Strip, 12 muzzles | 12,148 | 13,054 |
| [Bounty Hunter](seekers/WarlordSeeker.jpg), `WarlordSeeker` | Seeker | A giant revolver with its hammer back, a wanted poster nailed on top, and a lantern for an eye | [Smith Wesson CO1 Revolver Sketch](https://www.flickr.com/photos/don-stewart/2221849840), [Lantern in old house in Bodie](https://www.flickr.com/photos/ddebold/5114276704) | Strip, lantern, edge of the poster | 10,466 | 11,046 |
| [Long Shadow](seekers/ColossusSeeker.jpg), `ColossusSeeker` | Long leash | A giant sundial: the barrel is the pointer inside a stone half ring, and a blade stands on a dial at the back | [Sundial](https://www.flickr.com/photos/blondinrikard/14408692736), [Neonotology Stone Sundial by John Carmichael](https://www.flickr.com/photos/jlcarmichael/3485640945) | Strip, edge of the blade, 2 streaks on the barrel | 9,816 | 9,572 |
| [Plague of Locusts](seekers/CataclysmSeeker.jpg), `CataclysmSeeker` | Wide eye | A locust sits on the gun, and its eye of glowing facets is as big as the gun itself | [Macro Grasshopper](https://www.flickr.com/photos/deks/65237197) | Strip, facets | 11,494 | 11,314 |
| [Carrion Swarm](seekers/ExtinctionSeeker.jpg), `ExtinctionSeeker` | Swarm | A paper wasps' nest hangs on a dead branch. Every cell is a muzzle, and one wasp stayed | [Wasp Nest](https://www.flickr.com/photos/fivehanks/6586377093), [Wasp, nest and eggs.](https://www.flickr.com/photos/26085795@N02/3949060020) | Strip, 14 cells | 12,212 | 13,026 |
| [Fathom](seekers/GodSeeker.jpg), `GodSeeker` | Long leash | A copper diving helmet with four lit ports. Its air hose feeds the gun, and a harpoon rides over the barrel | [Diving Helmet](https://www.flickr.com/photos/misteraitch/2574479077) | Strip, 4 ports | 11,926 | 12,044 |
| [Fate](seekers/ForbiddenSeeker.jpg), `ForbiddenSeeker` | Seeker | A gambler's leather cup throws a die that always lands on the same face, and the eye is a die too | [Dice](https://www.flickr.com/photos/richardleonard/81705931) | Strip, pips | 13,392 | 11,544 |

Together 90,800 triangles instead of 94,414.

**Counts and joints:**

- **Falconer:** 1 lit iris, 1 black pupil, 1 yellow ring, 1 brow, 1 beak, 2 wings of 4 feathers each, 5 tail feathers, 1 bell. The barrel comes out of the pupil. The wings lie on the feathered back.
- **Wolfpack:** 19 muzzles with 12 lit, 1 headlamp, 1 handlebar, 1 fuel tank, 1 saddle, 2 finned cylinders, 2 exhaust pipes. The tank and the cylinders sit on the engine. The handlebar is clamped on the upper shell.
- **Bounty Hunter:** 1 cylinder with 6 flutes and 6 rounds, 1 hammer, 1 grip, 1 poster, 1 lantern, 7 rounds on a belt. The lantern stands on an arm beside the barrel. The poster is nailed on the upper shell.
- **Long Shadow:** 1 half ring with 13 hour marks, 3 arms, 1 dial with 11 marks, 1 blade, 3 stone courses, 1 antenna with 4 rods. Three arms hold the ring on the barrel. The dial lies on the stone foot.
- **Plague of Locusts:** 39 facets, 1 head with 2 jaws and 2 feelers, 2 wings with 4 veins each, 6 belly rings, 2 jumping legs. The barrel comes out of the eye. The wings lie over the belly.
- **Carrion Swarm:** 19 muzzles with 11 lit, 5 sheets of torn paper, 7 cells at the back with 3 lit, 1 branch with 2 twigs, 1 wasp. The branch holds the small comb, and the wasp stands on it.
- **Fathom:** 1 helmet with 4 ports, 1 breastplate with 12 bolts, 1 hose, 1 harpoon with 4 rods, 1 lead weight, 1 knife. The helmet sits on the breastplate. The hose runs over the upper shell into the barrel.
- **Fate:** 1 cup with 2 gold rims and 24 stitches, 2 dice, 6 betting chips, 2 cards. The big die lies in the cup and the small one on an arm beside the barrel. The barrel runs through the chips.

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Bounty Hunter | One poster now, on the upper shell. Its middle is (0, 3.6, 0.1), it is 2.8 wide and 6.1 long, and it faces up |
| Long Shadow | The streaks run from (±0.7, 0, 5.3) to (±0.65, 0, 8.9). The edge of the blade runs from (0, 2.4, -8.9) to (0, 3.8, -5.1) |
| Plague of Locusts | The middle of the eye at (0, 0, 7.5), with a radius of 3 |
| Carrion Swarm | The cells end between 8.9 and 10 in front, and lie within 3.7 of the middle. Three more lit cells look back, around (0, -1.2, -9.6) |
| Fathom | The helmet has its middle at (0, 0.5, -6.5). The ports are 3.25 from there: back, left, right and up. None looks to the front any more, because the mount would hide it |
| Fate | The middle of the big die at (0, 0, -7.35). It is 3.35 wide, and turned. The small die is at (2.55, 2.45, 6.6) and shows its one to the front |

**Checked:** `lune run models` passes them all. Every piece touches its part with and without `Detail`. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
