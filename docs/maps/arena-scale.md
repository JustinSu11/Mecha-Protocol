# How large things in the arena are

What people build has the size it has in real life, so a mech is clearly too big for its stairs, doors and railings. Justin
asked for this on 2026-12-24, after seeing tanks whose stairs a mech could have climbed. The numbers below are Claude's.

A pilot is 5 studs tall in the game. Read as a person of 1.75 meters, that makes one meter 2.857 studs, a mech of normal
size (100 studs) 35 meters tall, and the largest one (330 studs) 115 meters.

| Thing | In real life | Studs in the game |
|---|---|---|
| Pilot | 1.75 m | 5 |
| Handrail | 1.1 m high | 3.1 |
| Stair | 1.2 m wide | 3.5 |
| Door | 2.2 x 1.1 m | 6.2 x 3.1 |
| One floor of a house | 3.6 m | 10.3 |
| Car | 4.5 m long | 12.9 |
| Freight container | 12.2 x 2.4 x 2.6 m | 34.8 x 7 x 7.4 |
| Street lamp | 9 m | 26 |

`models/map/wrecks.py` draws in meters and has functions for these pieces. A cell of the picture sheet shows 12 meters, so
bolts and letters have the right size as well. Use them for everything new that people would have built.

A thing may be larger than a mech only if the real one is. Its stairs, doors and railings then show how large it is.

| In the arena | Real one it is as large as |
|---|---|
| Gas holder, 117 m high | [Gasometer Oberhausen](https://en.wikipedia.org/wiki/Gasometer_Oberhausen) |
| Cooling towers, 200 m high | [The tallest cooling towers](https://en.wikipedia.org/wiki/List_of_tallest_cooling_towers) |
| Bucket wheel excavator, 96 m high | [Bagger 293](https://en.wikipedia.org/wiki/Bagger_293) |
| Conveyor bridge beside it | [F60](https://en.wikipedia.org/wiki/Overburden_Conveyor_Bridge_F60), but shorter |
| Shipyard cranes, 96 and 106 m high | [Samson and Goliath](https://en.wikipedia.org/wiki/Samson_and_Goliath_(cranes)) |
| Container ship, 400 m long | [Ever Given](https://en.wikipedia.org/wiki/Ever_Given) |
| Radio telescopes, dish of 100 m | [Effelsberg](https://www.mpifr-bonn.mpg.de/effelsberg/facts/technical_data) |
| Railway bridge, 78 m high | [Göltzsch Viaduct](https://en.wikipedia.org/wiki/G%C3%B6ltzsch_Viaduct) |

Two things are larger than anything real on purpose: the fallen giant in the middle, and the plates of armor that came off
something like it. People left gangways, ladders and scaffolds on them, which show their size.
