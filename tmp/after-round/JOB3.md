# Melee, the outfit editor and everything else together (local copy only, about 30 minutes)

Code: branch `tmp/after-round-3`. It is the last round's version plus melee (blades that cut, deeper punches, a cloaking part, two melee mechs to copy, bots
that fight up close), the outfit editor and a fix in the builder. Each was tried alone. We look for what goes wrong between them. Win rates and
the pace are not the question.

Rules: own window, own local copy. Never open, change, save or publish the shared place, upload nothing, leave no plugin behind, change no code of the game.
Before you open the window: at least 20 GB free on C, 12 GB of memory free, at most one other window in Play. No frame rate is measured. If there is no
room, look again every few minutes for up to 40 minutes, then tell me. Stop Play below 5 GB of free memory. No lune tests there, only the build of the
place. Never press MAKE ME A NEW PLAYER, SHUT DOWN or anything that costs Robux: in the outfit editor only look at BUY, never confirm Roblox's window.

1. `git fetch origin tmp/after-round-3`, archive it into a new temporary folder, `rojo build default.project.json -o ../code3.rbxl`, then
   `lune run tmp/after-round/place.luau <map.rbxl> ../code3.rbxl ../after3.rbxl`. The map is the same as in the last round (test floor, with the yard
   and lifts of the FIGHT button). Output has to show `HEAL ready`, `PACE ready`, `STORM ready` and in Play `SOUND ready`. **Keep every line that starts
   with HEAL, PACE, STORM, MELEE, CLOAK or SOUND and every red error.**

**Match 1: you drive Buzzsaw (PC, real input, no god mode)**
2. In the builder open the archive, take the ready-made Buzzsaw (the Tester Kit gives you the parts). In the panel YOUR MECH: do names and numbers stand clear
   of each other, FIREPOWER too? Picture. Then TEST in the yard and cut a practice target: does it cut, do sparks and sound fit?
3. On the server: `Workspace.StrongBots = true`, `Workspace.FightSeconds = 150`. Press FIGHT. All bots drive melee mechs now. In the fight:
   - Let one cut you, then let one punch you. Is the red edge a steady glow while you are being cut, or does it flicker? Hits sound at most about 6 times a
     second. Picture.
   - Destroy a bot with the blades (weaken it on the server first if it takes long, the last cut is yours). "Kill repair +N" has to show.
   - When the arena closes in: do the melee bots walk back inside and fight on there? Look at the STORM lines: nobody should stay outside for more than
     about 20 seconds unless it is jammed, on its side or its movement parts are gone. Do bots stand around at the edge?
4. Get destroyed. WRECKED BY, the card and CLIMB IN clear of each other? Watch a melee bot from the seat for 20 seconds.
5. Results: picture. Does the Scrap fit the HEAL pay line, damage by blades counted?

**Match 2: guns and a cloak**
6. A mech with four guns and a Junk cloaking part (the one ability). In the yard's TEST: cloak on, off again. The dial or line says how long it lasts, and
   "Cloak in N s" after it.
7. `Workspace.StrongBots = nil` (a normal mix), FIGHT, `FightSeconds` stays 150. Cloak while a bot shoots at you from far away: does it lose you? Shoot: the
   cloak ends. One SOUND AbilityReady line about 10 seconds later. Then stand outside the closing circle while cloaked: the first bite may end the
   cloak (that is right). Every CLOAK line needs its reason: energy out, attack, damage or the key.

**Hangar**
8. Menu, OUTFIT: open, put on two things, save, close. Then dock and CLIMB IN: does the pilot in the rig wear it? One more match start and return: still
   on? Shop and builder open and close after it as before.

**Phone, 4 minutes** (smallest iPhone in the emulator, pick it BEFORE Play)
9. A fight with Buzzsaw: no FIRE button (there is no gun), nothing sits in its place, BOOST and the other buttons reachable. Picture. OUTFIT once open. Picture.

Close only your window. Push the lines as `lines3.txt` and the pictures as `.jpg` to `tmp-after-round-3/` on your branch, no names of people, IDs or tokens.
Tell me what matched, what didn't, every red error and what you skipped. If something of the test itself breaks, fix it in your folder, say what you
changed, and go on. Don't fix the game.
