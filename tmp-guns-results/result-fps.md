# Speed check of the punching arms

Local copy, 32 walking mechs, view 1920 x 1080, December 22, 2026, 9:12 to 9:26 PM. Free memory before the start: 36 of 63.1 GB, about 27 to 29 GB while it ran.

**The PC was not free.** League of Legends ran in front of the Studio window during all three runs, and an empty Studio start page was open. So compare the ways within a run, and don't trust the exact numbers. The same way differed by up to 6 FPS between two rounds.

**Result:** with the old code the arms were 15.1 and 5.4 FPS slower than the machine guns. With commit 11a7a1fd they are 4.7 and 0.6 FPS slower, 2.7 on average. The limit is 3, so that is a close pass.

## Run 1, old code (796c2ef8), 20 seconds each

```
ARMSFPS 1 none: 40.4 FPS, slowest 1% 17 FPS, 683 draw calls, 1461170 triangles
ARMSFPS 2 guns: 41 FPS, slowest 1% 17 FPS, 1033 draw calls, 1732555 triangles
ARMSFPS 3 arms: 25.9 FPS, slowest 1% 13 FPS, 1371 draw calls, 2249326 triangles
ARMSFPS 4 none: 43.6 FPS, slowest 1% 25 FPS, 933 draw calls, 1618725 triangles
ARMSFPS 5 guns: 36.9 FPS, slowest 1% 19 FPS, 1012 draw calls, 1713487 triangles
ARMSFPS 6 arms: 31.5 FPS, slowest 1% 12 FPS, 1346 draw calls, 2152508 triangles
```

Physics on the server: 60 in every round, 57 in round 6. 32 mechs each time.

## Run 2, old code with timers, 20 seconds each

```
ARMSFPS 1 guns: 37.6 FPS, slowest 1% 18 FPS, 1164 draw calls, 2073696 triangles
ARMSFPS 2 arms: 27.1 FPS, slowest 1% 13 FPS, 1628 draw calls, 2178169 triangles
ARMSFPS 3 armsNoEffects: 36.6 FPS, slowest 1% 18 FPS, 1318 draw calls, 1906653 triangles
ARMSFPS 4 armsNoPunch: 38.4 FPS, slowest 1% 22 FPS, 2078 draw calls, 2697564 triangles
ARMSFPS 5 guns: 33.3 FPS, slowest 1% 21 FPS, 912 draw calls, 1685207 triangles
ARMSFPS 6 arms: 33.1 FPS, slowest 1% 17 FPS, 1756 draw calls, 2561957 triangles
```

| Round | Arms.move | Walk | ShowpiecePlayer | ArmSkin.joints |
|---|---|---|---|---|
| 1 guns | - | 3.4 ms | 0.15 ms | - |
| 2 arms | 3.3 ms | 8.5 ms | 0.25 ms | 0.04 ms |
| 3 arms, effects off | 1.6 ms | 3.7 ms | off | 0.02 ms |
| 4 arms that never punch | 0.03 ms | 3.2 ms | 0.12 ms | - |
| 5 guns | - | 5.4 ms | 0.24 ms | - |
| 6 arms | 2.1 ms | 4.8 ms | 0.14 ms | 0.03 ms |

Milliseconds per frame. The time of `ArmSkin.joints` is part of `Arms.move`.

## Run 3, new code (11a7a1fd) with timers, 15 seconds each

```
ARMSFPS 1 guns: 40.9 FPS, slowest 1% 25 FPS, 1279 draw calls, 2096795 triangles
ARMSFPS 2 arms: 36.2 FPS, slowest 1% 20 FPS, 2016 draw calls, 2669736 triangles
ARMSFPS 3 guns: 35.9 FPS, slowest 1% 21 FPS, 1236 draw calls, 1873256 triangles
ARMSFPS 4 arms: 35.3 FPS, slowest 1% 23 FPS, 1810 draw calls, 2554076 triangles
ARMSFPS 5 still: 46.4 FPS, slowest 1% 22 FPS, 1406 draw calls, 2011899 triangles
```

| Round | Arms.move | Arms.settle | Walk |
|---|---|---|---|
| 1 guns | - | 0.00 ms | 2.7 ms |
| 2 arms | 0.26 ms | 0.49 ms | 3.7 ms |
| 3 guns | - | 0.00 ms | 4.7 ms |
| 4 arms | 0.27 ms | 0.53 ms | 3.9 ms |
| 5 still (never punch) | 0.02 ms | 0.00 ms | 1.1 ms |

Physics on the server: 60 in every round of runs 2 and 3.

## The picture

`fps/arms.jpg` was taken right after run 1 ended, not during a measured round. It shows about 20 of the 32 mechs, some with an arm stretched out. The server counted 32.

## The new rod (Riot arm, 11a7a1fd)

- It keeps its length of 37 studs in every recorded frame and comes out of the forearm at full stretch: `fps/RiotFist-rod-out.jpg`.
- **Flaw:** while the fist is less than 10 studs out, the rod sticks out behind the elbow by up to 8 studs, because it is longer than the forearm (27 studs). That lasts about 2 frames per punch: `fps/RiotFist-rod-behind-elbow.jpg`.
- No red errors. Not looked at: Military with the new code.
