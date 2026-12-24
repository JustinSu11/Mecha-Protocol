# Play test of the 100 new guns and legs (about 15 minutes)

Only in the LOCAL copy, after the new models are swapped in. Never save or publish it, and never run this in the shared place.
58 guns and 42 legs on 58 mechs. Each mech carries one gun design three times (left, right, top), so all three fire together.
Pages 1 and 2 have 9 mechs, pages 3 to 7 have 8, page 8 has 4 mechs in hangar docks.

1. **Edit.** Run all of `setup.luau` with `execute_luau`. It must print `PLAY setup is in`. It adds one Script and one LocalScript named `WeakPlay` and sets `MechTest` to 0 on Workspace (the game's own test mode: no match starts).
2. **Start Play** (a normal Play with a player, not Run). Wait for `PLAY page 1 of 8 is up`, up to 2 minutes. That line says which gun and leg each numbered mech has.
3. **What happens on pages 1 to 7,** in rounds of 36 seconds: walk down a slope of 15 degrees (0 to 7 s), stand on it and fire (to 12), turn once around (to 18), stand (to 21), walk back up (to 28), turn to the front, fire with a moving aim (30 to 36).
4. **Pictures, two for each page,** by setting attributes in the **Server** datamodel (on the client they don't reach the server):
   - `workspace:SetAttribute("WeakCam", 0)`: the whole page from the front. Take it while they fire.
   - `workspace:SetAttribute("WeakCam", n)`: mech n up close, 1 to 9. Take it 2 to 5 seconds after a round starts. `workspace:GetAttribute("WeakPhase")` says `down` or `back` while they walk. Pick another type of leg on each page.
   - `-1` gives the game's own camera back. It is daylight already. The test hides the game's screens.
5. **Wait for `PLAY page n is measured`** (37 s after the page came up), copy its `PLAY` lines, then `workspace:SetAttribute("WeakPage", n + 1)` in the Server datamodel.
6. **Page 8 is the docks.** Set `WeakCam` to 1, 2, 3 and 4 and take one picture of each: Leg, QuadLeg, SpiderLeg, ArchSpiderLeg. Look for feet in the floor or above it, and legs in the dock's posts. If a wall is in the way, set -1 and use the free camera (Shift+P).
   If it prints `found no four docks`: remove `MechTest`, press Play as usual, press B at your dock, put four legs of one type on a mech, close the builder and look at it. Repeat for each type.
7. **Stop Play. Edit:** run `clean.luau`. Check that no `WeakPlay` is left in ServerScriptService and StarterPlayerScripts, and that `MechTest` is gone from Workspace.

## Reading the lines

- `PLAY <gun> <side> model= shots= muzzle=`: `muzzle` is how far the front of the model is ahead of where the shot starts. About 0 is right, below 0 means the shot starts in the air. For a mortar it is measured along its pipe, and boxes around tilted meshes add a few studs.
- `PLAY <leg> model= walks= tilt= foot=`: `foot` is the largest gap between a standing leg's lowest point and the ground, on the flat and on the slope. `tilt` should be about 15, the slope.
- **`LOOK`** marks a line to check in a close-up: no shots, muzzle over 6 studs, foot over 4, walked under 100, or a model that isn't the part's own. The limits are guesses, so judge by the picture.
- Also look for: a gun that is upside down or on its side, a gun inside the body or a leg, a knee that bends the wrong way, pieces left behind, a foot that slides.

## Errors

- Stop and report: anything with `PLAY STOP`, `PLAY WRONG`, or a red error that names `PartBlock`, `MechAssembly`, `Walk`, `LegSkin`, `Turrets`, `Barrel`, `Weapons` or `WeakPlay`.
- Write down but go on: failed loading of a mesh (name it).
- Not from this test: DataStore or save errors, sounds, shop and product errors in an unpublished copy.

## What nobody has checked yet

- The scripts were compiled and never ran in Studio. If one stops with an error, report the line. Fix it only in the `WeakPlay` copy.
- Checked in Lune with the game's own rules: all 58 builds are valid, every gun sits on the side it is named for and faces forward, every leg reaches the ground, and each part is covered.
- The test ground is a plain field 3,000 studs above the map, not the arena's own terrain, because the arena has no spot I could be sure is free for 9 mechs. Walking on terrain is not tested.
- The mechs move and fire through the game's own drive and gun code, but on a fixed plan instead of the bots' choices. They fire straight ahead at nothing, and no shot can hurt them.
- Dock camera angles are a guess. Three mechs with Riot legs are over their weight limit, so they may walk slower.
