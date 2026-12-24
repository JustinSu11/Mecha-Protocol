# Second turn of the melee and cloak test, 2026-12-24

Local copies only. Commits (normal, then fast): `commits.txt`. Map: a copy of `alpha-20261222/alpha-test44.rbxl`, the same as last time. The 18 cloak models were built again with the local plugin: built 18, failed 0.

## 1. The look
No red errors in the server output of the first Play. The output of the three tries wasn't read.

- **Shimmer: fixed.** At 150 and at 60 studs the legs and the cloaking part are about as faint as the body, and not gone (`look/fix-150-after2.jpg`, `look/fix-60-after2.jpg`).
- **`Huge` at 150 studs:** body and legs are about equally faint. The small darker piece that I couldn't name last time is its `JunkCannon`. The mech is so big that the gun stands inside it, about 30 studs behind the front blocks, and it still shows darker than what is round it (`look/fix-huge-150-after2.jpg`).
- **Guns:** that cannon is the only gun I saw cloaked this time.
- **Extinction** (`look/ext-a.jpg`, `look/ext-b.jpg`): the band round the hem is green now and the rays are gone. Against the approved picture it is still too thin, and more grey than black. The light above is pale against the bright sky. Three tries in the local place:

| Try | `Ribbon` wide, clear | `Edge` wide, clear | `GLOWS` | `clear` of the halos | What it looks like |
|---|---|---|---|---|---|
| as delivered | 3.6 to 1.4, 0 to 0.3 | 2 to 0.8, 0.2 to 0.6 | 0.5 | 0.5 to 0.55 | thin green band, grey smoke |
| 1 | 6 to 3.4, 0 to 0 | 2.6 to 1.4, 0.1 to 0.35 | 0.2 | 0.3 | thick, but all green, and the ends are cut off hard |
| **2, closest** | 5.5 to 2, 0 to 0.5 | 1.5 to 0.7, 0.1 to 0.7 | 0.2 | 0.4 | black with a green edge, soft ends |
| 3 | 7 to 3, 0 to 0.25 | 1.8 to 0.8, 0 to 0.6 | 0.2 | 0.4 | blacker, but wide and smoky, and some ends are cut off again |

  Try 2 is still less dense than the approved picture. The light above is a little deeper green than as delivered, but stays pale in front of the sky in all three.
- **Gorilla** (`look/gorilla-front.jpg`, `look/gorilla-back.jpg`): the armor covers chest and shoulders, both thrusters sit on the back, and the arms hang from the shoulders. In this light the body is almost black. It stands past the edge of the test floor, so it seems to float there. That is the test, not the mech.

### 1b. One last look (`JOB4.md`, code abfe7fa0)
No red errors in the server output of the first Play. The output of the third-ribbon Play wasn't read.

- **Extinction with the second ribbon** (`look/ext-4-a.jpg`, `look/ext-4-b.jpg`): hardly blacker than try 2. The streaks are a little clearer, the haze round them is still gray.
- **With a third ribbon like the second** (`look/ext-5-a.jpg`, `look/ext-5-b.jpg`): **closer.** The streaks are clearly darker, with green in them and soft ends. It still isn't one closed black band round the hem: it reads as separate dark streaks. I changed it only in the open place and didn't save it.
- **Gorilla** (`look/gorilla-front-2.jpg`, `look/gorilla-back-2.jpg`): the body is plain light gray now, so its shape can be read. The legs are gray and orange. The arms are not: they are blue, brown and olive with some orange. One fist still reaches over the edge of the floor. The feet hang 3 studs above it, because the test holds the mech in place there.

## 2. The duels
Every line is in `duels-fast.txt` and `duels-normal.txt`. No red errors on the server or the client in either run.

**Why mechs left the floor: the test, not the game.** The side walls ended before the end walls, so each corner had a gap, and mechs drove or were pushed out through it at floor height. The "left the floor" results of the first turn very likely have the same cause: the walls were the same. Gorilla isn't knocking anyone off.

- First fast run: 9 of 40 left (`duels-fast-open-corners.txt`). It doesn't count.
- Normal run: I had made the side walls longer, but Roblox caps a part at 2,048 studs, so the gap stayed. The 4 duels that ended that way don't count, the other 36 do.
- Second fast run: an extra block closes each corner (`test.server.changed.luau`). Nobody left the floor, so all 40 count.

**Fast**

| Build | Won | Lost | Nobody | Left the floor | First hit after |
|---|---|---|---|---|---|
| Buzzsaw | 5 | 5 | 0 | 0 | 4.1 to 4.5 s |
| Buzzsaw, cloaked | 6 | 2 | 2 | 0 | 4.5 to 4.7 s |
| Gorilla | 3 | 7 | 0 | 0 | 3.9 to 4.4 s |
| Gorilla, cloaked | 6 | 4 | 0 | 0 | 4.4 to 4.6 s |

**Normal**

| Build | Won | Lost | Nobody | Left the floor | First hit after |
|---|---|---|---|---|---|
| Buzzsaw | 6 | 1 | 2 | 1 | 10.0 to 10.7 s, once 34.3 s |
| Buzzsaw, cloaked | 8 | 2 | 0 | 0 | 10.7 to 11.1 s |
| Gorilla | 4 | 5 | 0 | 1 | 10.9 to 17.4 s |
| Gorilla, cloaked | 5 | 3 | 0 | 2 | 11.5 to 11.9 s |

**Wins by enemy, both speeds together** (duels that count)

| Build | guns | lopsided | starter | full |
|---|---|---|---|---|
| Buzzsaw | 3 of 6 | 0 of 3 | 4 of 4 | 4 of 6 |
| Buzzsaw, cloaked | 6 of 6 | 0 of 4 | 4 of 4 | 4 of 6 |
| Gorilla | 1 of 6 | 2 of 3 | 4 of 4 | 0 of 6 |
| Gorilla, cloaked | 3 of 5 | 4 of 4 | 3 of 3 | 1 of 6 |

- **Buzzsaw never beat `lopsided`:** with and without the cloak 6 lost, 1 with no winner.
- **Gorilla beat `full` once in 12.**
- **Punches:** Gorilla threw 8 to 58 in the fast run (middle value 26, cloaked 16.5), 16 to 53 in the normal one (21, cloaked 17 to 115 and 30).
- **How long after its first hit a won duel ended** (middle value): fast: Buzzsaw 9.7 s, cloaked 3.7 s, Gorilla 28.7 s, cloaked 19.1 s. Normal: 7.1, 4.2, 14.8 and 27.5 s.
- **Energy:** in the fast run Gorilla never went below 48. In the normal run cloaked Gorilla ran down to 10 or less in 8 of 10 duels.
- Each pair ran only 2 or 3 times, so one duel more or less changes a cell a lot.

## 3. Buzzsaw as a player
W held for 28 s, god mode on, the camera turned to the bot by a script at most 180 degrees a second. The camera now moves round the mech, so it stays in the picture. No red errors.

To get to a bot I raised the mech's `Speed` attribute for about 2 s and moved it, because the game puts a mech back after a jump. It was back at 110 before I drove.

| Bot | First to last hit | Time with a cut in the last half second | Damage | Damage per second with a cut | End |
|---|---|---|---|---|---|
| last time: Scrappy Otter, legs | 22.5 s | 8.2 s | 1,468 | 179 | |
| last time: Crooked Bucket, wheels | 23.1 s | 4.9 s | 1,007 | 206 | |
| Crooked Moose, legs | 1.6 s | 1.6 s | 638 | | destroyed |
| Rusty Sprocket, legs | 9.6 s | 5.8 s | 2,877 | 496 | got away at 58% |
| Crooked Pigeon, wheels | 24.8 s | 13.6 s | 4,484 | 330 | destroyed |

- **Hits a second:** 55 in 9.6 s on Rusty Sprocket (5.7), 128 in 24.8 s on Crooked Pigeon (5.2). While blades touched it was about 9 on both. These come from the server and include rams. Last time's "2 to 4 cuts a second" was counted in samples on the client, so the damage columns compare better.
- They are other bots than last time, and last time W was let go for about 10 s. Crooked Pigeon looks like a Buzzsaw itself and drives as fast. It started 192 studs away instead of 400.
- **Slid past:** once with each of the two long ones.
- **Scrap still stops it.** Rusty Sprocket walked up a slope after 9.6 s and Buzzsaw stood below it for the rest (`play/walker-above.jpg`). With Crooked Pigeon it stood still for 12.5 s in all, first at the foot of a crane (`play/car-stuck.jpg`). It cut during part of that, because the bot came back to it.
