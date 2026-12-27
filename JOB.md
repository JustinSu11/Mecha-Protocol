# Upload 54 sound files

Only start when Justin's own typed message names this upload ("yes, upload the 54 picked sound files", or his own words for it). Upload only: nothing is saved, synced or published in the shared place, and no branch is switched in the project folder.

1. Get this branch without touching the project's checkout: `git fetch origin tmp/sounds-upload-54`, then `git archive origin/tmp/sounds-upload-54 files list.tsv | tar -x -C <folder>`. Use a new folder `sounds-upload-54` inside `D:\projects\Mecha-Protocol\sounds`, because Studio already allows that one.
2. Compare each file's SHA-256 with `list.tsv`. Stop if one differs.
3. Upload them the way it went on 2026-12-25 (33 files): Studio's MCP `open_cloud_invoke`, in a window with the shared place open, as audio under Justin's account. Name: the file name without `.ogg`. Description: "Mecha Protocol sound". One at a time. **Write `ids.tsv` (file, id) after each one,** and skip what is in it already, so that nothing goes up twice if the job starts again.
4. Give the game (10789223016) access to each, as last time, and check that each ID loads in Studio.
5. Report the 54 lines of `ids.tsv` in your answer. Then delete the folder `sounds-upload-54` and close only the windows you opened yourself.

If the PC, Studio or auto mode refuses something: stop, leave it, and report the exact words.
