# Eight repair beams, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the eight repair beams from 2026-12-20 and keep the part ID, size, style and stats. The themes are Claude's choice. Aqua Vitae keeps the pot still that Justin approved.

![Before and after](repair-beams-old-new.jpg)

**What they share:** 8 wide, 8 high, 20 deep, with the pivot in the middle. The bearing is on the left, where the gun mounts, and the clutch on the right. The emitter lies on the middle line and ends 10 studs in front of the pivot. A black core with one light strip, two calm shells and the mount are the same as on the [seekers](seekers.md). `models/kit/mender.py` has the emitters. The mount fills the sides in the middle, so the theme goes behind it, in front of it and on top.

None of them has a barrel, so that nobody takes one for a gun:

| Style | What shows it |
| --- | --- |
| Plain | A coil, and prongs that close around a light |
| Long beam | A long rod through three rings that get smaller to the front |
| Surge | Three thick windings and a wide mouth |
| Pulse | A round, lit tank between two caps, with a closed end |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Blacksmith](repair-beams/SiegeRepairBeam.jpg), `SiegeRepairBeam` | Surge | A brick forge with a fire behind a grate, blown by a leather bellows, with the anvil on the roof | [Blacksmith Bellows](https://www.flickr.com/photos/jurvetson/4317053415) | Strip, fire | 10,034 | 11,528 |
| [Field Medic](repair-beams/MilitaryRepairBeam.jpg), `MilitaryRepairBeam` | Pulse | A giant syringe full of serum, fed from a medic's canvas bag | [syringe](https://www.flickr.com/photos/ad-vantage/456313094), [USGI Canteen](https://www.flickr.com/photos/51792270@N03/19719269160) | Strip, serum | 10,102 | 13,798 |
| [Lifeline](repair-beams/WarlordRepairBeam.jpg), `WarlordRepairBeam` | Long beam | Three lifebuoys on a long rod, and behind them the winch that pulls you back | [Lifebuoy](https://www.flickr.com/photos/bevgoodwin/10132859753), [Lifebelt](https://www.flickr.com/photos/rightee/4308226) | Strip, rope on the rod, 1 turn on the winch | 22,064 | 16,170 |
| [Heart of the Mountain](repair-beams/ColossusRepairBeam.jpg), `ColossusRepairBeam` | Plain | A geode as big as the gun, broken open at the back, and its heart held by three crystal prongs in front | [GEODE DE QUARTZ AMETHYSTE](https://www.flickr.com/photos/marsupilami92/14675354291) | Strip, heart, some of the crystals inside | 8,992 | 10,588 |
| [Phoenix Thread](repair-beams/CataclysmRepairBeam.jpg), `CataclysmRepairBeam` | Long beam | A sewing machine that came through the fire, and it sews with a thread of embers | [Classic sewing machine](https://www.flickr.com/photos/rachelyra/6621485937) | Strip, 9 threads, 1 spool with its thread | 13,046 | 13,258 |
| [Last Rites](repair-beams/ExtinctionRepairBeam.jpg), `ExtinctionRepairBeam` | Plain | A stone angel prays on a tomb, and in front a stone bud closes around the last light | [Angel, Evergreen Cemetery](https://www.flickr.com/photos/dberry/3343499202), [Votive Candles](https://www.flickr.com/photos/garryknight/5812577098) | Strip, flame | 12,426 | 16,244 |
| [Aqua Vitae](repair-beams/GodRepairBeam.jpg), `GodRepairBeam` | Pulse | A pewter still over a brick fire, and its copper neck runs over the gun into a tank of healing spirit | [Distillery, St Nicholas Abbey](https://www.flickr.com/photos/bixentro/4631503139), [copper kettle](https://www.flickr.com/photos/25559122@N06/4988243063) | Strip, tank, 3 windows, spirit safe | 11,614 | 13,738 |
| [Lazarus](repair-beams/ForbiddenRepairBeam.jpg), `ForbiddenRepairBeam` | Surge | A mummy with a golden face looks back, and its torn linen opens like a trumpet with bone fingers inside | [Mummy](https://www.flickr.com/photos/kneoh/11209533765) | Strip, seams, mouth, eyes | 15,076 | 15,302 |

Together 103,354 triangles instead of 110,626.

**Counts and joints:**

- **Blacksmith:** 3 rows of 10 bricks, 3 iron hoops, 1 grate of 4 bars, 9 coals, 1 bellows with 2 oak boards, 1 anvil, 1 hammer. The bellows blows through a pipe into the fire. The anvil and the hammer lie on the upper shell.
- **Field Medic:** 1 glass, 2 white caps, 4 steel rods, 1 piston, 20 marks, 1 bag with 2 straps and a heart badge, 2 canteens, 1 drip hose. The rods clamp the glass between the caps. The canteens hang on the sides of the bag.
- **Lifeline:** 3 lifebuoys, 9 spokes, 5 turns of lit rope, 1 winch drum with 2 cheeks and a crank, 1 grappling hook. Three spokes hold each lifebuoy on the rod. The winch turns in a white frame.
- **Heart of the Mountain:** 1 heart with 4 side crystals, 3 prongs with 6 crystals at their feet, 3 windings, 1 shell of rock, 26 quartz points on its rim, 31 crystals inside, 5 on the roof. The prongs grow out of the collar of rock. The crystals stand on the inside of the shell.
- **Phoenix Thread:** 1 needle, 3 thread guides, 9 lit threads, 1 presser foot, 2 spools, 1 hand wheel with 5 spokes, 2 gold phoenixes. The needle runs through the guides. The thread runs from the spool over the head of the machine.
- **Last Rites:** 1 flame, 5 petals, 4 windings, 1 tomb with 3 panels, 1 angel with 2 wings of 12 feathers each, 1 wreath with 9 buds, 1 blank name plate. The petals grow out of the stone collar. The angel kneels on the tomb and looks back.
- **Aqua Vitae:** 1 tank with 3 hoops and 6 ribs, 1 tap, 1 pot with 3 round windows and 16 rivets, 1 neck with 3 clamps, 2 rows of 12 bricks, 1 spirit safe. The pot sits on the bricks. The neck runs from its cap into the tank.
- **Lazarus:** 3 windings with 2 lit seams, 8 bone fingers, 1 striped head cloth, 1 face with 2 lit eyes, 1 beard, 1 cobra, 8 linen strips. The linen is wound around the core. The head cloth closes the back.

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Lifeline | The rope runs around the rod from 5.0 to 9.2 in front, with a radius of 0.62. The lit turn on the winch has its middle at (1.1, 0.1, -6.9) and a radius of 2.66 |
| Heart of the Mountain | The middle of the heart at (0, 0, 8.1), with a radius of 1.15 |
| Phoenix Thread | The threads lie between 5.9 and 9.5 in front, with a radius of 2.6 that shrinks to 0.35 |
| Last Rites | The flame stands at (0, 0, 7.4) and points to the front, up to 9.7. The petals close around it |
| Aqua Vitae | The middle of the tank at (0, 0, 6.6), with a radius of 2.75. The spirit fills it now, from 5.0 to 8.2 in front. The spirit safe at (0, -3.45, 5.2). Steam leaves the cap of the pot at (0, 3.4, -6.6) |
| Lazarus | The lit seams lie 5.1 and 6.0 in front, with a radius of 2.62. The light in the mouth is at (0, 0, 7.7), and the eyes are at (±0.7, 0.8, -9.4) |

**Checked:** `lune run models` passes them all. Every piece touches its part with and without `Detail`. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
