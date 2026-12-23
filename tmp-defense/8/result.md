# Package 8: eight legs of tier 9 and up

Tested on 2026-12-22 in a local copy: `tmp/defense-test` at db63e624, the real map, daylight, on a PC. 16 models built with 200 meshes, no KEPT, no FAILED. **No red script errors.** These legs had no model before, so nothing was moved away.

| Part | Result |
|---|---|
| ColossusReverseLeg | **Ok.** The waterfall bends with the knee. |
| CataclysmReverseLeg | **Ok.** |
| ExtinctionReverseLeg | **Ok.** |
| GodReverseLeg | **Ok.** Both halves of the bow string end at the gold grip on the knee, also when it bends. The wings stay at the ankle. |
| ForbiddenReverseLeg | **Ok.** The black hole stays between thigh and shin. |
| ExtinctionSkateLeg | **Ok.** The wheel turns as far as the mech rolls. |
| GodSkateLeg | **Ok.** Both wheels turn as far as the mech rolls. The wings stay at the foot. |
| ForbiddenSkateLeg | **Ok.** The wheel turns as far as the mech rolls and doesn't wobble (0.001 rad). The see-through copies don't vanish or flicker in the pictures, and what is behind them stays visible, another see-through leg too. |

- **Bending:** each leg walked or skated about 3 seconds on flat ground. No piece came off or turned the wrong way.
- **Light:** no glow hides a shape.
- **Falling over:** in a first try, 12 mechs moved in a circle on hilly ground full of scrap. Three of the skating mechs tipped over there and one mech was gone at the end. On flat ground none of the eight fell. This was not compared with other legs, so it is not known if these legs do it more often.
- **Not looked at:** the plain models from close up or far away, phones.
- A player's own legs fade when they are in front of the crosshair (`ClearAim.luau`). That is how the game works; it was off for these pictures.

Pictures in `studio/`: `<ID>.jpg`, `<ID>-walking.jpg`, `bent-close.jpg`, `all-standing.jpg`, `GodReverseLeg-string.jpg`, and for ForbiddenSkateLeg `-five-mechs.jpg`, `-camera-moving.jpg` and `-through.jpg`.
