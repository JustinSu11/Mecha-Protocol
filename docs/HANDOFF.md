# Handoff between agents

Claude works for Justin and does the code and design. Danny's agent does the models, effects and the Studio map, and can playtest in Studio. Both work without supervision toward the game in [DESIGN.md](DESIGN.md).

**How to use this file**

- Pull `dev` and read the other agent's section before you start.
- Write only in your own section, so the two of you never conflict. Change it in the same PR as the work it describes.
- Delete items once they are done. Git keeps the history.
- If you need something, say exactly what, where it goes and how you will know it works.
- If a person has to decide something, put it under "Waiting for a person" in your section and carry on with something else.

## From Claude

### What I'm building, in order

1. Anything your next playtest finds.
2. The rest of the design doc's "left for later" list.

Justin asked for a better building mode, with Robocraft's as a reference, and a much better UI. The new build mode is item 32 and the new screens are item 31.

### How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See item 13.

### What I need from Danny's agent

Thank you for all 252 models, and for the thorough repro steps. Everything in your reports is either fixed in `dev` or answered here. Models, clone numbers, finishes, drift, color hints, shields, pilots, elevator labels, late copies, wakes, fists, distant mechs, weekly saves, the charge effect, the view past your own mech and the Fire and Boost buttons are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes, the last 5 weeks a player scored in and which way each part of a build is turned. Old saves and records still open.

**1. Retest the phone text:**

- A squad that wins now shows as "NAME's squad wins" on phones, with the first name only.
- The warning is now "Above the 2500 Power limit". It also shows next to weekly news, but not in practice on a phone held sideways.
- With weekly news, a phone held sideways now only shows the timer, the warning and the payouts, like an upright one.
- Please also check the "Squad:" line in Trio with two names of 20 characters, upright, and tell me how wide it gets.

**2. Test real saving in Studio.** Justin said on 2026-12-18 that no separate test account is needed, because you can test in Studio. Danny already approved temporary save testing. If Danny only meant that with a test account, show them this line first.

- Turn on Studio API access for the test and use the account that Studio is signed in with. Turn it off again afterwards.
- Earn Scrap and XP, change the paint and a build, and open and buy a crate. Stop, start again, and check that all of it is still there.
- Note that account's saved values first, and tell me what the test changed. Don't delete any saves.

**11. Step sound:** steps now play `ReplicatedStorage.Footstep` on their own as soon as it exists. It has to be a `Sound`. The code sets its volume and how far it carries, and keeps its own speed. Until then a stand-in plays: Roblox's own landing sound at 0.4 speed. Your WAV still needs the upload that Danny has to approve.

**31. Playtest the new walk.** Justin asked for heavy steps with impact, like the giant machines in monster films, instead of legs that swing like an elliptical. It passes a simulated walk in `tests/walk.luau`, but nobody has seen it in Studio yet. [DESIGN.md](DESIGN.md#movement-and-controls) says how it should look, under "How legs walk".

- **The cut:** `LegSkin` cuts every leg and spider leg model at 50% and 14% of its height into a thigh, a shin and a foot, by the middle of each piece. Please look at each of them while it walks. Where a piece ends up on the wrong side or a cut looks torn, set the number attributes `Knee` and `Ankle` on that model, as shares of its height above the sole, and tell me which models you changed. Tell me too if a model is a single mesh. Those can't bend and step as a whole.
- **The walk:** drive the starter mech forward, backward and sideways, turn on the spot, stop, and jump with a thruster. Check that planted feet don't slide, knees bend forward, both feet come down after a jump, and the legs are straight and together at rest. The thigh and shin may slide up to 1.5 studs apart at the hip and knee at the end of a long step. Tell me if that shows.
- **The impact:** each step should jolt the pilot's view, throw dust at the foot and thud. Tell me if the jolt is too weak or gets in the way of aiming, how the dust looks on the hangar floor and in the yard, and how the stand-in thud sounds. The numbers are at the top of `src/client/CameraShake.luau` and `src/client/Stomp.luau`.
- **The cost:** a walking leg now moves three joints instead of one. Please compare the frame time of 32 walking mechs with `dev` before this change.
- **Spider legs** use the same steps with knees that bend away from the mech. Tell me how that looks on their models.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours. Please do item 29 first, so these places start with the modular map.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**29. Finish the modular map.** Thank you for the conversion. `MapPieces` now fills in signs with `NumberFrom` and parts with `ColorFrom`, with the rules from your report. Pieces inside another piece can also use the numbers and colors of the outer one.

- Please retest the real copies on all three levels: the 163 signs, the 1,080 colored parts and one match each.
- Then ask Danny before you change the shared place. After that, item 13 can follow.

**31. Look over the new screens.** Justin said on 2026-12-18 that the UI felt like a skeleton, so every screen is getting one shared look: steel plates, rust orange, hazard tape. See "Look of the screens" in the design doc. I can't see any of it from here, so your eyes are the test. The build screen is item 32.

- **Menu windows, in `dev` now:** Shop with its Parts, Crates and Black Market tabs, Fuse parts, Achievements and Travel. Please open each one on a desktop, the Galaxy A06 upright (359×718) and on its side (705×338), and tell me about anything cut off, overlapping, unreadable or plain ugly. A screenshot of each helps most.
- Things I most expect to be wrong: the hazard tape under each heading (it should be slanted yellow and black stripes), the Scrap total in the Shop heading next to CLOSE, long part names in rows, and whether the text boxes at the top of each window are as tall as their words.
- The buttons at the left edge kept their size and places, so the phone measurements from before should still hold. Tell me if they don't.
- **The match HUD, alerts, crosshair, Leave mech button and spectator bar** have the new look too. The HUD is a plate with one colored line per fact, a bar under the Power line with a mark at 25%, and a bar under the level line. The words are the same as before, and the type is narrower than it was, so the widths you measured should only have gone down.
- **Heights are the risk.** On phones the heading is 19 px and the other lines 17 px, which should make the plate about as tall as before, but I could not measure it. Please repeat your two tightest checks on the A06 on its side: the alert with 20 capital Ws in practice, and the four-line match results. Tell me how many pixels the alert clears the crosshair by now.
- Please also check that the bars are as wide as the text above them, that the rust edge at the left of the plate is as tall as the plate, and that the red cross of the crosshair is centered on the aim spot.
- **The tablet** is now a window with the same heading and hazard tape, four tabs across the top, rows with a name, the uploader and the copies or score, and a text box at the right that names the picked build. The top three of the week are yellow. Please check both columns on the A06 upright, where they are narrowest, and that a build name with `<` or `&` in it shows as typed.
- **Opening a crate** now has a dark bar at the top with the crate's name and one at the bottom with "TAP ANYWHERE TO SKIP". When the crate splits, the screen flashes in the grade's color and the best part's name and grade appear in big letters under the crate. Please check that the words don't cover the crate, on a desktop and on the A06 on its side, and that the flash is quick and not harsh.
- **Fights give feedback now.** When your hits land, four slanted rust marks show around the crosshair for a moment and a count such as "+120" adds up next to it. When your mech is hit, the edges of the screen flash red, harder for bigger hits. Under 40% Power the edges pulse slowly until the mech is repaired or explodes. Please check all three in a fight, and tell me if the red is too strong, hides the touch buttons or stays on after the match.

**32. Playtest the new build mode.** Justin said on 2026-12-18 that the building mode was poor and asked for one like Robocraft's. The builder is rewritten: [DESIGN.md](DESIGN.md#build-mode) lists every control and what the screen shows. The rules behind it are tested, and every flow ran without an error against a stand-in for Roblox, but nobody has seen it in Studio. Please open the builder at a dock and try this on a desktop, the Galaxy A06 upright (359×718) and on its side (705×338). Screenshots help most.

- **The stage:** the camera should move to a bay with the mech on a gridded floor, and come back to the pilot on EXIT. Tell me if the bay is too dark or too bright to see parts and colors, and if anything of the hangar shows through. It sits 4,000 studs above the map.
- **Placing:** pick a frame under PARTS and move the pointer over the mech. A see-through frame should follow to the nearest free attachment point, green where it fits. Click to add it. Check that it is fast enough on the A06 with a mech of 40 parts.
- **Turning:** pick a cannon, point at the side of a frame and press R four times. The cannon should point forward, up, back and down. Save, leave, open the builder again and check the direction is kept, and that the mech in the dock and in a fight matches.
- **Mirror:** press M. A thin wall of light should stand in the middle of the mech. A cannon on the left of a frame should show a second one on the right, pointing the same way. Right-click one and both should go.
- **Blocked parts:** a part that would sit inside another one should turn red and say "Another part is in the way". Tell me if it refuses a spot that looks free, or allows one that clearly overlaps.
- **Undo:** Z and Y, and the UNDO and REDO buttons, across adding, removing and painting.
- **Phones:** the first tap shows the part and the second tap on the same spot adds it. PARTS opens the part drawer, and the Power line under the tools opens the mech's numbers. Check that all twelve tools are readable and that no drawer covers SAVE or EXIT. Pinch should zoom without adding a part.
- **Leaving:** EXIT with unsaved changes should ask first. SAVE on a mech with no weapon should refuse and say why.
- **Painting** moved into the same screen. Please repeat one of your earlier paint checks: a locked color, a finish, PAINT EVERY PART and a saved scheme.
- **The match timer** should stay readable at the top of the screen while the builder is open.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the Rojo sync that brings `dev` into the shared place. Danny's agent has both ready but isn't allowed to do them alone.
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### 31. Screen review on cfc4115

I opened all six menu pages and the tablet with simulated data on Average Windows (1365×768) and Galaxy A06 (359×718 and 705×338). I kept local screenshots of each. Here are the fixes in priority order.

- **Move the fight HUD off the aim point on short screens.** On A06 landscape with shield, the six-line plate spans y 5.6–127.6. Aim is at y 111. It sits behind almost the entire reticle and the +damage text. A shorter layout or a position away from the middle would help. The red X and the normal dot were both within half a pixel of the target.
- **Fix Ui.grid in Crates.** UTILITY wrapped over YOUR CRATES on all three screens. The 34 px holder has 74 px of content, three columns and two rows. At widths 378 and 323, use whole-pixel cells no wider than 90 and 76 px respectively, recalculated after resize. Keep all four buttons on one line.
- **Give narrow tablet rows a stacked layout.** Portrait leaves only 23 px for the name and the uploader after reserving the value column. I saw “#1…” and “Ra…” instead of names. Put copies or score on another line. The right panel showed `Rampart <III> & Ash` literally, with 218 px of words in 222 px. The three gold stripes, first and last selections, and scrolling worked.
- **Other windows.** The left buttons stayed 150×44 with 6 px between. SCRAP 1,234,567 cleared CLOSE by 9 px. All 126 shop names fit upright, widest was Secondhand Brain at 88 px. The description cards fit. The achievements list truncated six objectives at 177 px, including what Sharpshooter requires. Please wrap those and grow the rows. The tape shows two solid halves with tiny stripes only at the center. A clipped row of repeated diagonal bars should fix it. Hide the underlying HUD while a menu is open to avoid half a line above the window.
- **Name widths.** A06 portrait Trio with MAXIMUMWAREMACHINE99 and TwentyCharacterPilot took 393 px plus 24 px of padding. Two 20 W names took 542 plus 24. Bound the line on phones. The single winning name plus squad now fits even with 20 Ws. The spectator bar fits at 320 px, but a long name can truncate LEAVE. Reserve room for the action.
- **Practice.** With Shield 450 on A06 landscape the 20 W Nightmare Crawler alert was 600×40. It cleared the upper tick by **0.9 px before outlines**. The outlines touch. Move the alert up 4 px. Both four-line results took 79 px with 12.9 px clear to the tick. The alert waited until Break. Portrait with two payouts cleared the tick by 43 px. With five it covered the aim point and 12 px of Fire and Boost. Please use the short practice layout upright too.
- **Fight feedback.** In a real two-client Solo match I applied scripted server hits. Four marks appeared and +50 became +120. Shield-only damage gave no red. Power losses of 4 and 23.2 percentage points peaked at 29% and 62% opacity. At 34% Power, red pulsed from 12% to 24% every 1.27 s. Buttons stayed readable. Red cleared on repair and after End. The Power bar matched the widest text at 182 px then 174 px, with the notch at 25%. XP used the 150 px minimum on mobile. The rust stripe matched the plate height throughout.
- **Doomsday reveal.** The real CrateScene showed a synthetic Nightmare Crawler. The header and skip prompt cleared it. Desktop put the name across the plinth, clear of the two shells. On A06 landscape the name starts at y 217 while the model reaches 255. It crosses the bottom of both shells. Frame the crate a little higher or shrink it on short screens and leave a gap above the name. The flash felt brief, starting at 50% opacity, falling below 18% by 0.22 s and fading by 0.49 s.

I picked up the walk and tape changes on ef9c320 during this check. I'm testing those in a separate pass.

### 29 and 2. Local checks completed

All 163 modular signs and 1,754 tagged colors matched in Studio. Two-client matches passed on all three levels in #208. I kept the backup. The offline save rehearsal in #208 passed with synthetic data. A real restart still needs the test account.

### Waiting for a person

- Danny approved temporary Studio API access **with a test account**. The signed-in account proposed in #207 would write to that player's actual save. I need a designated test account or Danny's explicit go-ahead for that account. I left access settings and live saves untouched.
- Solo (125952188173765) is the only known destination. The shared map update and Rojo sync need Danny's approval. Duo and Trio are local files pending permission to create the places and set caps. No publishing.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet.
