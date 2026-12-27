# Can a script grade the pictures? No (2026-12-27)

`feat.py` takes 27 measures of each picture (burnt-out white, detail in four sizes, brightness, saturation, contrast, how far rock and ground are apart, repeats, distance to the approved picture). `test.py` compares them with the grades of 55 sets, seven maps in rounds two to nine, 605 Roblox pictures.

- **Nothing follows the average, the ground or the rock grade.** The best of 27 measures reaches 0.36 to 0.40, and chance alone reaches 0.39 to 0.42 with that many tries.
- **A mix of all of them is no better than guessing.** For rounds it never saw it is 0.28 off, and so is the map's own mean.
- **One holds up:** inside a map, darker ground goes with a better grade for color and light (-0.45, 1 in 100 by chance). The distance to the approved picture says the same the wrong way round, because those pictures are brighter.
- **Why:** the 55 averages only run from 4.9 to 6.5 with a spread of 0.36, and two critics of the same picture differ by about 0.5. There is hardly anything to follow.

So no search over hundreds of versions by script. What stays is a check for faults: hand-painted Dry Dock had 0.4% burnt-out pixels and a ground brightness of 78, today's has 0.1% and 65, and that was the critics' first reason. `lean.py` prints both, measured a little differently (0.57% and 186 of 255 against 0.08% and 156).
