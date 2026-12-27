# What mixes.py says about the packs after round nine

Built on 2026-12-27 from `tmp/map-look` at 124c0b69d, with db5ed22d (The Crevasse) and 0272195c (Slag Works) in it. 480 single placements are every wreck at every site in four turns.

| Map | Hard failures | Narrow gaps | 40 whole matches | Fixed pieces |
|---|---|---|---|---|
| The Crevasse | 0 | 85 | every lift and site can be reached | 14,133 |
| Slag Works | 0 | 377 | reached, but **in all 40 one way is more than 40% longer than it should be** | 10,769 |
| Dry Dock | 0 | 273 | every lift and site can be reached | 9,522 |

- **Slag Works doesn't pass yet.** Danny's agent had 40 of 40 on its own branch, so it comes from something that this branch adds: most likely a rock that `lift_rocks.py` slid off a lift. To find it: play one match again, leave out one moved rock at a time, and slide the guilty one to another side. That waits until the map gets the method of Dry Dock, because its rocks change then anyway.
- One RubbleStrip still reaches 4 corners over lift 21 of Slag Works, 2 studs high.
- "No room for a mech in view of lift N" in the log of `pack.py` is no fault. It only means that no dead mech stands in that view.
