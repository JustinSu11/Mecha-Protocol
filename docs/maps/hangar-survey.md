# Hangar survey, 2026-12-21

What stands where in the ring, and what a player meets on the way to a practice arena. Read from the shared place, version 111, and from a playtest of it. Nothing in the place was changed for this.

- [hangar-layout.json](hangar-layout.json): the whole ring, in world studs. `cf` is x, y, z and the 9 rotation numbers, `s` is the size, `col` means it blocks movement. `standing` lists what reaches the floor and is higher than 4 studs.
- [dock01.json](dock01.json): every part of Dock01, Bay01, Airlock01 and the bays on both sides (32 and 02), relative to `Dock01.MechSpot`.
- Pictures are in `tmp-dock/`.

## Practice entrances

All 8 are the same. Measured across the bay from the middle of its dock, looking outward, and outward from the middle of the map:

| What | Across | Outward |
|---|---|---|
| Mech spot | -60 to 60 | 3596 to 3716 |
| Dock posts | 86 to 92 | 3624 to 3730 |
| Barrels and scrap by the posts | up to 128 | 3614 to 3723 |
| Doorway | 138 to 338 | 3755 |
| Walkway, where the route marker leads | | 3490 |

- **Nothing solid stands in a doorway,** and none of the parts in the data reach into the 200 studs in front of one.
- **Seen from the walkway, the dock covers the door.** Someone who comes from the lower bay numbers looks through the dock's posts and the parked mech at the door and its sign (`practice01_from_walkway`, `practice08_from_walkway_mech`). The door starts 10 studs from the dock's scrap, so the two read as one place.
- It affects the docks in bays 3, 8, 11, 15, 20, 25, 28 and 31.
- **Dock01 stands right in front of the test track gate.** The gate is on the middle line of the dock, behind the mech, under a sign that says TEST TRACK (`testtrack_pilot`). To get in, a mech has to cross Dock01.
- The arena itself is behind the dock: the hallway goes out, turns back behind the dock for 400 studs, and turns again (`map_dock01-05`).

## Walked in a playtest

| Who | From | To | Time | Stopped by |
|---|---|---|---|---|
| Starter mech, 60 studs a second | Dock12 | inside practice arena 3 | 37 s | nothing |
| Pilot on foot, 16 studs a second | Dock01 | inside practice arena 8 | 189 s | nothing |

The mech left from Dock12 because the game put the player there. Both were steered along the route that the game's own marker uses, so a player who guesses the way takes longer.

## What makes no sense to a player

1. **The first thing a new player sees is the inside of the pilot rig.** They spawn in it, and its frame fills the screen (`dock_first_view_real`). The spawn plate in front of the rig isn't used.
2. **After plugging in, a barrel lamp hangs in the view,** right above the mech (`dock_plugged_in_view`).
3. **The practice sign faces the walkway only.** From the side, the crane beam and the dock's posts cross it.
4. **A light green patch in the floor** left of every practice door that was looked at (1, 3 and 8). It looks like a missing piece of floor (`practice01_mech`).
5. **Sky shows through** the top left corner of the practice doorway, and above the walls where the bays meet.
6. **Three minutes on foot** to the nearest practice arena, for a pilot from Dock01. The Travel menu is the only shortcut.
7. **Build mode shows nothing of the dock.** It opens on its own grid under a plain sky (`dock_build_mode`).

Not looked at: the entrances of practice arenas 2, 4, 5, 6 and 7 in the game. Their positions in the data are the same.
