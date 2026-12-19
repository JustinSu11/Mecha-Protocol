# Overwatch (`MilitaryRailgun`), the trial for the shared kit

Claude built this on 2026-12-19 for request D70 in the [handoff](../HANDOFF.md). It is a trial: the kit and the look can still change until Danny's agent has judged it.

![Overwatch from six sides, with its outline at 250 and 800 studs](railgun-military-trial.jpg)

**Brief:** 10 wide, 10 high, 48 deep. It mounts on its left side, and the muzzle is its front. Repeater style: short rails and a row of capacitors along the side. Military-Grade: clean steel, real weapon shapes, small lights.

| Piece | Count | Place, in studs from the middle | Channel |
| --- | --- | --- | --- |
| Spine, the inner frame | 1 | 23 behind to 5.5 in front, 4 wide | Secondary |
| Bearing with ribs and bolts | 1 | left side, 5 behind the middle, 3.6 radius | Hardware |
| Roof and belly plates with trim and rivets | 4 | 21 behind to 0.2 in front, with gaps of 0.4 | Primary, trim in Accent |
| Capacitors in a cage | 5 | right side, 3.8 apart | Hardware, cage in Accent |
| Rails with fins and a steel shoe | 2 | 1 to 24 in front, with an open gap of 2.2 | Secondary, shoe in Primary |
| Yokes that hold the rails | 6 | 8.2, 14.6 and 20 in front, outside of the gap | Accent |
| Recoil cylinders | 4 | 1.8 to 14.1 in front | Hardware, rod in Detail |
| Breech block with bolts | 1 | back end | Primary |
| Glow | 5 bands behind bars, 2 lamps | capacitors and roof | Glow |

- **Colors before painting:** in `models/kit/grades.py`.
- **What moves:** nothing inside the model. The whole gun turns on its bearing.
- **Numbers:** 18,578 triangles, 10,706 of them in `Detail`. Six meshes. The build removed 8,414 hidden triangles.

**Not done:**

- There are no reference images from before the build. Claude can't draw pictures here, so the first build from the script took their place, and this spec describes the finished model.
- The fifth pass of D69, damage and wear, is still missing, except for one notch in each roof plate.
- `lune run models` hasn't run on it, because Lune isn't installed on this computer. The build script counts the meshes and checks the block.
- Nobody has seen it in Studio or next to a part of Danny's agent.

To rebuild it: `blender --background --factory-startup --python models/kit/build.py -- MilitaryRailgun <folder outside the repo>`
