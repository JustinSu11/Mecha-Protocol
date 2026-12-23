# Party train: local test on 2026-12-22, stopped before the end

Three versions of the code were used: "first" (359cf0a4), "fix 1" (2318c3a5) and "fix 2" (22dccd0e).
Distances are in studs. "From the dock" is the distance between the player and their rig.

| Step | Code | Result |
|---|---|---|
| A1 shop page | first | Pass |
| A2 call, film, whole ride | first | Pass, numbers below |
| A3 output | first, fix 2 | Pass: no errors from the train, texts below |
| A4 hop off | first | Fail: back beside the train, 316 from the dock. After a whole ride 7,106 away, without the left menu |
| A4 hop off | fix 2 | Pass, see D1 |
| A5 call again | first | Works after setting TrainReady to 0. The 10 minutes were not waited out |
| A6 call from inside the mech | first | Pass: in the shop inside the mech at the dock, on board within 5 s, mech back at the dock |
| B1 alert | fix 1 | Pass. In a window 706 wide it covers part of the match box |
| B2 hop on from alert and Travel | fix 1 | Pass |
| B3 gift | fix 1 | Pass: players 2 and 3 got 400 Scrap once, player 1 none. Docked mechs show Overgrown |
| B4 hop off | fix 1 | Fail: 5,018 from the dock. Not repeated with three players on fix 2 |
| B4 reset | fix 1 | Pass: at the dock, walks, no Riding |
| B5 mech in the way | - | Not tested. The mech stood on the track when the test was stopped |
| B6 owner leaves | - | Not tested |
| C card on PC | first | Pass |
| C card on iPhone 13, on its side | first | Pass |
| C card on Xbox | first | Only the size was checked, it fits. No controller was active, so B was not tested |
| D1 near the dock | fix 1 | Fail: device 173 away at 0.1 to 0.5 s, 169 at 3 s |
| D1 near and far | fix 2 | Pass |
| D2 end of the ride, far side | fix 2 | Pass, after a full 5-minute ride |
| D3 Pilot right after hop off | fix 2 | Pass: in the mech, held, can leave it and walk |
| D5 lag 0.3 s | fix 2 | Pass |
| D6 Docks.board while riding | fix 2 | Pass: 0 from the dock and held on server and device, can leave and walk |

## A2, one reading a second, 296 readings

| | Smallest | Largest |
|---|---|---|
| Height above the hangar floor | 0.30 | 0.30 |
| Distance to the middle | 3,490.00 | 3,490.00 |
| Speed | 29.5 (speeding up) | 40.6 |
| Gap to the mech | 14.2 | 16.3 |

The gap was never missing.

## D with fix 2: distance from the dock

In the first 0.5 s the player is held beside the train on purpose, so "always within 10 from 0.1 s" can't hold any more.
Values after 1 s include walking with W, except in D2 and D6.

| Seconds | D1 near, server / device | D1 far | D2 | D5 lag | D6 |
|---|---|---|---|---|---|
| 0.1 | 177 / 186 | 6,969 / 6,968 | 7,069 / 7,070 | 7,092 / 7,092 | 2,212 / 2,205 |
| 0.3 | 177 / 186 | 6,969 / 6,968 | 7,069 / 7,070 | 7,092 / 7,092 | 2,212 / 2,205 |
| 0.5 | 177 / 186 | 6,969 / 0 | 7,069 / 7,070 | 7,092 / 0 | 2,212 / 0 |
| 0.7 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 3 | 22.4 / 26.2 | 14.5 / 14.5 | 0.7 / 0.7 | 16.4 / 23.6 | 0 / 0 |
| Free to walk after | 1.06 s | 1.08 s | 1.08 s | 1.07 s | held in the mech |

The left menu was there each time after D1 and D2. For D1 far and D2 the train drove to the far side by itself.
D5 had 0.3 s of lag on both the server and the player's side. It was set back to 0.

## Also seen
- The tow lines are thin, pale lines that start in the air behind the mech's feet. They don't look attached to it.

## Texts in the output
Known messages of a local copy, none from the train:
- The archive can't reach its data stores: You must publish this place to the web to access DataStore.
- Clans can't reach their data stores: You must publish this place to the web to access DataStore.
- Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened
- With test players only: Could not read the friends of -1: FriendPages: Request Failed because HTTP 400

In the three-player test the output was read only at the start.
