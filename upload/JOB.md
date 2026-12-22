# Rolling tracks and spinning fans: Studio job

Never merge this branch. **Only run this after Justin said yes to the look** (picture: before-and-after). Request D94.

Files here: `spinners.luau` (makes marked copies, changes nothing), `spinners-check.luau` (compares copies with the old models, changes nothing), `spinners-install.luau` (swaps them). Each returns one function. No mesh or picture gets uploaded.

1. **Local copy first.** In a local .rbxl with the current code: `copies = build(ReplicatedStorage.PartModels)`, then `ok, report = check(PartModels, copies)`. It must return true. Install there with `install(PartModels, copies, ServerStorage)`.
2. Drive a mech on tracks there: ahead, back and turning on the spot. The wheels roll with the ground and nothing pulls apart. Hover: the fans spin while it stands, faster when it moves. Look at the Riot pad from below. Take one screenshot of each.
3. **Shared place.** Save a backup version to Roblox (not "Download a Copy") and note the number. Count the models in PartModels.
4. Run build and check again on the shared models. If check returns false or anything errors, stop and change nothing. ColossusTrack should be left out, because it has five marks. If it is not left out, say so.
5. Run install. The count of models is the same as before, and the old ones are in `ServerStorage.OldPartModels.BeforeSpinners`. No other model changed.
6. Save to Roblox and note the number. Never publish, never restore a version. If something is wrong, move the old models back out of BeforeSpinners.
7. Report: backup and saved version, the check's report, the counts, and what the drive looked like.
