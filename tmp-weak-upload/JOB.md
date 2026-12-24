# Upload the other 183 rebuilt guns and legs

Justin asked for these models ("Yes, all of them", 2026-12-24 11:01 UTC, and "Start getting them in when they pass", 11:02 UTC) and typed his
yes for the upload at 12:06 UTC: "yes you can upload tonights finished parts and my pc will be on all night". His message comes with the
instructions of this job. **Without it, upload nothing and say so.** All 183 parts were finished that night and passed the review. The first
100 went up the same way at 13:15 UTC. This job uploads the 3,377 meshes in `names.txt` from the account that is signed in to Studio. **It
changes nothing in any place: no edit, no save, no publish.** The branch is never merged.

The first 927 meshes took about 20 minutes, so expect about 70. Stop at the time in the message that came with this job, even if some
meshes are missing.

1. A fresh folder: `git fetch origin tmp/weak-upload-2`, `git archive origin/tmp/weak-upload-2 tmp-weak-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 6 GB of memory are free, and that at most one other Studio window is open.
   Otherwise stop and report. If the shared place (125952188173765) is open in any window, Justin's included, **stop and report**: a second
   window would close the first one. Never close a window you didn't open.
3. Take older plugins of ours (`Weak*`) out of `%LOCALAPPDATA%\Roblox\Plugins` (move them to a folder beside it, delete nothing).
4. Three rounds, because all eight plugins at once would need too much memory:
   - round 1: `Weak_20`, `Weak_21`, `Weak_22`, `Weak_27` (1,316 meshes)
   - round 2: `Weak_23`, `Weak_24` (969 meshes)
   - round 3: `Weak_25`, `Weak_26` (1,092 meshes)

   In each round: copy that round's files into the plugin folder, open the shared place in a window of your own, and write down its version
   number. The plugins start by themselves, side by side. In Output each prints `MESH <name> <asset ID>` for each mesh and
   `Built <n>, failed <n>` at the end. They keep the IDs, so if one stops or some meshes fail, close your window without saving, open it
   again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an upload, stop and report the exact words. When all
   plugins of the round are through, close your window **without saving** and take the round's plugins out of the folder.
5. Write down the version number again after the last round. No plugin of ours may stay in the folder, because it loads in every Studio window.
6. Write `ids.txt`: one line for each mesh, `MESH MilitaryQuadLeg.Primary.Shin 123...`, from the Output or from the Studio log files. Check it
   against `names.txt`: 3,377 names, no ID twice. Commit it alone to a new branch `tmp/weak-upload-2-ids` and push it. No pull request. Push it
   after every round too, so nothing gets lost.
7. Report both version numbers, the counts, how long each round took, and anything that went wrong.
