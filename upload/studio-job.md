# Studio job: the Blueprint and Overgrown mech looks

Justin said yes to exactly this on 2026-12-22 22:40 UTC (upload and test, save what passes, backup first, publish nothing). Leave Justin's own Studio window alone. The shared place is at version 285 or later, with a new mirror shield, tracks and hover pads that must stay as they are. Justin approved both looks on 2026-12-22: "Both of these are really cool" (12:50 UTC) and "blueprint is good" (19:09 UTC), after a post that said both get uploaded, tested in Roblox and saved in the shared place, with a backup first and no publishing.

Everything is tested in a LOCAL copy first. Never publish, never restore a version, never use "Download a Copy" (it opens a prompt). Never upload the 36 flak guns and 36 punching arms from 2026-12-22. If something is refused, stop and report the exact wording.

Other jobs run on this PC at the same time (the ten parts, Dock 01 and a match check):
- Use your own Studio window, your own git worktree and your own test copy. Never touch, close or save another window, Justin's included.
- Studio loads every local plugin in every window. Before you open a window, look in the Plugins folder. If another job's upload plugin is there, wait up to 10 minutes for it to go. If it stays, stop and report. Never remove another job's plugin. Take yours out as soon as your upload is done.
- Don't measure FPS and don't save the shared place until the thread says it's your turn.

43 meshes and 2 pictures. counts.txt lists them. Nothing in the game gets replaced: both looks are new.

## A. Upload (about 10 minutes, a guess)
1. Check the Plugins folder as described above. Put in MechaLooks1.rbxmx (batch `looks1`).
2. Open the shared place so it uploads. This adds nothing to the place. Wait for "every mesh is uploaded", close your window without saving, and take the plugin out.
3. Write the 45 `MESH ...` lines to tmp/mesh-ids/looks1.txt and push them to the PC's branch at once. If the run stops, open the place again: it goes on where it stopped.

## B. Test in a local copy
4. Make the test place with place.luau: the scripts from code-looks.rbxl (dev 0182f363, which has the code of both looks) in the newest saved local map that has models in PartModels. Open it with open_place in a second Studio window.
5. Set the Workspace attribute BuildKitModels = true. Expect ReplicatedStorage.LookModels.Blueprint (30 meshes, a Texture `Grid`, a Beam `Band`) and LookModels.Overgrown (13 meshes), no KEPT and no FAILED line.
6. Play. Open Shop, Extras, Looks. Two look cards show, each with the player's own mech. Open each page, and wear the look there. Testers own every look, and "SOON" instead of a price is right. Screenshot the Looks page and both looks' own pages at PC size and in the phone emulator on its side, and also the Small items and Packs pages, which are new: nothing should overlap or be cut off.
7. Film each look for 10 seconds from the normal camera, standing and then walking, and one still from close up. Compare with pictures/ and with pictures/blueprint-game-2.mp4. The climbing light is narrower than in that video, on purpose.

| Look | What should happen |
| --- | --- |
| Blueprint | Blue mech with white lines on the edges of the body, guns and legs. A fine grid on the cubes that is easy to see through. Sizes in studs that can be read and aren't mirrored. A light climbs slowly over the mech |
| Blueprint, the light | On a wall it is one soft bright line from side to side, fading up and down. If it stands upright or fades left and right, the picture lies turned: report it |
| Blueprint, arriving | The lift carries the mech up into its drawing on the ground |
| Blueprint, destroyed | The drawing folds down flat with the legs stretched outward, gets the red SCRAPPED stamp, and rolls up. No leg flips over |
| Look page | Open Overgrown, go back, open Blueprint: the stand is empty with "Loading your mech..." until the new one shows, never the old look |
| Overgrown | Moss, flowers and vines grow in one diagonal drift, with open steel beside it. A few fireflies. No plant floats beside the mech |
| Overgrown, legs | Leaves at the shoulder stay on while the leg is fully stretched, and don't cut through it |

8. With each look: walk, turn, climb a slope, fire, lose a part. The pieces stay on what they belong to and break off with it. Nothing flickers. Turn the camera so that your mech hides the crosshair: mech and look fade together. Cloak if the build can: the look goes too.
9. Walk away from a second mech with each look until it changes to the light version: no visible jump. Film it.
10. Speed, LATER, only once the thread says it is your turn: 32 mechs bunched together. FPS over 20 seconds, three times: no look, all Blueprint, all Overgrown. Target 60. Repeat in the phone emulator and say that it isn't a real phone.
11. Any red error in the output counts. Copy videos, stills and errors to the PC's branch in looks-result/. STOP and report, with step 10 still open. The thread looks at them and says what passed.

## C. Save in the shared place, only after the thread says it passed
12. Save a version named "Backup before the mech looks" and write down its number.
13. Open the LIVE newest version of the shared place, never an older copy. Copy only the tested LookModels folder from the local copy into ReplicatedStorage. If one is there already, stop and report. Touch nothing else.
14. Save a version, close, open it fresh, check both looks and their counts. Report both version numbers.
