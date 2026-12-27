# The last save turn: hangar, arena, last models (one window, about 2 hours)

DRAFT, not started. Waits for: the joint PR in dev, Danny's agent's sync of that commit, the passed tests of the arena and of the second model swap, and for the arena
Justin's word after they have seen its Roblox pictures. I fill in the numbers in brackets then.

The rules of SHARED1.md hold: backup first, never publish, never restore a version, no live setting, no MAKE ME A NEW PLAYER, no SHUT DOWN, no purchase window. Nobody
else has the shared place open. 20 GB free on C, 17 GB of memory free.

1. Open it. **Look first, change nothing:**
   - Scripts: dev `[commit]`, `[count]` of them, the text of each one.
   - The version number went from 449 to 450 on 12-25 before 16:25 UTC without a save by us. Compare the contents with your report on 449: scripts, PartModels, ServerStorage.
   - The shield's two meshes, 86791219605287 and 129212034074620, belong to the same account as the effect pictures. Both have to load in Play in this place.
   - `strays.luau`: scripts that aren't from the repo. The local map file had two called `SoundLog`, marked TEST ONLY. If one is in here, stop and write me its lines.
     It also had `ServerStorage.DockTest`, four scripts of an old dock test. If it is here, write down what is in it and leave it in: old copies only go with Justin's yes.
   - `loads.luau`: every LOADS line that isn't fine, and by name the 17 pictures of FxImages (Blaze2 above all).
   - `old-copies.luau` as it is: the nine copies, BeforeDock01 first, because it wasn't in the local file.
   - The counts of SHARED1.md step 2.
2. **Save once: the backup.** Its version number.
3. **Old map copies out:** `old-copies.luau` with `DELETE = true`. Nine, never `OldPartModels`. The count of ServerStorage falls by about 140,199.
4. **Arena:** `tmp/arena-place`, 3f5b17fd or newer, its JOB.md, about 25 minutes, up to 12.4 GB for Studio. Justin approved it on 12-26 at 22:25 UTC, after its Roblox pictures. Finished with `done`
   before the hangar starts. ScrapyardKit with an empty Modules folder is right afterwards.
   The rehearsal of 12-27 took 715 seconds, 8.7 GB at most.
5. **Hangar:** `tmp/hangar-place`, 0ac7e82b, its JOB.md. It took 43 seconds in the local copy. In this place it finds the hangar by itself, don't set `MechaHangarCopy`.
6. **Last models:** `tmp/weak-swap-2`, c25dde98 or newer, `SWAP.md`. All four plugins have to answer before anything changes. Its local test passed on 12-25, 09:45 UTC:
   234 old models out, 369 in, so 135 more than before (891 become 1,026, as in the rehearsal of 12-27), `WEAK ok: 369 of 369 models` and `PILOT done: 8 of 8 looks`. About 25 minutes, the swap itself 7.
   check-models names a bone "Rubble" of ForbiddenRailgun: a false alarm, no mesh hangs on it.
   **The Kingpin film's folder (SKIP this unless I say that the film ships, Justin stopped it on 12-26):** `ReplicatedStorage.CrateFilms.Kingpin`, 268 models, `Pane` and the folder Surfaces, with `crate-film/in/upload/install-ready.luau` from `tmp/crate-film-in` 97481c59, run in Edit
   after the hangar, because it copies the yard's floor. It returns `KINGPIN MODELS IN: 268 meshes`. `NOTHING CHANGED` means it failed: run it once more. Then
   `ReplicatedStorage.Shared.KingpinFilm` has to hold six texts that aren't empty: Digits, Heads, Pieces, Plates, Tracks1 (190,000 letters), Tracks2 (187,700).
7. `/mnt/project-files/alpha/check-ids-everything.luau` (I copy it into this folder): 2,697 names, those of the arena among them. Every LOOK line is a finding.
8. `strays.luau` again, the names of the children of ServerStorage and Workspace, the attributes of all jobs gone. **Save.** Its version number.
   The rehearsal's file had 41.4 MB with the old map copies in it. Roblox takes places up to 100 MB.
9. Play, 15 minutes, with the test account: hangar, yard, one match with bots to its results and back, the parts window, one crate look (no purchase).
10. **Real saves, twice over.** Never tested so far, because a local copy can't reach them. "Server & Clients" with 1 client: that player is Roblox's own test player with a
    negative number, so no real person's save is touched. If the log says "Studio can't reach saves", stop here, write it down and change no setting. Otherwise: put one part
    on the mech, paint it, save, note Scrap, level, parts, builds and first steps, play one match to its pay, press FIGHT AGAIN or go back, close the client the normal
    way. Wait 10 seconds, stop, start the same again: everything is as it was. Then once more, stopped in the middle of a fight without a goodbye: the second start may wait
    up to 5 minutes for the save's lock, says so on the screen, and nothing is lost but that fight.
11. Stop, compare the counts with step 8. Close. Report as in SHARED1.md, step 12.

Last step: delete the temporary files that this job made itself, once its results are pushed. Keep every backup. Never touch files of earlier jobs or other threads.
