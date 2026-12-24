# Flying mechs: a second, short look at what was fixed

About 12 minutes, in Play, in your own window, on a local copy. Nothing gets uploaded, saved in the shared place or published.

The rules at the top of `JOB.md` hold here too: 20 GB free on drive C, at least 14 GB of memory free, one window of your own, close it at the end, never touch another one.

One `lune` process at a time, and none left running at the end (only stop ones you started). Don't run the repo's tests on this PC.

1. Steps 1 to 4 of `JOB.md`, with today's `origin/tmp/flying-playtest`, in a new folder and a new copy. The 54 models build from IDs that are uploaded already.
2. Before you start Play: `workspace:SetAttribute("FlySkip", true)`. That leaves out the long courses. Then start Play, highest graphics quality.
3. It runs by itself for about 3 minutes, up to `FLYTEST RESULT done`:
   - 90 seconds of four flying and four walking bots with a cliff of 300 studs in their middle. New: two of the flyers are under two rotors. None may fly into the cliff. Take two pictures of a flyer that rises in front of it or goes over it, if you can.
   - Then the player's side flies `fourRotor` with virtual keys. Hands off that window.
4. Pictures with `screen_capture`, 1600 wide, `workspace:SetAttribute("FlyView", ...)` on the server, 8 seconds before each:
   - `gradeGod top near` and `gradeCataclysm top near`, three pictures each, one second apart. **Does the glow on the blades stay on the blades while they turn, and is its middle the hub?** Before, it swung away from them by 4 to 6 studs. The same for `gradeExtinction`, `gradeForbidden` and `gradeWarlord`, one picture each.
   - `fourRotor quarter near` and `lopsided quarter near`: does each rotor's base stand on a block?
   - `gradeGod quarter near`, two pictures 2 seconds apart: do the feathers of the wings open and close?
5. Railguns: on the server `workspace:SetAttribute("FlyView", nil)`, then `workspace:SetAttribute("FlyTake", "railFlyer")`. If the screen shows a crosshair: a picture of it on the ground, then hold Space until the mech is 100 studs up, let go, and a picture of it in the air. **In the air its ticks stand further apart.** Fire a few times at the ground in the distance in both cases: on the ground shots go where the crosshair points, in the air they stray a little. If there is no crosshair in this test place, say so.
6. Stop Play, `save_place` (the local copy), `close_place`. Check that no `flyingswap` is left in Plugins.
7. Pictures and `flytest.log` into `tmp-flying/results2/`, commit only that folder on top of `origin/tmp/flying-playtest`, push it to your own branch.

Report: all lines with `FAIL`, `bots:` or `cliff`, every red error, what you saw for each question in bold, and what you skipped.
