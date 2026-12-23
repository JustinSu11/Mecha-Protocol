# Small pieces that come back must move (`fix/effect-late-detail`)

Local copy: dev at 1361c752, once as it is and once with the change of `fix/effect-late-detail` in `ShowpiecePlayer.luau`. CataclysmCannon on a standing test mech, by day, camera moved by script. Distances are measured from the middle of the mech, as the game does.

**The fix works.** The effect has one weak point: its sparks and green glow go out for a moment when it starts over.

| | without the fix | with the fix |
|---|---|---|
| Camera from 1500 to 300, then to 200 studs: does `Body_Detail.HaloA` move? | no, 0 of 3 (8 s each) | **yes, 3 of 3** |
| Starts to move after it is back | never | 0.02 to 0.13 s |
| Camera from 300 to 200 studs, effect already running with its hold on the piece | moves | moves, 3 of 3 |
| Most effects at once | 1 | 1 |
| Frames without an effect | 0 | 0 of 1253 |
| Things in the cannon's block afterwards | 43 to 47 | 47 every time |
| Red errors | 0 | 0 |

- **How to see the bug:** the effect has to start while the small pieces are off, so come from far away (1500 studs), stop at 300, then go in. Starting at 300 with an effect that already had the pieces does not show it.
- **Back out and in twice:** the effect starts over once each time, at 253 to 261 studs on the way out and at 211 to 212 on the way in. Nothing is left behind or drawn twice. At 1500 studs the effect and the small pieces are gone (19 things left in the block).
- **Does a player notice it?** No jump and no bright flash. But the old sparks and the glow vanish at once and grow back: right after the restart there are none, after 0.7 s the glow and the first sparks are back, after 3 s it looks full again. Zoomed in this is clear. At normal zoom the cannon is about 130 pixels wide in a picture of 1920, and the green glow on top blinks off. It happens in the same moment as the small pieces appear, on the way in and on the way out. I judged this from still pictures, not from a video.
- **Possible improvement, not tried:** let the old sparks and glow fade out instead of deleting them, or keep the lights and restart only the moving pieces.

Pictures in `play/`: `late-detail-1-before`, `-2-during`, `-3-0.7s-after`, `-4-3s-after` (zoomed in), `late-detail-normal-before` and `-normal-during` (normal zoom).
