# Upload the first 100 rebuilt guns and legs

Justin asked for these models ("Yes, all of them", 2026-12-24 11:01 UTC, and "Start getting them in when they pass", 11:02 UTC) and typed his
yes for this upload at 12:06 UTC: "yes you can upload tonights finished parts and my pc will be on all night". His message comes with the
instructions of this job. **Without it, upload nothing and say so.** All 100 parts passed the review. The job uploads the 927 meshes in
`names.txt` from the account that is signed in to Studio. **It changes nothing in any place: no edit, no save, no publish.** The branch is
never merged.

The turn in the shared place ends at **13:45 UTC**. Close your window by then, even if some meshes are missing.

1. A fresh folder: `git fetch origin tmp/weak-upload-1`, `git archive origin/tmp/weak-upload-1 tmp-weak-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free and that at most four other Studio windows are open. Otherwise stop and report. If the shared
   place (125952188173765) is open in any window, Justin's included, **stop and report**: a second window would close the first one. Never
   close a window you didn't open.
3. Take older upload plugins of ours out of `%LOCALAPPDATA%\Roblox\Plugins` (move them to a folder beside it, delete nothing), then copy the
   four files `Weak_10.rbxmx` to `Weak_13.rbxmx` into it. They only do something in the shared place, and only upload.
4. Open the shared place in a window of your own. Write down its version number. The plugins start by themselves, all four side by side. In
   Output each prints `MESH <name> <asset ID>` for each mesh and `Built <n>, failed <n>` at the end. They keep the IDs, so if one stops or some
   meshes fail, close your window without saving, open it again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an
   upload, stop and report the exact words.
5. Close your window **without saving**. Write down the version number again. Take the four plugins out of the folder.
6. Write `ids.txt`: one line for each mesh, `MESH JunkLeg.Primary.Foot 123...`, from the Output or from the Studio log files. Check it against
   `names.txt`: 927 names, no ID twice. Commit it alone to a new branch `tmp/weak-upload-1-ids` and push it. No pull request. If the time ends
   first, push what is there and say how many are missing.
7. Report both version numbers, the counts, how long it took, and anything that went wrong.
