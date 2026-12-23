# Package 1 in Roblox: EMP and Blink of Junk, Salvage, Street and Riot

Tested on 2026-12-22 in a local copy: `dev` at 80118e90, the real map, daylight, on a PC. All 16 models built with 6 meshes each, no KEPT, no FAILED. None of the 16 names had an older model to move. The build code of the package ran without the plugin and with its uploads blocked, because another job's upload plugin listens to the same switch.

| Part | Result |
|---|---|
| JunkEmp | **Ok.** The arc sits between the clamps on the front and on top, and nothing floats off while the mech walks and turns. Pressing the key jammed the two mechs within 200 studs for 3 seconds and none of the six further away. Small: on the plain far model the black clamp handle has a gap to its clamp, only visible when zoomed in. |
| JunkBlink | **Works, with one thing to fix.** From 250 studs the copper rings on top and the red lever knob float in the air: the insulators and the lever that hold them are in the `Detail` mesh, which the game hides at that distance. The white fuses and the wrench inside go too. Up close, the effect is in the right place in all three positions, and nothing floats off while walking. The blink stopped 68 studs ahead, short of a mech in the way. |
| SalvageEmp | **Ok.** Shape, letters and effect are in the right place on the front and on top. Fine while walking and turning. Far away the black clamps on the dish disappear, which hardly changes the outline. |
| SalvageBlink | **Two things to fix.** Its green light is far too strong: it paints the mech around it green, with a round edge on the front. From far away the black clamp blocks under the top bars and the two lamp strips at the sides float, because the pieces that hold them are in `Detail`. Fine while walking and turning. |
| StreetEmp | **Ok.** The closest to the approved picture. Fine while walking. |
| StreetBlink | **Ok up close.** The plain model has no rings in the tunnel, only an orange burst, so that jumps when it takes over. Not seen walking yet: its mech tipped over. |
| RiotEmp | **Ok,** but the arcs between the four knobs are only faint dots. Not seen walking yet: its mech tipped over. |
| RiotBlink | **One thing to fix.** The floating shards are dark with white edges up close and turn into solid white blobs on the far model. The gauge also loses its face. Not seen walking yet: its mech tipped over. |

## Worse than the approved picture

- **JunkBlink glows much less.** In `look.jpg` the inside is filled with warm light and the ghost outline beside it is a solid line. In Roblox the fuse wire and a few sparks glow, and the outline is a thin row of dots.
- **JunkEmp's arc is a row of dots,** not a jagged line of lightning. The ghost outline of JunkBlink is dotted the same way, so it may have one cause (not looked into).
- **JunkEmp's color:** the shape matches. The red and blue cases are darker, and the light of the arc is bluer and doesn't warm the coil.

- **SalvageEmp:** the blue arcs over the dish are thin rows of dots. In `look.jpg` they are clear, solid arcs.
- **RiotEmp:** the coil at the bottom is black and silver. In `look.jpg` it glows like warm copper.
- **All eight** look cooler and darker than in `look.jpg`, which has a warm light from below that the arena doesn't have.

Only the closest eight of these effects play at once. With 24 of these parts standing together, some showed their plain model and no effect from 195 studs. That is the limit in `Showpieces.luau` and not a fault of the parts.

## Pictures, in `studio/`

- `<ID>.jpg`: the Full model of each part alone, without its effect
- `six-on-mech-a.jpg`, `six-on-mech-b.jpg`: the other six on top and on the front, each twice, 3 seconds apart, from 40 studs
- `six-far.jpg`, `six-far-close.jpg`: 195 studs on the left, 480 on the right, zoomed in
- `six-walking.jpg`: walking. The last three mechs lie on their side

- `junk-compare.jpg`: the approved look on the left, Roblox on the right
- `junk-on-mech.jpg`: each position twice, 2 to 3 seconds apart, from 40 and 200 studs, then from 380 and 900 studs, zoomed in
- `junk-walking.jpg`: walking and turning
- `junk-far.jpg`: the far models, zoomed in
- `JunkBlink-250-studs.jpg`: just before and after the small pieces disappear

## Not checked yet

- StreetBlink, RiotEmp and RiotBlink while walking.
- The abilities of the other six. They run on the same code as the Junk ones.
- JunkEmp on the front while walking: the camera was behind a block. Standing still it was fine, and its fine mesh never left its place.
- A blink with a free path, over the full 150 studs.
- Phones, and speed.
