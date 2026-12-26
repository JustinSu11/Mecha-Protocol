# Put the new arena into the shared place (about 25 minutes, without the Play test)

It takes the old arena away from around the hangar and builds the new one 16,200 studs beside it, with the uploaded models. Justin chose
"Build this arena" on 2026-12-24 (07:20 UTC), which includes the swap into the shared place with a backup first. On 2026-12-25 (05:41 UTC)
they asked for a critic instead of saving it, so **the shared place needs a new typed yes from them, after they have seen the pictures from
Roblox.** A copy doesn't. **Never publish, never restore a version, no uploads.** Only the thread that has the shared place runs this there.

**Order:** this comes before the new hangar (`tmp/hangar-place`), and has to be finished with `done` before that one builds. The
code of `tmp/everything` has to be in the place before anyone plays, because the old code looks for the arena around the hangar. The build itself
doesn't need the code.

1. `git archive origin/tmp/arena-place tmp-arena-place | tar -x -C <folder>`. Put `ArenaPlace.rbxmx` into the Plugins folder. It only waits for
   its signal, in the shared place or in a copy that has the Workspace attribute `MechaArenaCopy`.
2. Open the shared place, with at least 17 GB of memory free. Output shows `ARENA plugin is there and waits`. Save once: that is the
   backup. Write down its version number.
3. Edit mode: `workspace:SetAttribute("MechaArena", "build")`. It checks the place, loads all meshes and pictures and compares
   their sizes, keeps the old arena with its ground in `ServerStorage.ArenaBefore`, writes the ground (12 minutes on 2026-12-25 with everything), builds, and
   compares what stands there with the numbers below. Don't press Play and don't save meanwhile. Wait for one of these lines:
   - `ARENA OK, build`: go on.
   - `ARENA WRONG` with `nothing was changed`: report the lines and stop.
   - Any other `ARENA WRONG`: report the lines. If the thread that has the place doesn't say otherwise, set `MechaArena` to `undo`, wait
     for `ARENA OK, undo` and stop.
4. Look at it once in Edit: from above, one lift, one wreck. `local arena = workspace.SoloYard.Arena:GetAttribute("Middle")` is its middle.
   Pictures only of the Studio view.
5. `workspace:SetAttribute("MechaArena", "done")` deletes `ServerStorage.ArenaBefore`, once the check passes again. After that only the
   backup version has the old arena.
6. Save. Write down the version number. Take the plugin out of the Plugins folder.
7. Play, with the code in the place: start a match with bots, watch the lifts come up in the arena, the walls sink, drive through a
   wreck and crush a house, watch the edge close in, and go back to the hangar. No red error names our scripts.

## Expected numbers

The plugin compares them itself. The same scripts, run on a stand-in of the place, give these.

| What | Number |
| --- | --- |
| Kinds of wrecks, small things | 12, 65 |
| Wrecks on their sites, landmarks, far backdrops | 10, 3,055, 3 |
| Hidden blocks that close low gaps | 866 |
| Lifts, lift pads, dressed lift plates | 32, 32, 64 |
| A lift | floor 304 studs wide, shaft 350 wide and 456 deep in the real place |
| Holes in the ground, spots with old ground around the hangar | 0, 0 |

**What else changes in the place:** the terrain's colors, the pictures of eleven terrain materials (Rock, Sand, Ground, Mud, Salt, Slate,
Basalt, Sandstone, Cobblestone, Limestone, Asphalt) and their size. Parts anywhere in the place that are made of one of these materials show the new pictures too.

## Pack it again

After a change to `models/map` or `models/assets.json`:
`lune run tmp-arena-place/make.luau tmp-arena-place/land tmp-arena-place/ArenaPlace.rbxmx`, and `lune run tmp-arena-place/try.luau <plugin>`
runs build, check, undo and done outside of Studio, with nine kinds of faults that it has to find.
