# Upload one sound file, Countdown-k.ogg

Justin picked it on 2026-12-27 at 20:16 UTC and said at 20:02 UTC: "you can upload anything for this game to my roblox account". Upload only: nothing is saved, synced or published in the shared place, and no branch is switched in the project folder.

1. Get this branch without touching the project's checkout: `git fetch origin tmp/sounds-upload-countdown`, then `git archive origin/tmp/sounds-upload-countdown files list.tsv | tar -x -C <folder>`. Use a new folder `sounds-upload-countdown` inside `D:\projects\Mecha-Protocol\sounds`, because Studio already allows that one.
2. Compare the file's SHA-256 with `list.tsv`. Stop if it differs.
3. Upload it the way the 54 files went: Studio's MCP `open_cloud_invoke`, in a window with the shared place open, as audio under Justin's account. Name: `Countdown-k`. Description: "Mecha Protocol sound". Upload it once only. If you can't tell whether it went through, look for `Countdown-k` in the account's audio before you try again.
4. Give the game (10789223016) access to it, and check that it loads in Studio and is 0.3 s long.
5. Report the ID and Roblox's review state. Then delete the folder `sounds-upload-countdown` and close only the windows you opened yourself.

If the PC, Studio or auto mode refuses something: stop, leave it, and report the exact words.
