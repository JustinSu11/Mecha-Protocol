# Swap the first 100 rebuilt guns and legs into the shared place (about 10 minutes)

Asked for by Justin: "Yes, all of them" (2026-12-24 11:01 UTC), "Start getting them in when they pass" (11:02 UTC), "yes you can upload tonights finished parts" (12:06 UTC, his answer to the question that also names saving them in the shared place). Tested in a local copy on 2026-12-24, results on the branch `tmp/weak-swap-1-result`.

1. The version saved before this swap is the way back. Write its number down.
2. Put `WeakSwap.rbxmx` into the Plugins folder before you open the window. It holds asset IDs only, uploads nothing, and only answers the signal `BuildWeakModels`.
3. Run `swap.luau` in Edit. It stops before it changes anything if one of the 100 parts (names in `parts.txt`) has no model yet. Wait for `WEAK ok: 104 of 104 models` (4 to 6 minutes). On `WEAK WRONG`: run `undo.luau`, report the line.
4. Check, then run `done.luau`. It deletes the 100 old models that `swap.luau` keeps in `ServerStorage.WeakOld` until then. `undo.luau` only works before this step.
5. Save. Take `WeakSwap.rbxmx` out of the Plugins folder.

**Numbers.** 100 old models go, 104 new ones come (4 parts have a full model too: CataclysmRailgun, ExtinctionLeg, GodScattergun, WarlordQuadLeg), with 927 meshes. So 815 models become 819. `swap.luau` works out the expected number itself and prints WRONG if it differs. In the local copy: 779 to 783 models, 5,529 to 5,592 meshes, 19,100 to 19,230 descendants. The change in meshes and descendants can differ a little in the shared place, because some of its old models may be newer.
