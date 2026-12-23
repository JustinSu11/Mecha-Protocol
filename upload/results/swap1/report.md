# Swap 1: 106 remade parts in the shared place

2026-12-22, San Diego time. Nothing was published and no version was restored.

| | |
|---|---|
| Code in the place before | `cfce3fed` (script sizes compared) |
| Backup | **version 342**, 8:16 PM |
| Saved with the new parts | **version 347**, 8:25 PM |
| PartModels | 546 before, 85 moved to `ServerStorage.OldPartModels.BeforeRemakes`, 216 built, 677 after |
| Built | 216 models, 1,533 meshes, 0 failed, no `KEPT`, 463 seconds |

I saved twice. I didn't make versions 343 to 346 by hand; they are probably automatic saves during the build, not confirmed.
The check before the save found no missing name, no model without a PrimaryPart, no empty mesh and no name twice.
To undo: move the models of the folder back into PartModels in place of the new ones, or use version 342.

## 8a. check-models

Server, version 347. Everything not listed here was `ok`, including "parts that fail to build: 0".

- LOOK parts that show as a plain block: 44 | CataclysmMissile, ColossusSkateLeg, ExtinctionDrone, JunkBlink, JunkDrone, JunkEmp, JunkMissile, JunkRepairBeam, JunkReverseLeg, JunkSeeker, JunkSkateLeg, MilitaryDrone, MilitaryMissile, MilitaryReverseLeg, MilitarySkateLeg, RiotBlink, RiotDrone, RiotEmp, RiotMissile, RiotRepairBeam, RiotReverseLeg, RiotSeeker, RiotSkateLeg, SalvageBlink, SalvageDrone, SalvageEmp, SalvageMissile, SalvageRepairBeam, SalvageReverseLeg, SalvageSeeker, SalvageSkateLeg, SiegeDrone, SiegeMissile, SiegeReverseLeg, SiegeSkateLeg, StreetBlink, StreetDrone, StreetEmp, StreetMissile, StreetRepairBeam, StreetReverseLeg, StreetSeeker, StreetSkateLeg, WarlordReverseLeg
- LOOK models much bigger or smaller than their part: 2 | ForbiddenMachineGun 1.7x, ForbiddenRailgun 2.3x
- LOOK effects that miss a piece of their model: 1 | ForbiddenRailgun:bone Rubble
- LOOK effects that wait for their full model: 8 | CataclysmCannon, ColossusCannon, ColossusSkateLeg, ExtinctionHoverPad, ForbiddenHoverPad, ForbiddenThruster, GodThruster, WarlordReverseLeg
- 677 models, 113 full, 4669 meshes. HoldPartsWithoutModel = nil, held parts: 0

The sizes and the missing bone were not in the job's list of expected lines. ForbiddenRailgun was in job 9's output too.

**Client: not complete.** The script with `LOAD = true` hit my 400 second limit before it printed anything. A second loader got
an answer for 3,336 of 4,641 meshes, all successful. Three requests never came back, which held up the 1,302 behind them.
So no mesh was refused, but 1,305 are not confirmed.

## 8b. Driving

Real match, mech of CataclysmSkateLeg, ColossusFlak, WarlordLauncher and GodShield on Junk frames. About 3.5 of the 5 minutes:
walking, skating, turning, boost key, both weapons. 40 and 55 FPS in two short readings. No error from ShowpiecePlayer, FullSkin
or PartBlock. **Not done:** the last 1.5 minutes, the picture by day and the picture of the builder.

## 8d. Looks

Blueprint and Overgrown both show on WarlordReverseLeg2, ForbiddenRailgun, GodCannon and GodShield, standing in the dock.
The red cloth on WarlordReverseLeg2 stays red in both. **Not done:** walking and firing in them.

## 8c. The ten parts of `scratch`

Not started as its own check. Seven of them were seen on the two mechs above; GodArchSpiderLeg, ForbiddenSpiderLeg2 and
ColossusQuadLeg were not.

## A match that didn't start

In the second playtest the squad was ready, the countdown ran out and the log said
`The launch failed: ServerScriptService.Server.ArenaLaunch:127: Still looking for places for the lifts`. The mech went back to its
dock and a new break of over four minutes began. The search runs at 3 ms a frame after the server starts, and I was ready within
about 35 seconds. In the first playtest I was ready after several minutes and the match started. The swap doesn't touch
this code, and it is the same on `dev` (d7af39fa). A player who is quick on a new server could get this.

## Also noticed

- Log: `ContentId ... failed` for 103974758436895 (`BlueprintLook.Band`) and 98794799576472 (`BlueprintLook.Grid`), while the
  Blueprint grid is visible in the pictures.
- From job 9, still true for this code: the cores of ColossusHoverStabilizer and ExtinctionHoverStabilizer stand still.

Pictures: `hangar-pilot-view`, `arena-pilot-view`, `arena-skating`, `arena-front`, `lift-blueprint`, `look-blueprint-dock`,
`look-overgrown-dock`. In the two arena pictures from the front the body is see-through because my test camera put the crosshair on
it; the pilot view shows it whole.
