# The one version as a whole, in a local copy (about 75 minutes, then 45 minutes of frame rate)

This is the version that Justin publishes. Each piece was tried alone or in groups. Nobody has seen all of it together, so look at it like a player who
wants to find a bug, and like Justin and Danny play: huge, lopsided mechs full of guns, legs close together, watching others after a defeat.

Rules: own window, own local file. Never open, change, save or publish the shared place. Upload nothing. Don't fix the game: write down what is wrong.
Before you open the window: 20 GB free on C, 17 GB of memory free, at most one other window. Stop Play below 5 GB free. No lune tests there. Never press
MAKE ME A NEW PLAYER, SHUT DOWN or anything that costs Robux, never confirm a Roblox purchase window. Don't set the attributes `MatchServers` or `Bracket`.
No screen recording. Pictures only of the Studio view. Take your plugins out of the Plugins folder as soon as your window is open.

## A. Make the file (25 minutes)

1. Fresh folder. `git fetch origin tmp/everything-round tmp/hangar-place tmp/flying-playtest tmp/cloaks-swap tmp/yard-test tmp/arena-look`, `git archive` each.
   `tmp/hangar-place` has to be at 0ac7e82b or newer, `tmp/yard-test` at 13c18a81 or newer.
2. The map file: copy `D:\projects\mp-weak-swap-2\base.rbxl` from SHARED1.md to `everything-map.rbxl` (delete the one you copied earlier). It has the new arena, today's
   models and the 104 rebuilt guns and legs. Plugins folder: `HangarPlace.rbxmx`, `flyingswap.rbxmx`, `CloakSwap.rbxmx`. Open the copy.
3. In Edit, one after the other, and keep all lines:
   - `workspace:SetAttribute("MechaHangarCopy", true)`, then `workspace:SetAttribute("MechaHangar", "build")`. Wait for `HANGAR OK, build`, then `"done"`.
   - `workspace:SetAttribute("BuildFlyingModels", true)`: 54 models, no `KEPT`, no `FAILED`.
   - `tmp-cloaks-swap/swap.luau`: `CLOAK ok: 18 of 18 models`.
   - `tmp/everything-round/check-ids.luau`: a LOOK line about a part is a finding.
   On a WRONG line: write me the lines at once and go on with the next one.
   **Write down the seconds of each. The same steps run in the shared place later, so say what was awkward.**
   - `tmp/everything-round/old-copies.luau`, first as it is (it only looks), then with `DELETE = true`. If this file has none of the nine folders, the lines say
     `is there 0 times`. Then A to C still show that the game runs without them, and the look at what is inside them happens in the shared place later, before the backup.
     `OldPartModels` stays.
   - `tmp/everything-round/loads.luau`: asks for each of the pictures, sounds and animations in the code, about a minute. Keep every `LOADS` line. `FxImages.Blaze2`
     (76566575554849, half the flames of every fireball) once said "no asset content representation" and matters most.
4. Take the attributes of these steps away, save the file, close the window.
   **Known, no find:** 209 more rebuilt guns, legs and other parts and the looks of the 8 bot pilots are in the code already, but their models come with a second swap that
   gets its own test. Until then these parts show their older model, and their lines in the blueprint look don't fit it.
   **The arena's far backdrop** in this file is up to 60 studs too fat and shows over the real wrecks. It gets new models, so it's no find. For A to C hide it: in
   Edit, `for _, m in workspace.SoloYard.Arena:GetDescendants() do if m:IsA("SpecialMesh") and m.Parent:IsA("BasePart") then m.Parent.Transparency = 1 end end`, only
   in `everything-test.rbxl` after step 5. For D leave it visible.
5. In the folder of `tmp/everything-round`: `rojo build default.project.json -o ../code.rbxl`, then
   `lune run tmp/everything-round/place.luau ../everything-map.rbxl ../code.rbxl ../everything-test.rbxl`.
   In Play, Output has to show `HEAL ready`, `PACE ready`, `STORM ready`, `GIVE ready`, `STEPS ready` and `SOUND ready`. Keep every red error, and every line that
   starts with HEAL, PACE, STORM, MELEE, CLOAK, SOUND, GIVE, FRAMES, HITCH or STEPS.

`workspace:SetAttribute("GiveBuild", "<name>")` on the server puts a test mech into your slot while you are docked. The names are in the line `GIVE ready`.

Look out for: the yard's far side plain white or gray (picture 138085518828527 warns "no asset content representation" but should show), and X over an open shop in the
mech, which must not leave the mech.

## B. A player's evening on the PC (real mouse and keys, no god mode)

`Workspace.FightSeconds = 200` on the server.

6. **Arrive.** Spawn, look around, walk to the rig, to the build desk and out to the yard. Is anything gray, floating, dark, or in the way? Do the menu
   (SHOP, MENU, SETTINGS), the boards, the big screens and the light fit? Pictures: first view, bay from the rig, yard from the gate.
6b. **Does the far arena make the hangar jerk?** In Edit, with the whole place loaded, a camera drive through the yard hung eight times for about 0.2 seconds, and most of
   that was gone without `SoloYard.Arena`. Nobody has looked in Play. Right after you arrived: stand still in the yard for 20 seconds, then turn the camera slowly all the
   way round, twice. Keep the HITCH lines. The same again after step 10, when the arena has been loaded once.
7. **Buy and read.** One free crate, one crate page with its odds, the parts window of a grade 9 and a grade 12 part. The grades are called Meltdown and
   Calamity everywhere. Is Forbidden or Cataclysm still written as a grade anywhere? Nothing may be sold as a hover pad.
8. **Build.** Open the builder with the starter mech. Add a rotor, a wing on both sides, a cloaking part. Do they show their models, do the wings mirror?
   Undo, save. Copy Buzzsaw from the archive: the copied line can be read and COPY stays in view.
9. **Yard.** Climb in, ride the lift, drive out. In the mech, open the shop: keys 1 to 6 switch its tabs, not the weapon. TEST, shoot two targets, cloak on and off. Boost with thrusters.
10. **Match 1 with Buzzsaw.** Press FIGHT in the yard. Loading screen, lift up, walls sink. Do all bots get out and drive? Fight: cut one, kill repair
    shows. Drive over small houses. Read the closing edge: the line lies on the hills, the wall has no gap to the ground. Stay to the end if you can.
    A won fight never says MECH DESTROYED. Results, reward window: **with it open, press E at the rig. It closes by itself and FIGHT is free.**
11. **Match 2, straight after,** with `GiveBuild = "cross"` (33 cubes each way). Before FIGHT: does it stand in the dock, does the camera see it, does
    the lift carry it, does it get through the gate? In the arena: does it come up whole, walk uphill, get stuck anywhere? Then let bots take it apart
    (`SetAttribute` on the server or just stand still). WRECKED BY, watch two others for 20 seconds each, climb in again.
12. **Match 3, flying,** with `GiveBuild = "bigPlane"`, then in the yard only `"fourRotor"` and `"lopsided"`. Take off, turn, dive, land, hit a hill, fly over the closing
    edge and back, fly as high as it goes. Does the camera stay outside the mech and the ground? Does the speed feel in hand? In the yard: fly against the dome.
13. **Leave in the middle.** Match 4: get out of the mech and go back to the hangar in the middle of the fight. Paid what was earned until then, no
    bonus. FIGHT again right away: it says when it works again, or starts.
14. **Yardgiant and yardlopsided** in the yard: spawn, climb in, drive, get out, build desk. Same questions as in 11.
15. OUTFIT: two things on, save, wear, match start and return: still on.
15a. **Level borders,** new pictures that reach 20 percent past their square: the level at the top right of the hangar, the badge beside a pilot's name in the hangar,
   Awards > Borders, and the results after a match. Sharp, in color, the number readable, nothing covered? On the phones in C, too.
15b. **Does it get slower or fuller?** Compare the STEPS and FRAMES lines of match 1 and match 4 in the same phase: things, MB and milliseconds. Growing by
    more than a tenth from match to match is a find. A step over 200 ms is one, too: say in which phase.

15c. **Silence (Justin, 25 December).** Only thrusters, rotors, weapons, engines, steps, hits and the click and hover of buttons make a sound now. Open and close the
   shop and the menu, paint, dance, invite somebody, get hit, lose a part: all silent, no red error about a missing sound. Light the thrusters and hold them (the burn
   rises under the lighting), fly from the spot to full speed.
   Open a crate with a rare part in the hangar, or fire it on the server: `game.ReplicatedStorage.Alert:FireAllClients("Tester", "ForbiddenRailgun", "Doomsday", true)`.
   **25 new sounds are in.** Listen for: a machine gun burst, a railgun shot and its hit, thrusters from start to burn, rotors from standing to flying, steps, an exploding
   mech. No "failed to load sound" line. If you can't hear, read the SOUND lines and say so.
   **Smoke of an exploding mech:** blow one up more than 500 studs away. The smoke column still stands there after 3 seconds.
   **An announcement** on a phone lies beside SHOP, MENU and SETTINGS, never over them. **E, F and Q** do nothing while the shop is open over the mech.
   Open one crate with three or more parts: the three pads rise 0.12 seconds apart, each sound a step higher than the one before.
   A card at the top in the middle, with a border in the grade's color, silent, nothing important covered, gone after 10 seconds. Then an announcement from the admin
   window, once in the hangar and once in a match: a silent banner. Do both again on the phone in C.

15d. **Only after the file was built again with the code of 25 December, 08:35 UTC or later** (I say when; the last block of C is a good moment). Five fixes of your finds:
   - Builder, search "wing", then "rotor", then "cannon", in a fresh start of Play: every card gets its picture within 20 seconds, CINDER WING too, without a click.
     A card that stays empty: before you click it, print on the client its ViewportFrame's `ImageTransparency`, its attributes and its children.
   - EVERYONE'S SCORES: your own row comes last without a number.
   - In the last 3 seconds before a match nothing says "You can build and shop while you wait".
   - The big screens in the yard: K/D, WINS and MECHS DESTROYED in full, no dots.
   - Numbers of a part from a thousand up have a comma: "Reaches 2,260 studs".
   - Win a match: the last mech explodes, and you still stand in yours for 2.5 seconds. Then VICTORY. With MATCH servers off, nothing hits you in that time.
   - Yard targets: a hit shows its mark and a number, and Scrap, XP and kills stay as they were.
   - Hold the trigger without energy: one click, then silence until you press again.
15f. **Fixes of your finds in section C** (needs the code of 25 December, 09:30 UTC or later). A picture of each:
    - PC at 1920 x 1080 and a TV size: the emote wheel, CHANGE EMOTES and the wheel on another player. Each wedge lies exactly under its figure and its words.
    - Smallest iPhone (667 x 375), sideways and upright: a rare card, an announcement and a small alert, in the hangar and in the yard. The card sits at the top and
      nothing lies on the goal card, the FIGHT plate, the tip or FIRE. Afterwards the goal and the tip come back.
    - iPad upright, shop: the tall tiles show the whole part, also while it turns and after you turn the tablet. Crates too.
    - AWARDS: both tabs have the same window and the X stays in the same spot.
    - Controller in an armed mech in the yard: SHOP shows the pad's View button, View selects SHOP, A opens it, B closes it, and after that the sticks and triggers
      work the mech again. D-pad left on the leftmost button stays there. CLIMB IN shows the pad's button, not E.
    - The buttons at the left (SHOP, MENU, SETTINGS) go away for the last 3 seconds before a match, on purpose. If one is missing at any other time, write down
      `Queued`, `Mustering`, `Testing` of the player and the phase.
15e. **How far a player sees and hits.** On the server print `workspace.StreamingEnabled, StreamingMinRadius, StreamingTargetRadius, StreamOutBehavior`. Then in a
   match stand still, put a bot 2,000 studs away in the open (on the server, `PivotTo`), aim at it with a cannon and fire: is the bot there on the player's screen, does
   the hit count, and what shows? If the bot isn't there at all, say from which distance on.

## C. Phone, tablet, controller (pick the device BEFORE Play)

16. Smallest iPhone, sideways: hangar with the menu open and shut, builder, a fight with the starter mech and with the flyer (are up and down reachable?),
    results. The same phone upright: hangar, shop page, fight. iPad upright: shop and builder. Pictures of all.
    **OUTFIT on the upright phone** (for the outfit thread, so it needs no window of its own): open it, all five tabs, save one, delete it again under Saved. Is the shirt
    icon in the hangar's MENU sharp and in line with the others?
17. Controller (Studio's controller emulator): from spawn through MENU, build desk, FIGHT, a shot, the results and back, without a mouse. In an armed mech in the
    yard with two kinds of guns: can you still get to SHOP and MENU? With the shop open: does the D-pad move between its buttons, and does the weapon stay the same?

## D. Frame rate with 32 mechs (nothing else in Play on this PC, I say when)

Window at the same size for all of it, in front, mouse still. Highest graphics level unless a line says another one.

The file for this: build the code again first, it now holds the honeycomb shields (`tmp/comb-ready` is merged in). Their two pictures come from Studio's own folder:
copy `effects/Hexagon.png` and `effects/HexShard.png` to `content\textures\mecha-comb-test` of the Studio version that opens the file, and delete that folder at the end.
`PACE OFF` lines name a mech that flies off faster than 1,200 studs a second or has no ground below it: always a find.
Every 10 seconds there are new lines now, `FRAMES cost` (what takes the time in a frame) and `FRAMES server` (it should do 60 steps a second). Keep them too.

18. **The hangar.** In the folder of `tmp/yard-test`: `lune run tmp/yard-test/speed_into.luau <everything-test.rbxl> <speed-yard.rbxl>`, then `tmp/yard-test/SPEED.md`
    from step 2. All YARDSPEED lines.
19. **The arena.** In the folder `tmp-arena-look` of `tmp/arena-look`: `lune run trial.luau <everything-map.rbxl> <code.rbxl> <speed-arena.rbxl>`. Open it, in Edit
    `workspace:SetAttribute("ArenaSkip", true)`, then Play. It changes the wrecks a few times, then 32 bots fight. Wait for `RESULT done`. Then on the server:
    - `workspace:SetAttribute("ArenaSpeed", "low giant flats over 6")`, about 5 minutes, until `SPEED done`.
    - Graphics level 7, then level 3, each `workspace:SetAttribute("ArenaSpeed", "low 6")`, about 2 minutes each. Set the level back.
    Keep every line with `SPEED`, and the `change` lines: more than 200 ms for the slowest step is a find.
    Goals: 55 frames per second or more with everything, slowest 1% at most 33 ms. The arena alone had 56 to 60 in its last test.
   Before step 20, one look from the side at the feet: press FIGHT in the yard and ride down with a two-legged mech, a spider and wheels. They stand on the lift's floor
   (since 09:56 UTC mechs are put down 2 studs lower), and drive off without sticking. The same for the target of a new player's first fight, if you get one.
20. **Two whole fights to the end,** in `everything-test.rbxl`, with `GiveBuild` `cross` and then `bigPlane`. In section B these fell from 60 to 27 to 48 frames a second
    in the last minute, with only 3 to 6 mechs left. The closing edge isn't the reason (320 looks at the ground take 1.1 ms). Was another Studio window in Play then?
    Keep the FRAMES and HITCH lines. If it falls again while nothing else runs: Ctrl+F6 for the MicroProfiler, Ctrl+P to stop it on a slow frame, a picture of it,
    and the names of the three longest bars, once with the server's threads. Then turn the camera at the ground, and write down whether the frames come back.
21. **Shields.** In a fresh `git archive` of `tmp/comb-studio`: `lune run comb-studio/shields-into.luau <speed-arena.rbxl> <speed-shields.rbxl>`. Every mech gets a shield
    that comes back 3 seconds after it broke. Open it and Play as in step 19. After `RESULT done`, stay within 500 studs of the fight, and on the client
    `workspace:SetAttribute("CombSpeed", 3)`: 72 seconds with and without the honeycombs. All COMBSPEED lines, and one picture of a shield that breaks. The script
    says so if a round measured nothing. Then go closer.

22. **The jumping spider.** After steps 20 and 21, in `everything-test.rbxl`: put `tmp/everything-round/bounce.client.luau` into `StarterPlayerScripts` as a LocalScript.
    Get into a match with the same spider and go to the ledge at 10975, 178, 3426 (move the mech there on the server if that is quicker: anchor its root, set the CFrame 5 studs
    over the ground beside the ledge, unanchor). Drive against the ledge from a few sides, let go of all keys, and wait 5 seconds each time. When it jumps,
    it prints 120 lines with `BOUNCE`. I need two of those blocks whole, the picture, and which parts of the mech touch the ledge.
    Then the same with a two-legged mech and wheels at the same spot, 1 minute each: only whether they jump too.

## E. Two players at once (about 40 minutes)

Justin and Danny play this together, and nobody has ever tried the game with two players. Studio can do it on one PC: "Server & Clients" with 2 clients
([testing modes](https://create.roblox.com/docs/en-us/studio/testing-modes.md)), or `StudioTestService` from a script. Build the code again first (step 5), it needs
3847b399 or newer in it.

**Memory:** this opens three more Studio processes. Before: 17 GB free, no other window of ours, nobody else in Play. Look at the free memory after the start and in
the fight. Below 5 GB: End Session, and tell me what the server and each client took. Then try with a smaller window and the lowest graphics for client 2, and if that
isn't enough either, skip to step 28 and say so.

Client 1 is "One", client 2 is "Two". On the server `player:SetAttribute("GiveBuild", "<name>")` gives a test mech to that player, `workspace.FightSeconds = 240`.
Always look at both screens: what does the other one see?

23. **Hangar.** Both arrive. Each has a dock of their own, sees the other's pilot, name, badge and mech, and hears no doubled sounds. One presses the interact key at
    Two: the wheel, their stats, an emote that Two sees. Squad up is gray here, on purpose. Both buy and open a free crate at the same moment. Both save a build.
24. **Yard, both in mechs.** One `cross` (33 cubes), Two a spider. Seen from the other screen: does the mech move smoothly, do the legs step at a normal speed, do
    the guns turn, do shots leave the muzzle? Drive into each other, push, one parks on the other's foot: nobody flies off. Shots do no damage there.
25. **Match, both press FIGHT** within a few seconds. Both get into the same match with bots, on lifts of their own. Before they meet: does each see the other at 1,500
    studs? Then One shoots Two:
    - Two's screen: hit flash, which side it comes from, blocks fall off where One aimed. One's screen: hit marks, damage count, the same blocks gone.
    - Two moves while being shot at: no jerk back, the mech stays in Two's hands (`PACE`, `OWNER` and `KEEP` lines, or `GetNetworkOwner` on the server: Two, not the server
      and not One). The same right after a kill repair.
    - Two cloaks: gone on One's screen, still a shape on Two's own. One uses an EMP: Two can't fire. Two's shield breaks and comes back on both screens.
26. **One destroys Two** while One is still in the fight. Two sees WRECKED BY for 4 seconds, then the card MECH DESTROYED with the pay, FIGHT AGAIN, WATCH and HANGAR. Two
    watches One for 30 seconds: smooth, the camera outside the mech, no FIGHT plate in the way. Then FIGHT AGAIN: Two waits for the next match and can walk around. One
    wins or dies: both get results at the same moment, with both names in the table. The next match takes both.
27. **Somebody leaves.** In a second match close client 2 in the middle of the fight: One plays on, Two's mech is gone or explodes, no red error. If `StudioTestService` can add
    a player: one who joins during a fight waits in the hangar and gets into the next match.
28. **Alone against bots, one client, normal Play.** Get destroyed: WRECKED BY stands alone for 4 seconds, without FIGHT button and level row, then the results come and count down
    from 10. Once on the PC, once on an upright Galaxy or iPhone: there the damage count and the energy stand at the left of the crosshair, clear of BLINK.

## F. Second look at what E found (15 minutes, one client, normal Play)

Build the code again first (step 5), it needs 3a673596 or newer in it. `StreamingIntegrityMode`, `StreamingMinRadius` and `StreamingTargetRadius` of Workspace: write down
what the file has, change nothing. A new line `PAUSED` says when Roblox stops the device and for how long.

29. **Destroyed while the match goes on.** On the PC, `workspace.FightSeconds = 240`, all 15 bots. Let them destroy you while others still fight, two times. WRECKED BY stands
    alone for 4 seconds: no FIGHT button, no level row, no gray box "Gameplay Paused" at any moment. Pictures 1 and 3 seconds after the death. Then the card MECH DESTROYED,
    and you stand in your dock with the floor under you. How many seconds from the death until you are awake? Count `workspace:GetChildren()` for `WreckSpot` 25 seconds later: 0.
30. **Survive to the end.** `workspace.FightSeconds = 40`, stay alive until the time is up. The results come up without the gray box, and closing them shows the hangar, not a hole.
    Keep the PAUSED lines around it.
31. **Watch and come back.** After one of the deaths in 29: WATCH for 20 seconds, then BACK TO HANGAR. Keep the PAUSED lines, and say whether the gray box shows.
32. **iPad upright** (device before Play): in the results press FIGHT AGAIN. EVERYONE'S SCORES and BACK TO HANGAR stay in a row, QUEUED with CANCEL below them, nothing cut off.
    A picture before and after.

## G. Third look (12 minutes, one client, normal Play)

Build the code again first (step 5), it needs cabcca41 or newer in it. Change your local copy the way you did for F: the bots fight on after your death. Roblox's gray box is
switched off in the code now, so the `PAUSED` lines may still come, but the screen must never blur.

33. **Watch until the mech you watch is destroyed,** two times, once with the next mech far away. The view stays at the wreck, sharp, until the next mech stands on ground that is
    there, then it jumps. How many seconds? After 2 seconds the plate says LOADING. The arrow buttons switch at once. A picture right after a jump. Count `WreckSpot` in
    Workspace 25 seconds later: 0.
34. **Die twice while the match goes on.** WRECKED BY alone for 4 seconds, then the card MECH DESTROYED, never both. One `WreckSpot` for each death.
35. **Fall apart outside of the closing arena,** alone against bots: the plate says THE CLOSING ARENA for 4 seconds, then the results count down from 10.
36. **Shoot past 1,500 studs:** a cannon and a railgun at the ground and at a mech 1,800 to 2,500 studs away. You see the shell arrive, its burst and the hit. Somebody else's
    shots out there still show nothing.
37. **Stand still while the ground loads.** Move your mech 8,000 studs away with a script: if Roblox stops it longer than half a second, a line says "The ground around you is still
    loading.", and it goes away by itself. A picture.

## H. A friend's first evening (25 minutes, one client, normal Play)

Everybody Justin invites starts from nothing, and nobody has looked at that since the hangar, the yard, the arena and the speeds changed. Build the code again first (step 5), it
needs 6bd11cfa or newer in it. In Edit set the Workspace attribute `TesterKit` to `false`, only in your local copy, so you start with the starter mech and nothing else. Leave the
bots as the game sets them. Change nothing else, give yourself nothing, and play it with real keys and mouse. Write down the seconds from the spawn at every step.
[What it should be like](../../docs/DESIGN.md#first-session-and-bots).

38. **The first fight, on the PC.** You start plugged into your starter mech in your own dock. Prompts lead you out one step at a time: walk, aim, fire. Does the yellow marker
    lead through the gate into the yard to the target, never into a wall, on the lift or out of the world? Does the target stand on the ground, in the open, and can you find it?
    How far is the way and how long does it take at the new speed? Beat it: does it shoot back, can you lose, are you repaired? Then the free Rustbox at the dock. Pictures of each prompt.
39. **The first new gun.** PUT IT ON MY MECH, the builder opens with the gun in hand and it glows on the mech, one click puts it on, SAVE, EXIT. Is the mech in view, are the tips
    readable, does a SAVE ever refuse? Then the HUD says to press FIGHT, and the line of first steps shows the next job and pays the ones you did.
40. **The first match,** played like a beginner with the starter mech: the prompts are gone, the bots are the easy ones. How long until you see a bot, until your first hit, until
    you die or win? Is a fight against one bot fair at the new speeds, or over in 3 seconds? How far do you have to walk with nothing happening? Results: level 2, the pay, the
    next job. Then FIGHT AGAIN and a second match.
41. **The same on the smallest iPhone, sideways** (device before Play): steps 38 and 39, and the start of a match. Prompts, marker, sticks, FIRE and the FIGHT plate don't cover each other.
    Skip the first fight once: the free Rustbox comes after the first match.
42. **Watching, once more.** In a match where you are out: watch a mech until it is destroyed, two times. The `PAUSED` line at that moment is now shorter than 100 ms (it was 453 to
    1,056). If you had to change your copy so the bots fight on after your death, do that only for this step, last.

## I. The fixes of H (12 minutes, one client, normal Play)

Build the code again first (step 5), it needs db8f22d8 or newer in it, and use the new `place.luau`: the old one switched the easy bots off for everybody unless `EasyBots` was
set. Now the bots are as in the game unless you set it. `TesterKit` = `false` as in H.

43. **PC, from the start to the first real match.** The target in the yard is really red (body red, dark and bone parts). PUT IT ON MY MECH, SAVE, EXIT: the camera shows the pilot
    with the mech behind them, not a wall. Also after a second look into the builder without a change (EXIT). While you hold Left Alt in the first fight, SKIP stays where it is.
    On foot, "PRESS FIGHT FOR A REAL MATCH" is the heading and nothing says NO MATCH STARTING YET above it. A picture of each.
44. **Crate.** The names of the parts in the free Rustbox can be read. In a run where you skip the first fight, the results of the first match name the Rustbox.
    Press FIGHT in that run about 10 seconds after the spawn: the match has 15 bots (it had about 7 to 10), and the STEPS line of that break shows no step over 150 ms.
45. **Phone, upright** (smallest iPhone, device before Play): in the first fight SKIP stands above the weapons and covers none, on foot HIDE stands beside SHOP and covers none of
    it. Both can be tapped. Then the camera after EXIT once on this device.
46. **OUTFIT** (steps 15 and 16, there is no line or picture of them so far). PC: two things on, save, wear, one match and back: still on. Upright phone: all five tabs, save
    one, delete it again under Saved, and the shirt icon in the hangar's MENU, sharp and in line with the others. Two pictures: OUTFIT upright, and MENU with the icon.
    If you did do them in B or C, say what you saw then. The upright phone is needed either way.
47. **Loading screens** (new, nobody has seen them in Studio). PC and the upright iPhone. Joining: a dark screen with MECHA PROTOCOL, a line, a tip and three steps stands from the
    first moment instead of Roblox's own, goes when your mech is ready (15 seconds after loading at the latest) and never comes back. In Studio it may only flash by: film-free, take
    pictures right after pressing Play, and write down how many seconds it stood. Everything behind it works at once afterwards: keys, mouse lock, sticks. Then FIGHT: the arena's name,
    a line under it and a tip that changes every 8 seconds, nothing over the list of pilots, nothing cut off. The way back the same. The two new pictures aren't uploaded yet, so
    both are dark behind the words. A picture of each, on both devices.

## J. The last fixes and the honeycomb shield (15 minutes, one client, normal Play)

Build the code again first (step 5), it needs a5c52a76 or newer in it, and use the new `place.luau`. `TesterKit` = `false` for 48 to 50, `AllShields` = `true` only for 51.

48. **EXIT at the desk, on the PC.** After the first fight walk to the BUILD desk, press B, EXIT without a change, and once more with a SAVE. The camera now shows your pilot with the
    mech behind them, both times. Once with the pilot turned away from the mech before B. A picture. Then turn the view yourself within the first 8 seconds: it stays where you turn it.
49. **The first fight can't be lost.** Stand still in front of the red target for 60 seconds without firing. Your mech gets hurt and loses parts, but is never destroyed and never
    sends you back to the dock: before a shot that would destroy it, it is whole again (`HEAL repair` line). Write down how often that happened and how often you got knocked over. GET UP
    works each time. Then shoot the target: the kill and the Rustbox come as before.
50. **Crate on the upright iPhone** (device before Play). While the crate falls, opens and shows its name, there is no thumbstick and no jump button. Once with a tap to skip. After
    COLLECT ITEMS both are back and the pilot walks and jumps. A picture of the open crate.
51. **Shields in a match** (PC, `workspace:SetAttribute("AllShields", true)` in Edit before Play, then FIGHT). Every other mech has a faint, clear ball with a blue rim, your own has none.
    Shoot one: a ripple with hexagons runs out from the hit and is gone within half a second. Shoot until it breaks: the ball bursts into glass, then hits show on the armor as usual.
    Then, with two mechs in view, `workspace:SetAttribute("BreakShields", 2)` on the server: both burst at once, without holes on the side you see. Pictures of a calm one, a hit, a break
    and two at once. Now graphics level 1 (Studio settings, Rendering, back afterwards): do the balls of mechs about 300 studs away still show? Write down the FRAMES lines with 16
    shields around, and every red error or `didn't load` line. Take `AllShields` out again.

## K. Loading pictures, thrusters without a key and small fixes (20 minutes, one client, normal Play)

Build the code again first (step 5), it needs ac96727a or newer in it. `TesterKit` = `false` for 52, on for 53 and 54.

52. **The loading pictures** (PC, window as large as it goes). Press Play and take a picture of the joining screen as early as you can: its picture shows, sharp enough that you see no
    blocks or blur from a normal seat. If it shows late or not at all, write down how many seconds after the first frame, and how long the screen stood. Then a match and back: the
    picture of the way home shows too. Studio read both as 1024x576 when asked for their size. A second start in the same window shows how it looks from the cache.
53. **The builder's list of keys** (PC). BUILD desk, B: the list says `Q  Parts, save, exit` as its last line and nothing overlaps it. Q frees the mouse, EXIT takes a click.
54. **Long names in a crate's results** (upright iPhone, device before Play). Open one crate with the tester kit: each part's whole name is there, smaller if it's long, never with dots.

55. Moved to section L.

56. **Thrusters fire by themselves, no sprint** (PC, tester kit on). A copy of Gorilla from the archive, then Buzzsaw:
    - Hold W on flat ground: flames only out of the thrusters on its back, about 319 studs a second (Gorilla) and 352 (Buzzsaw). For 30 seconds it is never put back. Let go: the flames
      are out at once. S, and A or D on Gorilla: they stay out.
    - Ctrl does nothing. Shift still crouches a mech on plain legs. Two dials at the bottom right, SPOT and the ability, without a gap. On an iPhone held sideways SPOT sits where BOOST was
      and nothing overlaps.
    - In the builder a mech with one thruster on its left, two blocks off the middle: drive it ahead and aim around. It follows the crosshair and doesn't spin. A picture of the notes.
    - Take one of Gorilla's two thrusters off in a fight (or by script on the server, as a hit does): it still walks and aims, slower.
    - A bot with thrusters (Gorilla or Buzzsaw): its flames show while it drives and go out when it stops, and in the hangar it doesn't race. The FRAMES lines of one match with bots, because
      flames burn all the time now.
    - No red errors from Pilot, MechDrive, Thrust, ThrusterFlames or BotWalk.
57. **Silent now:** a shot into the force field, a trigger without energy, an ability that is ready again. No `didn't load` line for them.
## L. New icons and small layout fixes (about 20 minutes, one client, normal Play)

Pull, then build the code again (step 5): it needs 14ebf27d or newer in it. First `loads.luau` in Edit: the four new pictures (UiImages.Scrap, ScrapPile, ScrapHeap, Xp) load.

55. **New icons for Scrap and XP** (PC, tester kit on; then the first three points again on the iPhone 7, upright). One picture of each:
    - A shop page with prices, and the player's Scrap at the top right: a gold nut in front of each number, not squashed, not blurred, same height as the letters.
    - MENU, Daily, the tab with the match rewards: a handful of scrap metal at 300 and 500, a heap at 800 and 1,500.
    - The results of a match: a blue double arrow in front of the XP, a nut in front of the Scrap.
    - The card for a match reward, once with Scrap and once with a crate (it shows the crate's 3D model, in the middle of its plate).
    - Extras: Boosts (nut and double arrow beside "2x") and Overtime ("x2"), the starter kit, and the season pass (its Scrap levels). Open no purchase window.
58. **Lines and cards that were in the way** (tester kit on with its 10,000,000 Scrap):
    - iPhone 14 held sideways (the one of section K), a mech with a cloak in the yard: the line below FIGHT is whole ("CLOAK READY"), also with a mech over the Power limit, and
      doesn't touch the weapon pictures.
    - Smallest iPhone (iPhone 7 or SE) held sideways, on foot in the hangar, with a part to save for: give yourself a level (on the server, by raising the attribute `XP` of the
      player far enough). The card stands right below the level, off Jump and FIGHT, and the part to save for comes back once the card goes.
    - A new player (`TesterKit` = `false`), PC: SKIP never stands on "WALK TO THE MARKER", not even in the first frames. In their first fight, once their only gun is shot off or
      taken off by script on the server: it is back at once and no line "NO GUNS LEFT" flashes.
59. **A Kingpin Crate opens as before** (tester kit on, PC): the film is in the code but switched off. Open one Kingpin Crate you have, twice: the short scene plays in the dock, SKIP
    ends it, the parts show, afterwards BUILD and CLIMB IN answer again. No line that starts with "The crate's film".

## M. With the new arena (one client, normal Play; not before the arena thread and the film are done)

Pull, build the code again (step 5). Start from the copy with the new arena, `everything-arena-2.rbxl`, that the arena thread made, not from the old map file.

60. **A long line below FIGHT** (iPhone 7 and iPhone 14 sideways, tester kit on): `PowerLimit` = 2500 on the player, on the client, in the mech in the hangar. The line stands there in two
    lines, whole: "TAKE PARTS OFF: 2,500 POWER AT MOST". It covers no button. Then without the limit: "CLOAK READY" is one line again.
61. **The closing arena on an upright iPhone 7:** in a match with bots, once inside and once outside the closing circle. Both lines of the warning are whole, also when they break, and
    the plate is as high as its words.
62. **A new player's first fight** (`TesterKit` = `false`, PC): walk to the marker, then stand still for 60 seconds while the target shoots. The mech rocks at no hit, never lies on its
    side, and after a lost leg it still walks. Then win the fight.

63. **Your own mech at the lowest graphics** (tester kit on, PC, 1920 x 1080). In Studio's settings, or with `settings().Rendering.QualityLevel` on the client, set level 1, then 2, 3 and 4, each
    with two mechs of your own: the usual walker of the round, and `yardgiant` (33 cubes tall). In the yard and in the arena, with the camera where the game puts it, and once zoomed out as far as it goes.
    One picture for each (`<mech>-<place>-<level>-<start or far>`). For each, the distance from the camera to the mech's middle, to the nearest and to the farthest corner of its
    box, and what is missing of it: nothing, the far half, all of it. The arena thread saw its own mech missing in two pictures at level 1 and doesn't know why. Put the level back to automatic
    afterwards.

64. **What Roblox still draws far away at level 1** (a try, nothing of it goes into the game). In the arena-2 copy in Play, camera set to Scriptable, about 200 studs over open ground, looking level
    over the sand with at least 4,000 studs free ahead. Run `far-boxes.client.luau` on the client. One picture at levels 1, 2 and 4. For each color and distance (400 to 4,000 studs):
    drawn or not. Red is a plain part, green a BoxHandleAdornment, blue a small SpecialMesh on a part of 2,048 studs, white like green but behind a wall (does it show through?). Also say how
    green and blue are lit next to red at 400 studs: flat color, shaded, does the haze of the sky cover them.
    Then, if green is drawn at 1,000 and farther: put 200 of them (`BoxHandleAdornment` of 20 studs, each on its own unseen part) into view at 1,000 studs, and read
    `game:GetService("Stats").RenderCPUFrameTime` and `SceneDrawcallCount` as the average of 5 seconds, with them and without, at level 1.

65. **Far mechs at level 1, with the new boxes.** `FarBox.mesh` in this folder isn't uploaded yet, so copy it into a folder `farbox` in the `content` folder of the Studio version that runs, and set
    `local MESH = "rbxasset://farbox/FarBox.mesh"` in `Client.FarMechs` of the local place only. Take the folder out again at the end. In the match, camera where the game puts it unless it says otherwise:
    - `yardgiant` as your own mech, level 1: the body has to show as a body now (joined blocks share big boxes, 12 for the body and 8 for legs and guns), not as loose cubes. At the start and
      zoomed out as far as it goes, one picture each, and one at the highest level zoomed out: no box may show outside of the blocks there. Same with `huge` and `cross` at level 1.
    - Bots at about 600, 1,000, 1,500 and 2,500 studs, level 1: drawn or not, one picture. Same picture at level 4 and at the highest level: does any box show outside of the real mech? Look
      closely at legs, guns and thin parts, from 460 to 700 studs away. Name each piece where one shows.
    - A cloaked mech beyond 500 studs stays hidden. A bot that loses parts and one that dies leave no box behind and none falls. `#workspace.Mechs:GetDescendants()` named FarBox after the match: 0 when
      nobody is far.
    - Cost: with 15 bots beyond 500 studs, `Stats.RenderCPUFrameTime`, `SceneDrawcallCount` and `HeartbeatTimeMs`, average of 5 seconds at level 1, with the boxes and with the folders taken out.
    - Own mech with its boxes on: it drives, turns and jumps as without them (speed over 5 seconds, both ways).

66. **Far boxes, last look.** Everything of step 65 passed on 2026-12-26 except two things, both changed since: `huge` at level 1 from 640 studs lost its top (now up to 64 boxes for the body), and
    the giant's legs were stubs (now one box each for thigh, shin and foot). Look at both at level 1, and once more at open legs at 500 studs at the highest level: no box may stand out.
    If the mesh is uploaded by then (`MESH` in `Client.FarMechs` isn't empty), use that one and nothing local.

## N. The Kingpin film for real, and the last looks (about 25 minutes, one client, normal Play, nothing else in Play on this PC)

**Steps 67 to 72 are OFF since 2026-12-26 06:00 UTC: Justin stopped the film, and it is switched off in the code. Do them only if I say that it ships after all. Steps 73 to 75 stay.**

Start from `everything-reh-d.rbxl`. Pull, `rojo build` (step 5), then `place.luau` with that file as the map and `everything-film.rbxl` as the new file. Open it.
17 GB of memory free before. Graphics level 21 for this window only.

67. **The film's models.** In Edit: `git show origin/tmp/crate-film-in:crate-film/in/upload/install-ready.luau`, run it whole, print what it returns. It has to say `KINGPIN MODELS IN: 268 meshes`.
    Write down its seconds and what was awkward: the same script runs in the shared place later. Save the file.
68. **Open a Kingpin Crate like a player** (tester kit on, 1920 x 1080 view). Server: `workspace:SetAttribute("FilmCrate", true)`. On foot in the hangar, MENU, Crates, open ONE Kingpin Crate you
    have. Never open a purchase window. The film plays, then the parts show. This very first
    opening is the only one with an empty cache, so its start time matters most. Keep every FILM and HITCH line. It has to start within 4 s. If it says "it never played", open the next one: that
    is a find, and the lines say how far it came.
69. **Record it once.** The same recorder as job 50 of the film (`crate-film/in/kit/record.ps1`, h264_nvenc, 60 pictures a second, only our own window, start after one quiet minute, delete the take if anything
    else shows or somebody uses the PC). Our window in front for the whole take. Start it, wait 2 s because
    the recorder stutters while it starts, then open a Kingpin Crate the same way. Keep the opening click and 3 s after the film. `film-real.mp4`, push at once.
70. **Skip in the middle:** open another one and skip at about 12 s. Afterwards: camera behind you, light and yard as before (FILM left everything as it was: true), BUILD and CLIMB IN answer, the menu opens. Picture.
    Once more, skipped in the black before it starts.
71. **All at once:** open several Kingpin Crates with one press. The film plays once, then all parts show.
72. **Phone:** stop, pick the iPhone 14 sideways, Play. The FILM line has to say `input Touch`. Open one: starts within 4 s, how much memory, one picture at 3, 9, 15 and 25 s. SKIP can be pressed.
    Then level 1 of the graphics on the PC view, one film, pictures at the same seconds: is anything missing (sky, crate, gate, gun, letters)?
73. **Driving in the yard:** does the light of a gate or of a tower jump while you drive away from it? Known: YardMast at 801 studs, YardTower 754, YardGateOver 710 to 1016 from the camera. Drive from the middle
    of the yard to the gate farthest away with the camera looking back, at level 21. Two pictures, just before and just after, of each piece that jumps. Would a player notice?
74. **Step 66** (far boxes), if the mesh isn't uploaded yet with the local one.
75. "CLOAK READY" below FIGHT on the iPhone 14 sideways, in a mech with a cloak that is loaded: whole and in one line.

Then close the window. Keep `everything-film.rbxl` (it is the newest test place now) and delete `everything-reh-d.rbxl` only if the new one opened and played well.

## O. What update 3 still has open (about 25 minutes, one client, normal Play)

`everything-reh-d.rbxl` as the map (step 5) and `everything-o.rbxl` as the new file. The far boxes need the local mesh as in step 65: `FarBox.mesh` into `content/farbox`, `MESH` in `Client.FarMechs` of this
file only, the folder out again at the end. Tester kit on, 1920 x 1080.

76. **The yard's light jumps** (step 73), before the match: drive the walker from the middle to the farthest gate, camera looking back, level 21, then once at level 3. For each piece that changes its light in one
    frame: name, distance from the camera, a picture before and after. Say honestly whether a player who isn't looking for it would notice.
77. **CLOAK READY** (step 75), iPhone 14 sideways, in the yard and in the hangar. In the hangar the line didn't show at all last time: is that so in the PC view too, and why (energy not full, not allowed to
    cloak there)?
78. **One whole match as `huge`, at level 1** (`FightSeconds` 200, 15 bots). Start and zoomed out: whole mech, no hole, nothing missing at the top (step 66). Drive, turn on the spot, jump and use the
    thrusters for a minute, once with the boxes and once with your own box folder taken out: same speed, same turning time, nothing shakes. Bots at about 1,500 and 2,500 studs: drawn. Watch the others after you are
    destroyed: rivals and their legs are whole there too.
79. **Losing pieces:** take a leg off a far bot and off your own mech by damage on the server (not by destroying the block), and two of a body's blocks. The boxes of the piece go in the same moment.
80. **A real cloaking part on a far bot** (a build with one through `GiveBuild` on a second mech, or give a bot's mech the part): cloaked, not one box may show at level 1.
81. **After the match:** which `FarBox` parts are left in `workspace`, and whose are they? Last time 38 stayed, 20 of them your own giant's. None may belong to a mech that is gone. Then a second match start: does
    the number grow from match to match?
82. Every `PACE OFF` line: the rule is new, it measures from the middle of what is left of a mech. Look at the bot at once if a line comes, is it really inside the ground?
83. `yardgiant` at level 1 in the yard, legs under its feet whole (step 66), and open legs at 500 studs at the highest level.

## P. Arena, hangar, all models and the newest code in one fresh file (about 100 minutes, half of it building)

The dress rehearsal of the save in the shared place: the same steps in the same order, in a local copy. Afterwards the looks 84 to 95. Maps 2 to 8, the quick crate openings and the
last sounds aren't in yet. They come on top of this file later, so keep it.

Your own window, a local file, script input only. Wait until mouse and keys have been quiet for 3 minutes, unless nobody has used the PC for longer. 20 GB free on C, 17 GB of memory free, at most one other
Studio window. If the maps' window is open and memory is short, do step 1 and wait for it.

1. **Without Studio.** `git fetch origin tmp/everything-round tmp/arena-place tmp/hangar-place tmp/flying-playtest tmp/cloaks-swap tmp/weak-swap-2`, `git archive` each into a fresh folder. Heads:
   arena 3f5b17fd or newer, hangar 0ac7e82b, weak swap c25dde98. The map file: `D:\projects\mp-weak-swap-2\base.rbxl`, copied to `everything-p-map.rbxl`, if its arena is still the OLD one around the hangar
   (`SoloYard.Arena` within 1,000 studs of the hangar's middle). If not, the copy of the game's place that the arena's test drive of tonight started from. Say which one you took and how many models
   `ServerStorage.PartModels` or `ReplicatedStorage.PartModels` holds.
2. **In Edit, in the order of the shared place,** each with its seconds and all of its lines, and Studio's memory at the highest point. On a WRONG line: write it down and stop there.
   - Arena: `ArenaPlace.rbxmx`, `workspace:SetAttribute("MechaArenaCopy", true)`, then `tmp-arena-place/JOB.md` steps 3 to 5, up to `ARENA OK, done`. About 17 minutes.
   - Hangar: `HangarPlace.rbxmx`, `MechaHangarCopy`, then `MechaHangar` = `build`, then `done`.
   - Only if they are missing in this file: 54 flying models (`BuildFlyingModels`) and 18 cloaks (`swap.luau`).
   - Weak swap 2 by its `SWAP.md`: `WEAK ok: 369 of 369 models`, `done.luau`, `PILOT done: 8 of 8 looks`.
   - `check-ids.luau` (2,697 names now), `loads.luau`, `strays.luau`. Every LOOK line and every line that doesn't load is a finding.
   - Write down the file's size in MB after saving: Roblox takes places up to 100 MB, and the shared place gets the same things.
   - Take the attributes of the jobs away, save as `everything-p-map.rbxl`, take the plugins out of the Plugins folder, close.
3. `rojo build default.project.json -o ../code.rbxl` in the folder of `tmp/everything-round`, then `lune run tmp/everything-round/place.luau ../everything-p-map.rbxl ../code.rbxl ../everything-p.rbxl`. If lune can't read a map
   that large, say so and put the code in with the way the arena's drive did it (`clean.luau`).
   Open `everything-p.rbxl`, highest graphics, pick the device in the emulator before each Play.

**Order of the looks:** PC first (92, 84, 90, 88, 89, 86, 94, 95), then the phones (85, 87, 91, 93). A whole match with bots goes along with 90 and 91.

84. **Far mechs on legs** (finds of section O): `hugegun` (new, `huge` with a cannon and two thrusters) and `yardgiant` at level 1, zoomed out, standing and walking: legs go from the body to the ground
    without gaps, no slits between the boxes of the body. A bot on two legs, one on spider legs and one on four legs at 600 and 1,000 studs, level 1. At the highest level at 500 studs: no dark bar stands
    out of a thigh, a shin or a foot, also while it walks.
85. **Buttons on a phone in the hangar:** iPhone 14 sideways, in a mech on its lift: no FIRE, no SPOT, no ability button. They come in the yard and when the fight starts, and go after the match. A finger that
    holds FIRE at the end of a match lets go.
86. **Not seen so far:** watching rivals after your own death with fights still going on (`FightSeconds` 300), thrusters that lift a giant (`hugegun`), the ability dial in a full PC window.

87. **After a lost fight on a phone:** iPhone 14 and Galaxy A06 sideways, let a Solo fight end after your own mech is destroyed: CLIMB IN stays away while the results are up and comes back afterwards
    (it covered CLOSES IN in version 456 of the shared place).
88. **The cursor in a mech** (PC window, our own window only, no invite is sent): press `/` for the chat, then Escape. Hold Left Alt, press INVITE, let go of Alt, close Roblox's window without inviting
    anyone. While the chat has the focus and while that window is open, `UserInputService.MouseBehavior` is `Default` and the cursor shows. After each it is `LockCenter` again.
89. **GET ALL with too little Scrap** (test Scrap only, no Robux): a copied build with two missing wheels and Scrap for one. Nothing is bought, the heading says how much is missing. With enough Scrap it buys both.
90. **A mech on wheels through every lift the test uses, Spawn08 among them** (Danny's agent once lost the 3D view there in a hidden capture): the arena shows on the way down and in the fight, in an open window.
91. **Signs over the places of the arena** (once the arena is in): iPhone 14 and Galaxy A06 sideways with three and with six kinds of weapons, and a PC. No sign lies behind the weapons, the score, the
    list of kills or a button, and none within a thumb's width of the crosshair, also while you aim up at a flyer. Turn the view slowly once around: signs go and come without flickering.
92. **The yard under the new skies** (once the arena is in): first minute after joining and after a match, on the ground and from the hangar's door. Bright, no black shade, stones around the pilot lie on the ground.
93. **A crate's offers on a small phone** (Galaxy A06 sideways and iPhone 7 upright): shop, CRATES, Rustbox, scroll to the end. GOOD, BETTER and the third name are whole, the green ribbon starts below the name,
    BEST stands whole in its strip. No purchase window gets opened.
94. **The arena's last fixes in a fresh build:** from the ground and in the air: loose boulders at most 31 studs high that the biggest mech walks over, no hill behind the stadium that hangs in the air, and the
    crushed cars as bright as in the arena's pictures. On a sign: also none behind Roblox's own buttons at the top left.
95. **A mech without legs:** shoot or script all legs off a bot in the arena, and off your own mech. The lowest block that is left lies on the ground, nothing of it is under the ground, and the camera stays above the ground.
    (The arena's drive saw a bot's PrimaryPart 9 studs under the ground. That alone is fine, because the PrimaryPart is only the middle.)

96. **The list of missing parts** (code newer than 9a0ebe5d): with a copied build that misses parts, the list shows while the part list is closed, goes when PARTS or PAINT opens, and comes back when it closes.
    PC and Galaxy A06 sideways.
97. **Ground on the way** (e287): drive a fast mech, no script for the loading point, from lift 32 through x 17,450 to 17,600, z -2,770 to -2,620, and once across the whole arena. At no moment does ground
    within 500 studs of the mech stay a dark hole for more than about a second. Also with the emulator's phone at graphics level 1.

98. **Lifts on their places** (code with "One blocked place no longer brings lifts up"): two matches with 16 squads. Every lift stands on one of the 32 marked places, inside its steel frame, none on the fallen
    giant or a wreck. Print each lift's height and the distance to the closest `LiftPad`.

99. **The five phone fixes**, on the iPhone 14 on its side and one on the Galaxy A06: BEST stands on the best crate offer; no place's sign lies behind the red
    or yellow closing warning, KNOCKED OVER or the alerts, none closer than 48 pixels to the crosshair's middle or on the energy number; after a match with a reward CLIMB IN
    comes only once the reward is closed; ADMIN doesn't cover the closing warning.

100. **KNOCKED OVER outside the arena**, Galaxy A06 with six kinds of weapons and iPhone 14 with four, `TipWait` held at 0 as in look 99: the red warning stands left of KNOCKED OVER and
    covers neither it nor the weapons, the crosshair or the Power, and ADMIN covers no part of GET UP.

101. **A flyer under a sloped roof** (code with "A flying mech doesn't stick to a sloped roof"), thrusters that push up, jump held the whole time, script input only. Write down the speed every
    half second. (a) Fly forward under the arena's dome where it slopes, then under any flat piece, such as a part of 600 x 20 x 600 studs that you put 300 studs over the ground in Play: the mech keeps
    at least 80% of its full speed and doesn't shake (the height changes by less than 2 studs from one half second to the next). (b) Past the edge of that piece, jump still held: it rises again within half a
    second. (c) In the open: take off, rise, let go and hold the height, land. Once each with thrusters, rotors and wings. Compare the rise speed and the held height with the code before (7d7de3fe): the same
    within 5%. If anything fails, say which part and how.

## Q. The same file again with the last arena package (about 65 minutes, 45 of them building)

Everything of section P stays as it is, with three differences:

1. Arena package 126b6386 on `tmp/arena-place`: the first arena's new far view, and 80 boulders that stand 1 to 52 studs lower. Start from the same `base.rbxl` as in section P and do the
   steps 1 to 3 again, into new files: `everything-q-map.rbxl`, `everything-q.rbxl`. Hangar and weak swap as before. Each step's seconds, all of its lines, the size in MB.
2. The code is `tmp/everything-round` with d66008ad in it. The far mech box has its ID now, so no local `.mesh` file and no attribute stands in for it.
3. Once Q passed, delete `everything-p-map.rbxl`, `everything-p.rbxl` and `everything-p-test.rbxl`. You made them, and Q replaces them. Keep `everything-p\map-before.rbxl`: that is the file
   to start from. `mp-weak-swap-2\base.rbxl` has a test arena in it, and the plugin refuses it.

102. **The fallen giant from far away**, graphics level 1, from the lifts about 1,300 and 1,500 studs away and from the air: it reads as a lying mech with a clean outline, not as crumpled foil, and it
     doesn't jump in size or place where the near model takes over. Its picture came back as 1024 x 1024 when it was checked, so say whether it looks blurred at 1,300 studs. Compare with
     `robocraft-map/arena-tested/giant-lowest-graphics-before-after.jpg` in the project folder. Levels 3 and 10 from the same places, and the frame rate at level 1 for 20 seconds.
103. **Boulders:** a slow flight around the arena, highest graphics. No boulder's edge hangs in the air with light under it, none is so deep that only a crumb shows, and all 32 lifts are free.
104. **Far mechs with the uploaded box:** level 1, Play, a bot at 600, 1,000 and 2,000 studs is there as boxes in its colors, and your own giant (`yardgiant`) shows its body to its pilot. The box
     loads (`ContentProvider`, no line in Output that names 113408896643110). At level 10 no box is seen.

**Looks 105 to 107 came later** (2026-12-27, 19:35 UTC): the code needs f2e145eb in it (quick crate openings and the 54 new sounds). If `everything-q.rbxl` is built already, only step 3
of section P comes again, without Studio.

105. **Quick crate openings,** no Robux, test crates only: each of the six crates once on the PC, the Kingpin once skipped in the middle, ten Rustboxes at once. iPhone 14 upright and on its side,
     one Kingpin each: the crate stays inside the picture (it stands farther away on an upright phone now, which nobody has seen), the grade's name and the part don't lie over each other. After
     each: the hangar is as bright as before, no blur, the camera follows the pilot again, CLIMB IN is back, `Workspace.Terrain` has no attachment named Bolt or CratePrize left. Once with Reduced
     Motion on (`GuiService` in the emulator, or skip it and say so).
106. **Every sound loads:** for each file in `Shared.SoundFiles` a Sound with that ID gets `IsLoaded` = true within 20 seconds, no red line in Output. Six were still in Roblox's review at 19:03 UTC:
     93166709075315, 115098849409008, 126015389525445, 94990065009712, 83964251010048, 97536399429892. The new countdown 86296477342410 was still in review at 20:26 UTC. List what doesn't load. One match with bots: music plays from the launch to the end
     (`Arena` is playing in the SoundGroup Music, silent in the hangar), and the slider Music in the settings turns it down.
107. **Silent menus:** hover and press ten buttons, open and close shop, settings and awards: no Sound starts (`Sound.Played` under SoundService and the screens).

## R. Dry Dock with the game's code (about 60 minutes), then what section Q has left

Code: this branch with 4bbfb3bd in it. Local files only, no upload, no shared place, no publishing.

**Without Studio, first of all:**

1. `lune run tmp/everything-round/pillar.luau D:\projects\mp-test-place\dry-dock\dry-dock.rbxl ..\dry-dock-2.rbxl` prints `pillar 1` or more.
2. The two files of the private test game, by section 1 of `tmp-test-game/JOB.md` on `tmp/test-game-2` (322ad430 or newer): `test-hangar.rbxl` from `everything-q-map.rbxl`, `test-drydock.rbxl` from
   `dry-dock-2.rbxl`. Both sizes. Delete the old two from this morning (you made them). Read back from each file: `Join` in ReplicatedFirst, the arena's Map, and the line of the roof fix. Report these
   two right away, before any Studio window: Justin publishes them.
3. `place.luau` of this branch with `dry-dock-2.rbxl` into `dry-dock-test.rbxl`, and with `everything-q-map.rbxl` into a new `everything-q-test.rbxl` with the new countdown.

**In Studio, `dry-dock-test.rbxl`, highest graphics first:**

108. **A whole match on Dry Dock with 15 bots:** the loading screen names Dry Dock and shows its picture. All 32 lifts come up on their places, none into a rock, a hall or a tank. Bots drive, find each
     other and shoot, and none stands stuck for more than 20 seconds (write down each one's way every 10 seconds). Signs over the ten places. The dome closes. Results, back into the hangar. A second match
     rolls the ten places anew. `strays.luau` and `loads.luau` once on this file.
109. **As a player:** drive a small mech, a `huge` and `yardgiant` from three lifts through the arch, the biggest hall, over the salt and up one slope: nobody gets stuck, falls through or hangs in the air.
     Halls, tanks and small things that only show up in Play stand on the ground. A flyer against the dome and over the cliffs.
110. **Weak devices:** level 1 from lift 24, camera at (210.5, 175, 1599.7) looking at the arch near (0, 0): the pillar right of the arch is one piece, no sky between foot and head. One picture. Then the
     iPhone 14 on its side at level 1, one minute of driving. Frame rate for 30 seconds each: level 10 and level 1 in the fight, and beside it The Mechyard the same way.

**Then in `everything-q-test.rbxl`:** 102, 104, the flight of 103 with the boulder at 15557 / 1668, the iPhone and Reduced Motion part of 105, the music part of 106, and whether 86296477342410 (the new
countdown) loads and is through Roblox's review.

## Report

After A, after B and after C: what matched, what didn't, each red error with its script and line, what you skipped, and free memory before and in Play. For each thing
that looks wrong: what a player sees, a picture, and how to see it again. Push the lines and pictures (`.jpg`) to `tmp-everything-round/` on your branch, no names of
people, no IDs, no tokens. Close only your window.

Last step of every job: delete the temporary files that this job made itself, once its results are pushed (older copies of the place, raw pictures, logs, test folders in Studio's
`content`). List them with their sizes first. Keep backups, the newest test place and what is needed to build it again. Never touch files of earlier jobs or other threads.
