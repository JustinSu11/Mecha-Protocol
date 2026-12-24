# The last fixes, the phone shop button and one flight

About 12 minutes. Everything here is fixed in the code, and none of it has been seen in Roblox.

**Rules.** The same as in JOB.md: local copy only, never the shared place, no uploads, no frame rates, at least 14 GB of memory and 20 GB on drive C free, one window of your own, at most two Studio windows on the PC while one plays. Justin is awake: if he uses the PC, wait.

**Getting ready.** New temporary folder, `git archive origin/tmp/yard-test`, build `code.rbxl` and `yard.rbxl` as in JOB.md, open it, run the setup in Edit (an answer "without the look" is fine here). On Workspace: `YardSkip = true`. Save under the same local name. Attributes go on Workspace, during Play on the server's side. Keep every YARDTEST line and every red error.

1. **The first view.** Play. As soon as the player stands at the rig, a picture of the whole game view at 16:9. The camera is turned toward the builder's desk, and the whole word BUILD stands to the right of the menu.
2. **Stops in the builder.** Open the builder, open its part list with Q, press TEST, press T. Leave the builder and open PARTS in the menu at the left once. Keep the SLOW lines with their times. Round five had up to 331 ms. Now none should be over about 200 ms.
3. **One flight.** `YardMech = "flyer"`, wait for "the mech is out in the yard". The heights are printed four times a second for 40 seconds, so start right away: hold Space for 3 seconds, let go for 4 seconds, hold W for 3 seconds, then hold the left Shift key until it lands. A picture in the air while it flies ahead. After letting go it may rise about 25 studs more, and then the height has to stay the same to within a stud or two. It leans a little into the flight and comes down evenly.
4. **The closing wall.** `YardMech = "small"`, `FightSeconds = 135`, `YardStart = true`. A picture from the middle once the wall stands at 700 studs: the sky and the ground behind it may be tinted a little, not yellow all over. Then `YardEnd = true`, `FightSeconds = nil`, and stop Play.
5. **The shop button on a phone.** Pick the phone in the device emulator **before** Play, because the game chooses its phone sizes when it starts. A small one, about 667 by 375.
   - Sideways, Play. In the hangar: the button beside the folded menu says SHOP with a number behind it, and nothing of it is cut off. Then `YardMech = "small"`: in the mech SHOP is a square, with its icon exactly in the middle. A picture of each, at the phone's full size. Stop.
   - Upright, Play. In the hangar both buttons are free, and nothing lies over them. A picture. Stop.

If time runs out, stop wherever you are. Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result-7` on the branch `tmp/yard-test-result`. Close your window. Answer with the FAIL and SLOW lines first, then what you saw at each point. No pull request.
