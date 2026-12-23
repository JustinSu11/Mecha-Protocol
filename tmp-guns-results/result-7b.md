# Package 7b: 5 parts

- ForbiddenMachineGun: ok. Shots start 0.5 studs from the tip. Its lamp gives the deck a soft green tint, no hard spot. The model is higher than its block: 13.5 against 8 studs. The plain model's masks and gold trim look jagged close up.
- GodBlade: ok. Hits.
- GodMachineGun: ok. 0.04 studs. On the plain model the runes become dashes close up.
- WarlordBlade: ok. Hits.
- WarlordCannon: ok. 0.02 studs. On the plain model the chains look jagged close up.

## How it was tested
Local copy with the scripts of `dev` at d1645f46 (with PR 1075), by day. Each part was on a mech that stood still, seen from about 40 studs. Each gun fired at that mech and every volley hit it. Each blade was driven into it.

- **Shot start:** measured against the barrel tip that the game works out. The middle of the visible muzzle was only judged by eye. The first volley once came out up to 15 studs off while the mech was still swinging around (ColossusCannon, ColossusMachineGun and CataclysmCannon). On the next volley it was right each time.
- **Driving and turning:** all parts were driven, and the guns also turned about 100 degrees. The models stay as close to their block as the old JunkCannon does. That the effect pieces stay along was measured for ForbiddenCannon, WarlordCannon, GodMachineGun, ColossusBlade, GodBlade and CataclysmBlade only.
- **Output:** no red errors. Only the data store warnings that every local copy shows.
- **Lying on the side:** on a roof, cannons and machine guns lie on their side, because their left side is the mount. That is how the game places them, and the old models do the same. It shows most on WarlordCannon, whose dragon head lies sideways.

## Not done
- The switch to the plain model far away was not watched in play. The pairs in `studio/` show the difference: the sizes match within 0.2 studs.
- Night, phone and FPS.
