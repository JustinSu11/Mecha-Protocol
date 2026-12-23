# Package 9b: 24 low-tier guns and blades

Tested on 2026-12-22 with `look-local` (meshes built from their points, no IDs) and `dev` at 1361c752.
Built 24, failed 0, nothing kept.

**All 24 are ok, with one thing still to look at: how they look in a playtest.** Meshes without an ID are invisible there.

| Part | Look by day | Play |
|---|---|---|
| JunkCannon | ok, faces forward, fits its block | 2 of 2 shots hit, start at most 0.01 studs off the tip |
| JunkMachineGun | ok, faces forward, fits its block | 22 of 22 shots hit, start at most 0.75 studs off the tip |
| JunkFlak | ok, faces forward, fits its block | 6 of 6 shots hit, start at most 0.03 studs off the tip |
| JunkBlade | ok, faces forward, fits its block | damaged the mech 1 time |
| SalvageCannon | ok, faces forward, fits its block | 3 of 3 shots hit, start at most 0.01 studs off the tip |
| SalvageMachineGun | ok, faces forward, fits its block | 8 of 8 shots hit, start at most 0.05 studs off the tip |
| SalvageFlak | ok, faces forward, fits its block | 6 of 6 shots hit, start at most 0.03 studs off the tip |
| SalvageBlade | ok, faces forward, fits its block | damaged the mech 1 time |
| StreetCannon | ok, faces forward, fits its block | 2 of 2 shots hit, start at most 0.01 studs off the tip |
| StreetMachineGun | ok, faces forward, fits its block | 25 of 25 shots hit, start at most 0.72 studs off the tip |
| StreetFlak | ok, faces forward, fits its block | 6 of 6 shots hit, start at most 0.02 studs off the tip |
| StreetBlade | ok, faces forward, fits its block | damaged the mech 2 times, one of its parts broke off |
| RiotCannon | ok, faces forward, fits its block | 2 of 2 shots hit, start at most 0.01 studs off the tip |
| RiotMachineGun | ok, faces forward, fits its block | 22 of 22 shots hit, start at most 0.64 studs off the tip |
| RiotFlak | ok, faces forward, fits its block | 9 of 9 shots hit, start at most 0.03 studs off the tip |
| RiotBlade | ok, faces forward, fits its block | damaged the mech 1 time |
| MilitaryCannon | ok, faces forward, fits its block | 2 of 2 shots hit, start at most 0.00 studs off the tip |
| MilitaryMachineGun | ok, faces forward, fits its block | 22 of 22 shots hit, start at most 0.67 studs off the tip |
| MilitaryFlak | ok, faces forward, fits its block | 6 of 6 shots hit, start at most 0.02 studs off the tip |
| MilitaryBlade | ok, faces forward, fits its block | damaged the mech 1 time |
| SiegeCannon | ok, faces forward, fits its block | 2 of 2 shots hit, start at most 0.00 studs off the tip |
| SiegeMachineGun | ok, faces forward, fits its block | 23 of 24 shots hit, start at most 0.73 studs off the tip |
| SiegeFlak | ok, faces forward, fits its block | 9 of 9 shots hit, start at most 0.03 studs off the tip |
| SiegeBlade | ok, faces forward, fits its block | damaged the mech 3 times, one of its parts broke off |

## How it was tested

- **Pictures:** `studio/9b-<tier>.jpg`. Each part sits on its block from `PartBlock.create`. The white box is the block, the yellow ball marks its front.
- **Size:** no model is longer, wider or higher than its block by more than 0.1 studs.
- **Guns:** 3 seconds of fire (4.5 for guns that charge) from 200 studs at a standing mech. The start of each shot was compared with the tip that `Barrel.tip` gives. The larger numbers of the machine guns are from a barrel that is still turning to the target.
- **Blades:** drove 3.5 seconds into a standing mech, which stood 130 studs away. Every blade touched it with its front.
- **Red errors:** none from the game. The only ones came from the test plugin: Studio's memory limit for meshes without an ID stopped it from building the models again on the player's side.

## Not done

- How the models look in a playtest, and on a moving mech. That needs the package with IDs.
- FPS, as asked.
