# Punch at a close mech (PR 1121)

Local copy, December 22, 2026, 11:10 to 11:40 PM. Old = dev at 09783167, fix = `fix/punch-close` at ad8f013f.

**The fix works: every mech in reach gets punched and hit. The old code threw no punch in any of the 14 cases.** One flaw is left: very close to a low mech, the crosshair can flicker to the red X although punches land. See "The flaw".

## Both runs of the original test

Shoulder to mech in studs. A punch reaches 70 studs (docs/DESIGN.md, "Arms punch").

| Case | Shoulder to mech | Old: crosshair, punches, hits | Fix: crosshair, punches, hits | As the job expects? |
|---|---|---|---|---|
| starter 5 ahead | 49 | red X, 0, 0 | ticks, 3, 3 | yes |
| starter 20 ahead | 63 | red X, 0, 0 | ticks, 4, 4 | yes |
| starter 40 ahead | 81 | red X, 0, 0 | red X, 0, 0 | no, but right: out of reach |
| low mech 5 ahead | 58 | red X, 0, 0 | **red X**, 3, 3 | **no: see "The flaw"** |
| low mech 20 ahead | 69 | red X, 0, 0 | ticks, 3, 3 | yes |
| low mech 35 ahead | 82 | red X, 0, 0 | red X, 0, 0 | no, but right: out of reach |
| low mech a bit to the side | 55 | red X, 0, 0 | ticks, 2, 2 | yes |
| starter 100 ahead: NO punch | 140 | red X, 0, 0 | red X, 0, 0 | yes |
| starter beside: NO punch | 22 | red X, 0, 0 | red X, 0, 0 | yes |
| starter behind: NO punch | 41 | red X, 0, 0 | red X, 0, 0 | yes |
| low mech behind a wall: NO punch | 78 | red X, 0, 0 | red X, 0, 0 | proves nothing: out of reach anyway |
| low squadmate: NO punch | 65 | red X, 0, 0 | red X, 0, 0 | yes |
| low mech that gets away: punch, NO hit | 65 | red X, 0, 0 | ticks, 1, 0 | yes |
| nobody there: NO punch | - | red X, 0, 0 | red X, 0, 0 | yes |

`PunchReach.find` took 0.007 to 0.045 ms per call.

Bots for up to a minute. "Hits taken" also counts their guns:

```
old: PunchBot1 | punches 1 | hits taken 7        fix: one bot was destroyed after 13 seconds
     PunchBot2 | punches 1 | hits taken 7             PunchBot1 | punches 3 | hits taken 19
                                                      PunchBot2 | punches 8 | hits taken 14
```

## Second run, fix only, with corrected cases

`punch/PunchCheck2.*`. The wall now stands in front of a mech that is in reach, and the crosshair is recorded in every frame.

| Case | Shoulder to mech | Punches, hits | Crosshair while standing still and punching |
|---|---|---|---|
| starter 5 ahead | 49 | 4, 4 | ticks all the time |
| starter 25 ahead | 67 | 4, 4 | ticks all the time |
| low mech 5 ahead, 3 times | 58 | 3, 3 each time | **flickers: red X from about 1.4 to 1.9 s and from 2.2 to 2.4 s** |
| low mech 10 ahead | 61 | 4, 4 | ticks all the time |
| low mech 15 ahead, twice | 65 | 4, 4 | ticks all the time |
| low mech 20 ahead, twice | 69 | 3, 3 | ticks all the time |
| low mech 10 ahead behind a wall: NO punch | 61 | 0, 0 | red X |
| low mech 10 ahead, wall gone | 61 | 3, 3 | ticks all the time |

So the wall does stop the punch.

## The flaw

- The low mech floats on hover pads and bobs up and down 0.8 studs, only on the player's screen.
- `PunchReach.find` tries two spots per block: the one closest to the aim and the one closest to the shoulder. Here the first is 70.45 studs away (reach: 70) and the second is at 45.0 degrees (limit: 45). The bob pushes the second one over the limit, and then it finds nothing.
- Spots of the same block between those two are in reach, down to 36 degrees within 70 studs. They are never tried.
- The server doesn't bob, so the punches landed all the same. But a mech that stands a little differently could be in reach and get no punch. I did not test that.
- Possible fix, not tried: also try the spot on the block where the reach of 70 studs ends, between the two.

## Real mouse button

Held for 2 seconds with CreateVirtualInput at the low mech 20 ahead: **4 punches, 4 hits**.

## Pictures

- `punch/before.jpg`: ticks on the crosshair just before the punch. The low mech stands almost completely behind the player's own mech, only slivers of it with a red outline show.
- `punch/lands.jpg` (0.35 s): the arm is stretched out and the hit glows orange next to the leg. The fist itself is hidden by the own mech.
- `punch/side.jpg` (0.35 s, another punch at the same distance): **the fist touches the front of the mech**, with the white flash right at the fist. The same from the other side.

The black box with the time is from the test. Frames and guns are plain blocks because this copy has no models for them.

## What was different from the job

- The spot of the speed test is on a hill up to 97 studs high, and I found no other flat spot with 280 studs free around it. So I put a flat floor of 2000 x 2000 studs above the map, in the local copies only.
- No script errors in either run. The messages about data stores are normal in a local copy.

## Not done

- The corrected cases with the old code.
- Other arms than the Junk ones, other players, phone.

# Second round (`JOB-punch2.md`)

`fix/punch-close` at 3dfe4e98, December 22, 2026, 11:34 to 11:45 PM. Same flat floor. Scripts: `punch/PunchCheck3.*`, and `PunchCheck4.server.luau` for the longest mech.

**The flicker is gone, and no case got worse.**

| Case | Shoulder to mech | Punches, hits | Crosshair in every frame | `find` on average | Slowest single `find` |
|---|---|---|---|---|---|
| starter 5 ahead | 49 | 3, 3 | ticks all the time | **0.136 ms** | 0.326 ms |
| starter 25 ahead | 67 | 3, 3 | ticks all the time | 0.035 ms | 0.177 ms |
| **low mech 5 ahead, a** | 58 | 3, 3 | **ticks all the time** | 0.056 ms | 0.237 ms |
| **low mech 5 ahead, b** | 58 | 3, 3 | **ticks all the time** | 0.051 ms | 0.126 ms |
| **low mech 5 ahead, c** | 58 | 4, 4 | **ticks all the time** | 0.049 ms | 0.223 ms |
| low mech 10 ahead | 61 | 3, 3 | ticks all the time | 0.046 ms | 0.189 ms |
| low mech 15 ahead, a | 65 | 4, 4 | ticks all the time | 0.026 ms | **1.520 ms** |
| low mech 15 ahead, b | 65 | 4, 4 | ticks all the time | 0.024 ms | 0.196 ms |
| low mech 20 ahead, a | 69 | 3, 3 | ticks all the time | 0.033 ms | 0.119 ms |
| low mech 20 ahead, b | 69 | 3, 3 | ticks all the time | 0.024 ms | 0.222 ms |
| low mech 10 ahead behind a wall: NO punch | 61 | 0, 0 | red X all the time | 0.044 ms | 0.312 ms |
| low mech 10 ahead, wall gone | 61 | 4, 4 | ticks all the time | 0.035 ms | 0.192 ms |
| longest mech 10 ahead, a | 58 | 3, 3 | ticks until its front blade is gone, then red X | 0.032 ms | 0.089 ms |
| longest mech 10 ahead, b | 58 | 3, 3 | the same | 0.039 ms | 0.325 ms |

- **Low mech 5 ahead, watched longer:** 12 seconds without punching, more than four of its bobs: 720 frames, 0 with a red X.
- **Punches differ by one** from the last run in some cases (3 instead of 4, or 4 instead of 3). The same case also differs by one within a run.
- **Time:** the highest average is 0.136 ms, in the first case of the run. It was 0.069 ms with two spots per block, in the same case. The highest behind the wall is 0.044 ms on average and 0.312 ms for a single call. The one call of 1.520 ms is a single outlier, and other Studio windows were running on the PC. The average is over 200 calls in a row, the slowest single is the longest of about 380 calls, one per arm and frame.
- **Longest mech** (86 studs long, 14 blocks): only its front blade is in reach, at 57.8 studs. It falls off about 1.4 seconds after the trigger goes down, and the next block is 73.3 studs away, past the reach of 70. So the red X after it is right. Without punches, the ticks stay for all of the 8 seconds that I watched.
- **Errors:** no script errors.

Not run again: the first list of 14 cases (squadmate, beside, behind, a mech that gets away), the bots, the real mouse button and the pictures.
