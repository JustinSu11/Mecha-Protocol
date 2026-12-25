# Swap the other 183 rebuilt guns and legs, 26 repaired parts and 8 bot pilots into the shared place (about 25 minutes)

Asked for by Justin: "Yes, all of them" (2026-12-24 11:01 UTC), "Start getting them in when they pass" (11:02 UTC), "yes you can upload tonights finished parts" (12:06 UTC), and for the 26 repaired parts and the pilots "Yes to all 4 of what needs me" (23:55 UTC), and again for all of it "Yes upload hangar and yard, first arena, 7 maps, icons, parts and pilots" (2026-12-25 03:15 UTC).

1. The version saved before this swap is the way back. Write its number down.
2. Put the four `WeakSwap_*.rbxmx` into the Plugins folder before you open the window. They hold asset IDs only, upload nothing, and only answer their own signals `BuildWeakParts2_1` to `_4`, which nothing else uses, so they can be in the folder together with the plugin of the first swap.
3. Run `swap.luau` in Edit. It stops before it changes anything if one of the 209 parts (names in `parts.txt`) has no model yet. After 10 seconds it must print `WEAK all plugins are building`. If it names plugins that are not loaded, close without saving and start again. Then wait for `WEAK ok: 369 of 369 models`. On `WEAK WRONG`: run `undo.luau`, report the line.
4. Check, then run `done.luau`. It deletes the old models that `swap.luau` keeps in `ServerStorage.WeakOld` until then. `undo.luau` only works before this step.
5. Run `pilots.luau`. It gives the eight pilots in `ServerStorage.PilotLooks` their new outfits and must print `PILOT done: 8 of 8 looks`. The way back is `PilotLooks-old.rbxm`.
6. Save. Take the four plugins out of the Plugins folder.
