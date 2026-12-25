# A short look at two fixes (local copies only, about 12 minutes)

Rules as in JOB.md: own window, own local copies, never open, change, save or publish the shared place, upload nothing, leave no plugin behind, change no
code of the game. Before you open the window: at least 20 GB free on C, 12 GB of memory free, at most one other window in Play. No frame rate is measured.
If there is no room, look again every few minutes for up to 40 minutes, then tell me. Stop Play below 5 GB of free memory. No lune tests there, only the
build of the places. Pick a device in the emulator BEFORE Play starts. Never press MAKE ME A NEW PLAYER, SHUT DOWN or anything that costs Robux.

**Place A: branch `tmp/after-round-2`.** Build it like in JOB.md with `tmp/after-round/place.luau` and the same map as in the last round (test floor).
On a PC, one match with bots, `Workspace.FightSeconds = 150` on the server before it starts.
1. When the arena closes in, stay outside for 15 seconds with nobody shooting at you, long enough to lose parts. Expected: the red plate, the slowly
   swelling red edge, health and parts go down, **no extra flash and no hit sound (no `SOUND HitSelf` line) at the bites.** PartLost lines are fine. How
   does it feel now, is it clear that you are losing health? Picture.
2. Still outside, let a bot hit you once or do it on the server with `MechHealth.hitPart` and a bot as the attacker: that one does flash and does sound.
3. Let your mech be destroyed by a bot. Within the next 4 seconds, picture: WRECKED BY, the MECH DESTROYED card and CLIMB IN if it is there. Nothing may
   cover anything else. If you wake up away from your rig, walk to it and see whether CLIMB IN sits above the card.

**Place B: branch `tmp/next-all`** (the version right after 434). Use the map of the last test of that branch (JOB8.md there, today's hangar). `place.luau`
of branch A works for it too if you leave out its patches of the pilot's six sounds, which that version doesn't have.
4. Phone, the smallest iPhone in the emulator, landscape: one fight. On the server give your squad a score of five digits, or look at the score bar with
   the attributes the HUD reads. "YOUR SQUAD" and the number may not touch, and the kill feed on the right stays readable. Picture.
5. Same phone: get destroyed. Picture of WRECKED BY + card + CLIMB IN within 4 seconds, same question as in 3.
6. If the emulator has a TV or console size: the same moment there. WRECKED BY has to be as large as the rest, not smaller. Do it twice in one Play if you
   can (a second death), because the second one was wrong before. Otherwise say it was not tried.

Close only your window. Push the pictures as `.jpg` to `tmp-after-round-2/` on your branch, no names of people, IDs or tokens. Tell me what matched, what
didn't, every red error and what you skipped. Don't fix the game.
