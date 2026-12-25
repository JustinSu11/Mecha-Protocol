# Upload two meshes of the Extinction cloaking part

**Approved by Justin:** the look by a tap on 2026-12-24 at 11:51 UTC ("Yes, use all 12"). The upload in his own words on 2026-12-25 at 03:15:43 UTC: "Yes
upload hangar and yard, first arena, 7 maps, icons, parts and pilots" (cmsg_013YcjdT15FMYMxk1Hmrfr8t1Rm4fWVs921Tnk496K7Py3). It answers a post
(cmsg_013YcjdT15FMYMxk1Hmrfr8tVFTL27JFn14ozcmg1j4one) whose line "Parts and pilots" names "2 smoke pieces for melee". Those are these two, the only
ones melee has left: the `Glow` piece of the Extinction cloaking part, small and full (the post calls them smoke, they are its glowing lines). **Without his message, upload nothing and say so.**

It takes about 5 minutes. **It changes nothing in any place: no edit, no save, no publish.** The branch is never merged.

1. A fresh folder: `git fetch origin tmp/cloaks-upload-2`, `git archive origin/tmp/cloaks-upload-2 tmp-cloaks-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 14 GB of memory are free, and that at most one other Studio window is open. **If the shared
   place (125952188173765) is open in any window, Justin's included, stop and report:** a second window would close the first one. Never close a window
   you didn't open. Justin may be at the PC: don't take his mouse or keyboard, so no clicks and no typing on his screen.
3. Take other upload plugins of ours out of `%LOCALAPPDATA%\Roblox\Plugins` (move them to a folder beside it, delete nothing), and put
   `MechaCloaks2.rbxmx` in. Look up Studio's path fresh, it was updated on 2026-12-24.
4. Open the shared place in a window of your own and write down its version number. The plugin starts by itself. In Output come two lines,
   `MESH ExtinctionCloak.Glow <id>` and `MESH ExtinctionCloakFull.Glow <id>`, then `Built 2, failed 0` and "every mesh is uploaded". If a prompt appears
   or Roblox refuses, stop and report the exact words.
5. Both IDs have to be new: not 99880305816300 and not 85272719530943.
6. Close your window **without saving**, take the plugin out of the folder, and write down the version number again.
7. Report both `MESH` lines, both version numbers and anything that went wrong. No commit is needed.
