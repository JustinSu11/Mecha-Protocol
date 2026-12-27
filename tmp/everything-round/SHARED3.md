# The save turn, now (2026-12-27, 23:30 UTC on)

Justin typed at 23:28:10 UTC: "Let me get this straight, are you putting the changes in the shared studio place called Mecha Protocol by GummyChamp7? thats what I need
you to do and I'll publish from there", and at 23:29:32 UTC: "No don't leave it out, we can put it in and I'll publish it then you can test it" (Dry Dock).
So everything goes into the shared place now, by us, the scripts too. **Never publish, never restore a version.** SHARED2.md holds, with these changes:

**Part 1, start at once.** Steps 1 to 6 of SHARED2.md in this order:
1. Look first (step 1). The scripts have to be dev `a4f4a5d3`, 520 of them, and `PartModels` 891. The place says 468 or more: compare the contents, not the number.
   If something differs, write me what, and go on with step 2 anyway: the backup changes nothing.
2. Save once: the backup. Its version number.
3. The nine old map copies out, `OldPartModels` and `ServerStorage.DockTest` stay.
4. Arena: `tmp/arena-place` **126b6386**.
5. Hangar: `tmp/hangar-place` 0ac7e82b.
6. Last models: `tmp/weak-swap-2` c25dde98. No Kingpin film.

Then stop, **don't save**, keep the window open and report. From step 4 on the place has the new map with the old code, so nobody can play it until part 2 is in.

**Part 2, the scripts, the checks and Dry Dock's file.** In the same window, after part 1:
1. `code/CodeSwap.rbxm` (this folder, commit 048e1b7a of `tmp/everything`, compared and tried in Lune) goes into the Plugins folder. When the output says `CODE plugin ready, 048e1b7a`, take the
   file out again. If it doesn't load into an open window, close and reopen the place only after you wrote me: part 1 isn't saved yet.
2. In Edit, `workspace:SetAttribute("MechaCode", "before")`. It has to answer `CODE ok: 525 the same, 520 of them scripts, 0 differ`. `CODE DIFFERS` lines are findings: stop and write me.
3. `"swap"`. It takes the four folders out, puts the new ones in and has to answer `CODE ok: 662 the same, 649 of them scripts, 0 differ`. On anything else: `"undo"`, stop, write me.
4. Steps 7 and 8 of SHARED2.md: `check-ids-everything.luau` (from /mnt it is in this folder as `check-ids-everything.luau`), `strays.luau`, names and counts, no attribute of a job left. Write down every
   attribute that Workspace has. `MatchServers` must not be there. **Save.** Its version number.
5. **Before any Play:** write me the version number at once. Then step 9 with the one test of everything (I send the list), and step 10, the real saves.

**Part 3, Dry Dock's place, without a window,** any time while something else runs: `rojo build default.project.json -o code.rbxl` on `tmp/everything` 048e1b7a, then
`lune run tmp/everything-round/code/map-place.luau <everything-r/dry-dock-3.rbxl> <code.rbxl> "D:/projects/mp-test-place/Dry Dock.rbxl" map` in this folder's branch. It stops if the arena is wrong. Its size in MB.
Don't publish it: Justin does. The old `test-hangar.rbxl` and `test-drydock.rbxl` aren't needed any more, delete them.

Justin is at the PC: no focus, no mouse, no keys, script input only. If the shared place is already open in a window of theirs, if somebody else is in it, or if less than
17 GB of memory is free: stop before you open it and write me the numbers and the largest programs. Below 6 GB free while it runs, wait with the next step and write me.
