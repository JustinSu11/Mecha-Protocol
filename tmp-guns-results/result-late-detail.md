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

## The blink, second round (`JOB-blink.md`)

Local copy with all of `fix/effect-late-detail` at d7afe197. By day, zoomed in, camera moved from 300 to 200 studs and back within 2 seconds. Each sheet holds the pictures from about 0.5 s before to 1.5 s after the effect starts over; the time is on each picture.

**The blink is almost gone: the sparks never go out. The green glow of the Cataclysm cannon can still dip for about a quarter of a second.**

| | CataclysmCannon, 3 times in and out | ForbiddenCannon, once in and out |
|---|---|---|
| Sparks and fire go out | never, in 0 of 6 passes | never, in 0 of 2 |
| Glow goes out | nearly or fully in 1 picture each of 4 of 6 passes, 0.37 to 0.45 s after the restart, back by about 0.7 s | no |
| Anything twice as bright | no | no |
| Piece still moves afterwards | yes, 6 of 6 | yes, 2 of 2 |
| Effects at once | 1, plus 1 old one that is switched off | same |
| `OldShowpiece` left about 7 s later | 0 | 0 |
| Red errors | 0 | 0 |

- Pictures and numbers were taken in separate passes: 6 for the pictures and 6 for the numbers with the Cataclysm cannon, 2 and 2 with the Forbidden cannon.
- **Likely cause of the dip (from the numbers, not tested):** a glow lives 1 second and a new one comes every 0.5 seconds. The new emitter makes its first one only after 0.5 s, and by then the old ones can already have faded. How strong the dip is depends on when the last old one came, which fits that it shows in some passes only.
- **Possible fix, not tried:** move the old `Halo` emitters over to the new effect instead of starting new ones. Calling `Emit(1)` at the start would close the gap too, but could make the glow up to twice as bright for a moment.
- The small pieces themselves still appear and disappear at once at these distances, as before.

Sheets in `play/`: `blink-cataclysm-in-1` to `-3`, `blink-cataclysm-out-1` to `-3`, `blink-cataclysm-in-1-whole` (the whole cannon, about a third of the picture), `blink-forbidden-in`, `blink-forbidden-out`.
