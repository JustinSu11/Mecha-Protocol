# Low tier special weapons and four effect parts: Studio test

Tested on 2026-12-22, 8:16 to 8:46 PM, in a local copy (place id 0) with fresh code from `origin/dev` d7af39fa. Paused at 8:46 PM for the uploads. Nothing was uploaded or published.

Place to go on from: `C:\Users\justi\Documents\MechaProtocol-playtest\low-20261222\low-test.rbxl`, saved at 8:46:15 PM. It holds the 40 models with `Muzzle` marks and still has the old `Barrel` code.

All shot numbers come from the patched MechTest arena. No real match was tried.

## Open

1. Missiles with `Barrel-pr1102.luau`: not tested. Do JunkMissile, SiegeMissile, GodMissile and ExtinctionMissile start under 1 stud from the tip, and do they fly on without a visible jump?
2. The two side pictures (`-muzzle.jpg`): not taken.
3. The fan of JunkDrone and SalvageDrone turns off its center (see below).

## Counts

- First build: 32 models built, no KEPT, no FAILED. Last line: `Built 32, failed 0: `
- Build with `Muzzle` marks: 40 models built, no KEPT, no FAILED. Last line: `Built 40, failed 0: `
- 40 of 40 have a `Muzzle` attachment on the PrimaryPart. None of the 11 missile launchers has a `Tube` attachment.

## One line per part

"Good" means that I looked at it next to its reference: shape and colors match, it isn't one flat color, and its numbers aren't mirrored. Shots are in their own table.

| Part | Look | Problem or remark |
|---|---|---|
| JunkMissile | good | |
| JunkRepairBeam | good | tiny slivers under the tank, seen from the other side |
| JunkSeeker | good | |
| JunkDrone | good standing still | **fan turns 0.80 studs off the middle of its ring** |
| SalvageMissile | good | no number, and its reference has none either |
| SalvageRepairBeam | good | the 4 of 64 is half behind the gauge, as in the reference |
| SalvageSeeker | **wrong** | two small strap buckles float above the box with sky between. The reference has it too, so it's in the model |
| SalvageDrone | good standing still | **fan turns 0.74 studs off the middle of its ring** |
| StreetMissile | good | |
| StreetRepairBeam | good | |
| StreetSeeker | good | a few tiny dark slivers near the lamp |
| StreetDrone | good | |
| RiotMissile | good | |
| RiotRepairBeam | good | |
| RiotSeeker | good | |
| RiotDrone | good | |
| MilitaryMissile | **wrong, small** | lifting eyes on top don't touch their black feet |
| MilitaryRepairBeam | good | |
| MilitarySeeker | **wrong, small** | lifting eyes on top don't touch their black feet |
| MilitaryDrone | **wrong, small** | lifting eyes on top don't touch their black feet |
| SiegeMissile | good | second color is weak from 300 studs; a tiny white sliver near a plate |
| SiegeRepairBeam | good | |
| SiegeSeeker | good | |
| SiegeDrone | good | second color is weak from 300 studs; jagged black triangles on the inner ring wall, where two surfaces cross |
| ExtinctionHoverPad | good | ember ball is dark red with yellow cracks, not a white blob |
| GodThruster | good, standing and boosting | feather tips blue, not white |
| ForbiddenThruster | good, standing and boosting | |
| ForbiddenHoverPad | good from the side and below | from slightly above, a thin dark band crosses the hole, and the round mounting plate is dark. The reference has no view from above |

The gaps of the Military lifting eyes were not measured.

## Where shots start

In studs, to the front end of the visible barrel, from the mesh points around the `Muzzle` mark. "Drawn" is what the player sees, "server" is `Barrel.muzzle`. Wanted: drawn under 1.

### With the `Muzzle` marks, old `Barrel` code

| Part | Drawn | Server | Target away | Result |
|---|---|---|---|---|
| StreetDrone | 0.34, 0.49, 0.58 | 4.08, 4.75, 5.28 | 519 | good |
| MilitaryDrone | 0.37, 0.44, 0.60 | 4.14, 5.16, 5.68 | 61 | good |
| SiegeDrone | 0.41, 0.55, 0.56 | 3.09, 3.72, 4.51 | 521 | good |
| GodDrone | 0.36, 0.40, 0.42 | 5.02, 5.42, 6.02 | 507 | good |
| ColossusDrone | 0.04, 0.25, 0.32 | 4.65, 5.02, 5.14 | 538 | good |
| JunkRepairBeam | 0.23 (one beam) | 1.64, 1.74, 1.76 | 162 | good |
| JunkMissile | **3.17** | 3.17 | 148 | too far |
| SiegeMissile | **2.67** | 2.67 | 506 | too far |
| GodMissile | **3.86** | 3.86 | 492 | too far |
| ExtinctionMissile | **3.13** | 3.13 | 499 | too far |

- The drawn numbers of the missiles are for the middle of the missile (2 x 2 x 7 studs), one shot each. The ends, rear and front: Junk 4.96 and 4.47, Siege 4.34 and 4.47, God 5.20 and 5.23, Extinction 4.75 and 4.64.
- Why: `Missiles.show` placed a missile only by attachments named `Tube`, so it ignored `Muzzle`. PR 1102 changes that and is not tested here.
- ColossusDrone, at something only 12 to 13 studs in front of it: drawn 0.66 to 2.38. Not counted in the table.

### Before the marks

| Part | Drawn start to the drawn muzzle | To the visible tip |
|---|---|---|
| JunkMissile | 0.16 to 0.78 | 2.42 |
| MilitaryMissile | 0.69 | 2.80 |
| ColossusMissile | 0.58 | about 0.4 |
| JunkRepairBeam | 0.03 | 1.13 |
| MilitaryRepairBeam | 0.03 to 0.05 | 0.82 |
| ColossusRepairBeam | 0.03 | about 0.1 |
| JunkSeeker | 0.01 to 0.07 | 0.71 |
| MilitarySeeker | 0.00 to 0.27 | 0.54 |
| JunkDrone | 0.21 to 0.37 | 3.54 |
| MilitaryDrone | 0.19 to 0.27 | 3.62 |

## Rotors of the low drones

10 frames each on the client. All are flat (axis at most 0.04° off), and the middle of the mesh stays in place.

| Drone | rad/s | Middle of the fan to the middle of the ring |
|---|---|---|
| Junk | 12.06 | **0.80** |
| Salvage | 12.15 | **0.74** |
| Street | 12.09 | 0.000 |
| Riot | 12.11 | 0.000 |
| Military | 12.20 | 0.000 |
| Siege | 11.92 | 0.000 |

The Junk and Salvage fans have three blades, and they turn about the middle of the mesh, not the hub. So they wobble, and the blade tips reach 5.40 and 5.24 studs instead of 4.90 and 4.70, into the ring and past it.

One JunkDrone measurement, 3 seconds after a respawn, gave 0.00 rad/s with the model leaning 75°. I didn't look into it.

## Console during Play, word for word

```
Mecha Protocol server started
The archive can't reach its data stores: You must publish this place to the web to access DataStore.
Clans can't reach their data stores: You must publish this place to the web to access DataStore.
Studio tester kit: every part, crate and color. It is never saved. Set Workspace TesterKit to false to stop
Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened
Mecha Protocol client started
```

No script errors in these. I last read the console at about 8:41 PM, so not for the last shots (Siege, God, Colossus, Extinction).

## Fault in the test, not in the game

When a new mech replaced the old one at once, the fire button stopped working: the old mech's `Trigger.arm` loop unbinds "Fire" up to 0.1 seconds later. My respawn patch caused that. With 0.8 seconds between them it worked. In the arena code a destroyed mech comes back after 3 seconds.

## Not checked

- Missiles with PR 1102, and the two `-muzzle.jpg` pictures
- A real match (Bracket = Rookie)
- A repair beam that heals somebody
- Firing any Salvage or Riot weapon; firing the missile, beam and seeker of Street, and the beam and seeker of Siege
- Shots of the other marked parts: RiotDrone, CataclysmDrone, ForbiddenDrone, the Salvage, Street, Riot, Military, Colossus, Forbidden and Warlord missiles, and every beam and seeker except JunkRepairBeam
- Loose pieces by a search through the meshes (only by eye)
- FPS (not wanted)
- Pictures of the four effect parts were taken on the models from before the `Muzzle` build

## Pictures

- `studio/low/<ID>.jpg`: 24, close up beside the view from 300 studs (enlarged 3.6 times), and 6 `<Tier>-other-side.jpg`
- `studio/ExtinctionHoverPad.jpg`, `ForbiddenHoverPad.jpg`, `GodThruster.jpg`, `ForbiddenThruster.jpg`
- `studio/shots/`: 12 pictures, all from before the `Muzzle` marks. The line of JunkDrone and the missile of ColossusMissile were not caught
