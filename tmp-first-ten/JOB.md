# Upload five pictures, then play the mark on the red mech. About 25 minutes

Justin picked the start in front of the red mech. He also wants a circle around it, an arrow over it and arrows on the ground that lead to it, like Hunter's Mark in World of
Warcraft. This branch has all of that, but its five pictures aren't in Roblox yet, so their ids are 0. How it should look: `docs/screens/first-fight/mark.jpg`.

**Uploads:** Justin typed a standing OK for anything for this game on 2026-12-27, message cmsg_013YcjdT15FMYMxk1Hmrfr8t8xeeXxoe6mdhyd61h9kzcb: "you can upload anything for this
game to my roblox account". These five pictures fall under it.

## Rules
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish or merge.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.
- Code: change only what step 1 and 2 say. Anything else that is wrong, write down.

## 1. Build and upload
Worktree from `origin/tmp/first-10-mark`. Build as last time, with `batch-test.rbxl` from `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-6.rbxl`.
Upload with the Studio connector's `upload_image` from a small web server on 127.0.0.1, as for the cranes, named like the files:
`MarkArrow.png`, `MarkArrowCore.png`, `MarkCircle.png`, `MarkCircleCore.png` from `effects/`. Leave `MarkGround.png` for step 2.

## 2. Which way a picture lies on a beam
In Edit, in your local file: two attachments in `workspace.Terrain`, A0 at (0, 300, 0) and A1 at (0, 300, -60), both with `CFrame.fromMatrix(position, Vector3.new(0, 0, -1),
Vector3.new(1, 0, 0))`, and a Beam with `FaceCamera=false`, `Segments=1`, `Width0=Width1=50`, `TextureMode=Stretch`, `TextureLength=1`, `TextureSpeed=0`, `CurveSize0=CurveSize1=0`,
`LightInfluence=0` and the texture MarkArrow. Look straight down from (0, 420, -30) with A1 at the top of the picture, and take a picture.
MarkArrow's point is at the BOTTOM of the file.
- It points to A0 or A1: upload `effects/MarkGround.png` as it is (its point is at the top of the file).
- It points sideways: upload `tmp-first-ten/MarkGround-right.png` under the name MarkGround, and copy it over `effects/MarkGround.png`.
Put MarkGround on the same beam. Its big arrow has to point to A1, with the small one behind it. If it points to A0, swap the two in `src/client/TargetMark.luau`:
`beam.Attachment0, beam.Attachment1 = tip, back`. If nothing shows from above, say so and try from below.
Delete the attachments. Put the five ids into `src/shared/FxImages.luau` in place of the zeros, run `lune run tests/firstFight` (it has to pass), and build again into
`first-ten-6b.rbxl`. `TesterKit` = false on the Workspace.

## 3. Play it
| Group | Screen | Starts |
| --- | --- | --- |
| A | PC, 1920x1080 or as big as it gets | 2 |
| B | your 360x640 phone, upright | 2 |
| C | the same phone on its side, 640x360 | 2 |
| D | an iPhone with a notch or Dynamic Island, sideways | 1 |

**First start of each group**, don't fire yet. Pictures, in the full size of the viewport: as soon as the loading screen is gone, then 1.5 and 2.0 seconds after it. Then hold FIRE until the red
mech explodes, one picture after the first hit and one about 1 second after the explosion. Check:
1. The circle closes in once and then sits around the whole red mech, from over its head to under its feet. The arrow is over it and goes up and down. Both are sharp, red with a pale core.
2. The arrows lie flat on the ground, on the left of the own mech, point to the red mech, move toward it (compare 1.5 and 2.0), and bend in to the circle. None flickers, sinks into the
   ground or floats visibly above it.
3. Nothing lies on the circle or the arrow over it: prompt, SKIP, LEAVE, FIRE, SINK, percent. On group C and D SKIP stands to the right of the prompt and touches nothing.
4. No white diamond while the red mech is in view. No SPOT touch button, no teal arcs and no percent. All three are back after the explosion, and the mark and the arrows are gone.
5. Seconds from the first FIRE to the explosion (3 to 5 before). No red errors.

**Second start of group A, B and C**, don't fire:
6. Turn the view 120 degrees away: the mark is out of view and the white diamond stands at the edge on the side to turn to. Turn back: the diamond is gone. One picture turned away.
7. Walk to the red mech. The arrows on the ground stay where they are on the ground while you walk (they don't get dragged along) and go away about 180 studs before it. One picture on the
   way at about 250 studs and one at about 120. The circle still fits around it.
8. Press SKIP once (group C): the mark, the arrows and the diamond go away.

If a check fails in two starts, write down what you see and go on.

## 4. Report
Pass or fail for each check and group, the seconds, red errors, and what you could not test. Push to a new branch `tmp/first-10-pictures-6`: the pictures (`tmp-first-ten/pictures-6/`, no
account name in them), `lines-6.txt`, and your changed `src/shared/FxImages.luau`, `effects/MarkGround.png` and `src/client/TargetMark.luau` if you changed them.
Then device view back to default, close your own window without saving anywhere shared, stop the web server, delete the worktree and the files you made this time. Leave `batch-test.rbxl`.
