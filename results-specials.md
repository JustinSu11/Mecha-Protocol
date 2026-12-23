# Specials test, round 1 (Junk parts only), corrected

Worktree: D:/projects/mp-specials-test (detached at origin/dev 3e47511a). Place: C:\Users\justi\Documents\MechaProtocol-playtest\specials-20261222\specials-test.rbxl (copy of d74\full5.rbxl with dev's Shared/Server/Client swapped in).
Studio process id 2772, studio_id ba05677a-cdc2-4603-9a09-6b38d0597467 (open, minimized, Edit mode). My test plugin (IDs hard-wired, no upload, attribute BuildSpecialsTest) was installed and removed again.

## Build
Output window: 8 DONE lines, "Built 8, failed 0:". No KEPT, no FAILED, no warning, no error. Nothing under these 8 names existed in PartModels, so nothing was moved (ServerStorage.OldPartModels.BeforeSpecials exists, empty).
8 models x 6 meshes = 48. Sizes in studs (x,y,z), Full same within 0.1: JunkDrone 9.5x11.0x11.8, JunkMissile 14.8x12.9x23.9, JunkRepairBeam 7.1x8.0x19.8, JunkSeeker 7.7x7.9x19.4. Nose is -Z. None of the 8 has a Muzzle attachment on Root.

## How the stills were made (second round)
Edit mode, ClockTime 14, models in a plain room. Camera: on the +X side, a little toward the nose (-Z), about 11 degrees above, so the nose points right and a bit toward the camera. Full close up fills about half the frame. Files in studio/:
- <ID>.jpg = the Full model close up (what the game shows close up, per src/client/FullSkin.luau)
- <ID>-plain.jpg = the plain model, same camera
- <ID>-60.jpg = the plain model about 60 studs away (distance 60 from its middle), same direction. At 60 studs the model is only about 15 percent of the frame width, so there is little to judge.
The first-round close-ups were of the plain models and from too far in front and too high. They are replaced. I opened each of the four Full close-ups, the plain beam and the 60 stud seeker with Read after saving. I did not open the other plain and 60 files again with Read (they came from the same capture run).

## What the reference sheets are
Grid of 3 columns x 2 rows. The model is the same in all three columns of a row, while the effects differ (drone: rotor angle and sparkle; missile: sparks, flame and fire glow; beam: drop position and steam; seeker: lightning and the flying spark). So columns are time steps of the effect, not Full against plain. Rows: top = close up, bottom = the same shot from far away. I could not tell from the pictures whether the bottom row is the plain model; it is too small. So I compare the Full model with the top row, and use the plain model only to show the difference.

## Per part
- JunkDrone, Full: matches the top row. Yellow/red/blue stepped body with rivets, gold cloverleaf fans, glass nose with gold tip, caged lantern in the cockpit, visible gears and a toothed canopy edge, red beacon on a bent antenna on top, rotor with gold balls on spokes and red tips, red/black gun below, blue skids with gold collars. Smooth, no facets. Plain: same colors, but faceted (flat triangles on the rotor, cockpit, nose), the gears are blobs, the beacon antenna is nearly invisible, no rivets.
- JunkMissile, Full: matches the top row. Smooth red/white nose cone with stars on the red band and the blue ring, blue star band, orange straps, wooden cart with hazard stripe, white bucket with a red band, red fins, candy-stripe ring. No facets. Plain: same layout, nose cone and bucket are faceted, star ring on the nose is missing.
- JunkRepairBeam, Full: gauge face and needle ARE there (white dial, black ticks, red needle). Yellow drop under the tip is there, orange glowing middle, two gears, red and gray coil wheels. Plain: the gauge is a blank pale disc, no face and no needle.
- JunkSeeker, Full: orange antenna tips ARE there (an orange ball at the end of both antennae) and the violet spikes ARE there along both antennae, which are black curved cables with violet barbs. Violet cage, pink tubes, silver/violet drill tip, orange body, red cable, fan wheel. Plain: the antennae are straight thin black lines without spikes or tips (one points down and runs long), the drill is faceted. So my round-1 note about missing antenna tips was true only for the plain model.

No effects (light, smoke, sparks, flicker, spinning) are in any still: they are code and only run in Play.

## Where shots start (src/)
Not only a Muzzle attachment:
- src/shared/Barrel.luau lines 349-358 (`muzzleOf`): reads an Attachment named `Muzzle` on the PrimaryPart of the gun's `Skin` model; with none it uses (0, 0, -block.Size.Z/2 * Skin.Shrunk), the front face of the gun block. Used for the client look of the shot via Barrel.live (line 361-367, joint C0) and the start line at line 369-378. The parts have no Muzzle, so shots start at the front face of the block.
- src/shared/Barrel.luau lines 435-463 (`Barrel.muzzle`, used by src/server/Weapons.luau:386): the server's start is always gun.Position + path.Unit * gun.Size.Z/2, from the block, never from the model.
- src/client/Menders.luau:39: the repair beam starts at Barrel.live(gun) or, without a model muzzle, at `gun.CFrame * stream.from`.
- src/client/GradeEffects.luau:499-505: a `Muzzle` attachment inside an effect model is moved to (0, 0, -length/2) of the barrel.
- The TIP constants in src/shared/Specials/JunkMissile.luau:7, JunkSeeker.luau:14 and JunkRepairBeam.luau:11 are only where the part's own effect (halo, sparks, drop) sits on the model, not where shots start.

## Not checked
Play mode and anything that moves or shines, the shot leaving the part, the plain model taking over at distance in the game, painted colors, special2 parts. No video, no FPS.

## Round 2: Play
Window 2: pid 4784, studio_id ab80b421-4860-466b-b333-24e3705b0ce5 (specials-test.rbxl). Plugin installed, built again: 8 DONE, "Built 8, failed 0:", no KEPT/FAILED; plugin file deleted again. Place saved to its own local file (no prompt; it holds the 8 built models plus my MechTest patch). Play stopped and window closed (CloseMainWindow did nothing, so Stop-Process -Id 4784 after checking the title was specials-test.rbxl and after the save) at 5:54 PM local. No helper programs were started.

Setup: I patched ServerScriptService.Server.MechTest in my copy (not the repo): the player's mech = BotBuilds.list[2] plus JunkMissile (top of frame 2), JunkRepairBeam (top of frame 3) and JunkDrone (below frame 2). list[2] turned out to be a walker with a cannon, machine gun and fist, not the hovercraft, and it has NO JunkSeeker. So the seeker was never in Play.

Output window at Play start (the only lines, none from the Junk parts): "Mecha Protocol server started", "The archive can't reach its data stores: You must publish this place to the web to access DataStore.", "Clans can't reach their data stores: You must publish this place to the web to access DataStore.", "Studio tester kit: every part, crate and color. It is never saved. Set Workspace TesterKit to false to stop", "Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened", "Mecha Protocol client started". No other error or warning was seen (I read the output once, early).

1. Parts on the mech: missile, repair beam and drone were built on the player's mech (the parts exist in Workspace.Mechs.238398814 with a Skin model each). Seeker: not tested.
2. JunkDrone rotor, measured on the client for 1.1 s while the mech stood still: the Fan mesh (Skin.Accent.Body_Accent.Fan) stays 0.00-0.03 degrees from the Skin Root's up axis and its middle did not move relative to the Root (0.000, 4.588, -0.350 in every sample). BUT its yaw relative to the Root stayed at 180.0 degrees in all 14 samples, so I saw NO spin in that second. I did not find out why (not spinning while standing still, or my sampling reading a value the spin doesn't change). The drone itself sat 4.04 degrees tilted from world up (Root up vs world), standing still. Not measured: while the mech drives and turns.
3. Effects: counted only, not watched. The three parts on the mech have enabled ParticleEmitters (missile 8, beam 6, drone 6) and Beams (missile 3, drone 7). I did not see sparks at the fuse, the flame, the falling drop, the turning gears or any shot or beam leave a part. No Muzzle attachment exists on any of the three, so by src/shared/Barrel.luau:349-358 shots start at the front face of the block (-Z, Size.Z/2); I did not measure an actual shot. I did not check for a white blob.
4. Full to plain switch: not checked. The player camera was 123-165 studs from the parts and I did not find a FullSkin on any of them at that distance.
5. Stills: studio/play-JunkDrone-onmech.jpg shows the Full-looking drone at the edge of the frame next to a leg, with a little gold sparkle around it. studio/play-JunkMissile-unclear.jpg does not show the missile clearly (the camera tool put me in the yard among big blocks); don't use it. No still of beam or seeker. The mech is much larger than the parts (the yard camera sees giant blocks), so close shots of the parts need a camera scripted from the part's own position, which I did not get to.

Could not check: seeker in Play; rotor spin and drone upright while driving/turning; all effects; shot and beam start positions; Full/plain switch; white blobs; video; FPS.
