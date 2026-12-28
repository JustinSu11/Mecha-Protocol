# What makes the frames drop? One Play in a test copy, about 15 minutes

Never in the shared place, and never while Justin plays. Nothing else may run on the PC. Take the newest local copy that has the hangar, the first arena and the live code (dev 7b81f940), as a new file.

1. `python tmp/frame-drops/instrument.py <checkout of 7b81f940>/src <new folder>/src`, copy `default.project.json` next to it, and sync that folder into the copy with Rojo. It times every client script by module. The game plays the same.
2. Play, highest graphics. Run each line below for 40 seconds with `workspace:SetAttribute("FrameLogRun", "<name>")` on the CLIENT. Each prints one table that starts with `FRAMELOG`. Keep all of them.

| Name | What the player does |
| --- | --- |
| dock still | on foot in the own dock, camera still |
| dock turn | the same, camera turning slowly |
| arena still | in a match with bots, mech stands |
| arena walk 1 | the mech walks straight ahead the whole time (W held) |
| arena walk 2 | the same, after `workspace:SetAttribute("FrameLogOff", "GroundCover")` |
| arena walk 3 | the same, after `FrameLogOff` = `GroundCover,SmallThings` |
| arena walk 4 | the same, with `FrameLogOff` = `` again |
| arena fight | near other mechs, shooting |

3. If a table's long frames have no module that is much higher than in the others, the time is not in our scripts: look at `came` and `went` (pieces of the map that load and unload), `gpu` and `render`, and take a MicroProfiler dump of 128 frames right after a long one (Ctrl+F6, Ctrl+P, Dump).
4. Send back all tables, any red error, and nothing else. Close the copy without saving, and delete it and the new folder.
