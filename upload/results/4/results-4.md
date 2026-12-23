# Studio job 4: 2026-12-22

Local copy with the `src` of dev 993e995f. `local4.rbxmx` built 28 models, 0 failed, no KEPT; the old models of these names were moved away first. The shared place wasn't opened, saved or changed.

## The two Junk legs
Walked by hand with the keys: forward, turn, backward, stop, jump, over slopes and junk. The skate leg also skated (F).

| Leg | What I saw |
| --- | --- |
| JunkReverseLeg (Pogo Stick) | Matches. No hole at the knee or the ankle, nothing tears or floats, the foot tilts with the slope. Between steps a corner of the sole can go into a slope for a moment |
| JunkSkateLeg (Shopping Cart) | Matches, with one thing to look at: when the leg bends far, the front top corner of the basket goes into the body block above it. Standing on flat ground it doesn't. The wheels roll while it skates, and at rest they stand on the ground (0.1 studs on flat ground, 0.6 on a slope) |
| SalvageSkateLeg, SalvageReverseLeg | They have no model of their own, borrow the Junk ones, and bend at the same knee |

Films: `JunkReverseLeg.mp4`, `JunkSkateLeg.mp4` (walks, then skates from about second 2). At 5.8 seconds the camera of the second one goes through a piece of junk, so it is black for a moment. The `-film.jpg` files show single frames.

## The other twelve
Second local copy, with the `src` of dev 90c710b5. All pictures are by day on a mech, `<ID>.jpg`. The `-film.jpg` files show single frames of the drive.

**Two things don't match:**

1. **RiotHoverPad breaks on dev as it is.** The table `SIDES` in `src/client/ShowpiecePlayer.luau` has only Front, Back, Top and Bottom, but this pad's effect also uses `Left` and `Right`. The error repeats, the pad gets no effect at all, and each time another set of its fine meshes is laid on it: 1092 extra meshes on one pad after a while, with pieces shifted out of place (`RiotHoverPad-dev-today.jpg`, the body blocks are hidden there). With `Left = Enum.NormalId.Left` and `Right = Enum.NormalId.Right` added in my local copy there were no errors, 6 meshes on each pad, and the effects showed (`RiotHoverPad.jpg`). Dev is not changed. The effects of these parts use `Left` or `Right` too, so I expect the same there, but haven't tested them: MilitaryHoverPad, SalvageHoverStabilizer, StreetHoverStabilizer, ColossusCannon, CataclysmCannon.
2. **RiotTrack: the dark half doesn't go dark.** The red and the blue half of the light bar both stay fully lit. Only the faint glow above them takes turns, 0.8 s each, not 1 s (`RiotTrack-lightbar-film.jpg`).

| Part | What I saw |
| --- | --- |
| ColossusTrack | Matches. No gaps, both end wheels turn with the belt. The wheels between them don't turn |
| JunkTrack | Belt without gaps, both end wheels turn. It rolled about 85 studs while the mech moved 110; the mech also turned and slipped, so this isn't a clean speed check |
| RiotTrack | Belt matches: 112.5 studs rolled for 113.2 driven straight. Light bar: see 2 |
| SiegeTrack | Matches. No gaps, both end wheels turn. The wheels between them, with the red rod, don't turn. About 210 studs rolled for 223 moved, also with some turning |
| MilitaryWheel | Matches. Round, arm still, 66 studs rolled for 66 of the mech's middle. That drive was mostly a turn, and there the outer wheel slips, because all wheels follow the middle of the mech |
| RiotWheel | Matches. Red 1 s, blue 1 s, the other half dark. Round, arm still |
| SiegeWheel | Matches. 205 studs rolled for 204. Arm, piston and frame stay still |
| StreetWheel | Matches. 239 studs rolled for 238, arm still |
| MilitaryThruster | Matches. Pink flame out of the back, bright rings and dark places in the bell |
| StreetThruster | Matches. Blue flame out of the back, bright ring and dark middle in the bell |
| WarlordThruster | Matches. Orange flame out of the back, bright and dark places in the bell |
| RiotHoverPad | On dev: see 1. The rotor spins flat there too. With the two lines added, soft air and dust go down |

## Repair beam and seeker again
JunkRepairBeam and JunkSeeker with the dimmer lamps: much better. The large pink and purple areas on the blocks are gone. A faint glow is left behind the part, with one small bright spot on the block beside it. Compare with the same names in `upload/results/3/`.

The shared place wasn't opened, saved or changed, and nothing was published.
