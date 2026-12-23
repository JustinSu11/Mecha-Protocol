# Mirrored weapons on the left of a mech: result

Local copies only, 2026-12-22. Branch `fix/upright-specials` at 830caddb, compared with `origin/dev` at 09783167. "Seen" means I looked at a picture, "measured" means a script gave the number.

## What is wrong or different

1. **Fixed in the second set (JOB-left3):** SiegeSeekerLeft had no black bolts on its rocket rack and no black rings around the red bolts. Now it has them.
2. **Better, but not completely free:** the strap on SalvageSeekerLeft still covers the outer sixth of the "8" in "38". The right side has the same: there the strap covers the outer sixth of the "3". It reads as 38 on both. In the picture of the first set, taken from a slightly different angle, the whole right stroke of the 8 was hidden.
3. **Small, new:** the grey plate beside the "27" on SalvageFlakLeft is dented differently from the right one. It has a few bright spots that reflect the sky, and its upper edge is cut at a slant. Only visible from close up.
4. **Small:** the "705" plate on MilitaryMachineGunLeft has one thin light edge that the right one doesn't have.
5. **The server starts a JunkMissile shot 1.9 to 3.2 studs from the visible tip,** on both sides alike. The missile that players see starts at the tip (0.05 or less). It misses "under 1", but meets "the same on both sides".

No red errors from the game, and no block of a saved mech moved.

## Step 6: firing (measured, in Play, by day, mech standing still)

At least 3 shots for each side, front target about 470 studs away, side target 60 to 110 degrees to the side. Distances in studs to the tip that players see.

| Weapon | Drawn start, front, R / L | Drawn start, side, R / L | Server start, front, R / L | Server start, side, R / L |
|---|---|---|---|---|
| JunkMissile | 0.03-0.05 / 0.03-0.04 | 0.03-0.05 / 0.00-0.04 | 1.87-2.82 / 2.38-2.83 | 2.37-2.92 / 2.02-3.20 |
| SalvageFlak | 0.73-0.75 / 0.71-0.75 | 0.72-0.74 / 0.72-0.74 | 0.38-1.60 / 0.24-1.35 | 0.75-1.14 / 0.85-1.41 |
| MilitaryCannon | 0.15 / 0.15 | 0.13-0.17 / 0.14-0.17 | 0.56-1.10 / 0.59-1.09 | 0.27-0.89 / 0.11-1.27 |
| StreetMachineGun | 0.75-0.91 / 0.73-1.06 | 0.69-1.02 / 0.73-1.25 | 0.62-1.08 / 0.62-1.13 | 1.12-1.61 / 0.81-1.40 |
| StreetSeeker | 0.01-0.34 / 0.02-0.43 | 0.01-0.15 / 0.03-0.36 | 1.02-1.19 / 0.21-1.10 | 0.49-0.83 / 0.49-0.76 |

- For SalvageFlak and StreetMachineGun the tip is the middle of all barrels. The drawn start of about 0.7 is the way from that middle to one barrel.
- In longer bursts the server start of StreetMachineGun went up to about 2.5 on both sides, because the model kicks back 1.45 studs.
- **Barrels of StreetMachineGun turn on the left:** 75 to 78 rad in 3 seconds, right 77 to 80. Both turn the same way round, so that isn't mirrored.
- **The model turns to the target** within 2 degrees and comes back. Kick left and right the same (JunkMissile 2.69, SalvageFlak 1.85, MilitaryCannon 3.92, StreetSeeker 0.93, StreetMachineGun 1.45 studs), back to within 0.001 studs and 0.13 degrees.
- **Target to the side:** only the gun on that side turns and fires, because the mech is in the way of the other. The same on both sides. MilitaryCannon is long enough to fire from both.
- Flak guns fire only from the ground (rule in the code), so I put a floor under the mech.
- Console: only lines about data stores that a local file doesn't have, and five "Failed to create EditableMesh that was requested due to reaching memory budget limits." from my own way of building the models on the client.

## Step 7: saved mechs (measured)

**No block differs.** A save record in the game's own format (version 19), written and read back as the data store does it, opened with `SaveRecord.open` and assembled with `MechAssembly.create`, once with each code.

- 1,403 builds: the starter mech, all bots, all 72 weapons of the six kinds and every other gun on the right, left, roof, front and back in all 4 turns, builds from before the 10-stud cells, and the oldest format.
- **27,116 blocks compared one by one: 27,116 with the same name, place, turn, size and shape.** Largest difference 0. None missing, none extra, no errors.
- 330 blocks look different on purpose: they get `Roll` 180 and the left model. All stand upright. That includes guns on the right that face backwards, and guns that hung upside down on the front or back.
- 48 builds with fists lose one part when they are read (13 to 12), the same with both codes: a fist isn't allowed on the roof.
- Full output: `step7.txt`.

## Step 8: effects (seen from the front, by day, and measured)

`play-WarlordMachineGun.jpg`, `play-WarlordCannon.jpg`, `play-GodMissile.jpg`, `play-ForbiddenRepairBeam.jpg`: on all four the effects on the left are in the mirrored place. Same number on both sides (12, 23, 21 and 19), and the ends of the beams mirrored within 0.001 studs. The halos of WarlordMachineGun are faint against the bright sky.

## JOB-left3: the second set of 18 models

- **Built 18, failed 0, no KEPT.** 90 meshes. It ran twice, because my place file still had the start attribute on. Same result both times.
- **SiegeSeekerLeft** (seen): the four black bolts on the rocket rack are there, and the round red bolts sit in black rings. A mirror image of the right one. `close3-SiegeSeeker.jpg`
- **Siege pairs** (seen from the side): mirror images, all six. Measured: 100 % of the points have a mirrored twin. `close3-Siege-pairs.jpg`, left model above, right model below
- **"38" on SalvageSeekerLeft** (seen): see point 2 above.
- **"27" on SalvageFlakLeft** (seen): as free as on the right, but other parts are covered. On the left the teal plate hides the lower left of the 2 and the grey plate a strip of the 7. On the right the teal plate hides the lower half of the 7 and the grey plate a strip of the 2. Both read as 27.
- **All numbers read the right way** (seen): Salvage 29, 64, 27, 38, 64. Military S-07, 705, S-23, S-07 and 705, 05, 05. SalvageMissile has none. `close3-numbers.jpg`, left beside right, light from the same side
- Points with a mirrored twin (measured): Salvage 97.8 to 99.8 %, Military 94.7 to 98.5 %. The rest is the numbers and small bits. Size differs only on the `Detail` mesh of MilitaryCannon (0.40 studs) and MilitaryFlak (0.47). Nothing is inside out.

## Steps 1 to 5 (reported earlier)

- 112 models with 617 meshes, then 56 with 300. No KEPT, no FAILED.
- Right 72 of 72 upright. Roof 72 of 72 on their foot. Left 46 upright with their left model, 26 upside down with the normal model, as expected. Gaps the same left and right. `grid.txt`

## Not checked

- The new 18 on a mech, in Play or while firing. I looked at them alone, from the side, in Edit mode. Steps 5, 6 and 8 used the first set.
- Any left model from behind or below. From above only Siege, and only the first set.
- The real data store (a local file has none), and the builder screen.
- The other left weapons while firing, and firing while the mech moves, at night or in a real match.
- Effects at night or while firing. Speed. Phones.
