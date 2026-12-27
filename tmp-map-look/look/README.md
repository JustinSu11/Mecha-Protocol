# Quick pictures of a new look

Tries dozens of looks for sand and rock on the real Roblox pictures of a map, without Studio. One look takes about a second for each view, once the view is drawn.

**How:** Blender draws a view of the map once and saves what each pixel is: its place, its direction, its material, and the light of the sun and of the sky
apart. `looks.py` then paints sand, salt, stones and rock from numbers, `stage.py` lights them the way Roblox does (fitted to today's Roblox pictures, off by
about 18 of 255) and puts them into the Roblox picture. Buildings, wrecks, signs and mechs stay as Roblox shows them.

**What it can't show:** new shapes. The winner still has to win in Roblox.

## Run it

1. Unpack `arena-maps/quick-look/dry_dock-views.tar` from the project's folder into a work folder and set `LOOK_WORK` to it. It holds eight views of Dry Dock and
   the Roblox pictures of round 10. Another map or view: `gbuf.py <map> <views> <samples> <width>` (8 minutes, then 1 minute for each view), then `foot.py`,
   then `fitnow.py <views>`.
2. `round2.py` draws 23 looks and today's as four sheets of six for each view, shuffled. Change its choices for the next round.
3. Give each view's folder to one fresh critic. Save its answer in `answers/`.
4. `effects.py round2.json r2-lift24=answers/r2-lift24.txt r2-lift12=answers/r2-lift12.txt` ranks the looks and says what each choice did to the grade.
5. `bigview.py <views> <number, or trial>` draws one look large, next to today's.

## Results on Dry Dock, 2026-12-27

| | best look | today's look | painted look |
|---|---|---|---|
| round 1, two critics | 5.8 | 3.5 | 2.0 |
| round 2, two critics | 5.8 | 3.0 | not shown |
| round 3, two critics, as tiles | 5.3 (5.0 without tiles) | 3.0 | not shown |

These grades are for small pictures, and only the order counts. They aren't the grades of the full critic.

- **Helps:** strong relief in the light (+0.6), salt on 25 to 32% of the ground (+0.4), dark ground at the feet of rocks (+0.2), pebbles (+0.2), deep brick rock,
  mauve sand that is darker than the rock.
- **Hurts:** tan ground (reads as a desert, not a dried-out pink sea), relief above 1.8, sand in the rock's own pink.
- **Still missing for both critics:** cracks in the salt with real depth, stones of clearly different sizes, contact shadows.
- **The winner** is look 22 of `round2.json`: `look2()` in `round2.py` turns it into colors and numbers.
- **For Roblox take `trial.json`:** the winner with pink sand. The winner's mauve sand is less pink than the picture that Justin approved
  ([dry_dock.jpg](../../docs/maps/approved/dry_dock.jpg)), and the critics graded pink and mauve the same (5.5 and 5.5, 4.9 and 4.9). This exact pink hasn't been
  graded yet.

- **Repeating doesn't hurt** (round 3): 240-stud tiles got 5.3, the same look without tiles 5.0. Borders that mix over 84 studs hurt (-0.4), more salt (34%) and
  deeper cracks help (+0.3, +0.2). `roblox.json` has these choices.

## From the look to Roblox

Roblox's ground materials only take uploaded pictures. A picture from memory or a file of the PC shows nothing there, which also made the painted ground of round 10
flat. Meshes do take pictures from memory, so the test lays thin meshes over the ground that the camera sees.

1. `ground_tiles.py roblox.json <folder>` makes the seven repeating pictures with their bumps.
2. `bake_rocks.py trial.json <atlases of paint.py> <rocks.npz,own.npz> <folder>` paints all rocks, with bumps (5 minutes).
3. `../new-look/new_map.py` changes where salt, gravel and sand lie, `../new-look/pack_new.py` packs the rest, and `lune run ../new-look/try_new.luau <file>` tries it.
4. `NewLook.luau` lists its commands at the top. The steps on the PC: [JOB11.md](../JOB11.md).

**Result in Roblox, 2026-12-27:** the third try beat today's look in all 8 views with both blind critics ([answers](answers/roblox-3.txt)). What it took: `../new-look/grade.py`
turns the quick tool's colors into those that Roblox needs, because sunlit ground comes out about three times as light there and rock gets only about a ninth of that light.
Each rock starts at its own place in the layers. Faults of the test only, not of the look: sheets cover the floor of far platforms and of the Tank Farm, a thin line of sand
shows along the inner edge of the platform, and borders between sand and salt have small steps.

References: Crossout's canyon (cx-09, cx-05), World of Tanks (wot-07, wot-02), Wreckfest 2 (wf-04), Mecha BREAK (mb-00). Their pages are in
[SOURCES.txt](../../models/map/arenas/critic/SOURCES.txt).
