# Second look, 2026-12-22, 9:41 to 10:02 PM

Local copy only: `C:\Users\justi\Documents\MechaProtocol-playtest\low-20261222\second-test.rbxl`, code of 5cc4f466 with a patched MechTest. Nothing uploaded, published or committed. All points are in studs in the part's own space (front is -Z, up is +Y).

## Needs a fix

| Part | What is wrong | Picture |
|---|---|---|
| MilitaryMissile | Both buckles on the holding rings float: the front one at (4.3, 3.3, -3.0) by 0.18, the rear one at (4.3, 3.3, 3.1) by 0.13. The rear one's small plate at (3.9, 3.9, 3.1) is loose on its own too. Cause, read in the code and not tried: `latch` in `models/parts/MilitaryMissile.py` line 121 sits at 22.5 degrees, on a corner of the 8-sided ring. 0 or 45 degrees is the middle of a flat side. | `studio/second/MilitaryMissile-buckles.jpg` |
| SiegeDrone | The blades reach 4.57 (sampled 4.60), but the ring's inner ledge (Primary) starts at 3.88. They cut through it all the way round, up to 0.21 deep. | `studio/second/SiegeDrone-blades.jpg` |
| JunkDrone | The blades pass through the wire around the ring (Detail), which reaches in to 4.14. They cut it from 4.19 to 4.82. The ring itself is clear. | `studio/second/JunkDrone-wire.jpg` (blade held still for the picture) |
| MilitaryDrone | Four thin grey spikes stick up above the number plate, and the grips under the "05" are a jagged M pattern. Probably the triangle reduction (a guess). | `studio/second/MilitaryDrone-spikes.jpg` |

Smaller:
- StreetDrone: blades reach 5.18, small Detail pieces at 8 spots start at 5.14.
- MilitaryDrone: blades reach 4.81, the ring starts at 4.80. Its four cooling plates at the back hold on to nothing, each 0.17 from the next.
- MilitarySeeker: the end cap at the back (0, 0.3, 9.3) is 0.30 away from the body. Measured only, not seen in a picture.

## 1. Build

52 models, 294 meshes, no KEPT, no FAILED, last line `Built 52, failed 0: `. 44 have a Muzzle mark; the other 8 are the hover pads and thrusters with their Full models. The marks are within 0.08 of the visible nose on the five launchers and 0.01 on ExtinctionDrone.

## 2. New weapons by day

Both good, on a mech without a pilot, full model and scene playing: `studio/CataclysmMissile.jpg`, `studio/ExtinctionDrone.jpg` (close up beside 300 studs). There is no reference picture for either.

| Part | Moves, whole way over 6 seconds | Glow | Fired |
|---|---|---|---|
| CataclysmMissile | lids (Primary.HaloA) 0.56 along the barrel, turning up to 4.6 degrees | light in the silos green; small marks on the hull yellow-green (about 217, 248, 69); nothing white | yes, flew 548 |
| ExtinctionDrone | feathers (Secondary.HaloA) 0.41 and wing blades (Secondary.HaloB) 0.72, up and down | blue-violet; only the middle of the eyes is nearly white | yes, line to the wall at 535 to 544 |

Very faint dark rays show around the owl against a bright sky.

## 3. Missile start (PR 1102)

Distance from the visible nose. One shot each, except where noted.

| Part | Drawn, middle of the missile | Rear / front end | Server start | Mech |
|---|---|---|---|---|
| JunkMissile | 0.71 | 3.68 / 3.46 | 3.90 | free |
| SiegeMissile | 0.59 | 3.47 / 3.62 | 5.39 | free |
| GodMissile | 0.01 | 3.50 / 3.50 | 13.76, mech on its side | held still |
| GodMissile, first shot | 2.22 | | 2.85 | sliding |
| ExtinctionMissile | 0.04 | 3.49 / 3.51 | 5.33 | held still |
| CataclysmMissile | 0.02 | 3.50 / 3.50 | 0.74 | free |
| ExtinctionDrone's line | 0.23 to 0.54 | | 0.85 to 1.69 | held still |
| ExtinctionDrone's line, first shots | 1.13 to 1.99 | | 3.5 to 6.7 | sliding |

Flight, measured in every frame (about 11.7 studs forward each): never a step back, at most 0.51 degrees of turn in a frame. In the first two frames the missile also slides sideways onto its real flight: at most 0.41 in a frame for Cataclysm, 2.42 Junk, 2.95 Siege, 2.53 Extinction, 1.55 God (5.26 with the mech on its side). After about 24 studs it flies straight.

Pictures: `studio/shots/JunkMissile-muzzle.jpg` (first frame, and just after) and `studio/shots/ExtinctionDrone-muzzle.jpg`. Both good: the missile's rear is at the nose, the line starts at the barrel ends. They show copies frozen in the moment of a real shot, in open sky.

## 4. Rotors

Turning measured on the client over 2 seconds (121 frames) on a standing mech. Shape measured from the meshes.

| Part | Turns | Middle moves | Blade tips | Ring inside | Clear |
|---|---|---|---|---|---|
| JunkDrone | yes, 12.0 rad/s | 0.001 | 4.88 (wanted 4.90) | 5.01 | of the ring by 0.13, not of the wire |
| SalvageDrone | yes, 12.0 rad/s | 0.001 | 4.71 (wanted 4.70) | 4.78 | yes, by 0.07 |
| WarlordDrone | yes, 12.0 rad/s, propeller at the front | 0.002 | 5.94 | none at that height | yes |
| StreetDrone | yes | 0.002 | 5.18 | 5.14 | no, see above |
| RiotDrone | yes | 0.002 | 5.05 | 5.34 | yes, by 0.29 |
| MilitaryDrone | yes | 0.001 | 4.81 | 4.80 | touches |
| SiegeDrone | yes | 0.002 | 4.57 | 3.88 | no, see above |

The hub cap's middle is 0.02 (Junk) and 0.01 (Salvage) from the point it turns about. The axis swings 0.02 degrees at most. The balancing specks show as tiny black dots in the open ring, only close up.

## 5. Buckles and lifting eyes

- SalvageSeeker: good, both buckles sit on the straps, no loose piece in the model (`studio/second/SalvageSeeker-buckles.jpg`).
- MilitaryMissile: buckles float (above). All 4 lifting eyes touch.
- MilitarySeeker: the lifting eye touches.
- MilitaryDrone: the 4 lifting eyes on the ring touch.

"Loose" means no point of a piece is closer than 0.13 to any other piece. Smaller gaps than that would not show up.

## 6. GodThruster boosting (PR 1100)

Good, the boost fire is blue: `studio/second/GodThruster-boost.jpg`. Above: my own mech with the boost key held. Below: in open sky, switched on with the `Thrusting` attribute. Flame 100, 150, 255; core 239, 244, 255; streaks 171, 199, 255; embers 124, 166, 255; shadow 24, 42, 80.

The key did nothing to the flames at first. That was my test place, not the game: my script had left out the `Thrust` remote, which the game starts in `Main.server.luau` line 77. I added it by hand during the test.

## Console, word for word

```
The archive can't reach its data stores: You must publish this place to the web to access DataStore.
Clans can't reach their data stores: You must publish this place to the web to access DataStore.
Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened
Shot is not a valid member of ReplicatedStorage "ReplicatedStorage"
```

The first three come from the place being local (the third came 3 times). The last one is a typo in my own test command. No other error or warning from the game; the rest was start messages and Studio's notes about my camera.

## Not checked

- MilitaryMissile, two spots that measure loose: a thin round plate at (-5.0, -1.2, 2.0), 0.20 off, and two flat plates at (1.6, -1.2, -3.0 and 3.1), 0.17 off. I took one picture of the round plate and of the front flat plate. No gap shows, but other pieces cover both spots, so this is open.
- MilitarySeeker's end cap in a picture.
- How the sideways slide of a missile in its first two frames looks to a player. It is measured only.
- A real match: all shots were in the MechTest arena.
- Missile starts of the other tiers, and more than one or two shots per part.
- WarlordDrone's hub cap (only that the middle of the mesh stays in place).
- Buckles and eyes on any other part than these four.
- Phones, a second player's view, and FPS (not asked for).
