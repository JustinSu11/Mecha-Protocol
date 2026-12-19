# The four lower railguns

Claude rebuilt these on 2026-12-19, because Danny's agent asked for it in D70 of the [handoff](../HANDOFF.md): its own four looked smoother than [Overwatch](railgun-military-trial.md). They replace those four. Nobody has seen them in Studio.

**All four:** 10 wide, 10 high, 48 deep, with the pivot in the middle and the muzzle at the front. The bearing with its six clamps is on the left and the clutch on the right, both on the pivot. Both cheeks, the rails, the clamps and the breech plug come from `models/kit/railgun.py`. Between the rails nothing blocks the view from the side, and the gap is at least 2.2 studs high, also between the clamps. Nothing moves inside the model.

| | Rebar Rifle, `JunkRailgun` | Girder Gun, `SalvageRailgun` | Lamp Post, `StreetRailgun` | Curfew, `RiotRailgun` |
| --- | --- | --- | --- | --- |
| Style | Plain | Heavy rail | Repeater | Long rail |
| What tells it apart | You can look through it behind the pivot. The rails run its whole length, with a truss between them | A thick pack at the back with three straps, and rails twice as thick as Curfew's | A row of four lanterns, and a post above the roof | Thin rails, and a scope above a low body |
| Rails | Two gutters with two bars of rebar each. The bars stick out at different lengths | Two I-beams with ribs, bolted joint plates and a split shoe | Short, with cooling fins and a flared shoe | Long, with a thin spar on posts behind each |
| Clamps on each rail | 2 | 2 | 2 | 3 |
| Body | Engine block with six cylinder heads, two return pipes, plates that don't match | Eight capacitor cans between the straps, bus bars over the roof | Stepped roof, slanted stripes in raised metal, cables on the left | Two shield plates on each side, two exhausts |
| Light | None | None | None. The lenses are bare metal | A slit of 3 studs behind bars on each side, blue |
| Triangles | 26,640, of them 13,306 in `Detail` | 24,058, of them 14,710 | 25,182, of them 16,218 | 20,066, of them 11,078 |
| Meshes | 5 | 5 | 5 | 6 |

Junk, Salvage and Street have no light, because the [grade table](../DESIGN.md#part-grades) gives them none. The blue of Curfew's slit is Claude's choice.

![Rebar Rifle from six sides](railgun-junk.jpg)

![Girder Gun from six sides](railgun-salvage.jpg)

![Lamp Post from six sides](railgun-street.jpg)

![Curfew from six sides](railgun-riot.jpg)

**The line-up:** [five railguns in the same gray](railguns-lineup.jpg), in a mixed order. The [key](railguns-lineup-key.md) is in its own file. All five come from Claude, so it shows whether they fit each other. To compare them with parts of Danny's agent, add those as `.glb` files:

`blender --background --factory-startup --python models/kit/lineup.py -- <seed> <folder outside the repo> JunkRailgun MilitaryRailgun <path to a .glb>`

**Not done:**

- No reference images from before the build, for the same reason as with Overwatch. The table above describes the finished models.
- `lune run models` hasn't run on them, because Lune isn't installed on Claude's side. The build script counted the meshes and checked the block.

To rebuild one: `blender --background --factory-startup --python models/kit/build.py -- JunkRailgun <folder outside the repo>`
