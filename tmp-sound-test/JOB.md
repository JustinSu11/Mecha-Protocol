# Hear the new cannon in a fight, in a local copy

Local copy only. Never open, save, sync or publish the shared place, never switch the branch of `D:\projects\Mecha-Protocol`,
and close only the Studio window you opened. Other threads may have windows open, so leave those alone. If something refuses,
stop and report it word for word. No recording of the screen.

## Build the place (in a new temporary folder)

1. In the project folder: `git fetch origin feat/fight-sounds-from-zero tmp/cannon-test`. Then `git archive origin/feat/fight-sounds-from-zero src default.project.json rokit.toml` into the temporary folder, and `git archive origin/tmp/cannon-test tmp-sound-test` next to it.
2. Copy `tmp-sound-test/SoundLog.client.luau` into `src/client/`. Only in the temporary folder.
3. `rojo build -o code.rbxl`, then `lune run tmp-sound-test/place.luau <copy of a map> code.rbxl cannon-test.rbxl`. Take the newest local map you have.
4. Open `cannon-test.rbxl` in a Studio window of its own.

`workspace.SoundLog` on the client counts what plays. Its attributes: each sound's name with how often it started, `<Name>Most`, `AllMost`, `Names`, `Ended`, `Stuck`, `Files`, `Fastest`. Read them in the client's datamodel.

## Run A: the files (1 minute)

Play with one player. After 15 seconds read `Files`. Pass: all three say `loaded=true`, with lengths of about 2.27, 2.48 and 1.35 seconds. If one isn't loaded from a local place, write down the exact line in Output and go on.

## Run B: a fight of bots (about 5 minutes)

Set the workspace attributes `MechTest = 0` and `BotTest = 10` in Edit, then play with one player. Read the attributes every minute. If the bots carry no cannons, give the player's mech one in the simplest way you know (tester kit, or a build of blocks and two Junk cannons).

- Pass: `Names` has Cannon, CannonHit, MachineGun, Hit and Explode.
- Pass: `Stuck` is missing or 0 while `Ended` is above 50. It means that a sound says it stopped once it has ended.
- Pass: `AllMost` stays below 100.
- Pass: no error or warning from GameSounds, Hits or MechSounds in Output, and no sound that failed to load.

## Run C: what a cannon's shell hits (about 5 minutes)

With a cannon on the player's mech, or by calling the same server code that fires a gun:

1. Three shots at the ground, and three at a slope of rock (`ScrapBanks.Slope`). Pass: `CannonGround` rises by one per shot, `CannonHit` doesn't.
2. Three shots at a wreck or a wall of steel. Pass: `CannonHit` rises by one per shot, `CannonGround` doesn't.
3. Ten shots at a mech that walks. Pass: `CannonHit` rises for every shot that did damage on the server, also when it breaks a part off.
4. Three shots at the sky. Pass: neither rises (the dome's own sound, DomeHit, may).
5. A mech with four machine guns fires for 5 seconds with no other machine gun near. Read `Fastest` after it. Pass: at most 17. A build can only be saved in the hangar dock, so do this one in a normal match with bots (`Bracket = "Rookie"`, no `MechTest`).

If a step takes more than three tries, skip it and say so. Don't change the game's code to get past it.

## Report

- `Files`, and for runs B and C all counts, `AllMost`, `Ended`, `Stuck`, `Fastest`.
- Each pass or fail above, and what you skipped.
- Every error or warning from our scripts, word for word.

At the end, close the window you opened. Nothing gets committed or pushed.
