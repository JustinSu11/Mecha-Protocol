# Upload the FEEDBACK icon

One picture, `docs/screens/icons/feedback.png` (PR 1532), about 3 minutes when the shared place is open anyway. It changes nothing in the
place. This branch is never merged. Justin's standing OK for uploads to his account: cmsg_013YcjdT15FMYMxk1Hmrfr8t8xeeXxoe6mdhyd61h9kzcb.
Not run yet. It is the plugin of tmp/menu-icons-upload with one picture instead of 21.

1. Do it in the PC session that puts the next update into the shared place, before the scripts are packed. Only one window can have that place open.
2. Copy `MechaFeedbackIcon.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins` and open the shared place (125952188173765). The plugin starts by itself.
3. Studio's log gets `IMAGE FEEDBACK <asset ID>`, `MECHA FEEDBACK ICON DONE, 0 failed`, then `LOADED FEEDBACK Success`. If a prompt appears or Roblox refuses, stop and report the exact words.
4. Put the ID into `FEEDBACK = ""` in `src/client/UiImages.luau`, by a small PR into `dev`, and use that commit for the update.
5. Take the plugin out of the folder, and delete this branch.
