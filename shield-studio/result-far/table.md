# Which kinds show, in Edit without Play

| Graphics level | 220 studs | 300 studs | 450 studs |
|---|---|---|---|
| 1 | all ten | all ten | all ten |
| 3 | all ten | all ten | all ten |

- The name signs don't appear in the stills. Top row, left to right: 1 to 5. Bottom row: 6 to 10.
- `EditQualityLevel` was set, and it works: the arena has less detail at level 1 than at 21 (`arena-level1-300`, `arena-level21-300`). In both, kinds 1 to 9 stand in one row 300 studs ahead, and all show.
- At level 1, kinds 1 to 9 also show at 300 studs while they move every frame (`arena-level1-300-moving`).
- `arena-level1-moving-steps`: kinds 1 to 9 at 180, 220, 240, 260, 280, 300, 320, 400 and 600 studs. Kinds 1 to 8 show. Kind 9 at 600 doesn't, maybe because the ground hides it. Not checked.
- So Edit doesn't repeat what the speed test showed in Play at level 1: a mesh ball and a ball part at 80 and 180 studs showed, at 300 they didn't (`result-speed/check-level1-balls-80-180-300-600.jpg`). The cause is still open.
- Not done, as asked: levels 2 and 5, 900 studs, and step 4.
