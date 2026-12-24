# Notes of the two bot matches

Code f24f38d7, 8 bots each, one local playtest. The player's mech was parked at (0, 1600, -9000): in match 1 uncloaked, in match 2 cloaked. Bot names are made up by the game.

**These are not the full notes.** The script kept one row per bot and second in the playtest's memory, and they went with it. What is left is what was printed: a summary per bot, and for some bots one row every 5 or 10 seconds. The scripts are the exact ones that ran. They need test helpers that are not in this folder.

Never written down: condition (health), target, whether a bot saw an enemy, lost legs. Repairing: in match 1 only in the summaries, in match 2 as `R` in the rows.

## Reading a row

`328:2400,178,-9 m0 - n185` is second 328 of the fight, position x,y,z, studs moved sideways since the last note (about 1 s), `S` if it shot in the last 1.05 s or `-`, and studs to the nearest enemy bot (the parked mech doesn't count).

`still` is the longest run of seconds with under 2 studs moved, no shot and an enemy bot within 400. `slide` is the same with under 60 studs moved in 20 s. A shot ends both. So a bot can stand on one spot much longer than its `still`.

## The three cases

1. **Within 60 studs of one spot, no shot: Hungry Bucket, match 2, about second 242 to 305,** near (733, 43, 2000). `slide` reached 44 at second 305, and it looks 20 s back. No shot from about second 262 to 305, and none in the samples at 247 and 257. No repair in any sample from 227 on. The nearest enemy bot in the samples was 103 to 142 studs away, and Loud Anvil stood there (case 2).
2. **On one spot: Loud Anvil, match 2, from at the latest second 186 to the end at 359,** at (639, 50, 1935). In the sample at 308 it was 19 studs higher, then back. It repaired 11 s in the whole match, when is not known. Its longest run without a shot and with an enemy within 400 was 4 s, so it did shoot in between. In the samples from second 338 on, every enemy was over 2,000 studs away and it still stood there.
3. **Over 1,000 studs from every enemy bot:**
   - Hungry Walrus, match 2: 293 of 356 s. Samples: 5 to 45, 75 to 196 and 257 to 358.
   - Loud Anvil, match 2: 93 of 356 s. Samples: 5 to 65 and 338 to 358.
   - Hungry Wrench, match 2: 83 of 251 s. Samples: 5, 15, 126 and 156 to 196.
   - Loud Moose, match 1: samples 101 and 117 to 262. Nothing is left from before 101.
   - Bent Ferret, match 1: samples 162 to 358, always over 2,300.
   - Rusty Anvil, match 1: samples 218 to 262.

Also: Loud Moose and Rusty Anvil, match 1, stood 174 to 211 studs apart: Loud Moose at (2400, 178, -9) in the samples 328 to 348, Rusty Anvil at (2270, 161, -139) in the samples 328 to 338. This is the 25 s without a shot, ending at second 348. Loud Moose's summary says `repairing` at second 348. For Rusty Anvil no repair was noted.
