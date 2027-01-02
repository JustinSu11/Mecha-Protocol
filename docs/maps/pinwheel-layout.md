# Pinwheel layout of the Solo arena

Justin approved the pinwheel on 2026-12-19, after seeing it as shaped grey models: "Go with the pinwheel". This page has the positions. Why it is better than a straight grid is in [greybox-remake.md](greybox-remake.md), and the rules are in [The arena](../design/arena.md#the-arena).

![The pinwheel from the air, in shaped grey models](pinwheel-from-the-air.png)

![The same yard from low above](pinwheel-low-flight.png)

![The same yard from a cockpit near the center](pinwheel-cockpit.png)

![The same yard from a cockpit on a plaza](pinwheel-cockpit-plaza.png)

Justin said on 2026-12-19 that the ground in these pictures is good. They are the reference for how much the ground rolls and how much scrap lies on it. An earlier version looked right from the air and flat from a cockpit, with only loose scrap lying on it. So judge the ground from a cockpit: mounds, ridges and dips have to show against the horizon for a 100-stud mech. Here the mounds are up to about 40 studs high.

The pictures are a preview from Blender, not the game. Every shape in them is a stand-in, and Danny's agent decides the real look. The orange figures are 100 studs tall.

## The pattern

- A slot is 800 studs square and a plaza is 400 studs square. Neither is turned: their edges run along X and Z.
- From one slot, the next ones are at (+800, +400) and (-400, +800) studs in X and Z.
- Each slot has a plaza centered at (+600, -200) from its own center.
- Everything stays at least 160 studs inside the 3,200-stud radius. That gives 28 slots and 31 plazas.

`lune run greybox` prints the same positions and writes them to `build/greybox-pinwheel.json`. The pattern and its numbers are Claude's choice.

## Slot centers

The center of the arena is (0, 0). Positions are in studs.

| Slot | X | Z |
| --- | --- | --- |
| 1 | -1440 | -2000 |
| 2 | -1840 | -1200 |
| 3 | -2240 | -400 |
| 4 | -240 | -2400 |
| 5 | -640 | -1600 |
| 6 | -1040 | -800 |
| 7 | -1440 | 0 |
| 8 | -1840 | 800 |
| 9 | 560 | -2000 |
| 10 | 160 | -1200 |
| 11 | -240 | -400 |
| 12 | -640 | 400 |
| 13 | -1040 | 1200 |
| 14 | -1440 | 2000 |
| 15 | 1360 | -1600 |
| 16 | 960 | -800 |
| 17 | 560 | 0 |
| 18 | 160 | 800 |
| 19 | -240 | 1600 |
| 20 | -640 | 2400 |
| 21 | 2160 | -1200 |
| 22 | 1760 | -400 |
| 23 | 1360 | 400 |
| 24 | 960 | 1200 |
| 25 | 560 | 2000 |
| 26 | 2560 | 0 |
| 27 | 2160 | 800 |
| 28 | 1760 | 1600 |

## Plaza centers

| Plaza | X | Z |
| --- | --- | --- |
| 1 | -2040 | -1800 |
| 2 | -2440 | -1000 |
| 3 | -840 | -2200 |
| 4 | -1240 | -1400 |
| 5 | -1640 | -600 |
| 6 | -2040 | 200 |
| 7 | -2440 | 1000 |
| 8 | 360 | -2600 |
| 9 | -40 | -1800 |
| 10 | -440 | -1000 |
| 11 | -840 | -200 |
| 12 | -1240 | 600 |
| 13 | -1640 | 1400 |
| 14 | 1160 | -2200 |
| 15 | 760 | -1400 |
| 16 | 360 | -600 |
| 17 | -40 | 200 |
| 18 | -440 | 1000 |
| 19 | -840 | 1800 |
| 20 | 1960 | -1800 |
| 21 | 1560 | -1000 |
| 22 | 1160 | -200 |
| 23 | 760 | 600 |
| 24 | 360 | 1400 |
| 25 | -40 | 2200 |
| 26 | 2360 | -600 |
| 27 | 1960 | 200 |
| 28 | 1560 | 1000 |
| 29 | 1160 | 1800 |
| 30 | 760 | 2600 |
| 31 | 2360 | 1400 |
