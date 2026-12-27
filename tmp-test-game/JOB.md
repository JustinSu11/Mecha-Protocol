# The private test game: every match on a server of its own

**Don't start before the thread says so AND Justin typed a yes that names a private test game in his account.** The game's
code is the branch `tmp/test-game-2`. It is the one version (`tmp/everything`) with match servers switched on, and it is never
merged.

**Rules.** Never open, change, save or publish the shared place (125952188173765) or its game. One Studio window of your own,
at least 20 GB free on C and 17 GB of memory. No mouse or keyboard of Justin's. Upload no models, pictures or sounds. If
a step needs a click that only a person can do, stop there and say exactly which one. If the PC refuses a step, don't look
for a way around it: report it.

## 1. The two files, without Studio

1. `rojo build default.project.json -o ../code-test.rbxl` on this branch.
2. The map file is `everything-q/everything-q-map.rbxl` of section Q, with the new arena and the new hangar in it.
   `lune run tmp-test-game/place.luau <everything-q-map.rbxl> ../code-test.rbxl ../test-hangar.rbxl hangar`, then
   `lune run tmp-test-game/place.luau <dry-dock-2.rbxl> ../code-test.rbxl ../test-drydock.rbxl map`. `dry-dock-2.rbxl` is Dry Dock's own place (section R), from the
   thread that made the map. The step stops if a file has the wrong arena.
   Nothing about its look gets judged here.
3. **Write down the size of both files in MB.** Roblox takes places up to
   [100 MB](https://create.roblox.com/docs/projects/place-files). If one is larger, stop and report what makes it large.

## 2. The game

1. Publish `test-hangar.rbxl` as a **new experience** in Justin's account, named `Test Hangar 1227`. It has to stay private.
   Read back that it is private before you go on. The real game's name must not be in it.
2. Add `test-drydock.rbxl` as a place of that game, named exactly `Dry Dock`. The code finds it by this name, and the hangar by
   the word "Hangar". The Mechyard needs no place: its matches run on other servers of the hangar's place.
3. In the game's settings, switch on Studio's access to API services. Without it no save can be handed over.
4. Read back both place ids, and give them to the thread. They don't go into the repo.
5. Look whether the game's settings have "Access Control for Places", what it says, and who may change it. Set it to "Secure
   within universe only" here. Write down where the switch is: the real game needs it too.

## 3. In Studio, with real moves (about 25 minutes)

Test mode, not Server & Clients: only Test and Team Test can move between places. Keep every line that starts with `TESTGAME`,
every red error and the time it came.

1. Play the hangar. `TESTGAME hangar <id>, maps Mechyard DryDock` has to come first. If a map is missing, a name is wrong.
2. The ten moves start by themselves about 8 seconds after the pilot stands in the hangar. Touch nothing until the list of
   times shows (about 5 minutes). Keep the line `TESTGAME RESULT`.
3. Press FIGHT. Within about 20 seconds the loading screen has to name the map, then the move, then the lift up with **the
   same mech**. Write down the seconds from FIGHT to the fight, and which map it was.
4. Fight for 2 minutes, then on the server set the player's mech to 0 health. Results have to show, then BACK TO HANGAR.
   In the hangar: is the Scrap there, is the level right, is the mech whole again?
5. Press FIGHT three more times. The two maps have to take turns, and no other map may ever be named.
6. Once more, and close the game in the middle of the fight. Start again: is the Scrap of that fight there?

## 4. In the normal app (about 10 minutes, only when Justin isn't using the PC)

Open the test game in the Roblox app. The ten moves run by themselves, and the times go into the game's own data store
`TestGame`. Close the app. Read the store from Studio's server side:
`game:GetService("DataStoreService"):GetDataStore("TestGame"):GetAsync("events")` and the keys that start with `moves`.

## 5. Report

The size of both files, the table of times per move, seconds from FIGHT to the fight, the order of the maps, what was wrong,
every red error, and what you skipped. No names, ids or tokens in the repo. Close only your window, leave no plugin behind,
and delete `code-test.rbxl` and the two test files once the results are pushed.
