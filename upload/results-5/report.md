# Star thruster, wheel smoke and showpiece videos, 2026-12-22

Tested in a local copy with the scripts of `tmp/showpiece-colors-upload` (3743de5; the glow mesh from c152f7a), on a PC.

## Uploaded mesh

`MESH ForbiddenThruster2.Glow.Scene 127037169141831`

This was the only upload. The other 11 mesh IDs are unchanged.

## Thruster hull: passes, with other colors than the branch

The branch's colors (`3a2a22`, `4a342a`, `40332e`) were still blue in the shade, for example 18/21/27 on the nozzle.
These values pass, on both models. The material stays SmoothPlastic.

| Mesh | Color |
|---|---|
| Primary | `38200f` |
| Secondary | `44281a` |
| Hardware | `462814` |

**Still to do in the repo:** `COLORS` in `models/parts/ForbiddenThruster2.py` and the matching asset data need these values, or the next build brings the old ones back.

Average color measured in the pictures (red/green/blue):

| Patch | Full | Light |
|---|---|---|
| Shade: ring | 14/11/10 | 14/11/10 |
| Shade: nozzle panel | 22/15/13 | 22/15/13 |
| Shade: under the nozzle | 21/17/20 | 21/17/20 |
| Shade: rib | 16/12/12 | 16/12/12 |
| Shade: collar | 20/14/13 | 19/14/13 |
| Sun: disc | 69/27/18 | 47/26/18 |
| Sun: mount plate | 82/47/35 | 82/48/35 |
| Sun: plate, left | 57/32/26 | 55/32/27 |
| Sun: nozzle rib | 60/40/38 | 58/40/38 |

Exception: one narrow strip under the nozzle on the sunny side measures 21/23/31. It mirrors the sky.

## Light star: matches on a mech

Brightness of the star (0 to 255), and the share of dark red in it:

| View | Full | New light | Old light |
|---|---|---|---|
| On the mech, close | 136, 34% | 134, 35% | not measured |
| On the mech, about 105 studs away | 145, 12% | 127, 19% | not measured |
| Plain copies without effects, right patch | 159, 19% | 130, 39% | 172, 9% |
| Plain copies without effects, left patch | 147, 26% | 119, 50% | 168, 10% |

- On a mech the two look about equally dark, so it was swapped.
- Without the effects the new light star is redder and about 18% darker than the full one. The old one was 8 to 14% brighter. If it should come closer, lower `DARKER` (1.7) a little.
- Pictures: `light-star-on-mech.jpg` (full left, light right; close above, far below) and `light-star-full-new-old.jpg` (full, new, old).

## Wheel smoke: passes with the branch's values

`clear` 0.15, `rate` 4, `size` 2 to 6, `lasts` 2 to 3, `speed` 2 to 4, at { 7, 6, z * 0.6 }.

**The shared place still runs the old smoke script** (`clear` 0.4, `rate` 3, `size` 2.5 to 7, seen in version 264). The new smoke needs the next script sync.

## Frame rate, 32 mechs with four wheels each, 20 seconds per run

| Run | Average | Slowest 1% |
|---|---|---|
| With smoke, 1 | 59.9 | 50.1 |
| With smoke, 2 | 60.0 | 46.4 |
| Without smoke, 1 | 59.9 | 46.2 |
| Without smoke, 2 (31 mechs) | 58.7 | 35.3 |

This PC only, not a phone. Only the closest wheels show the full effect, so smoke never runs on all 128.

## Shared place

| Version | What |
|---|---|
| 260 | Backup "Backup before the thruster hull" |
| 261 | Both thruster models with the brown hull |
| 262 | Not saved by this job. All part models were unchanged in it |
| 263 | Backup "Backup before the light star" |
| 264 | `ForbiddenThruster2` with the new glow mesh |

264 was reopened: both thruster models are as tested, the 545 models other than `ForbiddenThruster2` are unchanged, and the ram plate's new gears are right in a fresh load. Nothing was published or restored.

## Videos

About 10 to 11 seconds each, 1920x1080, no interface, the same daylight. They are smaller copies of the 2192x1232 recordings.

- `film-ram.mp4`: front, then close
- `film-shield.mp4`: closed, breaks after 4 seconds. The shield was set to 0 by a script
- `film-pad.mp4`
- `film-wheel.mp4`: standing, driving after 4 seconds
- `film-thruster.mp4`: side, then back
- `film-thruster-both.mp4`: full (left) and light (right) together, then the light one from the side. The light one was held on its light model by a script

## Seen on the side

- The wheels of the test car hover 1.25 studs above the ground when it stands. The part's block ends 1 stud above it.
- On a phone, the match rewards in the Daily window break their names and numbers over several lines (`daily-phone.jpg`).

## Shop, `feat/shop-motion` (35dc358)

- **Rays:** they stay inside the big card's edge, on PC (`shop-pc.jpg`) and on an iPhone 17 Pro on its side (`shop-phone.jpg`).
- **BEST ribbon: not checked.** The crate offers that carry it stay hidden in a local copy.
- On the phone, the old price of the big deal shows no line through it (320 next to 192). On PC it does.
