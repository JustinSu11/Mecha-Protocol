# Job 2: the eleven remade parts in Studio

Tested on 2026-12-22 in a local copy, by day. The shared place was not changed, and nothing was published.

## Upload and build
- 172 of 172 meshes uploaded, every ID different. They are in `tmp/mesh-ids/remake2.txt`.
- 22 models built, 0 failed, no KEPT and no FAILED.

## What I saw
| Part | Result | What I saw |
|---|---|---|
| SalvageTrack | Matches | The flywheel turns while it drives and the bulb in the middle glows. It went over a slope. |
| MilitaryTrack | Matches, no slope | The belt runs clean around both end wheels. |
| WarlordTrack | Matches | The jaw opens by about 4 degrees, so you only see it up close. The green heart beats. It went over a slope. |
| GodTrack | Matches, no slope | The belt runs clean around both end wheels. |
| JunkWheel | Matches | Rolls, stays round, the arm stays upright. |
| StreetWheel | Matches | The smoke stays at the ground. It also smokes while the mech stands still. |
| RiotWheel | **Light bar is off** | See below. The rest matches. |
| WarlordWheel | Matches, drips not seen | Rolls, stays round, the arm stays upright. I couldn't make out the wax drips by day. |
| CataclysmWheel | Matches | The red blades wind slowly between the loose blocks. Nothing cuts through the arm. |
| StreetThruster | Matches | The violet flame comes out of the back. It is there at rest and gets stronger with boost. |
| SiegeHoverPad | Matches | The fan spins, the arcs run around the rim one after the other, the green mist goes down. |

**All four tracks:** no gaps, jumps or loose links in the frames I checked. Both end wheels turn. The belt moved 1 to 8% less than the ground did. My measurement skips some frames, so part of that is the measurement.

## What doesn't match
- **RiotWheel:** by day nobody sees the light bar swap. The left half stays blue and the right half stays red. The soft glows in front do switch every second, but the lenses are so bright that it doesn't show. If players should see it, the lenses themselves have to go dark in turn.
- **Gold looks like mustard yellow** on the God, Warlord and Salvage tracks, as in job 1.

## Not tested
- MilitaryTrack and GodTrack over a slope: they started on flat ground and stayed there.
- The plain models from far away.
- FPS, as asked, and a real phone.

## How it was filmed
- Each film shows the part from 60 studs, then close: standing, backward, forward, turning. The stills are frames from those films.
- `HoverBelow` is the pad from underneath. `RiotRest` is the Riot Wheel standing still.
- The test mode doesn't start the game's boost message, so I switched the boost flame on by hand.
