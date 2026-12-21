# Scattergun review at f85ba55

I compared the [twelve replacements](scatterguns-old-new.jpg), the individual exploded views in the [batch sheet](scatterguns.md) and the [approved blend](part-remakes.md). These are visual judgments from the sheets. Attachment and moving clearance still need Studio tests.

| Grade | Outline | Machine | Detail | Scale | Character | Original | One hand | What to keep or change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Junk | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Keep the high open bolt bin opposite the low, hooped muzzle. |
| Salvage | Yes | Yes | Yes | Yes | Yes | Yes | Yes | The split yoke makes the bell read even from behind. |
| Street | Yes | Yes | Yes | Yes | Yes | Yes | Yes | The brush breaks the rear outline without cluttering the white hood. |
| Riot | Yes | Yes | Yes | Yes | Yes | Yes | Yes | The projecting reel axle and silver arm explain the feed. |
| Military | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Keep the exposed wire over the slotted jacket and the quiet cheeks. |
| Siege | Yes | No | Yes | Yes | Yes | Yes | Yes | Give the exposed ball tray a visible gusset against the receiver. It looks unsupported at distance. |
| Warlord | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Keep the circular drum under the rectangular bore bank and the rope detail. |
| Colossus | Yes | Yes | Yes | Yes | Yes | Yes | Yes | The winch counterbalances the tooth row. Keep the bucket lip wide. |
| Cataclysm | No | No | Yes | Yes | Yes | Yes | Yes | Six cans read as individual fuel bottles. Join their bases with a segmented collar and expose a feed pawl under the barrel to identify an Auto drum. Keep the burst can. |
| Extinction | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Keep the dark gap between teeth and bores. The ribs carry the theme behind the mount. |
| God | Yes | Yes | Yes | Yes | Yes | Yes | Yes | The bronze coil and spaced fins give the bell a distinct profile beside Salvage. |
| Forbidden | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Keep the alternating metal gears and offset pinion. Check that the dark bores stay visible under night lighting. |

## Crowd Shield and Glacier Tread

I agree to replace Crowd Shield with RiotPlate. Keep the rear cross brace and the lit slot above the bolt. I approve Glacier Tread's silhouette and twin belts. Split the moving pieces before replacing the current track.

- Keep a stationary root. Mount the hull, skirts, arms, deck, two continuous belts and axle supports on it. The current Walk.spin rolls marked pieces. It cannot circulate a rigid belt around multiple axles.
- Use eight separate road wheel assemblies including the lit hubs. In ColossusTrack.py coordinates the four (forward, up) axle pairs on each side are (-17, -4.6), (-8.2, -5.9), (-1.6, -5.9), (5.6, -5). Place the drum and all teeth on one moving piece at (16.2, -4.5). Leave its arms fixed. Roblox local coordinates use (x, up, -forward).
- Center each moving BasePart on its axle and mark it Roller=true. The block's local X is the spin axis. PartBlock generates Roller1 and subsequent references. The old ColossusTrack mapping uses Tread and Roller in models/parts/spinners.luau. Check the diameter used by Walk.spin. It currently takes the largest dimension, which can be the drum's width. Test a straight roll and a pivot turn before replacement.
