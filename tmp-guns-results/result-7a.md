# Package 7a: 10 parts

- CataclysmBlade: ok. Hits.
- CataclysmCannon: ok. Shots start 0.02 studs from the tip.
- CataclysmMachineGun: ok. 0.4 studs. The middle looks filled: orange and pink ribbons with a pink glow. The plain model has lumpy muzzles close up.
- ColossusBlade: ok. Hits.
- ColossusCannon: ok. 0.02 studs. The plain model shows small dark slivers on the red bands close up.
- ColossusMachineGun: shoots right, 0.5 studs, but the glass drum **still looks half empty by day** after PR 1081. The dark clouds run, but at 2 puffs a second they are too faint to see. With 12 a second, tried only in my local copy, the drum fills with dark blue and the lightning stands out. See `play/ColossusMachineGun-middle.jpg` (as it is in dev) and `play/ColossusMachineGun-middle-rate12.jpg` (the try).
- ExtinctionBlade: ok. Hits.
- ExtinctionCannon: ok. 0.00 studs, shot before PR 1075. On the plain model two orange rods shrink to thin lines close up.
- ExtinctionMachineGun: ok. 0.4 studs, shot before PR 1075.
- ForbiddenCannon: ok since PR 1079. The hard orange spot on the block beside it is gone, see `play/ForbiddenCannon.jpg`. Shots start 0.01 studs from the tip, and the middle is filled with a bright blue-white ball that its rock shells partly cover from the side. The model is wider than its block: 15.9 x 18.8 against 12 x 12 studs.

## How it was tested
Local copy with the scripts of `dev` at d1645f46 (with PR 1075), by day. Each part was on a mech that stood still, seen from about 40 studs. Each gun fired at that mech and every volley hit it. Each blade was driven into it.

- **Shot start:** measured against the barrel tip that the game works out. The middle of the visible muzzle was only judged by eye. The first volley once came out up to 15 studs off while the mech was still swinging around (ColossusCannon, ColossusMachineGun and CataclysmCannon). On the next volley it was right each time.
- **Driving and turning:** all parts were driven, and the guns also turned about 100 degrees. The models stay as close to their block as the old JunkCannon does. That the effect pieces stay along was measured for ForbiddenCannon, WarlordCannon, GodMachineGun, ColossusBlade, GodBlade and CataclysmBlade only.
- **Output:** no red errors. Only the data store warnings that every local copy shows.
- **Lying on the side:** on a roof, cannons and machine guns lie on their side, because their left side is the mount. That is how the game places them, and the old models do the same. It shows most on WarlordCannon, whose dragon head lies sideways.

## Not done
- The switch to the plain model far away was not watched in play. The pairs in `studio/` show the difference: the sizes match within 0.2 studs.
- Night, phone and FPS.
