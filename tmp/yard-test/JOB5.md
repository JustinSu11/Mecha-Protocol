# Nine fixes from round four, fifth round

About 22 minutes. Round four found nine problems. All are fixed in the code, none has been seen in Roblox.

**Rules.** The same as in JOB.md and JOB4.md: local copy only, never the shared place, no uploads, no frame rates, at least 14 GB of memory and 20 GB on drive C free, one window of your own, at most two Studio windows on the PC while one plays.

**Getting ready.** New temporary folder, `git archive origin/tmp/yard-test`, build `code.rbxl` and `yard.rbxl` as in JOB.md, open it, run the setup in Edit, save under the same local name. Press Play and wait for `YARDTEST RESULT done` (about 5 minutes). Keep every YARDTEST line and every red error.

- **The freeze.** Lines with SLOW say when the server or the screen stopped for more than 120 ms. Round four had one of about 1,000 ms right before "Loading", and one of 420 to 540 ms around "Ready". Now there may be none over about 200 ms.

**Then by hand, still in Play, in this order.** Attributes go on Workspace on the server's side. If time runs out, stop wherever you are.

1. **The first view.** Right after `YARDTEST RESULT done`, set `YardDock = "small"`, press nothing and take a picture of the whole game view at 16:9. The camera now starts 20 degrees turned toward the builder's desk. The whole word BUILD must stand to the right of the menu, and nothing of the rig may cover the pilot. If the view didn't turn, stop Play, start it again and take the picture as soon as the player stands at the rig.
2. **Back from TEST, twice.** `YardDock = "small"`. Open the builder at the rig, press TEST, drive a little, press T (BACK TO BUILD). The builder's camera must look at the mech again, not at the dock. Do it a second time without closing the builder. A picture right after each return.
3. **The closing wall up close.** `YardMech = "small"`, `FightSeconds = 135`, press FIGHT. When the edge has started to move in, drive to it. One picture with the camera right next to the wall, one with the wall between the camera and the mech, one from inside looking out. Round four was yellow all over there. Now you must be able to see through it, with the line on the ground still clear. Then `YardEnd = true` and `FightSeconds = nil`.
4. **Results after a loss.** `YardMech = "small"`, press FIGHT, and when the mech stands in the arena `YardLose = true`. A picture when the mech is wrecked (WRECKED BY shows) and two of the results. Nothing may lie over the results: no WRECKED BY, no CLIMB IN, no ADMIN. Once they are gone, CLIMB IN and ADMIN must be back.
5. **FIGHT in the builder.** `YardDock = "small"`, open the builder, place one block and don't save. A picture of the bar at the top: FIGHT stands left of TEST. Press FIGHT with the mouse. In the arena the mech must have the block. `YardEnd = true`. The same once more with another block and Enter in place of the mouse. Open the builder afterwards: both blocks are still there.
6. **TRY IT on the starter mech.** `YardDock = "starter"`. In the shop, press TRY IT on a spider leg, then on a wheel, then on a railgun. None may be refused. A picture of the mech in the yard each time: is the new part on it, does it hang in the air, does the mech stand and drive? After each one the player must be back with their own mech.
7. **The open lids.** `YardMech = "giant"`, wait for "the mech is out in the yard", `YardStart = true`. A picture as soon as the loading screen is gone, one a second later, one when the mech is up. The first one must show the arena and the open shaft, no rusty ceiling. Once up: one picture of the ground beside two other lifts, from about 1,000 studs away. No pale strips may lie there.
8. **Small phone, only if two minutes are left.** Device emulator, a small phone held sideways (Galaxy A06 or iPhone SE). Three pictures: FIGHT below the builder's bar, the arena's warning while the mech stands outside the closing edge (it must stay clear of the crosshair), and the results (no number may lie under a button).

Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result-5` on the branch `tmp/yard-test-result`. Close your window. Answer with the FAIL and SLOW lines first, then for each of the points what you saw. No pull request.
