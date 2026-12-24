# Upload job: the 12 cloaking parts (batch cloaks1)

Upload only, into Justin's own Roblox account, through the shared place "Mecha Protocol" (place 125952188173765). **Change, save and publish nothing in that place.** It holds version 423, which Justin wants to publish.

**Justin's approvals**
- The look: Justin tapped "Yes, use all 12" on 2026-12-24 at 11:51:16 UTC, on the card "Put these 12 cloaking parts into the game?".
- The upload, typed on 2026-12-24 at 12:06:25 UTC: "yes you can upload tonights finished parts and my pc will be on all night". It answers a post that asked for a yes to upload "tonight's finished parts to your Roblox account and save them in the shared place: the 12 cloaking parts, the rotors and wings, and the rebuilt guns and legs that pass the critic".

**Before you start**
- Drive C needs at least 20 GB free, and at most four other Studio windows may be open. Otherwise wait and say so.
- Only one window may have the shared place open. If another thread's window still has it open, stop and say so. Don't close it.

**Steps**
1. `git fetch origin tmp/melee-studio`, take `tmp/cloaks-upload/MechaCloaks1.rbxmx.gz` out of it into a new temporary folder (`git show origin/tmp/melee-studio:tmp/cloaks-upload/MechaCloaks1.rbxmx.gz > ...`) and unpack it with Python's `gzip`. It should be 27,944,720 bytes.
2. Look into the Plugins folder (`%LOCALAPPDATA%\Roblox\Plugins`). Move other Mecha upload plugins out, if any thread left one, and put them back afterwards. Copy `MechaCloaks1.rbxmx` in.
3. Open the shared place. The plugin uploads by itself and prints `MESH <model>.<channel> <asset ID>` for each mesh. Wait for `Mecha models: every mesh is uploaded.` Expect 18 models and 102 meshes, none skipped, none failed. If the run stops, open the place again: it goes on where it stopped.
4. Take the plugin out of the Plugins folder. Close your window without saving.
5. Put the 102 `MESH` lines into `tmp/mesh-ids/cloaks1.txt` on your own branch and push it. Answer with the branch, the commit and the number of lines.

Keep the unpacked plugin in your temporary folder: the Studio test after this one builds the models from it in a local copy.
