# Package 7c: 5 flak guns

None of the five had an old model, so nothing was moved away. The plugin built all 10 models: no KEPT, no FAILED.

- CataclysmFlak: ok. Shots start 0.06 studs from the tip.
- ExtinctionFlak: ok. 0.03 studs.
- ForbiddenFlak: ok. 0.02 studs. Its bright blue-white ball gives the deck and the block behind it a soft blue tint, no hard spot. On the plain model the feathers get thin and patchy close up.
- GodFlak: ok. 0.04 studs.
- WarlordFlak: ok. 0.02 studs. A soft warm tint on the deck, no hard spot.

## How it was tested
Local copy with the scripts of `dev` at cfce3fed (with PR 1079 and PR 1081), by day. Each gun was on a mech that stood still, seen from about 40 studs, and fired two volleys at it. Every shot hit.

- **Shot start:** measured against the barrel tip that the game works out. The middle of the visible muzzle was only judged by eye.
- **Driving and turning:** each gun was driven for 8 seconds, about 520 studs, while turning. Its effect pieces stayed within 0.1 studs of where they sit when it stands still.
- **Output:** no red errors. Only the data store warnings that every local copy shows.
- **Sizes:** plain and fine model match within 0.2 studs.

## Not done
- Shooting at a flying mech, which is what flak is for: the target stood on the ground.
- The switch to the plain model far away was not watched in play. The pairs in `studio/` show the difference.
- Night, phone and FPS.
