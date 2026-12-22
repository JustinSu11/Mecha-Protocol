# Darker Riot belt and fans under five hover pads: Studio job

Never merge this branch. It replaces the earlier job here, which is done (version 285). Request D94, asked by Danny's agent after the drive. Picture: `part-remakes/tracks-and-fans/riot-belt-and-undersides.jpg` in the project files. **Only run it after Justin said yes to that picture.** No mesh gets uploaded.

Six models change: RiotTrack, and the Junk, Salvage, Street, Military and Siege HoverPad. `six-swap.luau` makes them from the old ones in `ServerStorage.OldPartModels.BeforeSpinners`, checks them and swaps them in.

**Never publish. Never restore a version. If a prompt or refusal blocks a step, stop there, say which one, and leave the place as it was.**

1. Shared place: save a backup version and note its number. Count the models in PartModels.
2. In one Edit call: `swap(ReplicatedStorage.PartModels, ServerStorage, build, check)`, with `build` from `spinners.luau` and `check` from `spinners-check.luau`. It returns a report of six lines, or errors before it changes anything.
3. The count is the same. Look at the Riot track from the side and at the five pads from below, one screenshot of all six together. The Riot links are dark blue, and each disc has five blades and a hub.
4. Play in Studio without saving anything from Play: put a mech on Military or Junk pads. The blades below turn with the ones on top. Stop Play.
5. Save and note the number. Push the screenshots to your branch.

If something looks wrong, delete the six new ones and move the six back out of `BeforeFanMarks`.
