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
- 17 of 20 pictures not compared side by side with their reference (only WarlordRepairBeam, ExtinctionRepairBeam, GodDrone were).
- Missile, repair beam and drone shots/beam: the left mouse button fired only the seekers in my test, so shot start for the missile, beam and drone is NOT measured.
- "Pieces that float from far": not seen in the far crops, but they are only about 100 px wide.
- Full to plain switch with moving camera, effects at the right place, mesh counts of all 40 by script.
- Other Studio windows, plugins, uploads: untouched.

## Round 2, effects on (Play, mech in the game's Mechs folder, dev cfce3fed)

Method: Studio pid 15956 (specials7r2.rbxl, local copy), test mech via Workspace.MechTest/Tier, my own camera in the client. The game sets LocalTransparencyModifier ~0.98 on all parts of the player's own mech when the camera is near, so the part looks invisible; my camera step reset it to 0. In the later sessions it also hid frame blocks/pads/cockpit (LocalTransparencyModifier 1, client only). Pictures: studio/<ID>-fx.jpg, close up left, small crop of a ~300 stud shot right. The block had no child "FullSkin" (the full model is placed elsewhere), so that check could not be used.

- ColossusDrone: effects on: blue lightning arcs and sparkles, wings visible, seen from the front. Good.
- ColossusMissile: cyan sparks, smoke; shot from behind (nose hidden). Not redone.
- ColossusRepairBeam: teal burst and claw tip with beam wisp, as reference. Good.
- ColossusSeeker: frost mist, ice crystals around wolf drum. Good.
- WarlordMissile: red glowing seal, red nose, gold frame. Good.
- WarlordDrone: green glow, sparkles; redone but still seen from BEHIND (the ring of green engines is its back), and in shadow (dark picture).
- WarlordRepairBeam: redone with frames hidden: green glow tubes, blue lightning at the tip, whole part visible, dark (shadow).
- WarlordSeeker: gold/blue, lantern sparkles, purple glow. Good.
- CataclysmDrone: green glow, gold/black. Good.
- CataclysmRepairBeam: redone, frames hidden: red/gold with orange fire coils and a yellow-green insect seeker in front. Good.
- CataclysmSeeker: yellow/green insect machine with glow. Good (wait: the picture may show a different part's seeker, two seekers on the mech).
- ExtinctionMissile: black/green orb with fins, green glow. Weak: part small, partly hidden by other parts.
- ExtinctionRepairBeam: black spiky claw, green glow, white/blue lightning seeker next to it. Good.
- ExtinctionSeeker: from above; the centre may be the repair beam (two seekers, picked one by name). Ambiguous.
- ForbiddenDrone: green lantern ring with sparkles and thin vertical lines. Good.
- ForbiddenMissile: red/black blade star over gold gears, seen head-on from the muzzle end (wrong side).
- GodDrone: gold armillary ring, white feather wings, yellow glow. Good.
- GodMissile: gold star-shaped launcher seen from the muzzle end, small in frame. Weak.
- GodRepairBeam / GodSeeker: gold/white/teal with teal glow and lightning. Good.

Far crops: taken from rubble hills, the mech is small in the middle; often with a grey frame block in front. Weak.

Observed problems: after pressing X (leave rig) with the Extinction mech, its parts dropped to y = -23 and tumbled (void); a second respawn without X was fine. In the Extinction mech one seeker has up.y = -1 (upside-down).

Not checked: firing of missile launcher and repair beam (the two attempts with keys Two/One and left mouse gave no new parts in the workspace at all, not even for the seekers that fired earlier, so the measurement did not work and nothing can be said about the shot start); rotor speed (rad/s) of the drone; Forbidden seeker/repair beam (no model); Cataclysm missile (no model); a real day-light comparison for the dark Warlord pictures; ForbiddenMissile and GodMissile side view; ColossusMissile and ColossusDrone side view.
Console: only the studio's "execute_luau changed camera type" notices and the DataStore messages ("The archive can't reach its data stores: You must publish this place to the web to access DataStore.", "Clans can't reach their data stores: ...", "Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened"). No script errors from the game.

## Round 3 (shots and rotor), window pid 15080, studio_id c29a4fe7-0628-49b6-b30a-59bbe02839ed, specials7r2.rbxl, Tier = Colossus

No camera code, no camera touched. Only user_keyboard_input and user_mouse_input for input, one DescendantAdded listener (Client) for names containing "Missile".

- WarlordDrone-fx.jpg corrected above: seen from BEHIND (ring of green engines is the back), dark.
- Missile launcher shot start: NOT MEASURED. The mech sat the whole time in the airlock "SHAFT 01" (Docks plugged in, `InMatch` nil, no match started in about 4 minutes; no clock/phase values visible to the client). In that state the weapon bar is hidden (it needs Armed and 2 or more weapon kinds, it never showed), keys 2 and left mouse (held 1 s, crosshair on the shaft wall) produced 0 "Missile" objects (listener table n=0). Pressing X / clicking LEAVE (X) did not move the mech out (position stayed 264.6, 29.0, 2687.0, Piloted=true) and did not start a match. So there are no numbers for distance to Barrel.muzzle or to the front face. Launcher block ColossusMissile: position 259.6, 47.0, 2667.0, Reach attribute 180.
- Repair beam (key 3, hold 2 s): NOT TESTED (same reason). Reading src/client/Menders.luau: a beam that heals nobody is still drawn (thin 0.5 wide, pale), a beam on a healed squadmate is thick and bright (width 2). So it does not need a damaged friend to show. It starts at Barrel.live(gun) (the model's muzzle) or `from`.
- Rotor, ColossusDrone, 10 frames at about 60 fps: the model (Skin: Root, Primary, Hardware, Glow, Detail) has NO separate turning part. The block has no Fan1 and no Drone1 weld (client and server checked: children are SkinJoint, Skin, Mount, WeldConstraint, TouchInterest). Skin.Root relative to the block: rotation 0.0000 rad per frame for all 10 frames (0 rad/s), center shift 0.018 studs over the 10 frames, skin up axis in block space (-0.010, -0.922, -0.388), which is the fixed tilt of SkinJoint.C0 (about 23 degrees from the block). Nothing turns on this drone in this state (in the airlock, mech standing). Not checked: WarlordDrone, and the mech driving.
- Not measured: everything about shots. Not checked: whether a match would have started with more waiting (nothing indicated it).

## Checked afterwards

- All 20 pictures, first round (no effects), were put beside their references: same model and colors, no missing group.
- No drone of tier 7 and up has a separate rotor mesh (tmp/mesh-ids/special*.txt: only JunkDrone has `Accent.Fan`). So there is no rotor to measure: the propeller of WarlordDrone is fixed to its body, and only the light streaks of its effect turn.
