# Facts from crate-film.rbxl, 2026-12-23

Map: alpha-test21.rbxl (2026-12-23 10:46 PC time). Scripts: feat/crate-promises at 17e5ce1e. Read in Edit mode, rounded to whole studs.

- SoloYard pivot: 0, 0, 0, no rotation. Attributes: Airlocks 32, ArenaApothem 3200, ClearMargin 70, GridWidth 4, LiftDepth 192, MechEnvelope 120, Mode Solo, Revision 6, SlotSize 800.
- SoloYard children: HangarRing, Foundations (empty), Arena, Perimeter, Distant foundry, Elevator (Bay Bay01, DoorTravel 8.21), SpawnPoints, YardOrigin.
- Arena children: Cover, ModuleSlots, Landmarks, Dressing, Shafts, Layout (Sky = Clear).

## Terrain height under each crane's slab

| Crane | Slab centre | 80 studs +x / -x / +z / -z |
|---|---|---|
| Crane1 | 382 | 328 / 382 / 365 / 375 |
| Crane2 | 108 | 113 / 104 / 120 / 83 |
| Crane3 | 92 | 84 / 92 / 92 / 91 |
| Crane4 | 192 | 182 / 139 / 206 / 160 |

## Skies (ServerStorage.ScrapyardKit.Skies)

Active: Clear. Each folder holds YardSky, YardAir and YardGrade. Colors are 0 to 1.

| Preset | ClockTime | Brightness | Ambient | OutdoorAmbient | CloudCover | CloudDensity | CloudColor | Wind |
|---|---|---|---|---|---|---|---|---|
| Clear | 15.4 | 3 | .290 .282 .282 | .431 .416 .400 | 0 | 0 | .647 .722 .859 | 4, 0, 1 |
| Cloudy | 14.5 | 2.2 | .298 .298 .306 | .455 .455 .455 | .64 | .58 | .882 .898 .914 | 21, 0, 5 |
| ToxicPall | 14.8 | 1.6 | .259 .282 .235 | .392 .431 .353 | .99 | .89 | .396 .439 .380 | 13, 0, 3 |
| RustSunset | 17.6 | 3 | .376 .302 .271 | .588 .459 .384 | .32 | .61 | .800 .529 .388 | 12, 0, 3 |
| FloodlitNight | 22.5 | 3 | .588 .620 .745 | .784 .831 .941 | .19 | .38 | .357 .412 .608 | 7, 0, 2 |

Lighting also holds Lamp glow (Bloom) and Sun shafts (SunRays). ExposureCompensation is 0.18.

## Dock01 (SoloYard.HangarRing.Docks.Dock01)

- MechOrigin: 0, 0, 3656, no rotation, so it faces -Z. Turntable is 159 wide and Deck 147 wide, both at the same centre.
- Direct children: Turntable, Deck, Index ring, Coupling, MechSpot, MechOrigin, Rig, PilotSpawn, PilotRig, BuilderControls, ServiceAccess, Dressing, Clutter, Standing zone, Tick (x12), Boundary (x8), Guide (x2), Pad edge (x2).
- Nothing inside Dock01 shows 01. The signs and the crane belong to Concourse.Bay01 (last section).
- The bridge crane is one MeshPart named ServiceCrane. No separate trolley or hook part turned up near the dock.

## Crate cases and parts (extents)

- CrateCases, each with Body and Lid: Rustbox 13, 10, 9. Lockbox 13, 9, 10. Warden 12, 11, 10. Doomsday 14, 11, 9. Kingpin 12, 11, 10. Contraband 15, 9, 8.
- Lid attributes OpenAxis 1, 0, 0 and OpenAngle: Rustbox 72, Lockbox 72, Warden 66, Doomsday 70, Kingpin 68, Contraband 66.
- PartModels, all present: ForbiddenRailgun and ForbiddenRailgunFull 10, 23, 48. ColossusFlakFull 12, 13, 29. WarlordCannonFull 12, 12, 35. StreetCannon 12, 11, 36. MilitaryCannon 10, 11, 36.

## Cranes (SoloYard.Arena.Landmarks)

Mast = Beam and Slab parts. Wreck = Armor, Drum, SheetA. Trolley = the Chunk of size 30, 14, 36. Hook cable = the Rod of length 118.

### Crane1
- Counterweight or cab Chunk: `CFrame.new(2106, 786, -489, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 50, 56, 50
- Counterweight or cab Chunk: `CFrame.new(2181, 826, -366, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 44, 34, 40
- Hook cable Rod: `CFrame.new(2432, 737, -162, 0.000, 1.000, 0.000, -1.000, 0.000, 0.000, 0.000, 0.000, 1.000)` size 118, 4, 4
- Jib Beam: `CFrame.new(2235, 814, -337, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2257, 814, -360, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2316, 814, -256, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2339, 814, -279, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2397, 814, -175, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2420, 814, -197, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2479, 814, -93, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(2501, 814, -116, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib stay Rod: `CFrame.new(2152, 869, -443, -0.592, -0.387, 0.707, -0.547, 0.837, -0.000, -0.592, -0.387, -0.707)` size 179, 3, 3
- Jib stay Rod: `CFrame.new(2367, 869, -227, 0.692, 0.147, -0.707, -0.208, 0.978, -0.000, 0.692, 0.147, 0.707)` size 470, 3, 3
- Rear jib Beam: `CFrame.new(2137, 814, -435, -0.707, 0.000, 0.707, 0.000, 1.000, 0.000, -0.707, 0.000, -0.707)` size 160, 24, 12
- Rear jib Beam: `CFrame.new(2159, 814, -458, -0.707, 0.000, 0.707, 0.000, 1.000, 0.000, -0.707, 0.000, -0.707)` size 160, 24, 12
- Slab: `CFrame.new(2205, 372, -390, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 120, 26, 120
- Trolley Chunk: `CFrame.new(2432, 802, -162, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 30, 14, 36
- Wreck Armor: `CFrame.new(2432, 648, -162, -0.177, -0.970, 0.165, 0.984, -0.174, 0.036, -0.006, 0.169, 0.986)` size 130, 22, 90
- Wreck Drum: `CFrame.new(2440, 641, -125, 0.970, -0.177, 0.165, 0.174, 0.984, 0.036, -0.169, -0.006, 0.986)` size 72, 60, 60
- Wreck SheetA: `CFrame.new(2424, 662, -196, 0.904, -0.360, 0.230, 0.426, 0.790, -0.440, -0.024, 0.496, 0.868)` size 90, 8, 60

### Crane2
- Counterweight or cab Chunk: `CFrame.new(-2277, 518, 1180, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 50, 56, 50
- Counterweight or cab Chunk: `CFrame.new(-2281, 558, 1036, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 44, 34, 40
- Hook cable Rod: `CFrame.new(-2397, 469, 733, 0.000, 1.000, 0.000, -1.000, 0.000, 0.000, 0.000, 0.000, 1.000)` size 118, 4, 4
- Jib Beam: `CFrame.new(-2313, 546, 984, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2343, 546, 873, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2344, 546, 992, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2373, 546, 762, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2374, 546, 881, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2403, 546, 650, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2404, 546, 770, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib Beam: `CFrame.new(-2434, 546, 659, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 117, 24, 12
- Jib stay Rod: `CFrame.new(-2294, 601, 1117, 0.217, 0.142, -0.966, -0.547, 0.837, -0.000, 0.809, 0.528, 0.259)` size 179, 3, 3
- Jib stay Rod: `CFrame.new(-2373, 601, 822, -0.253, -0.054, 0.966, -0.208, 0.978, -0.000, -0.945, -0.201, -0.259)` size 470, 3, 3
- Rear jib Beam: `CFrame.new(-2277, 546, 1117, 0.259, 0.000, -0.966, 0.000, 1.000, 0.000, 0.966, 0.000, 0.259)` size 160, 24, 12
- Rear jib Beam: `CFrame.new(-2308, 546, 1126, 0.259, 0.000, -0.966, 0.000, 1.000, 0.000, 0.966, 0.000, 0.259)` size 160, 24, 12
- Slab: `CFrame.new(-2314, 104, 1044, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 120, 26, 120
- Trolley Chunk: `CFrame.new(-2397, 534, 733, -0.259, 0.000, 0.966, 0.000, 1.000, 0.000, -0.966, 0.000, -0.259)` size 30, 14, 36
- Wreck Armor: `CFrame.new(-2397, 380, 733, -0.254, 0.389, 0.885, 0.961, 0.206, 0.185, -0.110, 0.898, -0.426)` size 130, 22, 90
- Wreck Drum: `CFrame.new(-2361, 379, 718, -0.389, -0.254, 0.885, -0.206, 0.961, 0.185, -0.898, -0.110, -0.426)` size 72, 60, 60
- Wreck SheetA: `CFrame.new(-2431, 389, 746, -0.312, 0.308, 0.899, 0.079, 0.951, -0.298, -0.947, -0.022, -0.322)` size 90, 8, 60

### Crane3
- Counterweight or cab Chunk: `CFrame.new(793, 505, 1052, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 50, 56, 50
- Counterweight or cab Chunk: `CFrame.new(834, 545, 1191, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 44, 34, 40
- Hook cable Rod: `CFrame.new(1024, 456, 1453, 0.000, 1.000, 0.000, -1.000, 0.000, 0.000, 0.000, 0.000, 1.000)` size 118, 4, 4
- Jib Beam: `CFrame.new(1021, 533, 1416, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(1051, 533, 1531, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(1079, 533, 1515, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(878, 533, 1232, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(906, 533, 1216, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(936, 533, 1332, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(964, 533, 1316, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib Beam: `CFrame.new(993, 533, 1432, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 117, 24, 12
- Jib stay Rod: `CFrame.new(825, 588, 1109, -0.419, -0.273, 0.866, -0.547, 0.837, -0.000, -0.725, -0.474, -0.500)` size 179, 3, 3
- Jib stay Rod: `CFrame.new(978, 588, 1373, 0.489, 0.104, -0.866, -0.208, 0.978, -0.000, 0.847, 0.180, 0.500)` size 470, 3, 3
- Rear jib Beam: `CFrame.new(809, 533, 1112, -0.500, 0.000, 0.866, 0.000, 1.000, 0.000, -0.866, 0.000, -0.500)` size 160, 24, 12
- Rear jib Beam: `CFrame.new(837, 533, 1096, -0.500, 0.000, 0.866, 0.000, 1.000, 0.000, -0.866, 0.000, -0.500)` size 160, 24, 12
- Slab: `CFrame.new(863, 91, 1174, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 120, 26, 120
- Trolley Chunk: `CFrame.new(1024, 521, 1453, 0.500, 0.000, -0.866, 0.000, 1.000, 0.000, 0.866, 0.000, 0.500)` size 30, 14, 36
- Wreck Armor: `CFrame.new(1024, 367, 1453, -0.114, -0.745, -0.657, 0.993, -0.086, -0.075, -0.000, -0.662, 0.750)` size 130, 22, 90
- Wreck Drum: `CFrame.new(1000, 357, 1481, 0.745, -0.114, -0.657, 0.086, 0.993, -0.075, 0.662, -0.000, 0.750)` size 72, 60, 60
- Wreck SheetA: `CFrame.new(1044, 386, 1427, 0.589, -0.617, -0.522, 0.329, 0.773, -0.542, 0.738, 0.148, 0.658)` size 90, 8, 60

### Crane4
- Counterweight or cab Chunk: `CFrame.new(-1070, 633, -2088, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 44, 34, 40
- Counterweight or cab Chunk: `CFrame.new(-1145, 593, -2211, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 50, 56, 50
- Hook cable Rod: `CFrame.new(-818, 544, -1884, 0.000, 1.000, 0.000, -1.000, 0.000, 0.000, 0.000, 0.000, 1.000)` size 118, 4, 4
- Jib Beam: `CFrame.new(-1016, 621, -2059, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-749, 621, -1838, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-772, 621, -1816, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-830, 621, -1919, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-853, 621, -1897, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-912, 621, -2001, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-934, 621, -1978, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib Beam: `CFrame.new(-993, 621, -2082, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 117, 24, 12
- Jib stay Rod: `CFrame.new(-1099, 676, -2165, -0.592, -0.387, 0.707, -0.547, 0.837, -0.000, -0.592, -0.387, -0.707)` size 179, 3, 3
- Jib stay Rod: `CFrame.new(-883, 676, -1950, 0.692, 0.147, -0.707, -0.208, 0.978, -0.000, 0.692, 0.147, 0.707)` size 470, 3, 3
- Rear jib Beam: `CFrame.new(-1091, 621, -2180, -0.707, 0.000, 0.707, 0.000, 1.000, 0.000, -0.707, 0.000, -0.707)` size 160, 24, 12
- Rear jib Beam: `CFrame.new(-1114, 621, -2157, -0.707, 0.000, 0.707, 0.000, 1.000, 0.000, -0.707, 0.000, -0.707)` size 160, 24, 12
- Slab: `CFrame.new(-1046, 179, -2112, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 120, 26, 120
- Trolley Chunk: `CFrame.new(-818, 609, -1884, 0.707, 0.000, -0.707, 0.000, 1.000, 0.000, 0.707, 0.000, 0.707)` size 30, 14, 36
- Wreck Armor: `CFrame.new(-818, 455, -1884, -0.025, -0.850, -0.526, 0.989, -0.099, 0.113, -0.148, -0.517, 0.843)` size 130, 22, 90
- Wreck Drum: `CFrame.new(-838, 451, -1851, 0.850, -0.025, -0.526, 0.099, 0.989, 0.113, 0.517, -0.148, 0.843)` size 72, 60, 60
- Wreck SheetA: `CFrame.new(-801, 467, -1915, 0.731, -0.513, -0.450, 0.367, 0.852, -0.374, 0.575, 0.109, 0.811)` size 90, 8, 60

## Bridge crane and number signs near Dock01

- Workspace.SoloYard.HangarRing.Concourse.Bay01.Canopy.Gantry rib: `CFrame.new(186, 209, 3554, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000, 1.000, 0.000, 0.000)` size 418, 19, 22
- Workspace.SoloYard.HangarRing.Concourse.Bay01.Canopy.ServiceCrane: `CFrame.new(0, 176, 3546, 1.000, 0.000, 0.000, 0.000, 0.000, -1.000, 0.000, 1.000, 0.000)` size 705, 14, 35
- Workspace.SoloYard.HangarRing.Concourse.Bay01.Canopy.Gantry rib: `CFrame.new(0, 209, 3564, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000, 1.000, 0.000, 0.000)` size 398, 19, 22
- Workspace.SoloYard.HangarRing.Concourse.Bay01.Canopy.Gantry rib: `CFrame.new(-186, 209, 3554, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000, 1.000, 0.000, 0.000)` size 418, 19, 22
- text "BAY   01" on Workspace.SoloYard.HangarRing.Concourse.Bay01.Bay no: `CFrame.new(-93, 13, 3565, 1.000, 0.000, 0.000, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000)` size 18, 5, 2
- text "01" on Workspace.SoloYard.HangarRing.Concourse.Bay01.CellID: `CFrame.new(0, 152, 3763, 1.000, 0.000, -0.000, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000)` size 79, 69, 2
- text "DOCK   01" on Workspace.SoloYard.HangarRing.Concourse.Bay01.Canopy.DockMarker: `CFrame.new(0, 178, 3539, 1.000, 0.000, 0.000, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000)` size 117, 31, 2
- text "RECLAIM   /   01" on Workspace.SoloYard.HangarRing.Concourse.Bay01.Reserve.Reclamation.Bin: `CFrame.new(-251, 80, 3677, 1.000, 0.000, 0.000, 0.000, 1.000, 0.000, 0.000, 0.000, 1.000)` size 127, 36, 88
