# New screens: third Studio test

PR 1327, branch `feat/ui-like-the-artifact`, tested 2026-12-24 in a local copy (map from `alpha-test43.rbxl`), one player, tester kit. First try 13:04 to 13:09 UTC at 50b44c51. Second try 14:22 to 14:44 UTC at f7e5c5ff7. Nothing was uploaded, saved to Roblox or published. No frame rate was measured. Pictures are in `pictures3/`. The account name is painted over or replaced.

## The five worst

1. **BUY is pushed out of view on the part page on big screens** (22, 21). On the TV, BUY, SELL and two of the four stats need scrolling. At 1920x1080 SELL is cut off at the bottom. The description box is too tall and half empty. 1280x720 is fine (16). I didn't look up the cause.
2. **Spotting fails without a word under a low roof** (46). With a test roof and two test walls around the mech: 16 presses with the enemy under the crosshair, 0 red tags, no "Nobody spotted". Details under B. The roof was mine, not the map's.
3. **iPhone on its side, hangar: "LEVEL 41" lies over the headline** "DRIVE INTO AN AIRLOCK TO FIGHT" and the line below it (30). The checker doesn't catch overlaps.
4. **iPhone builder: taps on the mech did nothing after I had dragged the view** (36, 37, 38). No part, no red line. In a freshly opened builder taps worked. It can also be my simulated touch, so it needs a try on a real phone.
5. **The T was gone after SAVE and EXIT on the iPhone.** The reopened builder had 1 cube instead of 4. The mech was unfinished ("2 things to fix"), so SAVE may have refused it. Not looked into.

## Errors (step 1)

None names a script of ours. The client list holds five entries, all from my own test input. The server list holds data store warnings only, as in any local file. One of them, "Couldn't look up the weekly reward", comes from `Showcase:64` and has the same cause.

## Steps

| Step | State | Result |
|---|---|---|
| 6. First window after joining | Pass | Daily opened first after a fresh join (04). Heading and tabs are clear of Roblox's buttons, tabs start 20 px in |
| A. Build, PC | Partly | T of five cubes and the track worked, one click each (07, 08). One cube first went to the side because I aimed wrong. The track is two cells wide, so it sits half a cell off the middle. **Legs with the mirror: not tried** |
| A. Build, iPhone | Partly | T of five cubes: two taps each, all worked. Track in a fresh builder: first tap said "Tap the same spot again to add it", second placed it. Mirrored leg, tried once on a mech with a track: refused with "It has to reach the ground. Put it under a block", in **yellow, not red** (39). **Two mirrored legs: not achieved** |
| 2. PC, 1280x720 | Mostly | Table below |
| 3. Bigger and odd sizes | Partly | Scale 1.066 at 1366, 1.499 at 1080, 1.558 on the TV emulator (its screen is 1728x972). Part page: see the five worst. Featured is fine at all three (24, 25). On the TV, FEATURED was outlined while PARTS was open (22), after my key presses. Not seen: Parts and Crates lists, builder |
| 4. Phones and tablets | Partly | iPhone 17 Pro on its side only: hangar and builder. **Not seen: its shop, its fight, upright iPhone, Galaxy A06, iPad** |
| B. Spotting | Partly | Below |
| 9. Six finds | One of six | Leaderboard on the TV hides the menu buttons, and they come back (23). ADMIN stays and touches the window's corner |
| 7. Flip | Not started | |
| 5. Prompts | Partly | CLIMB IN shows once, I saw no black Roblox prompt, and a click boarded the mech. After the match it said TAP on a PC (47). I had used simulated touch before that, so it may be left over from it. Walking away and the controller's names: not tried |
| 8. First screens | Done, first try | Roblox starts at 1x1 for about 0.3 s |
| 10. `rbxassetid://nil` | Done | Printed nothing in this copy, so where it comes from is still unknown |

## Step 2, PC at 1280x720

The checker had 0 finds on every shop tab, the part page, the airlock, the fight and the results.

| Screen | What I saw |
|---|---|
| Hangar, Awards (01, 02) | Like the design. SCRAP is a word instead of the icon (expected) |
| Shop (10 to 13, 16) | Like the design: grade bars, light behind the models, green ribbons. The parts look smaller in their cards than in the design picture |
| Extras (14) | The starter pack fills the left 70%, the rest is empty. "Once for each pilot" is there twice |
| Season (15) | The cards in the premium row look cut off at the bottom |
| Builder (05d, 06) | Like the design, but it stands on an open grid under the sky, and the design picture shows the hangar behind. The checker calls the numbers 1 to 9 cut, but they look whole |
| Airlock, fight, results (40 to 43, 47) | Nothing wrong seen. The match had no real opponent |
| Not seen | Parts window, Clan, Stats, Titles, Travel, the card after being destroyed |

iPhone builder (33, 34): no BUILD heading, and POWER shows "5" without the limit. Both differ from the design picture. Long part names end in dots.

## B. Spotting

| Where | Presses | Red tags |
|---|---|---|
| On the lift in the open, closest and farthest zoom | 112 | 112 |
| Same place, test roof 70 studs above the mech's middle, test walls behind and beside it | 16 | **0** |

- **Only one direction counts.** I wanted 45 degree steps, but the mouse wasn't locked and the game's camera undid my turns. In the failed round every look direction was the same, and I assume that for the other rounds too.
- I couldn't move the mech to a real wall, slope or crane, because it stayed at the lift. So those are **not tested**, and roof and walls were not tried apart.
- Presses were sent through the `Spot` remote with the real camera. My own simulated Q did nothing, which I didn't look into.
- Failed position: camera (238.9, 194.4, -2134.3), look (0, -0.208, 0.978), mech (238.9, 117.6, -2083.3), enemy 381 studs along that look. The roof's underside was at y 187.6, so **the camera was inside the roof**.
- **Likely cause, from reading the code:** `MechCamera.clearLength` uses a sphere cast of 4 studs. The first cast stops the turning point right where the sphere touches the roof. The second cast starts there, and a sphere cast skips what it already touches, so the camera goes up into the roof. The server's `Spotters.isCamera` uses a thin ray, hits the roof and refuses without telling the player.

## Memory

32.8 GB free before opening, 27.9 after. At 14:27:54 it read **0 GB**: six `lune` processes that I didn't start held about 64 GB. I stopped play and tried to close my window, but it hung on a save prompt. Two minutes later they were gone and 46 GB was free, so I carried on in the same window. The rule was to close it below 6 GB, and I didn't manage that. After that it stayed at 38 GB or more. My window was closed at 14:44:55.
