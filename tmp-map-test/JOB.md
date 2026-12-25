# The seven new maps in Studio

Each map gets a test file of its own, with the ground, the wrecks and the landmark in it. **Part A** is one map with everything, about
50 minutes. **Part B** is the other six, about 20 minutes each. Do only the part you were told to do.

**Rules.** Never the shared place (125952188173765), never publish, no uploads, no screen recording, no question to Justin and nothing
that needs a click from Justin. One Studio window of your own. Before you open it: at least 20 GB free on C, at least 17 GB of free
memory, and at most one other Studio window. If one of them isn't so, open nothing and report the numbers. If a script fails, fix that
line in your copy, say what you changed, and go on.

**Files.** A fresh folder. `git fetch origin tmp/map-test tmp/everything`, `git archive` both. Build the code:
`rojo build -o <code.rbxl>`. If `tmp-map-test/ids.json` is missing or holds only `{}`, stop and say so. For each map, in
`tmp-map-test/common/`: `lune run next.luau <new-arena-test-11.rbxl> <code.rbxl> <map> <map-<map>-1.rbxl>`. The first file is the first
arena's test copy, saved after its step `done`: `D:\projects\mp-alpha-copies-20261224\new-arena-test-11.rbxl`. Only read it, never change it. The new map
takes the place of the first arena, 16,200 studs beside the hangar. The hangar stays as it is. The maps are `fairground`, `crevasse`, `caldera`, `slag_works`, `watch_hill`,
`dry_dock` and `glacier`.

## For each map

1. Open its file, highest graphics quality. In Edit, in a `task.spawn`: `require(game.ServerStorage.NewArena.Build).ground()`, up to
   6 minutes. It ends with a line that starts with `MAPTEST the ground`. `compare` says how far the ground is off the plan.
2. In a `task.spawn`: `require(game.ServerStorage.NewArena.Build).wrecks()`. Run it from the command bar or a plugin,
   because a normal script may not set the wrecks' pictures. It should say 12 modules, and at the end how many meshes
   and solid shapes stand. The same scripts on a stand-in of the place gave: `crevasse` 717 and 800, `fairground` 2865 and 969,
   `slag_works` 745 and 923, `dry_dock` 781 and 1083, `glacier` 3338 and 1004, `watch_hill` 2723 and 698, `caldera` 1173 and 866. **Save the file on the disk.** Note the size of the file, the seconds and Studio's memory.
3. Pictures with `require(game.ServerStorage.NewArena.Look).at(name)`: `hero`, `air`, `low`, `back`, `far`, `edge`, 1600 wide, as
   `shots/<map>-edit-<name>.jpg`. In Edit the small houses and vehicles are missing and the lifts are there, that's right. Compare `hero` with
   `tmp-map-test/<map>/blender-hero.jpg`, which has about the same view. **The question is the color:** is anything gray, brown, white
   or black that has another color there? Measure the average color of a piece of ground, of rock and of the landmark in both pictures
   and write the numbers down. Does a tree or a rock float, does anything stick out of a cliff, is anything a checkerboard?
4. Press Play. The test runs by itself: the game's own change of wrecks (`change` lines, "off their site" has to be 0), 16 drives past all lifts and wrecks and to the landmark, then a fight of 32 bots. Keep every line that starts
   with `ARENATEST` up to `RESULT`, and every red error. A `STUCK` line is important: `touches` says what is in the way. Take a picture
   there. Lines with `UNDER the ground` count, too: say how far under it the bot is.
5. On the server: `workspace:SetAttribute("ArenaStop", true)`. Then `workspace:SetAttribute("ArenaCrush", "landmark")`: after 9 seconds
   a mech walks through the small town under the landmark. One picture before, one in the middle, one after the line `crushed:`. If a
   rock or the ground hides the camera, move `from` in `scenes.luau` and say so. Do the houses look stamped flat, and does the mech get
   through without `STUCK`?
6. The picture for Justin: `workspace:SetAttribute("ArenaView", "scene:landmark")`, wait 10 seconds, 1600 wide,
   `shots/<map>-landmark.jpg`. It should look like `blender-scale.jpg`: three pilots close to the camera, a mech, and the landmark behind them.
   Everybody has to stand on the ground. Then `"scene:loading"`, the same way, as exactly 1920 x 1080 `shots/<map>-loading.png`: it
   becomes the picture behind the map's name on the loading screen, so no window, text or button may be in it. It should look like
   `blender-loading.jpg`, or like `blender-hero.jpg` where that is missing, with a mech close by on the right. Then `ArenaView` = `"hero"` and `"low"` as `shots/<map>-play-<name>.jpg`, now with the small things.
7. Stop Play, close the window without saving, push the pictures and the lines (`shots/<map>-log.txt`) to the branch `tmp/map-test-shots`,
   without the .rbxl files. Keep those on the disk, they become the real places.

## Part A: `fairground`

It has the most in it: 703 trees, a pond and the giant tree. All seven steps, and before step 7:

- The lowest graphics. First, in Edit: `require(game.ServerStorage.NewArena.Look).far(workspace.SoloYard, true)`, which shows the far
  backdrop. It is hidden otherwise, because the uploaded one is too fat and sticks out of the real wrecks. Then `settings().Rendering.QualityLevel = Enum.QualityLevel.Level01`, `hero`, `air` and `edge` as
  `shots/fairground-level1-<name>.jpg`. The far backdrop has to show there, with no hole and no second copy that sticks out of the real
  one. Then the highest again.
- **The frame rate, only with no other window in Play.** Stop Play, `workspace:SetAttribute("ArenaSkip", true)` in Edit, Play again.
  After `RESULT`, on the server: `workspace:SetAttribute("ArenaSpeed", "hero low back far")`, about 5 minutes, don't touch the PC. The
  same with `"low hero"` at `Level03`. Keep the `SPEED` lines.

## Part B: the other six, `crevasse` first

It has the narrowest ways, so its drives matter most. The seven steps for each map. In `slag_works`, also look at the pools: is the
acid green and see-through, does its surface end at the ground without a gap? And does the landmark look like a geyser that throws water,
from close by and from far away, or like a statue?

In `dry_dock`, the picture `low` looks at the rock arch from its narrow side. Put it next to `hero` of `caldera`: can you still tell the
arch from the lava needle?

Report for each map: what is wrong, the colors that differ, which drives failed and why, how many things the mech broke, and the one
picture you would show Justin.
