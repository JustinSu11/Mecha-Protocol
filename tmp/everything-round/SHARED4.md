# The small update after the first live playtest (2026-12-28)

What is in it, all in commit `30a0e257` (branch `fix/camera-release-offer-tags`, on top of dev), which `code/CodeSwap.rbxm` here holds:
- PR 1526: after TEST or TRY IT the world went on loading around the old mech in the hangar. A mech hung over an open lift shaft at the start of a match, and a flyer froze far out in the yard. Danny's agent
  proved the cause in Studio on version 490, so don't repeat that on the old code.
- PR 1528: the view jumped 55 studs when a wall behind the mech cleared after zooming in, and discounts covered prices on a very small phone.

**Never publish, never restore a version.** Start only when I say that the PC is free. The shared place is at version 490 or more, with the same 649 scripts as 485.

**Part 1, the code.** Shared place, one window, Edit:
1. `code/CodeSwap.rbxm` of this commit into the Plugins folder, take the file out again when the output says `CODE plugin ready` with `30a0e257`.
2. `workspace:SetAttribute("MechaCode", "before")` has to answer with 0 differ. If something differs, somebody changed the place: stop and write me what.
3. Which version is open? If nobody has it open and nothing was changed since, that version is the backup. Otherwise save once first. Its number.
4. `"swap"`, again 0 differ, else `"undo"`, stop, write me. No attribute of the job left on Workspace, no `MatchServers` there. **Save only after part 2 passed.**

**Part 2, the test, about 20 minutes, in Play in the same window:**
1. TEST, and FIGHT during the test drive, so that the match starts while they drive: platform under the mech, other mechs in sight, the mech drives, and on the server `player.ReplicationFocus` is the root of
   their mech. Once with a normal mech, once with one of 6 x 6 x 6 cubes, once with TRY IT.
2. TEST with a flyer, through the middle to the far side of the yard, more than 3,300 studs from its dock, and turn there. It keeps moving and turning, the focus is its root the whole time. If it freezes:
   its position, `GameplayPaused` on the client, and `StreamingIntegrityMode`, `StreamingMinRadius`, `StreamingTargetRadius` of Workspace.
3. In the match: with a rock or wall behind the mech scroll in, then drive away from it. The camera's distance to the mech changes by less than 10 studs a frame at 60 FPS. The same when scrolling during the
   last seconds of the lift ride. In the open it reacts to the wheel at once.
4. The mech blows up on purpose: the pilot looks at the wreck, watches others, and wakes up in the hangar. PR 1526 touched that code.
5. Emulator, Galaxy A06: Shop, Crates, Rustbox, turned upright and back. GOOD, BETTER, 10 CRATES and the prices are whole, no discount covers them. One picture of each way.

Passed: save, write me the version number. Every red error with its time. Stop at the first thing that a player can't play on with.

**Part 3, Dry Dock's file, no window needed:** `rojo build default.project.json -o code.rbxl` on `30a0e257`, then
`lune run tmp/everything-round/code/map-place.luau <everything-r/dry-dock-3.rbxl> <code.rbxl> "D:/projects/mp-test-place/Dry Dock.rbxl" map`. Its size, and its scripts compared with `30a0e257`.

Close the window at the end and delete what you made, but keep `Dry Dock.rbxl` and `dry-dock-3.rbxl`.
