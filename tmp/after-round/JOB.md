# The version after the next one, all together (local copy only, about 35 minutes)

Code: branch `tmp/after-round`. It is dev plus PRs 1347 (FIGHT button, closing arena, levels), 1381 (a kill repairs you), 1288 (guns hit harder, one
life is shorter), 1395 (six sounds only the pilot hears), 1397 (red edges on every hit) and 1377 (names of the rebuilt parts). Each was tried alone, never
all together. We look for what goes wrong between them.

Rules: own window, own local copy. Never open, change, save or publish the shared place, upload nothing, leave no plugin behind, change no code of the
game. Before you open the window: at least 20 GB free on C, at least 12 GB of memory free, at most one other window in Play. No frame rate is measured. If
there is no room, look again every few minutes for up to 40 minutes, then tell me. If Justin is using the PC for something heavy, wait. Stop Play below 5 GB
of free memory. No lune tests there. Studio was updated tonight, so look up its folder first.

1. `git fetch origin tmp/after-round`, archive it into a new temporary folder, `rojo build -o ../code.rbxl`, then
   `lune run tmp/after-round/place.luau ../map.rbxl ../code.rbxl ../after.rbxl`. The map is the one that PR 1381's test used (`heal.rbxl`, or the map
   beside it): the newest local place with the yard and lifts of PR 1347. Write down the commit and the map.
2. Open `after.rbxl`. The Output has to show `HEAL ready`, `PACE ready` and, in Play, `SOUND ready`. **Keep every line that starts with HEAL, PACE or
   SOUND and every red error.**

**Match 1, a whole one (PC, real input, no god mode)**
3. Press FIGHT, bots fill the match. Fight as a player would, with a mech of four guns (Tester Kit parts). While you fight:
   - Red edges: a machine gun that hits you makes a steady glow without blinking, also while your shield holds. One cannon hit that breaks nothing makes one
     stronger flash. Picture of each.
   - Hold the trigger until the energy is empty and 3 seconds longer. Boost until it is empty. Spot an enemy with Q. Lose a part. Each has a SOUND line.
   - Destroy a bot while you are damaged (weaken it on the server first if it takes long, the last shot is yours). All health and parts back, "Kill repair
     +N", **and no red flash at that moment**. Picture.
4. After you are destroyed, watch on from the seat until the match ends. No SOUND line may say WHILE NOT IN A FIGHT. Does a kill's repair or a hit on the mech
   you watch flash your screen? It must not.
5. Results: picture. Does the Scrap fit the HEAL pay line? Then press FIGHT AGAIN.

**Match 2, the closing arena**
6. Before it starts, on the server: `Workspace.FightSeconds = 150`. Use an EMP or blink, wait until it is ready again (one SOUND line). When the arena closes in,
   stay outside the circle for 15 seconds: how does it look and sound, with the red edges and the hit sound once for every tick? Tell me if it is too
   much. Picture. A kill outside the circle repairs nothing. Then go back in, the glow has to stop within a second.
7. Leave the match for the hangar the usual way once it is over. Dock, builder, TEST in the yard, back: no red flash, no SOUND line, no red error.

**Match 3, bots only, how fast it goes now**
8. `Workspace.FightSeconds = nil`, FIGHT again, park your mech: cloaked, anchored, far away, as in the bot tests, until the match ends or 6 minutes are over.
   I need all PACE lines. How many are left when the arena starts to close?

**Phone, 3 minutes** (pick a small iPhone in the emulator BEFORE Play)
9. One fight: the red glow doesn't hide the buttons, "Kill repair" and the energy ring are readable. Picture.

Close only your window. Push the lines as `lines.txt` and the pictures as `.jpg` to `tmp-after-round/` on your branch, no names of people, IDs or tokens. Tell me
what matched, what didn't, every red error, and what you skipped. If something of the test itself breaks, fix it in your folder, say what you changed, and go
on. Don't fix the game.
