# Studio job 10

Local copy only (`remakes10-test.rbxl`), code from `dev` at 923bc3c2. Nothing was published and the shared place stayed closed.

## Plugin a: 2 of 44 parts

Build: 4 models built, 0 failed.

- **WarlordReverseLeg: works, one thing to look at.** Stands and walks, knee and ankle bend, the chest, the coins and the glow stay on
  the thigh. While it walks, the black disc at the hip tilts with the thigh, so a wedge of air opens between the disc and the
  block above (`WarlordReverseLeg-walking.jpg`, less in `WarlordReverseLeg-hip.jpg`). The coordinator counts it as passed, because every
  leg does this.
- **ColossusSkateLeg: pass.** Stands, walks and skates, knee and ankle bend, the ice, the frost and the glowing heart show. The boulder
  doesn't turn while walking and rolls while skating: 1 to 11 degrees in most steps of 0.05 seconds, at only 3 to 15 studs per second,
  because the mech was up against a pile of scrap. Not seen at full skating speed (85).

I switched skating on from the server in the running playtest. On this code the skate key is F; LeftShift crouches.

No red lines from the game in the output. The only messages were about data stores, which a local file can't reach.

Pictures of the two parts are by day: `<ID>.jpg`, `<ID>-walking.jpg`, `WarlordReverseLeg-hip.jpg`, `ColossusSkateLeg-skating.jpg`.

## Plugin b: 24 of 24 looked at

24 models built, 0 failed. Nothing glows on any of them.

- **HoverStabilizer, all six tiers: pass.** Whole, right on the block.
- **Thruster, all six tiers: pass.** Whole, right on the block. Not fired.
- **SkateLeg, all six tiers: pass.** Skated at 84 to 102 studs per second. The knee bends without holes and all four wheels turn (two per leg).
- **ReverseLeg of Junk, Salvage, Street, Riot and Military: pass.** Walked, knee and ankle bend, no holes seen.
- **SiegeReverseLeg: works, one thing to look at.** When the leg is stretched while walking, you can see the ground between the thigh and
  the round knee (`SiegeReverseLeg-gap.jpg`, the far leg). Bent, or standing, it looks closed. The game pulls the two halves up to 1.4 studs
  apart there (measured on this leg only), and this thigh ends just above the knee, so nothing covers it. A longer thigh end would hide it.

## Plugin c: 18 of 18 looked at

18 models built, 0 failed. Nothing glows on any of them.

- **Track, all six tiers: pass.** Driven on uneven ground. All four wheels turn and all four belt pieces move, measured on one of the two
  tracks. No gaps between the links in the pictures.
- **Wheel of Junk, Street, Riot, Military and Siege: pass.** Driven at 89 to 112 studs per second. The wheel rolls, the arm stays still.
- **SalvageWheel: rolls fine, one flaw in the look.** Thin black slits show in the white rim, probably the dark tire coming through
  (`SalvageWheel-rim.png`, enlarged). Seen from about 45 studs.
- **HoverPad, all six tiers: pass.** The fan turns and shows from below, everything else stays still.

On these test mechs the black strut between a track and the body goes through the body block next to it and comes out of its front (JunkTrack,
SalvageTrack, MilitaryTrack, less on StreetTrack and SiegeTrack). The game adds that strut, it isn't in the models.
I haven't checked if it also happens with the old tracks.

No plain part has a Full model. No red lines from the game in any playtest, only messages about data stores, which a local file can't reach.

## check-models

Run on the server and on a client, without loading every mesh (`LOAD` off). I pasted it with the types and comments left out, so that it returns its text.
Both sides gave the same LOOK lines. **None of the 44 parts of this job is in them.** They describe my local copy, which starts from an
older set of models than the shared place, so the long lists are not the state of the shared place.

```
LOOK parts that show as a plain block: 154 | CataclysmArchSpiderLeg, CataclysmArchSpiderLeg2, CataclysmArchSpiderLeg3, CataclysmBlink, CataclysmDrone, CataclysmFlak, CataclysmLauncher, CataclysmLauncher2, CataclysmLauncher3, CataclysmMissile, CataclysmQuadLeg, CataclysmQuadLeg2, CataclysmQuadLeg3, ColossusArchSpiderLeg, ColossusArchSpiderLeg2, ColossusArchSpiderLeg3, ColossusBlink, ColossusDrone, ColossusEmp, ColossusLauncher, ColossusLauncher2, ColossusLauncher3, ColossusMissile, ExtinctionArchSpiderLeg, ExtinctionArchSpiderLeg2, ExtinctionArchSpiderLeg3, ExtinctionBlink, ExtinctionDrone, ExtinctionEmp, ExtinctionFlak, ExtinctionLauncher, ExtinctionLauncher2, ExtinctionLauncher3, ExtinctionMissile, ExtinctionQuadLeg, ExtinctionQuadLeg2, ExtinctionQuadLeg3, ForbiddenArchSpiderLeg, ForbiddenArchSpiderLeg2, ForbiddenArchSpiderLeg3, ForbiddenBlink, ForbiddenDrone, ForbiddenEmp, ForbiddenFlak, ForbiddenLauncher, ForbiddenLauncher2, ForbiddenLauncher3, ForbiddenMissile, ForbiddenQuadLeg, ForbiddenQuadLeg2, ForbiddenQuadLeg3, GodBlink, GodDrone, GodEmp, GodFlak, GodLauncher, GodLauncher2, GodLauncher3, GodMissile, JunkArchSpiderLeg, JunkArchSpiderLeg2, JunkArchSpiderLeg3, JunkBlink, JunkDrone, JunkEmp, JunkFlak, JunkLauncher, JunkLauncher2, JunkLauncher3, JunkMissile, JunkQuadLeg, JunkQuadLeg2, JunkQuadLeg3, MilitaryArchSpiderLeg, MilitaryArchSpiderLeg2, MilitaryArchSpiderLeg3, MilitaryBlink, MilitaryDrone, MilitaryEmp, MilitaryFlak, MilitaryLauncher, MilitaryLauncher2, MilitaryLauncher3, MilitaryMissile, MilitaryQuadLeg, MilitaryQuadLeg2, MilitaryQuadLeg3, RiotArchSpiderLeg, RiotArchSpiderLeg2, RiotArchSpiderLeg3, RiotBlink, RiotDrone, RiotEmp, RiotFlak, RiotLauncher, RiotLauncher2, RiotLauncher3, RiotMissile, RiotQuadLeg, RiotQuadLeg2, RiotQuadLeg3, SalvageArchSpiderLeg, SalvageArchSpiderLeg2, SalvageArchSpiderLeg3, SalvageBlink, SalvageDrone, SalvageEmp, SalvageFlak, SalvageLauncher, SalvageLauncher2, SalvageLauncher3, SalvageMissile, SalvageQuadLeg, SalvageQuadLeg2, SalvageQuadLeg3, SiegeArchSpiderLeg, SiegeArchSpiderLeg2, SiegeArchSpiderLeg3, SiegeBlink, SiegeDrone, SiegeEmp, SiegeFlak, SiegeLauncher, SiegeLauncher2, SiegeLauncher3, SiegeMissile, SiegeQuadLeg, SiegeQuadLeg2, SiegeQuadLeg3, StreetArchSpiderLeg, StreetArchSpiderLeg2, StreetArchSpiderLeg3, StreetBlink, StreetDrone, StreetEmp, StreetFlak, StreetLauncher, StreetLauncher2, StreetLauncher3, StreetMissile, StreetQuadLeg, StreetQuadLeg2, StreetQuadLeg3, WarlordArchSpiderLeg, WarlordArchSpiderLeg2, WarlordArchSpiderLeg3, WarlordBlink, WarlordDrone, WarlordEmp, WarlordFlak, WarlordMissile, WarlordQuadLeg, WarlordQuadLeg2, WarlordQuadLeg3
LOOK models much bigger or smaller than their part: 3 | ForbiddenRailgun 2.3x, ForbiddenRailgun2 2.3x, ForbiddenRailgun3 2.3x
LOOK full models below grade 7 (would play an effect): 2 | JunkRepairBeamFull, JunkSeekerFull
LOOK effects that miss a piece of their model: 1 | ForbiddenRailgun:bone Rubble
LOOK effects that wait for their full model: 79 | CataclysmBlade, CataclysmBlink, CataclysmCannon, CataclysmDrone, CataclysmFlak, CataclysmMachineGun, CataclysmRamPlate, CataclysmRepairBeam, CataclysmReverseLeg, CataclysmSeeker, CataclysmShield, CataclysmWheel, ColossusBlade, ColossusBlink, ColossusCannon, ColossusDrone, ColossusEmp, ColossusMachineGun, ColossusMissile, ColossusRamPlate, ColossusRepairBeam, ColossusReverseLeg, ColossusSeeker, ColossusShield, ExtinctionBlade, ExtinctionBlink, ExtinctionCannon, ExtinctionEmp, ExtinctionFlak, ExtinctionHoverPad, ExtinctionMachineGun, ExtinctionMissile, ExtinctionRamPlate, ExtinctionRepairBeam, ExtinctionReverseLeg, ExtinctionSeeker, ExtinctionShield, ExtinctionSkateLeg, ForbiddenBlink, ForbiddenCannon, ForbiddenDrone, ForbiddenEmp, ForbiddenFlak, ForbiddenHoverPad, ForbiddenMachineGun, ForbiddenMissile, ForbiddenRamPlate, ForbiddenReverseLeg, ForbiddenShield, ForbiddenSkateLeg, ForbiddenThruster, GodBlade, GodBlink, GodDrone, GodEmp, GodFlak, GodMachineGun, GodMissile, GodRamPlate, GodRepairBeam, GodReverseLeg, GodSeeker, GodSkateLeg, GodThruster, GodTrack, GodWheel, WarlordBlade, WarlordBlink, WarlordCannon, WarlordDrone, WarlordEmp, WarlordFlak, WarlordMissile, WarlordRamPlate, WarlordRepairBeam, WarlordSeeker, WarlordShield, WarlordTrack, WarlordWheel
```

395 models, 44 full, 1380 meshes.
