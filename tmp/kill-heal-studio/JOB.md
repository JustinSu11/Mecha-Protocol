# Studio job: every kill repairs you, and the new match pay (local copy only, about 25 minutes)

Code: branch `tmp/kill-heal-studio`. It is draft PR 1381 (on top of PR 1347) plus this folder. Justin approved both changes on 2026-12-24. What the
game should do is in `docs/DESIGN.md` under "Health and Scrap in a match" and "What a fight pays".

Rules: own window, own local copy. Never open, change, save or publish the shared place, upload nothing, leave no plugin behind, change no code
of the game. Before you open the window: at least 20 GB free on C, at least 12 GB of memory free, at most one other window in Play. No frame rate
is measured, so it can run beside another window. If there is no room, look again every few minutes for up to 40 minutes, then tell me. If Justin
is using the PC for something heavy, wait. Run no lune tests there.

1. `git fetch origin tmp/kill-heal-studio`, archive it into a new temporary folder, `rojo build -o ../code.rbxl`, and then
   `lune run tmp/kill-heal-studio/place.luau ../map.rbxl ../code.rbxl ../heal.rbxl`. The map is a copy of the newest local place that has the new yard and
   lifts of PR 1347. Write down the commit and the map.
2. Open `heal.rbxl`, look at the Output for `HEAL ready`. **Keep every line that starts with HEAL and every red error.**

**Match 1, on the PC, with real input** (press FIGHT, bots fill the match; god mode off, or it hides what we look for)
3. Before the first kill, let bots shoot off at least one part of your mech. Then destroy a bot. If your aim takes too long, weaken the bot on the
   server first, but the last shot must be yours, fired by the mouse. Expected: all health back at once, lost parts snap back on, "Kill repair +N"
   under the crosshair for 2.5 seconds, the repair sound for about a second. One picture right before the kill, one within 2 seconds after it.
4. Press R, and X on an emulated controller: nothing may happen, and no Repair button, dial or held Scrap may be on the screen. No Scrap piles in the arena.
5. Destroy a second bot with a full mech: no notice should come up, because nothing was repaired.
6. Get destroyed, or win. Picture of the results. The Scrap there has to be 200 for each minute in a fight + dealt / 5 + 250 for each mech
   destroyed (more or less by Power) + 700 for a win. The HEAL pay line has the numbers. Boosts come on top.

**Match 2, leaving in a fight**
7. Deal some damage, then set `Workspace.HealKick = true` on the server. A `HEAL pay out` line with Scrap above 0 has to come before the player is gone,
   and no red error. Stop.

**Phones** (pick the device in the emulator BEFORE Play starts)
8. Small phone (iPhone SE size), sideways: into a match, picture of the fight screen, a kill, picture with the notice. Nothing overlaps, no Repair button.
   The same with an iPad if time is left.

**First fight**
9. Set the Workspace attribute `TesterKit` to false in edit mode, then Play: a new player's first fight. There is no step about standing still to repair,
   destroying the practice target repairs the mech, and one line says so. Picture of that line. Set it back afterwards.

**Big mechs**
10. In Play, set `Workspace.HealLoad = true` on the server. Four mechs stand on a floor 4,000 studs up, lose about half of their Power and destroy a
    starter mech each. Wait for `HEAL load done` (about a minute). Expected: 100% health, as many blocks after as whole, moved only a few studs, upright.
    One picture of the huge one right after its repair, to see that no part is out of place.
11. Close only your window. Push the lines as `lines.txt` and the pictures as `.jpg` to `tmp/kill-heal-studio/result` on a new branch
    `tmp/kill-heal-studio-result`, no pull request. No names of people, IDs or tokens. Tell me what matched, what didn't, and every red error.

If something of the test itself breaks, fix the test in your folder, say what you changed, and go on. Don't fix the game.
