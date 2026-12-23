# Package 9d: ForbiddenBlade (Reality Cutter)

Tested on 2026-12-22 with `look-local` (meshes built from their points, no IDs) and `dev` at 1361c752.
Built 2 (`ForbiddenBlade` and `ForbiddenBladeFull`), failed 0, nothing kept.

**The blade is ok, except that its two rings can hardly be seen by day.** That is for the art director to judge.

| Check | Result |
|---|---|
| Two thin rings around the break | **Hardly visible.** Only a faint, broken red arc shows above the blade, on both sides. The blade covers most of the rest. See `play/ForbiddenBlade-rings.jpg` (enlarged, with more contrast) |
| Light flares up once a second | Yes. The lamp goes from 0.67 to 0.92 about once a second and fades |
| Lamp that throws a hard spot | None seen, on the blade or on the hull |
| Splinters in the wrong place | No. They hang around the break on both sides and sway by at most 0.31 studs and 4 degrees |
| Hit on a standing mech, blade on the right | Yes, 1 hit, one part broke off |
| Hit on a standing mech, blade on the left | Yes, 2 hits, two parts broke off |
| Red errors | None |

## The finer pieces were missing at first

When the camera came to the mech, the `Detail` pieces of the full model were missing. After the effect started again close up, all 6 full pieces were there on both blades. This is the bug from `result-9c.md` that `JOB-late-detail.md` is about. In this test it showed as checkered boxes, because the plain meshes have no ID. With IDs a player would see the plain pieces instead.

## How it was tested

- `studio/ForbiddenBlade.jpg` (full) and `studio/ForbiddenBlade-plain.jpg`, by day.
- In play, one blade 45 studs to the right and one 45 studs to the left of the middle of a mech, both pointing forward.
- For the hits I drove 3.5 seconds into a mech that stood 140 studs away, once with each blade.

## Not done

- The plain model in a playtest: it is invisible there without an ID.
- Night, phone, FPS.

## Rings, second round (`JOB-rings.md`)

Pictures: `play/ForbiddenBlade-rings2.jpg` (from the side) and `play/ForbiddenBlade-rings2-sky.jpg` (sky behind it). By day, in play, no added contrast. Both were taken with the final numbers below as real code in the local copy.

- **The numbers of `fix/cutter-rings` are not enough.** The ring shows as faint single dots. The pattern of a ring is one round spot of light, repeated `streaks` times, so more streaks give more dots and not a fuller ring. The inner ring (radius 5.4) is completely hidden behind the blade.
- **These numbers give a soft red ring above and below the blade:**

| | wave 1 | wave 2 |
|---|---|---|
| `radius` | 7.2 | 7.4 |
| `lean` | `{ math.pi / 2, math.pi / 2 }` | same |
| `color` | `"core"` | `"core"` |
| `wide` | 1.6 | 4 |
| `streaks` | 2 | 2 |
| `turns` | 0 | 0 |
| `bright` | 2 | 2 |
| `clear` | 0 | 0.1 |
| `light` | false | true |

- `lean` has to change too: it turns the ring so that its two brightest spots sit above and below the blade, and the gaps between them lie behind it.
- `streaks = 0` does not work: the length of the pattern becomes infinite and the ring disappears.
- Seen and not changed: a thin, faint red spike points up and down at the brightest spot. It comes from the star shape of the pattern picture.
- Only the right side was looked at with these numbers, not the left one.
