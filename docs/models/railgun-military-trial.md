# Overwatch (`MilitaryRailgun`), the trial for the shared kit

Claude built this on 2026-12-19 for request D70 in the [handoff](../HANDOFF.md). This is round two, with the three changes from round one and the colors that Danny's agent sent. Danny's agent passed it and wants no further change. The [four lower railguns](railguns-lower.md) are built to match.

![Overwatch from six sides, with its outline at 250 and 800 studs](railgun-military-trial.jpg)

**Brief:** 10 wide, 10 high, 48 deep. It mounts on its left side, and the muzzle is its front. Repeater style: short rails and a row of capacitors along the side. Military-Grade: clean steel, real weapon shapes, small lights.

| Piece | Count | Place, in studs from the middle | Channel |
| --- | --- | --- | --- |
| Spine, the inner frame | 1 | 23 behind to 5.5 in front, 4 wide | Secondary |
| Bearing with ribs | 1 | left side, on the pivot, 3.6 radius. Its rim ends at the side of the block, and the hub with six clamps sits 0.8 deeper | Hardware, hub in Accent |
| Stepped clutch with teeth | 1 | right side, on the pivot, 2.61 radius. The whole railgun family gets it | Hardware, hub in Accent |
| Cheek plates | 2 | one on each side around the pivot | Primary |
| Roof and belly plates with trim and rivets | 4 | 21 behind to 0.2 in front, with gaps of 0.4 | Primary, trim in Accent |
| Capacitors in a cage | 5 | right side, 3.3 apart, behind the clutch | Hardware, cage in Accent |
| Rails with fins and a steel shoe | 2 | 1 to 24 in front. Between them nothing blocks the view from the side for 18 studs, 2.2 high | Secondary, shoe in Primary |
| Rail clamps | 4 | two on each rail, 14.9 and 20 in front. None reaches the other rail | Accent |
| Recoil cylinders | 4 | 5.2 to 14.4 in front | Hardware, rod in Detail |
| Breech block with bolts | 1 | back end | Primary |
| Wear | 7 chips, 2 repair plates | edges of the armor, left cheek, back end | the riveted plate in Secondary, the welded one in Hardware |
| Glow | 5 bands behind bars, 2 lamps | capacitors and roof | Glow |

- **Colors before painting:** in `models/kit/grades.py`.
- **What moves:** nothing inside the model. The whole gun turns on its bearing.
- **Numbers:** 24,694 triangles, 15,130 of them in `Detail`. Six meshes. The build removed 9,282 hidden triangles. Round two had 23,708. Since then only its hoses and their clamps got rounder, because hoses with 8 sides showed facets.

**Not done:**

- There are no reference images from before the build. Claude can't draw pictures here, so the first build from the script took their place, and this spec describes the finished model.
- `lune run models` passed on round two at Danny's agent. It hasn't run since the hoses changed.
- Nobody has seen it in Studio.

To rebuild it: `blender --background --factory-startup --python models/kit/build.py -- MilitaryRailgun <folder outside the repo>`
