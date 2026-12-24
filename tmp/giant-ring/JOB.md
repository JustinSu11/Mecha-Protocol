# How fast is the new hangar?

Rules: work only in local copies. Never open, change, save or publish the shared place. Upload nothing. Close only the Studio windows
you opened. **This job measures frame rates, so run it only when you were told that it's your turn,** with no other Studio window in
Play. Note how much memory is free before you start.

1. New temporary folder. `git fetch origin tmp/giant-ring`, `git archive origin/tmp/giant-ring | tar -x -C <folder>/repo`.
2. In `<folder>/repo`: `~/.rokit/bin/rojo.exe build -o ../code.rbxl`, then
   `lune run tmp/giant-ring/place.luau ../map.rbxl ../code.rbxl ../old.rbxl old` and the same with `../new.rbxl new`.
   `map.rbxl` is the map of the earlier runs, from before any change to the hangar.
3. Open `new.rbxl`. In the Edit session: `return require(game.ReplicatedStorage.RingTrial.setup)()`. Keep the whole answer. Every line
   `STILL THERE` is something of the old place that a mech runs into.
4. Take pictures in Edit: straight down on the whole ring from 22,000 studs up, into the hall along the lane near Dock22, at the wall at the end of that
   hall, from the lane
   at a practice arena's doorway, from inside that arena back to the doorway, and from the middle of the arena, 200 and 1,600 studs up, at the
   hangar and the foundry behind it. The ring is 8,000 studs from the middle now, and the old arena in the middle stays as it is.
5. Set the same graphics level for both places (level 10 of 10 for Play), and make the game view the same size.
6. Start Play in `new.rbxl` and wait for `RINGTEST RESULT done` (about 6 minutes). Keep every RINGTEST line and every red error. Take
   one picture of the view `lane` while the giant mechs are in it. Stop Play.
7. The same in `old.rbxl` (about 3 minutes), without step 3 and 4.
8. Play `new.rbxl` a second time and keep the numbers too, so we see how much two runs differ.
9. Pictures as `.png` and all lines as `output.txt` into `tmp/giant-ring/result` on a new branch `tmp/giant-ring-result`, push it, and
   answer with the numbers and what you saw. No pull request.
