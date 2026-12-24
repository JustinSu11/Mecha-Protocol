# Map step for the version after 434, in the SHARED place (about 40 minutes)

NOT BEFORE the alpha thread writes "go": Justin has published 434, PR 1377 is merged and Danny's agent has synced the scripts.
Only one window may have the shared place open. Never publish, never restore a version, no live setting, never press
MAKE ME A NEW PLAYER or SHUT DOWN. No uploads. At least 20 GB free on C and 12 GB of memory.

1. Put `WeakSwap.rbxmx` (branch `tmp/weak-swap-1`, folder `tmp-weak-swap/`) into the Plugins folder, then open the shared place.
2. Save once: that is the backup. Write down its version number, `#ReplicatedStorage.PartModels:GetChildren()` (815 expected), the
   descendants of PartModels, `ServerStorage.SoloYard` and `ServerStorage`, and the names of the children of `ServerStorage`.
3. Compare the scripts with the dev commit you got with the "go": count, and the text of each one. Stop if one differs.
4. Edit mode: run `swap.luau`, wait for `WEAK ok: 104 of 104 models` (4 to 6 minutes). On `WEAK WRONG`: `undo.luau`, stop, report.
5. Run `tmp-next/check-ids.luau` (this branch). Every line that starts with LOOK is a finding, report it word for word. A part named in
   the last line is one without a model: report those that aren't looks, arena, hangar or crate pieces.
6. Run `done.luau`. PartModels has 819 models now. The children of `ServerStorage` are the same as in step 2, nothing of a test is left.
7. Save. Write down the version number. Take the plugin out of the Plugins folder.
8. Play, about 15 minutes, a normal account of the test kind that you always use:
   - Blueprint look on a Leaf Spring (SalvageLeg2) and a Lamp Post: the white lines sit on the new model, none floats beside it.
   - The new names show in the builder: Patchwork Leg, Hull Crawler, Nitro Strider, Leaf Spring.
   - `alpha/check-models.luau` on server and client. Known and fine: sizes of ForbiddenRailgun and ForbiddenMachineGun.
   - One match with bots to its results and back into the hangar. Fly along a roof with Space held for 6 seconds (over 250 studs).
   - Build one change, leave, start Play again: the change is still there.
9. Stop Play. Compare the counts and the children of `ServerStorage` with step 7: Studio saves by itself when Play starts. Save once more
   only if something differs from step 7 and you know why.
10. Close the window. Report: backup version, new version, all counts, findings, red errors that name our scripts, what you skipped.
