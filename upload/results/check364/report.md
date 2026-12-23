# Playtest of the saved shared place, version 364

Private Play test by day on 2026-12-22, about 10:50 to 11:20 PM San Diego time. Nothing was saved or published. A check after the
test found nothing left behind in the place. All mechs were test builds of plain frames.

**Result: all six steps good. Nothing found that is broken for a player.**

| Step | Result |
|---|---|
| 1. Looks | good |
| 2. Forbidden blade, seeker, repair beam | good |
| 3. 16 lower guns and blades | good |
| 4. Ten pairs of punching arms | good |
| 5. SalvageWheel and SiegeReverseLeg | good |
| 6. Three big legs | good |

## 1. Looks

Blueprint and Overgrown stay on every part while the mech walks, turns, jumps and fires. Nothing floats off. The two Blueprint
textures (103974758436895 and 98794799576472) each logged one failed first request again, and then showed correctly.

![Blueprint walking](1-blueprint-walk.jpg)
![Blueprint jumping](1-blueprint-jump.jpg)
![Blueprint after firing](1-blueprint-fire.jpg)
![Overgrown walking](1-overgrown-walk.jpg)
![Overgrown after the jump and firing](1-overgrown-fire.jpg)

## 2. Forbidden weapons

- Seeker: 20 shots, each starts 2.9 studs from the muzzle.
- Repair beam: 20 shots, 0.6 studs from the muzzle.
- Blade: one charge cut 4 of the target's 6 parts off. The red ring is faint, as already known.

In some pictures the mech's own body blocks are missing. The game fades them when they cover the crosshair, and the side camera of
the test shows that from outside.

![Seeker](2-forbidden-seeker.jpg)
![Repair beam](2-forbidden-repair-beam.jpg)
![Blade](2-forbidden-blade.jpg)

## 3. Lower guns

Junk, Street, Riot and Military. The distance is from the start of the shot to the muzzle of the model.

| Gun | Distance in studs |
|---|---|
| Cannon | 2.5 to 2.9 |
| Machine gun | 0.8 to 1.1 |
| Flak gun | 1.1 to 1.3 |

| Blade | What one charge did |
|---|---|
| Junk | cut 4 of 6 parts off |
| Street | cut 1 part off |
| Riot | target health from 100% to 89% |
| Military | target health from 100% to 88.5% |

The charges had different lengths, so the blades can't be compared with each other here.

![Junk](3-junk.jpg)
![Street](3-street.jpg)
![Riot](3-riot.jpg)
![Riot, flak side](3-riot-flak.jpg)
![Military](3-military.jpg)
![Military, flak side](3-military-flak.jpg)

## 4. Punching arms

One arm on each side. Both point forward and upright, and both punch and reach the target in every tier. "Idle" is how far a piece
moved while the arm did nothing. The small movement of Warlord, Colossus, Cataclysm and God comes with their own effect. For
Warlord I confirmed it in the effect's script (the ember breathes), for the other three it is my reading.

| Tier | Idle, studs | Own particles | Own lights | Own beams |
|---|---|---|---|---|
| Salvage | 0.00 | 0 | 0 | 0 |
| Street | 0.00 | 0 | 0 | 0 |
| Riot | 0.00 | 0 | 0 | 0 |
| Military | 0.00 | 0 | 0 | 0 |
| Siege | 0.00 | 0 | 0 | 0 |
| Warlord | 0.49 | 8 | 2 | 0 |
| Colossus | 0.43 | 7 | 1 | 7 |
| Cataclysm | 0.37 | 9 | 2 | 4 |
| God | 0.07 | 9 | 2 | 28 |
| Forbidden | 0.00 | 13 | 3 | 32 |

The lower tiers still show the common hit burst where a punch lands. Every hit in the game has it.

God did not punch on the first try, because its target stood on wreckage from the run before, out of reach. On level ground it
punched 9 times.

![Salvage, idle](4-salvage-idle.jpg)
![Street, winding up](4-street-windup.jpg)
![Riot](4-riot.jpg)
![Military](4-military.jpg)
![Siege](4-siege.jpg)
![Warlord](4-warlord.jpg)
![Colossus](4-colossus.jpg)
![Cataclysm](4-cataclysm.jpg)
![God](4-god.jpg)
![Forbidden](4-forbidden.jpg)
![God and Forbidden, idle](4-god-and-forbidden-idle.jpg)

## 5. Repaired parts

- SalvageWheel: drove 213 studs, the wheels turn, and the rim has no slits.
- SiegeReverseLeg: walked 178 studs, and the knee is closed.

![SalvageWheel](5-salvage-wheel.jpg)
![SalvageWheel driving](5-salvage-wheel-driving.jpg)
![SiegeReverseLeg, knee](5-siege-leg-knee.jpg)
![SiegeReverseLeg, mid step](5-siege-leg-step.jpg)

## 6. Big legs

Four legs each. GodArchSpiderLeg walked 124 studs, ForbiddenSpiderLeg2 104 and ColossusQuadLeg 112.

![GodArchSpiderLeg](6-god-arch-spider-leg.jpg)
![ForbiddenSpiderLeg2](6-forbidden-spider-leg2.jpg)
![ColossusQuadLeg](6-colossus-quad-leg.jpg)

## Output

No red line from ShowpiecePlayer, FullSkin, PartBlock or a Remake script. What was there:

- `GradeEffects:123: attempt to index nil with 'grade'`, once. **I caused it:** I renamed a leg for the camera to a name that is not
  in the parts list. It stopped the script that draws the wake of high-grade parts, so I started that script again and repeated
  step 6. The numbers and pictures above are from the repeat, which had no errors.
- "Failed to upload TexturePack", 4 times, status 429 (too many requests).
- The two Blueprint textures, once each, see step 1.
- "Studio access to APIs is not allowed": saved data is switched off in Studio, so this test says nothing about saving.
