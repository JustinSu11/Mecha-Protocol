# See the pilot rig and the build desk at a pilot's size

What it is for: Justin says the pilot rig and the build desk have the wrong scale for the pilot. `models/map/station.luau` on branch
`fix/pilot-station-size` makes them smaller. This shows a pilot next to them, before and after.

Rules as in JOB.md: only a local copy in a Studio window of its own, upload nothing, never open, save or publish the shared place,
close only your window, pictures through the Studio tools and never of the whole screen. Playing in the local copy is fine here.

1. New temporary folder. `git fetch origin fix/pilot-station-size`, `git archive origin/fix/pilot-station-size | tar -x -C <folder>/repo`,
   build `code.rbxl` with rojo from it, and copy the base map of your last run to `<folder>/map.rbxl`.
2. Put the new scripts into the copy the way your other test sessions do, and `models/map/station.luau` as a ModuleScript `Station`
   in `ServerStorage`. Open it.
3. Edit: in `SoloYard.HangarRing.Docks`, for `Dock01` (new dock) and `Dock02` (old dock), put a plain R15 figure of 5 to 5.5 studs
   (`Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15)`, anchored, no
   scripts) at the `Rig` marker, turned by 180 degrees, and a second one at `BuilderControls.BuildHere` facing the desk. Say how tall
   the figures are.
4. Picture of each station from about 14 studs behind the pilot and 4 up, and one from the side that shows rig, desk and both
   figures: `station-01-before.jpg`, `station-01-side-before.jpg`, the same with `02`.
5. `for _, dock in workspace.SoloYard.HangarRing.Docks:GetChildren() do require(game.ServerStorage.Station)(dock) end`. Then move the
   figures to the markers again and take the same pictures as `-after`.
6. Look at each one: does anything float, sink into the floor, overlap or flicker? Do the grips of the rig reach the pilot's hands
   or elbows? Is the worktop at the hip? Is the head clear of the beam in Dock02? Are the words on the signs still readable?
7. Remove the figures. Play once. You start at a rig: does the pilot stand on its base, neither floating nor sunk in? Take a picture of
   the player's own first view. Press E: does the pilot stay in place, do the two cables sit at the shoulders? Leave the mech again.
   Walk to the desk and press B: does the builder open? Are both prompts there? Walk through the rig from behind and from the side:
   can you get in and out without getting stuck? Then stop, make the other kind of dock the player's (`Docks.takeClear` takes the last
   one in the folder: set the Parent of all others to nil and back), and do the same there.
8. Close your window without saving.

Pictures as JPEG, at most 1600 wide, on `tmp/bay-look-pictures` in `tmp/bay-look/station`. Report: figure heights, the answers of steps 6
and 7 for both docks, and every red error that isn't in a run without this change.
