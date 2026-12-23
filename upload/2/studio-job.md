# Studio job 2: eleven more remade parts

Looks passed by the review loop that Justin asked for on 2026-12-22, 23:30 UTC ("create a loop that will review and approve the part remakes and they can start as soon as midnight tonight", cmsg_013YcjdT15FMYMxk1Hmrfr8t9YNv95eJ2aFDbA8hpipQPY). Same rules as job 1: test in a LOCAL copy only, never save or change the shared place, never publish, never restore a version, never "Download a Copy".

Parts: SalvageTrack, MilitaryTrack, WarlordTrack, GodTrack, JunkWheel, StreetWheel, RiotWheel, WarlordWheel, CataclysmWheel, StreetThruster, SiegeHoverPad, each also with Full at the end of its name. 22 models, 172 meshes, see counts.txt.

1. Upload with MechaRemakes2.rbxmx (batch remake2) as in job 1, part A. Push the IDs as tmp/mesh-ids/remake2.txt.
2. In the local copy, move the old models of these names to ServerStorage.OldPartModels.BeforeRemakes2, set BuildKitModels = true, expect 22 models and no KEPT or FAILED.
3. Screenshots by day of every part like the pictures in pictures/, close up and from about 60 studs.
4. Drive a mech with each track and each wheel, forward, backward, turning and over a slope. Film 8 seconds each.

| Part | What should happen |
| --- | --- |
| All tracks | The belt runs around both end wheels without gaps, jumps or links that stick out, at the speed of the ground. Both end wheels turn with it. The middle wheels stand still, that's known |
| SalvageTrack | Its flywheel turns while it drives, the bulb in the middle glows |
| WarlordTrack | The jaw of the boar opens a little, the green heart beats |
| All wheels | They roll with the ground, stay round, and the arm on top stays still. Smoke, dust and drips stay at the ground and don't spin with the wheel |
| RiotWheel | The light bar swaps between red and blue once a second |
| CataclysmWheel | Flames swirl between the loose blocks, and nothing cuts through the arm |
| StreetThruster | A violet flame comes out of the BACK |
| SiegeHoverPad | The fan spins, arcs jump underneath one after the other, green mist goes DOWN |

5. results-2.md: what you saw for each part, and what doesn't match.
