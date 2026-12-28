# How large things in the arena are

**The mechs are the giants.** Justin on 2026-12-24: "pilots should feel that their mechs are larger than life, an oil rig and cargoship being larger than the mechs kind of make you question it, if anything, those things should feel like it would be crushed by our mechs". So the arena only shows things that a mech towers over, and many of them are crushed already. The numbers and the rules below are Claude's, and they hold for all eight maps. Justin saw pictures of the first arena made by them and said "Yeah that size is good".

A pilot is 5 studs tall in the game. Read as a person of 1.75 meters, that makes one meter 2.857 studs, a mech of normal size (100 studs) 35 meters tall, and the largest one (330 studs) 115 meters.

1. **Next to a pilot everything keeps its real size.** Justin asked for this earlier the same day, after seeing tanks whose stairs a mech could have climbed. What changes is which things we show: a coaster of 65 meters instead of a container ship, houses with two floors instead of tower blocks.
2. **Nothing that people built is higher than the hip of a normal mech,** 50 studs or 17 meters. Thin masts, chimneys and cranes go up to 80 studs. Long things may be longer than a mech if they are flat, such as a train or a quay.
3. **Only nature and dead giants are bigger than a mech:** rock, hills, and robots like the fallen giant in the middle. They are the cover, together with heaps of small things: a hill of crushed cars or containers may be as high as cover needs, because each piece of it is small. The steps of the quarry are rock too: the upper one is 74 studs high, less than a normal mech.
4. **Small things stand in groups,** such as a street, a harbor or a row of tanks, so a mech stands in a tiny town.
5. **Everything shows that mechs were here.** Footprints run through the streets, with houses flat inside them and leaning ones beside them. Ships are broken over a rock, a train lies around one like a belt, cranes are bent.
6. **What was made for mechs has the size of a mech:** the lifts, the walls around them and the stadium.

The sizes that show how large a mech is:

| Thing | In real life | Studs in the game |
|---|---|---|
| Pilot | 1.75 m | 5 |
| Door | 2.2 x 1.1 m | 6.2 x 3.1 |
| Car | 4.5 m long | 12.9 |
| Street lamp | 9 m | 26 |
| House with two floors | 10 m high | 29 |
| Freight container | 12.2 x 2.4 x 2.6 m | 34.8 x 7 x 7.4 |
| Tug | 24 m long | 69 |
| Coaster | 65 m long | 186 |
| **Mech of normal size** | **35 m high** | **100** |

`models/map/props.py` has these things, `models/map/rocks.py` the rocks, and `models/map/wrecks.py` puts them together. They are drawn in meters. Running `python3 props.py` prints the size of each.

**A mech walks through the small things and breaks them** (Claude's choice): it stamps houses flat and knocks thin towers over. Nothing small is solid, so nothing holds a mech up.

**Where the rules come from:** *Pacific Rim* shows how large its robots are with [cranes, vehicles and welders around them](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx) and with [buildings in the foreground](https://www.fxguide.com/fxfeatured/monster-mayhem-pacific-rim/). The makers of *MechWarrior 5* let mechs walk through buildings for ["the power fantasy of piloting a BattleMech"](https://www.unrealengine.com/en-US/developer-interviews/mechwarrior-5-revamps-the-series-with-destructible-environments-refined-ai-and-advanced-procedural-levels). *Dawn of the Monsters* has [everything small get crushed under its giants](https://gamedeveloper.com/design/5-tips-for-making-fighting-games-with-giant-monsters). The rocks follow Monument Valley, Bryce Canyon and Arches National Park.
