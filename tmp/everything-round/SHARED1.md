# The new part models into the SHARED place (one window, about 45 minutes)

What: 104 rebuilt guns and legs, 54 rotors and wings, 18 cloaking parts. All meshes are uploaded already, nothing gets uploaded here. The arena and the
hangar come in a later step, **don't touch them here**.

Justin typed on 25 December 05:13 UTC: "Yes you can save the finished models in the shared place", the answer to a question that lists these three groups and a
backup first. Never publish, never restore a version, change no live setting, never press MAKE ME A NEW PLAYER or SHUT DOWN, no purchase window.

Before: 20 GB free on C, 12 GB of memory free. Nobody else has the shared place open, Justin neither: look for a second editor in the window's title and
in the team list. If somebody is in there, wait and write me.

1. Fresh folder, `git fetch origin tmp/everything-round tmp/weak-swap-1 tmp/flying-playtest tmp/cloaks-swap`, `git archive` each. Look into the Plugins folder:
   take nothing out that isn't ours, but if another job's loader is in there, stop and say which. Put in `WeakSwap.rbxmx` (tmp-weak-swap), `flyingswap.rbxmx`
   (tmp-flying/upload) and `CloakSwap.rbxmx` (tmp-cloaks-swap). Open the shared place. When the window is open and all three answer, take the three files out of the
   folder again, so that no other window gets them.
2. **Save once: that is the backup.** Write down its version number, `#ReplicatedStorage.PartModels:GetChildren()` (815 expected), MeshParts and descendants of
   PartModels, descendants of `SoloYard` and `ServerStorage`, and the names of the children of `ServerStorage`.
3. **Scripts:** they should be dev `a4f4a5d3728deaeb9d9b2c2dd46aaf938b715e06`, 520 of them. Compare the text of each one. If one differs, stop and write me.
4. **Guns and legs:** `tmp-weak-swap/swap.luau`, wait for `WEAK ok: 104 of 104 models` (4 to 6 minutes). On `WEAK WRONG`: `undo.luau`, stop, write me. Don't run
   `done.luau` yet. 819 models.
5. **Rotors and wings:** none of the 54 names may be there yet. `workspace:SetAttribute("BuildFlyingModels", true)`, wait for the end: 54 models, no `KEPT`, no `FAILED`, 54
   more children and 304 more MeshParts than before. 873 models.
6. **Cloaking parts:** `tmp-cloaks-swap/swap.luau`, wait for `CLOAK ok: 18 of 18 models`, 18 more children and 102 more MeshParts. 891 models. On `CLOAK WRONG`: `undo.luau`.
7. `tmp/everything-round/check-ids.luau`: every line that starts with LOOK is a finding, report it word for word. Lines about arena, map, hangar, yard, crate or
   look pieces are expected, those aren't in the place yet. A LOOK line about a gun, a leg, a rotor, a wing or a cloak is a real one: then don't save, write me.
8. `tmp-weak-swap/done.luau`. The children of `ServerStorage` are the same as in step 2. The attributes of the three jobs are gone from Workspace.
9. **Save.** Write down the version number.
   **Then a local copy:** File > "Download a Copy" (not "Save to File As", which would tie the window to the file) to `D:\projects\mp-weak-swap-2\base.rbxl`. Check that the
   file is there, its size, and that the window still shows the shared place. Two jobs need this file. If the dialog can't be used, say so and go on.
10. Play, about 10 minutes, with the test account you always use:
    - Blueprint look on a Leaf Spring (SalvageLeg2) and a Lamp Post: the white lines sit on the new model, none floats beside it. Picture.
    - Look at ten of the new guns and legs in the parts window: a model, not a block, right side up.
    - One match with bots to its results and back into the hangar.
    - `tmp-flying/upload/show.luau` on the server, one picture from the front as its JOB-SWAP.md step 7 says.
11. Stop Play. Compare the counts with step 9: Studio saves by itself when Play starts. Save once more only if something differs and you know why.
12. Close the window. Report: backup version, new version, all counts before and after, the seconds of each step, findings, red errors that name our scripts, what you
    skipped. Push pictures and lines to `tmp-everything-round/shared1/` on your branch, no names of people, no IDs, no tokens.
