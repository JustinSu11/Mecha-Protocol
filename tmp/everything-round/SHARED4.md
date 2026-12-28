# The small update after the first live playtest (2026-12-28)

Two bugs of the playtest, both the same cause (PR 1526, in dev as `86598070`, which `code/CodeSwap.rbxm` here holds): after TEST or TRY IT the world went on loading around the old mech in the hangar. So a mech hung over an open lift shaft at the
start of a match, and a flyer froze far out in the yard. **Never publish, never restore a version.** Start only when I say that the PC is free.

**Part 1, the freeze on the old code, 5 minutes.** Shared place, one window, Play, nothing saved. Press TEST with a flyer (by script input), fly it through the middle to the far side of the yard, more than
3,300 studs from its dock, and turn there. Write down every second: position, `player.GameplayPaused` on the client, and on the server whether `player.ReplicationFocus` is the root of the mech they fly.
Write `StreamingEnabled`, `StreamingMinRadius`, `StreamingTargetRadius`, `StreamingIntegrityMode` and `StreamOutBehavior` of Workspace too. If it doesn't freeze, go on anyway and tell me.

**Part 2, the code.** In Edit, same window:
1. `code/CodeSwap.rbxm` of this commit into the Plugins folder, take the file out again when the output says `CODE plugin ready` with the new commit.
2. `workspace:SetAttribute("MechaCode", "before")` has to answer with 0 differ. If something differs, somebody changed the place: stop and write me what.
3. Save once: the backup. Its version number.
4. `"swap"`, again 0 differ, else `"undo"`, stop, write me. No attribute of the job left on Workspace, no `MatchServers` there. Then the test below, and **save only when it passed**. Its version number.

**Part 3, the test, about 15 minutes, in Play in the same window before the save:**
1. Part 1 once more with the new code: the flyer keeps moving and turning, the focus is the root of the mech they fly the whole time.
2. TEST, and FIGHT during the test drive, so that the match starts while they drive: platform under the mech, other mechs in sight, the mech drives. The same once with a mech of 6 x 6 x 6 cubes, and once with TRY IT.
3. A normal match without TEST, to its results and back. Then the mech blows up in a match on purpose: the pilot still watches the wreck and wakes up in the hangar, because the fix touched that code.
4. What I add here for the frame drops, if that fix is in.

Every red error with its time. Stop at the first thing that a player can't play on with. Close the window at the end and delete what you made.
