# Put the 18 models of the 12 cloaking parts into a place (about 5 minutes)

**Approved by Justin:** the look by a tap on 2026-12-24 at 11:51 UTC ("Yes, use all 12"), and the upload and the save in the shared place in his own words at
12:06 UTC: "yes you can upload tonights finished parts and my pc will be on all night" (cmsg_013YcjdT15FMYMxk1Hmrfr8tVnAyhmk7BBKgVJ4Be1KRqy). It answers a post that
asks to upload the 12 cloaking parts and to save them in the shared place, with a backup first and nothing published.

All 102 meshes are uploaded. The 12 parts never had a model, so nothing gets replaced.

1. The version saved before this step is the way back. Write its number down.
2. Put `CloakSwap.rbxmx` into the Plugins folder before you open the window. It holds asset IDs only, has no upload step and only answers the attribute
   `BuildCloakModels`.
3. Run all of `swap.luau` in EDIT mode. It returns at once. Read the console until `CLOAK ok: 18 of 18 models` (1 to 5 minutes). On `CLOAK WRONG` or an error: run
   `undo.luau` and report the line.
4. `CLOAK before` and `CLOAK after` have to differ by 18 models and 102 meshes.
5. Take `CloakSwap.rbxmx` out of the Plugins folder. Save only if this is your turn to save the shared place. Never publish.

**What to look at in play:** a mech with a cloaking part shows its model instead of a plain block, and the ability key hides the mech.

## Dry run in a local copy first (5 minutes)

Before the shared place: the same steps 2 to 5 in a local file, whose `PartModels` holds none of the 18 models (a map file from before the cloaking parts were built, with the code of the newest `tmp/everything`). Save nothing. Then run `swap.luau` a second time: it has to stop with "has a model already". Then `undo.luau`: the counts have to be the same as at `CLOAK before`.
