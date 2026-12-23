# Hear every sound once, in a local copy

Local copy only. Never open, save, sync or publish the shared place, never switch the branch of `D:\projects\Mecha-Protocol`,
and close only the Studio window you opened. Another thread is working in the shared place right now, so leave its window
alone. If something refuses, stop and report it word for word.

## Build the place (in a new temporary folder)

1. In the project folder: `git fetch origin feat/fight-sounds tmp/sound-test`. Then `git archive origin/feat/fight-sounds src default.project.json rokit.toml` into the temporary folder, and `git archive origin/tmp/sound-test tmp-sound-test` next to it.
2. Copy `tmp-sound-test/SoundFiles.luau` over `src/shared/SoundFiles.luau`, and `tmp-sound-test/SoundLog.client.luau` into `src/client/`. Only in the temporary folder. The recordings in it are free ones of the Creator Store that stand in for ours, so every sound is the wrong recording. That is meant.
3. `rojo build -o code.rbxl`, then `lune run tmp-sound-test/place.luau <copy of a map> code.rbxl sound-test.rbxl`. Take the newest local map you have. The newer it is, the better: the one of last night's checks, or the maps named in earlier jobs.
4. Open `sound-test.rbxl` in a second Studio window.

`workspace.SoundLog` on the client counts what plays. Its attributes: each name with how often it started, `<Name>Most`, `AllMost`, `LoopsNow`, `Names`. Read them in the client's datamodel.

## Run A: a fight without anyone clicking (about 4 minutes)

Set the workspace attributes `MechTest = 0` and `BotTest = 10` in Edit, then play with one player. Stay until bots have fired, broken parts off, exploded and used abilities. Every minute, read `Names`, `AllMost` and `LoopsNow`.

- Pass: Railgun, Cannon, MachineGun and whichever other guns the bots carry, Hit, HeavyHit, Burst, ShieldHit, ShieldBreak, PartBreak, Explode, Step, Arena or Hangar are in `Names`.
- Pass: `AllMost` stays below 100. Report the number.
- Then drive your own mech by script or by keys: jump, thrust for 3 seconds, stop. Pass: Jump, ThrustStart and Thrust are heard, and `Thrust` leaves `LoopsNow` within a second after you stop.
- Destroy all bot mechs on the server. Pass: a second later, `LoopsNow` has no Thrust, Hover, Wheels, Tracks, Skate, Repair or RepairBeam from them.

## Run B: hangar, builder, crates and a match (about 12 minutes)

Remove `MechTest` and `BotTest`, set `Bracket = "Rookie"`, and play with one player. The tester kit gives every part and crate in Studio.

1. In the hangar: `LoopsNow` has Hangar and not Arena.
2. Plug in and out of the rig: PlugIn, Unplug.
3. Builder: place, turn, mirror, remove, undo, paint a part: Place, Turn, Remove, Paint.
4. Open one cheap and one expensive crate, and skip one while it rattles: CrateLand, CrateRattle, one CrateOpen, Reveal. The rattle stops when it is skipped. Fuse something if it is quick: Fuse.
5. Travel to another place in the hangar: Travel. An emote and a dance: Emote, and Dance in `LoopsNow` only while it goes on.
6. Ready up for a match and ride the lift: Countdown (about 10), DoorShut once, Lift in `LoopsNow` until the ride ends, FightStart once. In the arena `LoopsNow` has Arena and not Hangar.
7. Fight: HitMark, Kill and Scrap if you get that far. End the match early on the server if there is a simple way: Win or Lose, then LevelUp if the level rose.

If a step takes more than three tries, skip it and say so. Don't change the game's code to get past it.

## Report

- Every line in Output that is an error or a warning from our scripts, word for word, above all from GameSounds, MechSounds, MatchSounds, Hits or a sound that failed to load.
- For run A and B: `Names`, all counts and `<Name>Most`, `AllMost`.
- Each pass or fail above, and what you skipped.
- Anything that sounded or behaved wrong: a sound that started again and again, a loop that didn't stop, a sound at the wrong moment.

At the end: `save_place` (the local file), then `close_place`. Nothing gets committed or pushed.
