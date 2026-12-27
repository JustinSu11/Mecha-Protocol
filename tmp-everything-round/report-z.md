# Dry Dock with the game's code (section R, looks 108 to 110)

Local copy only. Nothing saved in the shared place, nothing published. One approved upload at the end: the far view with the pillar closed.

**Result: Dry Dock works.** Six matches (five in the first window, one in the second), no red error in the first window's log. One flaw found, the gap in the pillar, and it is fixed in `dry-dock-3.rbxl`.

Free memory: 30.5 GB before opening, 19.7 GB in Edit, 14.8 to 17 GB in Play. My Studio peaked at 16.4 GB.

## 108. A whole match with 15 bots: passed

- The loading screen says DRY DOCK and shows its picture (e383), also on the iPhone.
- All 32 lifts are clear: nothing solid in 300 x 300 x 300 studs above each, no ground more than 6 studs above a pad. Measured, and 16 mechs came up well in each match.
- The ten places were rolled anew in each of the three matches where I compared them. Signs in the sky stand over them.
- Bots drive, meet and shoot; 14 of 15 were destroyed in the first match. The dome closes (e385), results, back into the hangar.
- Way of each bot: written down every second. Two stood for more than 20 seconds:
  - a flying bot, 76 s at (-1187, 590, -4536), as one of the last left, with its nearest enemy 7,500 studs away. It hung in the air and waited.
  - a bot on the ground, 29 s at (5343, 42, 4833), until it was destroyed, with an enemy 122 studs away. I didn't see whether it was caught or just fighting on the spot.
- `loads.luau`: 157 of 157 load. The new countdown isn't in that list, so I loaded it by itself: it loads, 0.3 s long.
- `strays.luau`: only our test helpers and the nine known old scripts in ServerStorage.

## 109. As a player: passed

| Mech | Way | Seen |
|---|---|---|
| Small (`yardsmall`) | lift by the arch, arch both ways, salt, town, 3,000 studs up the slope to the harbor (height 60 to 774) | no stop, 139 studs a second |
| Huge (`hugegun`, because `huge` has no weapon and can't start) | north lift, arch, salt | no stop, 20 studs a second (e386) |
| Giant (`yardgiant`, 304 x 330 x 80) | east lift, over a rock, arch, over the car stacks | slowed for about 10 s at the rock and about 25 s on the stacks, came off both by itself |
| Flyer (`fourRotor`) | into the dome, over the cliffs, along the ground and up again | the dome stops it at 7,139 studs from the middle, highest point 1,798; not caught anywhere (e394, e395) |

- **There is no hall to drive into.** The sheds are smaller than a mech, as the design says, and mechs walk over them. So I skipped "through the biggest hall".
- All kinds of places stand on the ground: e388 power plant, e389 antennas, e390 trains, e391 quarry, e392 refinery, e393 building site; town, harbor, tank farm, containers and car stacks too.
- Small remark, look only: at the container yard a dark red triangle of ground and a hard straight edge beside the road (e402).

## 110. Weak devices: one flaw, fixed

- **Before:** at level 1 from lift 24 the head of the pillar hung by a thin strip with sky under it (e398, close up e399).
- **After:** with the new far view the pillar is one piece (e400, close up e401). In the right leg of the arch two tiny slits of sky stay, only a few pixels wide.
- iPhone 14 on its side, level 1, one minute of driving with the thumbstick: 58 frames a second, slowest 1% 41 ms (e396, e397).
- In the fight on the PC, 30 s each: level 10: 59 frames a second, slowest 1% 34 ms. Level 1: 60, slowest 1% 32 ms. The Mechyard comes in the next report.
- Small remark: on the iPhone the shop button in the hangar reads "SHOP…", because a three-digit count of crates doesn't fit. My test account has 306.

## Skipped

- The biggest hall (there is none to enter) and a second look at the 29-second bot.
