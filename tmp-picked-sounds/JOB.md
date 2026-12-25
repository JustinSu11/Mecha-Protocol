# Upload 33 sound files (25 sounds) and give the game access

Justin's yes, typed in the project chat on 2026-12-25 at 07:26 UTC: "Level borders look good, and yes you can upload the 25 sounds and delete old map copies". It answers this question: "Can I upload the sounds you picked and give the game access to them? It takes about 20 minutes with Mecha Protocol open on your PC, and nothing gets published." Deleting the old map copies is NOT part of this job. Another thread does that.

The files were all made by Danny's agent for this game.

1. Check first: drive C has at least 20 GB free, and at most one other Roblox Studio window is open, so that two are open with ours. Is a window open that already has the shared place? Then don't open a second one, say so and stop. Never close a window that this job didn't open.
2. Get the files without switching the branch of D:\projects\Mecha-Protocol: `git fetch origin tmp/picked-sounds`, then put the folder `tmp-picked-sounds` of `origin/tmp/picked-sounds` into `D:\projects\Mecha-Protocol\sounds\picked-upload\` (that place is approved in Studio). Check the 33 hashes in `list.tsv` (first 12 digits of SHA-256). Never `git add` them.
3. Open the shared place Mecha Protocol. Don't save it, don't publish it, don't change anything in it.
4. Upload each file ONCE as audio with Studio's `open_cloud_invoke`, under Justin's account (238398814), like the cannon on 2026-12-24. Name: `Mecha ` + the file name without its ending. Write each ID down right after it, in `ids.tsv` next to the files (file, tab, ID), so nothing goes up twice. If an upload is refused, stop and keep the exact words.
5. Give the game (universe 10789223016) access to the new IDs: PATCH `/asset-permissions-api/v1/assets/permissions`, subject Universe, action Use.
6. Check each ID: its review state, and that it loads in Studio with a length close to the one in `list.tsv`.
7. Close the window that this job opened, without saving. Move `sounds\picked-upload` out of the repo folder, to the desktop folder for finished jobs or the temp folder.
8. Answer with all 33 lines: file, ID, review state, loaded length. Then anything that didn't work, in the exact words.

If the PC or auto mode refuses a step, stop and leave it, and say the exact words.
