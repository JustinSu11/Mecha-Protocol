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

**Part 2, the scripts and the checks.** I write it here while you do part 1: all four script folders at once from one commit, by a plugin that also compares them, then
steps 7 to 12 of SHARED2.md. Dry Dock's own place gets a file with the same scripts.

Justin is at the PC: no focus, no mouse, no keys, script input only. If the shared place is already open in a window of theirs, if somebody else is in it, or if less than
17 GB of memory is free: stop before you open it and write me the numbers and the largest programs. Below 6 GB free while it runs, wait with the next step and write me.
