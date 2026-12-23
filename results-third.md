# Third look, 22 December, 10:09 to 10:22 PM

Local file place only, own test arena (MechTest), code of `fa6502fe`. Not a real match.

## Wrong or open

1. **MilitaryDrone: the blades still touch the ring.** Measured: tips reach 4.809 studs, the flat sides of the ring come in to 4.803. That is 0.006 too much, the same as before the fix.
2. **SiegeDrone: the ring has surface faults.** Seen: dark notches cut into the inner silver edges (top and bottom), and one flat pale sliver lies on top of the rim. A pointed splinter sticks out beside the red hourglass on the side plate. Notches and splinter are already in the picture of round 1 (`studio/low/SiegeDrone.jpg`), so they are not new. `studio/fix3-SiegeDrone.jpg`, third picture.
3. **MilitaryDrone: the grips under the number plate still have pointed teeth.** Seen from above they stick out as a zigzag. From the side they look like a flat pad with four bolts. The four grey spikes above the number plate are gone (seen).
4. **ForbiddenSeeker: the light beside the slit is pale yellow-green, not white** (170, 234, 112), and a small green spot with hard edges sits in the middle of the black slit.
5. **ForbiddenRepairBeam hangs upside down on the left mount of the test mech**, so the phoenix's head points down. Not checked in the builder.
6. **The two plugins can't rebuild their meshes in Play**: 8 of 9 models failed there, see the console below.

## ForbiddenSeeker, ForbiddenRepairBeam

| | Seeker | Repair beam |
|---|---|---|
| Glow, measured by day | iris about (53, 178, 48), brightest 200 pixels (194, 231, 160), 0.05% of pixels above 240 in all channels | egg median (211, 87, 104), brightest 1% (239, 220, 195), at most 0.16% above 240 |
| Movement in 6 s, 361 frames | pupil turns 19.4 degrees from the first frame, feathers move 0.89 studs | shell moves 0.72 studs, train turns 4.1 degrees |
| Firing, server | 8 hits took a Junk mech from 100% to 97.97% | brought it from 97.97% back to 100% in about 1 s |
| 300 studs, seen | green eye can be made out | rose egg can be made out |

The seeker's shot is yellow and the repair beam mint green, so neither has its part's color. That is for the art director.

## The five repaired parts

| Part | Seen | Measured |
|---|---|---|
| JunkDrone | wire is outside the blades' path | tips 4.890, nearest still surface at that height 5.107. Nearest still point anywhere 0.219 away. Fires |
| SiegeDrone | faults of point 2 | tips 4.567, ring 4.780. Nearest still point anywhere 0.125 away. The old ledge is out of the way. Fires |
| MilitaryDrone | points 1 and 3 | tips 4.809, ring 4.803. Fires |
| MilitaryMissile | the four buckles on the box and the two on the bands sit on their surface, from the front and the side | fires: one missile, 1.5 s after the weapon was picked |
| MilitarySeeker | two buckles sit flat on the side plate, end cap sits on the body | fires, about every 0.11 s |

"Fires" means the server started the reload of that gun while the button was held, and for the missile also that the client drew a missile. No hit on a target was recorded for these five.

## Not checked

- Rotor speed and direction in this round. It was 12 rad/s in the rounds before.
- The remaining gap of the buckles and the end cap in studs. Only looked at.
- Far side of each part (only one side was photographed).
- Hits and damage of the five repaired parts, and where their shots leave the barrel.
- Hit shapes: the server's copies of these meshes were empty.
- A real match, night light, a phone, speed.

## How

In Edit both plugins built everything: `Built 5, failed 0`, `Built 4, failed 0`, no KEPT. In Play they ran out of memory, so the same mesh data went into my local place and was built on the client as fixed-size meshes, then put on the mechs there. For the firing test of the Military parts, objects near the mech were made invisible and unhittable, in the running test only.

## Console, word for word

In Play with the plugins (first window):

    Failed to create empty EditableMesh that was requested due to reaching memory budget limits.
    FAILED MilitaryDrone: user_MechaThirdFix3.rbxmx.MechaModelUpload.Main:47: attempt to index nil with 'AddVertex'
    Built 1, failed 4: MilitaryDrone, MilitaryMissile, MilitarySeeker, SiegeDrone
    Built 0, failed 4: ForbiddenRepairBeam, ForbiddenRepairBeamFull, ForbiddenSeeker, ForbiddenSeekerFull

The two lines "Failed to create" and "FAILED" came once for each of the 8 models. In the second window there was no error, only the known messages of a local place:

    The archive can't reach its data stores: You must publish this place to the web to access DataStore.
    Clans can't reach their data stores: You must publish this place to the web to access DataStore.
    Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened
