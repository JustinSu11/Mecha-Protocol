# Look 100: KNOCKED OVER outside the arena

2026-12-27, 13:08 to 13:16 UTC. Code e50d3ae3 on the local copy `everything-p-test.rbxl`, Studio's device emulator, two matches. Nothing was uploaded, published, saved or bought.
Free memory: 28.3 GB before, 12.8 GB in Play, 28.6 GB after closing. No red error from the game in the Studio log. KNOCKED OVER was forced with `TipWait` held at 0, as in look 99.

| Case | Red warning on KNOCKED OVER, weapons, crosshair or Power | ADMIN on GET UP | Picture |
|---|---|---|---|
| Galaxy A06, six kinds, knocked over | none in 546 frames | none | e368 |
| iPhone 14, six kinds, knocked over | none in 362 frames | none | no picture |
| iPhone 14, four kinds, knocked over | none in 892 frames | none | e369 |
| iPhone 14, six and four kinds, standing | none in 481 frames | not shown | e370 (four) |

**The overlap is fixed.** Two things to know:

1. **Testers only, open: on the Galaxy A06 ADMIN now covers weapon buttons.** With six kinds, the warning and KNOCKED OVER up, ADMIN finds no free spot and goes back to its home, x 138 to 234, y 2 to 46, on top of
   the weapon row (4,032 square pixels, the machine gun and part of the cannon). `ScreenFit.free` in `src/shared/ScreenFit.luau`, line 52, returns the home spot when nothing is free.
2. **On the iPhone 14 with four kinds the warning doesn't stand left of KNOCKED OVER, as the look says, but above it** (warning x 169 to 406, y -20 to 64; KNOCKED OVER x 292 to 456, y 76 to 164). There is room between the
   match lines and the weapons there, and it covers nothing. In the first measurement after the warning came up, it lay on ADMIN for up to 903 square pixels. In the next one it no longer did.
