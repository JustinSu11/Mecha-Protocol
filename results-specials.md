# Specials 7 test (tier 7 and up), dev d1645f46, local place specials7-test.rbxl
Build: 40 models, console "Built 40, failed 0:", no KEPT, no FAILED line, 6 meshes each (checked 12 of 40 by script before the rest finished; the console shows DONE for all 40).
Pictures: studio/<ID>.jpg = close up Full model (left) + far (right, 300 studs, cropped and enlarged 2x). NO EFFECTS in these pictures (see "not checked").

## One line per part (what I saw myself)
- ColossusDrone: good. Blue/gold, lens with blue glow, claws; matches the colors of the family. No white blob.
- ColossusMissile: good. Blue drum, red nose and fin, gauges, cyan glow in the middle.
- ColossusRepairBeam: good. Dark teal body with olive spikes, teal drop, gold crown at the front.
- ColossusSeeker: good. Dark blue/white body with a wolf-film drum in cyan glow, ice crystals, barrel at the front.
- WarlordDrone: good. Green shark-face body, gold trim, rotor blades, green lamps.
- WarlordMissile: good. Red/white/black/gold with a red glowing seal, chain.
- WarlordRepairBeam: good, compared with its reference: same model (green coil drum, gold nozzles, tip). 
- WarlordSeeker: good. Dark blue barrel, gold dial, tags, black arrows.
- CataclysmDrone: good. Gold/blue/black sphere with spikes, green glow lamp, blue beads.
- CataclysmRepairBeam: good. Red/gold wheel, orange coils, claws.
- CataclysmSeeker: good. Green/yellow/black body, yellow tank, gold spikes.
- ExtinctionMissile: good. Black body, grey nose and fins, green glow in a ring of black shards.
- ExtinctionRepairBeam: good, compared with its reference: black and white ribs, icy blue flame in the middle, same model.
- ExtinctionSeeker: good. Black bird shapes, green glow, long dark barrel.
- ForbiddenDrone: good. Moon crescent with a black cat in a green lantern.
- ForbiddenMissile: good. Red/cream rings with gears and a red ring at the front.
- GodDrone: good, compared with its reference: same model (gold/white/blue gyro, feathers, flame in the middle).
- GodMissile: good. Gold and blue with many gold blades and wings.
- GodRepairBeam: good. White/gold with teal ball and white flowers, teal ribbons.
- GodSeeker: good. Gold/teal/white, ribbons, teal glow, gold barrel.
Seen in all 20: color on every part group, no white blob over a part, no dark surface turned white, nothing flat-colored. The far crops are small but the shape and colors read.

## Play check (Colossus set on the mech: drone, missile launcher, repair beam, 2 seekers)
- All 4 parts present after start and after driving (W 2 s, W+A 1.5 s), none fell off (drone block-to-skin distance stayed 2.5-3.3 studs).
- Drone upright: Skin.Root tilt from vertical 0.8-2.5 degrees over 6 s while standing/driving/turning. No roll (right vector Y between -0.03 and 0.03). Its facing was 10-13 degrees from the camera direction (it aims at the crosshair target, not at the camera axis), so the earlier 23-74 degree lean is not there on dev d1645f46.
- Rotor: not re-measured in this round (measured earlier on 77307fc8).
- Shots, seeker (fired with the left mouse button): burst effect appeared at (350.2,44.5,2883.4) for the seeker whose front face is (350.3,44.5,2883.3), and at (377.4,35.2,2880.7) for the seeker whose front face is (377.4,35.1,2880.7). Within 0.1 stud of the front face.
- Console at the end: only "Mecha Protocol server started", the two "can't reach its data stores: You must publish this place to the web to access DataStore." lines, the tester-kit line, "Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened", "Mecha Protocol client started". No script errors.

## Not checked
- Effects in the pictures (effects need the real mech; my attempt failed because the light skin is hidden and the full skin did not follow an anchored mech). Effects on the mech were seen in two passing screenshots (cyan fire at a Colossus missile, ice sparks) but not judged.
- (Done afterwards) All 20 pictures were put beside their references: same model, same colors, no missing group. Seen without effects and in daylight, so glow and overall brightness can't be compared. The big teal arcs around GodRepairBeam in the reference are not in the Studio picture: probably part of the effects, not confirmed.
- Missile, repair beam and drone shots/beam: the left mouse button fired only the seekers in my test, so shot start for the missile, beam and drone is NOT measured.
- "Pieces that float from far": not seen in the far crops, but they are only about 100 px wide.
- Full to plain switch with moving camera, effects at the right place, mesh counts of all 40 by script.
- Other Studio windows, plugins, uploads: untouched.
