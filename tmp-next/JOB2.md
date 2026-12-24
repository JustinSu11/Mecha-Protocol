# Short second look (about 25 minutes, one window, local copy only)

Code: branch `tmp/after-next-3`, commit f24f38d7c094e80eed113c145c41ec8c27d1f07a. Compared with the round before it only has four small screen fixes, a change to how bots walk around a wreck (#1368), a fix for the recoil of roof guns (#1370), and new names and Blueprint lines for the first 100 rebuilt guns and legs (#1377).

Rules as before: local copy only, never save to Roblox, never publish, never open the shared place. At most one other Studio window, 20 GB free on C, 12 GB free memory, stop Play under 5 GB. If a person is using the PC, don't start: report that instead.

Use the local copy of the last round, with the 104 swapped models in it (PartModels at 779 plus the 4 new ones), and this code in place of the old. Leave out the test-only change in `Match`.

**Important for every phone step:** pick the device in the emulator first and start Play after that. The game chooses its phone sizes when it starts. In the last round the pictures of the Galaxy A06 show PC sizes at the level and the Scrap, so the device was probably switched during Play.

1. **Galaxy A06 on its side, started that way (4 min).** Hangar: does the plate DRIVE INTO AN AIRLOCK TO FIGHT cover LEVEL? Write down the left and right edge of `MatchHud.NextMatch` and the left edge of `MatchHud.LevelAndScrap`, in pixels. Season page: the whole name "Season 1: Welcome to the Mechyard" stands above the bar, and the note ends with "premium reward you passed." Extras, Starter: "12 WASTELAND COLORS" is whole. Then the same three pages on an iPhone on its side. One picture each.
2. **iPad upright (1 min).** Featured page: a picture 1 second and one 4 seconds after opening. The crate OPEN YOUR CRATES is black only in the first one, because every card lights up from a dark shape.
3. **End of a match (4 min).** On PC, a script that looks at every frame: is the results band (`MatchHud`, the frame with DEFEAT or VICTORY) visible in the same frame as any menu button at the left edge (SHOP, PARTS, DAILY)? Expected: never, for the whole time from the end of the match until 2 seconds after the band is gone. The buttons do come back afterwards.
4. **Bots around a wreck (8 min).** Solo match with as many bots as the map takes, watched from a spectator seat, with a script that writes down for every bot once a second: position, whether it moves, whether it has shot in the last second. Expected: no bot stands still or slides along one wall for more than 20 seconds while an enemy is within 400 studs, and the match ends by itself. Write down the longest time any two bots within 400 studs of each other went without a shot. Flying bots too, if there are any.
5. **Roof cannon (2 min).** A Junk cannon on the roof and one on the side, fire level, watch from the side: every muzzle hops up a little, none jerks sideways or down.
6. **Blueprint lines (3 min).** A mech in the Blueprint look with a Leaf Spring (`SalvageLeg2`), a Lamp Post (`StreetRailgun`) and a Bucket of Bolts: the white edges lie on the shapes, none floats beside them. One close picture of each. The builder names `SalvageLeg2` Leaf Spring.
7. All red and orange lines of the log since Play. Then close the window.

Report for each step: passed or not, numbers, pictures of anything odd (branch `claude/project-thread-mivw2e`, folder `tmp-next-pictures-2`).
