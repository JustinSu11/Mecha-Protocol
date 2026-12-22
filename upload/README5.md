# Texture test (20 minutes): one picture over a whole mech

Runs right after `README4.md`. **Only in the unsaved local copy.** Nothing from this test goes into the shared place, and nothing gets published. Justin hasn't picked the textures yet: they are test pictures.

The question: can `Texture` objects show one picture that runs on from block to block, over slopes too, and does the game still reach 60 FPS with 32 mechs? The code is in `src/shared/TextureSkin.luau`.

1. **Prepare.** Put this branch's code into the local copy. Upload the ten pictures in `upload/textures` and put their ids (`rbxassetid://...`) into `TextureSkin.IDS`: `grid.png` is `grid`, `<name>_paint.png` is `paint`, `ember_glow.png` is the `glow` of ember.
2. **Calibrate (at most 10 minutes).** In edit mode, build a small body by hand and call `TextureSkin.cover(block, at, "grid")` on each block, where `at` is the block's place in the body: a `JunkCube` block of 20 x 10 x 30, a second one of 10 x 10 x 10 beside it, one on top, and `JunkSlope` in all four turns next to them (use `PartBlock.create`, and keep every block on the 10-stud grid). The letters should run on from block to block (A1, B1, C1 to the right, A1, A2, A3 down), read the right way round on the four upright sides, and not be cut at a block's border. If they don't, change only the values at the top of `TextureSkin.luau` (`SIDES` for Top and Bottom, `OFFSET_SIGN`, `TURN_SIGN`, `MESH_START`) until they do. If `Rotation` turns around another point than the start of the picture, write down which one and correct the offsets for it. Write down exactly:
   - what a slope shows on its slanted side, and which `Face` paints it
   - whether round shapes, the pyramid and the cone show the picture without stretching
   - which values are right in the end
   If slopes can't show it at all, say so and go on.
3. **Look.** Set Workspace attributes `TextureTest = "visible"` and `TextureName` to one name at a time, and build the mech from `BodyBench.show()` and a painted one for `splinter`, `plated` and `ember`. One picture of each from the front corner, without interface, next to `reference/eight-textures.jpg` in look. Report whether the lines of the block kinds (heavy, light, compact) can still be seen under the picture, whether ember glows, and whether a seam or a black side shows anywhere.
4. **Measure (about 8 minutes).** Workspace `MechTest = 0`, `CrowdBench = true`, Play. Same window size as before (1038 x 1069). Keep every `CROWD |` line. It compares plain mechs, textures on the visible sides, and textures on all sides, 32 mechs each, with eight different pictures at once.
5. **Send back:** the ids, the final values, the CROWD lines, errors in the output, and the pictures in `upload/pictures5` on the branch you may push to. Commit your changed `TextureSkin.luau` there too. Close the local copy without saving and say when Studio is free.
