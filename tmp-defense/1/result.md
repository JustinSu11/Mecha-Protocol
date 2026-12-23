# Package 1 in Roblox: EMP and Blink of Junk, Salvage, Street and Riot

Tested on 2026-12-22 in a local copy: `dev` at 80118e90, the real map, daylight, on a PC. All 16 models built with 6 meshes each, no KEPT, no FAILED. None of the 16 names had an older model to move. The build code of the package ran without the plugin and with its uploads blocked, because another job's upload plugin listens to the same switch.

| Part | Result |
|---|---|
| JunkEmp | **Ok.** The arc sits between the clamps on the front and on top, and nothing floats off while the mech walks and turns. Pressing the key jammed the two mechs within 200 studs for 3 seconds and none of the six further away. Small: on the plain far model the black clamp handle has a gap to its clamp, only visible when zoomed in. |
| JunkBlink | **Works, with one thing to fix.** From 250 studs the copper rings on top and the red lever knob float in the air: the insulators and the lever that hold them are in the `Detail` mesh, which the game hides at that distance. The white fuses and the wrench inside go too. Up close, the effect is in the right place in all three positions, and nothing floats off while walking. The blink stopped 68 studs ahead, short of a mech in the way. |
| SalvageEmp, SalvageBlink, StreetEmp, StreetBlink, RiotEmp, RiotBlink | Built. Not judged yet. |

## Worse than the approved picture

- **JunkBlink glows much less.** In `look.jpg` the inside is filled with warm light and the ghost outline beside it is a solid line. In Roblox the fuse wire and a few sparks glow, and the outline is a thin row of dots.
- **JunkEmp's arc is a row of dots,** not a jagged line of lightning. The ghost outline of JunkBlink is dotted the same way, so it may have one cause (not looked into).
- **JunkEmp's color:** the shape matches. The red and blue cases are darker, and the light of the arc is bluer and doesn't warm the coil.

## Pictures, in `studio/`

- `JunkEmp.jpg`, `JunkBlink.jpg`: the Full model alone, without its effect
- `junk-compare.jpg`: the approved look on the left, Roblox on the right
- `junk-on-mech.jpg`: each position twice, 2 to 3 seconds apart, from 40 and 200 studs, then from 380 and 900 studs, zoomed in
- `junk-walking.jpg`: walking and turning
- `junk-far.jpg`: the far models, zoomed in
- `JunkBlink-250-studs.jpg`: just before and after the small pieces disappear

## Not checked for the Junk parts

- JunkEmp on the front while walking: the camera was behind a block. Standing still it was fine, and its fine mesh never left its place.
- A blink with a free path, over the full 150 studs.
- Phones, and speed.
