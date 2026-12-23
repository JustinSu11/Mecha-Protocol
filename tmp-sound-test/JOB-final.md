# Last check of the sounds: does each one load, and is the lift quiet afterwards

Part 1 opens the shared place only to read. Everything else happens in a local copy. Never save, sync or publish the shared
place, never switch the branch of `D:\projects\Mecha-Protocol`, never `git add` a sound file, and close only windows that you
opened. If something refuses, stop and report it word for word.

## 1. Has Roblox approved the sounds? (3 minutes, the shared place)

1. `git fetch origin feat/fight-sounds tmp/sound-test`. Compare all 124 IDs in `src/shared/SoundFiles.luau` of origin/feat/fight-sounds with `sounds\fight-upload\ids.tsv` (as sets: every ID in one is in the other). Report any difference.
2. Open the shared place in your own window and read the moderation state of all 124 with `open_cloud_invoke`, as after the upload. Close the window without saving.
3. Send me a short note right away: how many are Approved, Reviewing and Rejected, with the names of the last two groups. Then go on.

## 2. Build the local copy

As in `JOB.md`, but WITHOUT the stand-in `SoundFiles.luau` (it is gone from the branch): `git archive` of origin/feat/fight-sounds and of origin/tmp/sound-test into a new temporary folder, only `SoundLog.client.luau` into `src/client/`, `rojo build`, `lune run tmp-sound-test/place.luau <newest local map> code.rbxl sound-final.rbxl`, open it.

## 3. Does every sound load? (2 minutes, Edit)

Run `tmp-sound-test/loadall.luau` with execute_luau. Pass: "124 of 124 loaded with the right length". Report every other line. The right length shows that each name has its own recording.

## 4. In play (about 6 minutes)

1. `Bracket = "Rookie"`, one player. In the hangar `LoopsNow` has Hangar. Ready up and ride the lift. Pass: `Creak` isn't in `Names` in the first 15 seconds after the lift ends, FightStart is heard once, `LoopsNow` has Arena.
2. `BotTest = 10`, `MechTest = 0`, a new play, 3 minutes. Pass: guns, hits, Burst, PartBreak and Explode are in `Names`, `AllMost` stays below 100, and Output has no error from our scripts and no line about a sound that failed to load or has no permission.
3. If it is quick by script: fire guns of three grade 10 to 12 sets that weren't tried yet. Pass: `<Set>Fire` is in `Names`.

## Report

Each pass or fail, `loadall`'s answer, `Names` and `AllMost` of both plays, and every error or warning in Output that names a sound, word for word. At the end `save_place` (the local file), then `close_place`.
