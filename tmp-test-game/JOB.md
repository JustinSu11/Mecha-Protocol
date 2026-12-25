# The private test game: every match on a server of its own

**Don't start before the thread says so AND Justin typed a yes that names a private test game in his account.** The game's
code is the branch `tmp/test-game`. It is the next version with match servers switched on, and it is never merged.

**Rules.** Never open, change, save or publish the shared place (125952188173765) or its game. One Studio window of your own,
at least 20 GB free on C and 17 GB of memory. No mouse or keyboard of Justin's. Upload no models, pictures or sounds. If
a step needs a click that only a person can do, stop there and say exactly which one. If the PC refuses a step, don't look
for a way around it: report it.

## 1. The three files

`rojo build default.project.json -o code.rbxl` on this branch, then for each place
`lune run tmp-test-game/place.luau <map.rbxl> code.rbxl <new.rbxl> hangar|map`. It takes out what tests left behind, and stops
if something the game needs is missing. The thread names the three maps: the newest local copy with the new hangar and yard,
and the finished places of The Mechyard and Old Fairground. All three need the docks, the lifts and `ScrapyardKit`.

## 2. The game

1. Publish the hangar's file as a **new experience** in Justin's account, named `Test Hangar 1225`. It has to stay private.
   Read back that it is private before you go on. The real game's name must not be in it.
2. Add the other two files as places of that game, named exactly `The Mechyard` and `Old Fairground`. The code finds them by
   these names, and the hangar by the word "Hangar".
3. In the game's settings, switch on Studio's access to API services. Without it no save can be handed over.
4. Read back the three place ids, and give them to the thread. They don't go into the repo.

## 3. In Studio, with real moves (about 25 minutes)

Test mode, not Server & Clients: only Test and Team Test can move between places. Keep every line that starts with `TESTGAME`,
every red error and the time it came.

1. Play the hangar. `TESTGAME hangar <id>, maps Mechyard Fairground` has to come first. If a map is missing, a name is wrong.
2. The ten moves start by themselves about 8 seconds after the pilot stands in the hangar. Touch nothing until the list of
   times shows (about 5 minutes). Keep the line `TESTGAME RESULT`.
3. Press FIGHT. Within about 20 seconds the loading screen has to name the map, then the move, then the lift up with **the
   same mech**. Write down the seconds from FIGHT to the fight.
4. Fight for 2 minutes, then on the server set the player's mech to 0 health. Results have to show, then BACK TO HANGAR.
   In the hangar: is the Scrap there, is the level right, is the mech whole again?
5. Press FIGHT again. It has to be the other map.
6. Once more, and close the game in the middle of the fight. Start again: is the Scrap of that fight there?

## 4. In the normal app (about 10 minutes, only when Justin isn't using the PC)

Open the test game in the Roblox app. The ten moves run by themselves, and the times go into the game's own data store
`TestGame`. Close the app. Read the store from Studio's server side:
`game:GetService("DataStoreService"):GetDataStore("TestGame"):GetAsync("events")` and the keys that start with `moves`.

## 5. Report

The table of times per move, seconds from FIGHT to the fight, what was wrong, every red error, and what you skipped. No names,
ids or tokens in the repo. Close only your window, leave no plugin behind.
