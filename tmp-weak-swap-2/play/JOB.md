# Play test of the 209 new parts (about 30 minutes)

Only in the LOCAL copy, after the new models are swapped in. Never save or publish it, and never run this in the shared place.

- Pages 1 to 12: 85 guns and 107 legs on 107 mechs. Each mech carries one gun design three times (left, right, top), so all three fire together.
- Pages 13 and 14: 17 mechs for the parts of other types, one part each (abilities, shields, thruster, wheel, ram plate, fists, drone, seeker, repair beam).
- Page 15: 4 mechs in hangar docks.

1. **Edit.** Run all of `setup.luau` with `execute_luau`. It must print `PLAY setup is in`. It adds one Script and one LocalScript named `WeakPlay` and sets `MechTest` to 0 on Workspace (the game's own test mode: no match starts).
2. **Start Play** (a normal Play with a player, not Run). Wait for `PLAY page 1 of 15 is up`, up to 2 minutes. That line says which gun and leg each numbered mech has.
3. **What happens on pages 1 to 14,** in rounds of 36 seconds: walk down a slope of 15 degrees (0 to 7 s), stand on it and fire (to 12), turn once around (to 18), stand (to 21), walk back up (to 28), turn to the front, fire with a moving aim (30 to 36).
4. **Pictures, two for each of pages 1 to 12,** by setting attributes in the **Server** datamodel (on the client they don't reach the server):
   - `workspace:SetAttribute("WeakCam", 0)`: the whole page from the front. Take it while they fire.
   - `workspace:SetAttribute("WeakCam", n)`: mech n up close, 1 to 9. Take it 2 to 5 seconds after a round starts. `workspace:GetAttribute("WeakPhase")` says `down` or `back` while they walk. Pick another type of leg on each page. On the pages where they stand, pick `CataclysmMortar3`, `ColossusMortar2`, `CataclysmQuadLeg`, `CataclysmQuadLeg2`, `CataclysmQuadLeg3`, `WarlordSkateLeg` and `ForbiddenSpiderLeg2` too.
   - `-1` gives the game's own camera back. It is daylight already. The test hides the game's screens.
5. **Pages 13 and 14, two pictures of each mech.** `WeakCam` n goes close to the part itself, and `workspace:SetAttribute("WeakBack", true)` looks at it from behind (`nil` for the front). Take them at these times, `WeakPhase` tells you:
   - Blink and EMPs go off when `fireSlope` starts. The wolf (`ForbiddenBlink2`) and the dragon (`ForbiddenEmp2`) must move as they do today.
   - Shields break when `turn` starts and are back at `stand`. `ForbiddenShield2`: the mirror breaks into pieces that float. Look if the claws or the wreath of thorns cut into the pieces or into each other. Three pictures: whole, broken, whole again.
   - The thruster fires in `back`. Fists: the rings of `GodFist` must sit around the arm and not cut through it.
   - Leave the page up for two rounds, so there is time for the pictures.
6. **Wait for `PLAY page n is measured`** (37 s after the page came up), copy its `PLAY` lines, then `workspace:SetAttribute("WeakPage", n + 1)` in the Server datamodel.
7. **Page 15 is the docks.** Set `WeakCam` to 1, 2, 3 and 4 and take one picture of each: Leg, QuadLeg, SpiderLeg, ArchSpiderLeg. Look for feet in the floor or above it, and legs in the dock's posts. If a wall is in the way, set -1 and use the free camera (Shift+P). If it prints `found no four docks`, skip this page and say so.
8. **Stop Play. Edit:** run `clean.luau`. Check that no `WeakPlay` is left in ServerScriptService and StarterPlayerScripts, and that `MechTest` is gone from Workspace.

## Reading the lines

- `PLAY <gun> <side> model= shots= muzzle=`: `muzzle` is how far the front of the model is ahead of where the shot starts. About 0 is right, below 0 means the shot starts in the air. For a mortar it is measured along its pipe, and boxes around tilted meshes add a few studs.
- `PLAY <leg> model= walks= tilt= foot=`: `foot` is the largest gap between a standing leg's lowest point and the ground, on the flat and on the slope. `tilt` should be about 15, the slope.
- **`LOOK`** marks a line to check in a close-up: no shots, muzzle over 6 studs, foot over 4, walked under 100, or a model that isn't the part's own. The limits are guesses, so judge by the picture.
- On pages 13 and 14 `LOOK` for the fists, the drone and the repair beam is likely fine: they only reach near targets or a hurt friend, and there is none.
- Also look for: a gun that is upside down or on its side, a gun inside the body or a leg, a knee that bends the wrong way, pieces left behind, a foot that slides.

## Errors

- Stop and report: anything with `PLAY STOP`, `PLAY WRONG`, or a red error that names `PartBlock`, `MechAssembly`, `Walk`, `LegSkin`, `Turrets`, `Barrel`, `Weapons`, `Showpiece` or `WeakPlay`.
- Write down but go on: failed loading of a mesh (name it).
- Not from this test: DataStore or save errors, sounds, shop and product errors in an unpublished copy.

## What nobody has checked yet

- Pages 1 to 12 and 15 use the scripts that ran well with the first 100 parts. Pages 13 and 14 were compiled and never ran in Studio. If one stops with an error, report the line. Fix it only in the `WeakPlay` copy.
- Checked in Lune with the game's own rules: all 124 builds are valid, every gun of pages 1 to 12 sits on the side it is named for and faces forward, and each part is covered.
