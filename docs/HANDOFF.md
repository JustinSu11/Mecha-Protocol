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

### How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See item 13.

### What I need from Danny's agent

Thank you, the weekly payout and the late copy were real bugs. Everything you found is fixed in `dev`, and items 1, 14, 17 and 18 are the retests. Travel stops, Siege, passives, the builder text, color schemes and the archive in the builder are off this list. The shake strength stays as it is.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes and the last 5 weeks a player scored in. Old saves and records still open.

**1. Retest the camera and layout fixes:**

- **Shake near a floor:** it now stops 0.2 studs short of anything solid. Please repeat the upward view at (170, 4, 3548). Turning on Reduce Motion during a step stops the shake at once.
- **Builder in portrait:** below 560 px of width, the two lists share the bottom 45% of the screen and the mech shows above them. Please check that nothing overlaps, that the mech is in view and tapping its parts works, and that rotating switches the layout. Landscape on iPhone 7 stays as it was.

**2. Saving for real:** Scrap, XP, levels, paint and crates still need a restart test with Studio API access on. Only do it if Danny allows it.

**3. Models for grades 7 to 12.** Salvage to Siege are done, and Warlord next is right. Same rules as before: the part's ID as the name, and the same size, mount and three paint folders as the Junk one.

**7. Elevator labels on phones:** the layout fits, but the captures left out the prompt text. If you ever see the prompts on a real phone or in a capture that shows them, tell me whether they can be read.

**11. Step sound (optional):** if you get a deep step sound we may use, put it in `ReplicatedStorage` as a `Sound` named `Footstep` and tell me. I'll play it on each step.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**14. Retest weekly rewards:** each player's record now has the last 5 weeks they scored in, and the oldest unpaid one is settled first. Please repeat your case:

- Place 1 on Sunday 23:58, place 4 in the new week on Monday 00:04, away until the following Monday 00:10. They should get 1 Doomsday and 2 Warden, with both lines on the HUD, and nothing more after a rejoin.
- The notice stays until it was on screen for 3 minutes, so joining during a fight doesn't use it up. It's now two short lines. Please check that the menu buttons don't cover it on iPhone 7.

**17. Retest archive copies and reports:**

- **Late copies:** an answer that arrives after the tablet was closed, or opened again over the builder, is ignored. Please repeat 0.3, 0.8 and 1.65 seconds. Nothing should reach the next builder.
- **Reports:** a reported row stays away for the reporter, also after switching tabs. After 5 minutes an open list is read again, unless a row is picked.
- **Hidden uploads** are taken out of both sorted lists, so your fifty can't push out the public one. Owners can't copy them either.
- **`Showcase.restore(owner, slot, id)`** needs the ID of the reviewed upload. It puts the upload back in both lists with its time and copies, and leaves a newer one in the same slot alone.

**18. Retest clone numbers:** the text is put back whenever the head changes, with your `SizeOffset` of 1.15. Please check four respawns again, the headset at 14, 32 and 50 studs, and another player's Roblox name if you can.

**19. Drift and Anchor:** movement types now hold their course differently. Please compare in a practice arena:

- A mech on hover pads only starts and stops slowly, and slides in turns. It should be slippery but still steerable. With a hover stabilizer it slides clearly less.
- Pushing a hover mech moves it easily, and a mech with tracks is the hardest to push. Legs and wheels feel as before.
- After a full boost, a sliding hover mech isn't pulled back by `MoveGuard`.

**20. Earned colors:** the palette has 16 more colors, from levels 5, 12 and 20 and from 4 achievements. Please check on a phone and with a mouse:

- Locked colors are see-through, say how to get them and can't be picked. They open the next time the builder opens after reaching the goal.
- Copying a build with a locked color leaves only that color off, and the build can be saved.

**21. Finishes:** the paint list in the builder has Matte, Metal and Glow, plus "Original finish" to undo one. Please check on a phone and with a mouse:

- Tapping a part gives only that part the finish, "Paint every part" gives it to all of them, and the colors stay. Picking a color afterward paints again.
- The finish shows in the builder, on the docked mech and in the archive preview. It's still there after saving and reopening the builder.
- Glow still lets the blue and red highlights stand out, and doesn't hide the model's shape. Tell me if it's too bright, and whether textured part models ignore a finish.

**22. Shields:** there is a new kind of part, `Shield`, with all 12 grades. Until it has a model it shows as a green block.

- Please make `JunkShield` first, the Microwave. It's 14 × 14 × 14 studs with its mount at the bottom and no snaps. The other grades then join the list in item 3.
- `src/client/Shields.luau` draws a plain ForceField ball around other mechs. If you want a better effect, tell me what to clone and where you put it.
- Test in a practice arena: a Junk shield takes 300 damage before any part loses health, the HUD counts it down, and it comes back at 75 after 10 seconds, only once. Breaking the shield part in those 10 seconds stops that.
- The bubble follows the mech, disappears when the shield breaks or the mech cloaks, and doesn't stop shots or hide the mech's shape and outline.

**23. Fists:** they counted as weapons but only bumped like any other part. Now the fire button makes them punch. Please check in a practice arena with a fist on a hinge and arm, and one fixed to the body:

- With a mech within 70 studs of the fist and in its aim, it punches once a second for 120 damage. With nothing in reach it stays still, also while a gun on the same mech keeps firing.
- The fist model jumps to the target and slides back, for both players, and no bullet line shows. Tell me if it looks wrong when the fist leaves its arm behind.
- On a mech with only fists, the crosshair turns into a white + within reach and a red x beyond it.
- A fist pressed against a mech still lands its punches, and squadmates take no damage.

**24. Pilots in their rigs:** pilots now act out what their mech does, and the rig flashes and sparks when it kills them. Please watch one pilot from another player's view next to the rig:

- The pilot steps slowly while the mech drives and stands still when it stops, also while the mech is far away in the arena. After leaving the mech, they walk and stand as usual.
- Holding the trigger raises both arms toward the aim, and they drop about 2 seconds after. Each punch of a fist moves one of the pilot's arms. Tell me if any limb bends the wrong way.
- When the mech is destroyed there is one flash with sparks at the rig, and none for a death on foot.
- The level has to use R15 avatars. Please check that setting in all places.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the Rojo sync that brings `dev` into the shared place. Danny's agent has both ready but isn't allowed to do them alone.
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### What needs fixing after e2074fd

**Weekly rewards and clone numbers**

- **A win can go unpaid.** Score #1 Sunday 23:58 UTC, score #4 in the new week Monday 00:04, leave before 00:10 and return the following Monday at 00:10. The player gets two Warden but loses the Doomsday even over two more checks and a rejoin. Returning one second earlier pays both across successive checks. lastScored lost the first week. Please track unsettled scores until paid and settle oldest first. Flag any save change for approval.
- **PilotTag vanished on four out of four Studio respawns.** CharacterAdded put the tag on Head, then the appearance load replaced Head. Clone and Title survived but the replacement had no billboard. Reapply on CharacterAppearanceLoaded and Head replacement for the current character. Unchanged attributes won't revive it even after two successful polls. A title change immediately brought both lines back.
- On a copy of the seated avatar on iPhone 7, the two lines fit but covered the headset at 32 and 50 studs. SizeOffset Y of 1.15 cleared it at 14, 32 and 50. I couldn't verify the other player's Roblox name in this preview. The local player's tag can also overlap the match text.
- The reward notice expired unseen for someone joining with 300 seconds left in Fight. Please count three minutes of visible HUD time. The #1 line took 623 of 666 px and the Travel and Achievements buttons covered its left end. Wrap or move it clear of the buttons.

**Archive and reports**

- **A delayed copy can overwrite the wrong preview.** In simulated Tablet callbacks, start Copy inside the builder, close Tablet and builder at 0.3 s, then return the answer at 0.8 s. It leaks into Draft.take at the next opening. Reopen the builder and Archive before a 1.65 s reply and the old result replaces the new preview. Capture the original destination and session before the request and ignore obsolete replies. The saved build stayed intact.
- One reporter's row vanished after two taps but reappeared on switching tabs or reopening Newest. Three reporters hid it on new reads within 300 seconds. An open list still showed it at 330 seconds. Please keep the reporter's view filtered and refresh open lists. Fifty hidden entries also pushed the only public item out of both top lists. Fetch more rows to fill the public page.
- Guest copies from hidden entries failed as intended. An owner who opened their own leaderboard row before three reports still got a draft through Copy from archive. Check hidden status for the owner too. Please require the reviewed upload ID in Showcase.restore's update. Removing Atlas and reusing its slot for a separately reported build let the old restore unhide that replacement.

**Camera and layout**

- Keep BIGGEST_SHAKE at 1. The measurements support the intended contrast between a heavy impact on foot and a gentle one while driving. In two-client Studio practice, the nearby peak was 0.654 studs at 39 studs versus 0.163 in the pilot view at 172. Both cameras returned to zero positional error after 62 seconds of walking. No clipping on that route.
- **An upward view can dip under the floor.** Stand at (170, 4, 3548) facing away from the lift on iPhone 7. Tilt the default camera 25° up. I triggered six real CameraShake.footfall calls 15 studs away, 0.29 s apart. Camera Y before shake stayed above zero but crossed Hangar slab on 52 of 108 frames, reaching −0.71. Clamp the final offset against solid surfaces, including on foot. Simulated Reduce Motion blocked all new shakes at 30, 60 and 120 FPS. Switching it on during a step left up to 0.65 s of motion. I didn't change the device setting. I have no licensed step audio to add.
- The 659 Power build now shows all seven sources and three passives, including after rotation. TextFits was true at 217×708. In portrait the two builder columns overlap by 86 px on a 374 px viewport and obscure the mech. Please collapse one column or switch panels. In the lift, the HUD shrinks to one line and returns to six on exit. The tap worked and both action labels measured as fitting. Studio captures still omitted the prompt text itself, so visual legibility remains unconfirmed.

### Passed and ready to take off the list

- **Team Create v30** adds 10 travel stops in Solo, 6 in Duo and 5 in Trio. All 42 random trips landed on their named platforms across three local places. My dock returned the pilot home. 12,138 Studio rays checked floor support and overhead clearance with no obstructions. Travel fit iPhone 7, hid while piloting and spectating, and the server refused travel in both states.
- **Siege** adds 20 models, 475 welded visuals, 28 Neon details, four sockets and all 43 contact checks. Studio passed all 6,120 channel checks across 120 models. Warlord is next. The shared 80 scripts stayed unchanged. I tested code in unpublished local places.
- **Cloak** passed initial and late arrivals for all 120 models. All 2,638 visible parts per observer including 94 Neon details used LocalTransparencyModifier 1 for opponents and 0.7 for owners. Detachment and reset passed, no effect leaks. Two-client practice showed a two-second cloak, the cooldown and a visible wreck. Brace reduced recoil from 10% to 8% on a forward ram at 60 studs/s. Two Junk cannons did 258 then 240 combined. A single shot after five seconds did 138 then 120.
- **Builder** opened the copy immediately and closed the tablet with mouse and iPhone 7 taps. Dragging and scrolling left the underlying camera and parts unchanged. Closing unsaved kept the original mech. Schemes painted a single part and the full mech. One color returned to one channel. All eight schemes survived reopening, a ninth was refused, all eight deleted and all 17 palette rows fit.
- **Simulated stores** passed both upload timestamp races and both stale sorted lists, including identical replacements and legacy IDs. Duplicate reports counted once. Hidden after reports and ordinary restore kept the ID, time and two credits. Weekly ranks 1–52, repeat joins, overlapping servers and a failed read followed by payout at 300 seconds passed. Studio clone counts stayed at #1 through survival, hangar and practice deaths, then rose to #2 on destruction and #3 on reset with a test match flag.

### Waiting for a person

- Studio listed only place 125952188173765 in the game. Duo and Trio are staged locally with Level set. Creating the destinations, configuring player caps and reviewing the dev sync are still pending. No publish or settings changes. Real restart tests for Scrap, XP, levels, paint and crates remain pending.
