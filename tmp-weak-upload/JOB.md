# Upload the other 183 rebuilt guns and legs, 26 repaired parts and 8 bot pilots

Justin typed his yes twice. Both messages come with the instructions of this job. **Without them, upload nothing and say so.**

- **183 guns and legs** (`Weak_20` to `Weak_27`): 2026-12-24 12:06 UTC, "yes you can upload tonights finished parts and my pc will be on all
  night". All 183 were finished that night and passed the review.
- **26 repaired parts and 8 bot pilots** (`Weak_30`, `Weak_31`): 2026-12-24 23:55 UTC, "Yes to all 4 of what needs me". Point 2 of the
  message Justin answered was the page with these 26 parts and 8 pilots, old and new, and the question if the rest can be uploaded.

This job uploads the 3,897 meshes in `names.txt` from the account that is signed in to Studio, the same way as the first 100 parts on
2026-12-24 at 13:15 UTC. **It changes nothing in any place: no edit, no save, no publish.** The branch is never merged.

The first 927 meshes took about 20 minutes, so expect about 85. Stop at the time in the message that came with this job, even if some
meshes are missing.

1. A fresh folder: `git fetch origin tmp/weak-upload-2`, `git archive origin/tmp/weak-upload-2 tmp-weak-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 6 GB of memory are free, and that at most one other Studio window is open.
   Otherwise stop and report. If the shared place (125952188173765) is open in any window, Justin's included, **stop and report**: a second
   window would close the first one. Never close a window you didn't open.
3. Take older plugins of ours (`Weak*`) out of `%LOCALAPPDATA%\Roblox\Plugins` (move them to a folder beside it, delete nothing).
   Roblox updated Studio on 2026-12-24, so look up the path of the program first. An older path may not work any more.
4. **Every round stands on its own.** Another session may need the shared place in between. After each round, report the round, the count and
   the time, and go on with the next one, unless a message told you to stop after the round. Then stop with no window of yours open.

   Four rounds, because all ten plugins at once would need too much memory:
   - round 1: `Weak_20`, `Weak_21`, `Weak_22`, `Weak_27` (1,316 meshes)
   - round 2: `Weak_23`, `Weak_24` (969 meshes)
   - round 3: `Weak_25`, `Weak_26` (1,092 meshes)
   - round 4: `Weak_30`, `Weak_31` (520 meshes)

   In each round: check first that nobody else has the shared place open. Copy that round's files into the plugin folder, open the shared place in a window of your own, and write down its version
   number. The plugins start by themselves, side by side. In Output each prints `MESH <name> <asset ID>` for each mesh and
   `Built <n>, failed <n>` at the end. They keep the IDs, so if one stops or some meshes fail, close your window without saving, open it
   again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an upload, stop and report the exact words. When all
   plugins of the round are through, close your window **without saving** and take the round's plugins out of the folder.
5. Write down the version number again after the last round. No plugin of ours may stay in the folder, because it loads in every Studio window. (In any other place these
   plugins do nothing: they only start by themselves in the shared place, and no longer answer the build signal `BuildKitModels` of other jobs.)
6. Write `ids.txt`: one line for each mesh, `MESH MilitaryQuadLeg.Primary.Shin 123...`, from the Output or from the Studio log files. Check it
   against `names.txt`: 3,897 names, no ID twice. Commit it alone to a new branch `tmp/weak-upload-2-ids` and push it. No pull request. Push it
   after every round too, so nothing gets lost.
7. Report both version numbers, the counts, how long each round took, and anything that went wrong.
