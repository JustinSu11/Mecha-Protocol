# The new version in the shared place, and the one test of everything

**The shared place is ready for Justin to publish: version 485. The backup from before is version 479.** Dry Dock's own file is ready too: `D:\projects\mp-test-place\Dry Dock.rbxl`, 44,281,535 bytes. I published nothing, restored nothing and changed no live setting.

No red line from the game's own scripts. What I didn't see is listed under "Not seen or skipped".

## What went in

| Step | Result | Time |
|---|---|---|
| Nine old map copies out | 140,208 pieces | |
| First arena | `ARENA OK, build`, `done` | 750 s |
| Hangar, 32 docks | `HANGAR OK, build`, `done` | 44 s |
| Last part models | 369 of 369, 234 old ones out | about 3.5 min |
| Pilot outfits | 8 of 8 | |
| Scripts | before: 525 lines the same, 0 differ. After: 662 the same, 649 scripts, 0 differ | |

| Counts | Before | After | After the test |
|---|---|---|---|
| Scripts | 520 | 649 | |
| PartModels, models | 891 | 1,026 | |
| PartModels, meshes | 6,522 | 8,111 | |
| PartModels, all pieces | 19,906 | 24,118 | 24,118 |
| SoloYard, all pieces | 49,305 | 66,420 | 66,420 |

The rest of the folders is the same before and after the test as well, and Workspace has no attributes left over.

## The test in the shared place (Studio's test save, all parts)

1. **Coming in: passed.** Hangar, climbing in, 60 frames a second.
2. **Normal match: passed.** Launch after 13.3 s, 15 bots move and shoot, music, 51 frames a second while walking, slowest frame 86 ms. A match with damage paid +121 XP and +972 Scrap (e427).
3. **Wide mech, giant, flyer: passed.** Legs of the wide mech and the giant without jumps or blinks. The giant fits the lift (e429) and walks 22 studs a second, because it is overweight. The flyer flew about 220 studs a second for a third of a circle, then the bots shot it down.
4. **Builder: passed.** Test drive and back (e430), mirrored part (e431), save, and the mech in the dock has the new parts.
5. **TRY IT and crates: passed.** TRY IT swaps all six legs and gives them back (e432). Kingpin (e433), ten Rustboxes on the iPhone 14 sideways (e434), pilot and name hidden and back. Nothing bought.

## Dry Dock and two players (copy of `Dry Dock.rbxl`, same scripts)

- **Dry Dock: passed.** Its loading screen says DRY DOCK with its own picture (e435), lift 32 (e436), 47 to 60 frames a second, one match to its results (+43 XP, +351 Scrap). FIGHT AGAIN queued at once, and the next match started about 15 s later.
- **Two players: passed.** I ran this on the Dry Dock copy and not in the shared place: 17.9 GB were free there, only 12.4 GB with the shared place open.
  - Each has a dock and sees the other's pilot and mech. Both get into the same match, on lifts of their own.
  - Round 1: a bot destroyed Player2. The card came with the pay, FIGHT AGAIN, WATCH and HANGAR.
  - Round 2: Player1 destroyed Player2 by script. Player2 watched Player1 (e437), switched to a rival (e438) and went back to the hangar.
  - Watching: 57 frames a second, slowest frame 72 ms, measured while the camera was stuck (next line), so not a fair number.
  - **Not a fault:** in round 1 the watching camera was stuck in the hangar. Studio's test tool had put the camera type back in the middle of the switch, its own log line says so. In round 2, without that call, it was right from the start.
  - Memory: 17.9 GB free before, 7.4 GB after the start, 4.9 GB after about 4 minutes. That is below the limit of 5 GB, so I ended round 1 there. Round 2 ended at 6.1 GB.

## Findings, all small

- **Shop, Parts tab, the first time:** the card of Richter Stilt showed only a scrap of the leg for at least 8 s, without the word LOADING (e439). A minute later it was complete, and all its 15 meshes load. The design doc says that a loading card shows LOADING.
- **Kingpin, the first time:** the platforms were empty with LOADING for up to 10 s.
- **Results screen:** it says "You came 7th of 16" and next to it "2ND OF 16" over the time survived (e427). The second one is the place for surviving, which the design doc allows. It reads like a contradiction, so that is a question of taste.
- **Yellow lines in the two-player windows:** 14 images that aren't in `models/assets.json` or the code didn't load. I don't know what they belong to. I saw no gap on the screen.

## Not seen or skipped

- **Real saves:** not possible. Studio has no access to the data stores ("Studio access to APIs is not allowed"). I changed no setting. Saving shows only after publishing.
- **Moving players from the hangar to Dry Dock** (between the two places): only after publishing.
- The arena closing in: every match was over for me before that.
- The giant's results screen: I only saw its reward afterwards.
- FIGHT AGAIN in the Mechyard: my click came too late there. I saw it work on Dry Dock.
- The very first loading screen with the game's name.
- Two players: squads, a player who leaves in the middle, buying and saving at the same moment, and cloak, EMP and shield from the other screen.

## Red lines

- `StudioAccessToApisNotAllowed` for the data stores, as expected.
- Two from my own test scripts, and some from Roblox's own menus in one of the test windows.
