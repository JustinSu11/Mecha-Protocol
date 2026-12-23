# Package 9c: 4 models

Built 4, failed 0.

- WarlordMachineGun: ok. Every shot hit (10 of 10) and started 0.06 studs from the tip. The light beats strong, weak, pause, about every 1.3 seconds. The pump wheel turns 12 degrees a second. **It stood still once on the other mech,** see below. That comes from shared code, not from this gun.
- SalvageFist: ok. The number reads 80 on the right arm.
- SalvageFistLeft: ok. The number reads 08 on the left arm.

## The wheel that stood still

On the target mech the wheel did not turn at first (0.0 degrees a second), while the one on my own mech did. After I restarted the effect close up it turned, and it also turned after the camera went 900 studs away and came back.

- **Cause, from the code:** `src/client/LightSkins.luau` takes the `Detail` pieces off mechs that are far away. `src/client/ShowpiecePlayer.luau` looks for the pieces it moves only once, when the effect starts (`looseOf`). If the effect starts before the pieces are back, they stay still, and they also miss their finer layer (4 covers instead of 6).
- **How often:** it depends on the timing. I saw it in one of three starts on the target, right after the camera jumped there.
- **Who else:** every plain part whose effect moves a `Body_Detail.…` piece can have it, such as several of the remade guns, blades and shields. I only saw it on this gun.
- **Possible fix, not tried:** start the effect again when `Detail` pieces come back.

## How it was tested

Local copy, by day: scripts of `feat/punching-arms` at 796c2ef8, with `Arms`, `Turrets` and `ArmSkin` from 11a7a1fd and `RemakeHeavyMachineGuns.luau` from `dev` (PR 1104).

- **Driving:** 321 studs over hills while turning to 120 degrees. The effect stayed on the model (0.00 studs). On slopes the whole body of the mech, legs included, is drawn up to 25 studs away from its solid blocks. The gun moves along with it and sits right on the hull, see `play/WarlordMachineGun-driving.jpg`.
- **Lying on the side:** on a roof this gun lies on its side like the other machine guns, so the pump wheel is on top.
- **Output:** no red errors, only the data store warnings of every local copy.

## Not done

- The two Salvage arms were only looked at in Studio. Their punch was tested in 9a, with the old number.
- Night, phone, FPS, and the switch to the plain model far away.
