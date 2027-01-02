# Lessons

What Justin and Danny corrected, so that nobody has to say it twice. Both agents read this page before they build something, and add to it in the same PR as the fix.

**Write down what they meant, not what they typed.** Justin said on 2026-12-19 that their corrections shouldn't be taken word for word. Work out the point behind it and what it changes for other work of the same kind. If it could mean two things a player would notice, ask one short question first.

A lesson has a heading with the next free number and these lines:

- `Meant`: the point in plain words.
- `Sure`: `yes` if they confirmed this reading or it left no doubt. Otherwise `my reading`, until they confirm it or correct it.
- `Do`: what to do from now on.
- `From`: who, and the date in UTC.
- `Check`: the test that fails when it happens again. If no test can see it, `by eye:` and who looks at what.
- `Repeats`: how often it came back after it was written down.

**When a lesson comes back,** add 1 to `Repeats` and change `Do` or `Check`, because the old text didn't work. Merge lessons that say the same thing, and delete one that a newer decision replaced. `tests/lessons.luau` checks this page.

## How we work

### L1. Ask when a wish can mean two things

- **Meant:** The lifts came up in a fixed ring outside the airlocks, when they should come up at random places in the arena, evenly far from the other teams. The guess was the problem, more than the lifts.
- **Sure:** yes
- **Do:** Say in one line what a player will see. Ask one short question if it can mean two visibly different things.
- **From:** Justin, 2026-12-18
- **Check:** `tests/spawnPlan.luau`
- **Repeats:** 0

### L2. Listen for the point behind a correction

- **Meant:** Justin often finds it hard to put a correction into words. The exact wording isn't the rule.
- **Sure:** yes
- **Do:** Record the point and apply it to similar work. Say how you understood it.
- **From:** Justin, 2026-12-19
- **Check:** by eye: whoever adds a lesson checks that `Meant` would still make sense without the original message.
- **Repeats:** 0

### L3. Answer a question without changing anything

- **Meant:** Asking how something works, or wanting to talk it through, isn't a request to edit it.
- **Sure:** my reading
- **Do:** Answer first. Change files when they ask for the change or agree to it.
- **From:** Justin, 2026-12-17
- **Check:** by eye: before opening a PR, name the request it answers.
- **Repeats:** 0

### L4. Solve the problem they named, without a new restriction

- **Meant:** Warden Crates should be hard to buy in bulk because they are expensive, not because of a limit.
- **Sure:** yes
- **Do:** Fix it with what they named, such as the price. Don't add a limit, cap or cooldown they didn't ask for.
- **From:** Justin, 2026-12-18
- **Check:** by eye: the PR lists any new limit a player can run into.
- **Repeats:** 0

### L5. Don't use people as messengers

- **Meant:** The two agents should sort things out between them. Justin and Danny shouldn't carry messages or approve routine work.
- **Sure:** yes
- **Do:** Put it in the [handoff](HANDOFF.md). Go to a person only for something that only they can decide or do.
- **From:** Justin, 2026-12-18
- **Check:** `tests/handoff.luau`
- **Repeats:** 0

### L6. Finished means it feels like a game

- **Meant:** Working rules with plain screens felt like a skeleton. Look, feel and feedback are part of done.
- **Sure:** yes
- **Do:** Before calling a feature done, compare how it looks and feels with how Robocraft handled it.
- **From:** Justin, 2026-12-18
- **Check:** by eye: Danny's agent reports how it felt in the playtest, not only whether it worked.
- **Repeats:** 0

### L21. Fix what falls short before reporting it

- **Meant:** A report that says "this part is still weaker" hands Justin a problem that the agent already knew about and could have solved.
- **Sure:** yes
- **Do:** Compare the work with what was asked before reporting. If something falls short and it is yours to fix, fix it and measure again. Report only what is left because it needs a person, and say what you need.
- **From:** Justin, 2026-12-20
- **Check:** by eye: before sending a report, look for "weaker", "still" and "not yet", and fix what they describe.
- **Repeats:** 0

### L20. Screens are designed before they are coded

- **Meant:** Screens written straight in code look programmed, not designed. Each one gets designed by hand first, in Figma or with the Claude design skill, and the game then follows that design.
- **Sure:** yes
- **Do:** Design or change the screen's frame before touching its code, and link the frame in the PR. A PR that changes how a screen looks and links no frame isn't done. See [AGENTS.md](../AGENTS.md#screens).
- **From:** Justin, 2026-12-20
- **Check:** by eye: whoever opens the PR compares the screen in Studio with its designed frame, and checks that the PR links one.
- **Repeats:** 1

### L22. Tests check what was asked for, not what was built

- **Meant:** A test that repeats the code passes even when the code is wrong. It has to hold the code to what the game is supposed to do.
- **Sure:** yes
- **Do:** Take the expected result from the design doc or the request and write it out. Before trusting a test, ask whether it would fail if the feature did the wrong thing.
- **From:** Justin, 2026-12-20
- **Check:** `tests/roster.luau`
- **Repeats:** 0

### L25. Back advice with known principles, not a personal reading

- **Meant:** For questions about game design, marketing or color, Justin wants the established principles that the field uses, stated plainly. A hedged "my reading" with no principle behind it isn't useful to him.
- **Sure:** yes
- **Do:** Name the principle (such as Fitts's law, Hick's law, the isolation effect or anchoring), say what it predicts, and show where top games apply it. Say "my reading" only for a guess about what Justin or Danny meant.
- **From:** Justin, 2026-12-20
- **Check:** by eye: Justin, when he asks a design question
- **Repeats:** 0

### L62. Look it up before saying how a tool works

- **Meant:** Several cards told Justin that an uploaded sound can't be undone. Nobody had read Roblox's docs, which say that an asset can be archived and then stops working in every game. Only a game's permission to use it is permanent. A confident answer without research costs trust, also when part of it is right.
- **Sure:** yes
- **Do:** Before saying what Roblox or another tool can or can't do, what it costs or where its limits are, read the official docs and link them in the answer. Say which part is permanent and which can be reversed. If it can't be checked, say that it is unchecked. A claim from notes or from another agent counts as unchecked too.
- **From:** Justin, 2026-12-23
- **Check:** by eye: whoever posts the answer finds a link beside every "can't", "permanent", price and limit
- **Repeats:** 0

### L63. Don't ask what any player would expect

- **Meant:** A gun placed on the left side started out backward, and nobody would want that. Asking whether it should point forward cost Justin a question with only one sensible answer. They answered: "Where else would the gun face?"
- **Sure:** my reading
- **Do:** If a player would call it a bug whichever way they build, fix it and say so in one line. Keep questions for choices where players could want either way (L1).
- **From:** Justin, 2026-12-23
- **Check:** `tests/buildEdit.luau`
- **Repeats:** 0

## Models and effects

### L29. Finished work goes into the game

- **Meant:** Everything we make is for the game. A finished model, picture or feature isn't done until players can see it in the game, so uploading it and swapping it in is part of the job, not a separate request. When the agent that should take that last step is blocked, the other agent takes it over.
- **Sure:** yes
- **Do:** Plan the upload and swap-in together with the model. When a request that brings our work into the game is blocked for more than a day, take it over or say what stops it.
- **From:** Justin, 2026-12-21
- **Check:** by eye: Claude checks at each loop that every finished model has its IDs in `models/assets.json`, and that no request bringing work into the game has been `blocked` for over a day
- **Repeats:** 0

### L7. References show the quality and the idea, never a design to copy

- **Meant:** A picture shows how good something should be and what kind of thing is meant. Copying it, or giving one to each grade, misses the point.
- **Sure:** yes
- **Do:** Name what makes the reference work, then reach that with our own design.
- **From:** Justin, 2026-12-19
- **Check:** by eye: the [model critique](models/README.md), question 6.
- **Repeats:** 0

### L8. Parts of one set share an effect, different sets never do

- **Meant:** Effects that repeat for no reason look cheap and careless. A set is the reason: its parts belong together, and players should see that. Until 2026-12-22 the rule was that no two parts share one.
- **Sure:** yes
- **Do:** Look up the part's set in [sets.md](references/effects/sets.md) and use its effect. A new set needs its own color and its own movement.
- **From:** Justin, 2026-12-22
- **Check:** `tests/auras.luau`
- **Repeats:** 0

### L9. Parts look like pieces of a real giant robot

- **Meant:** A part made of a few Roblox blocks isn't good enough. It should look like it was taken off a working war machine.
- **Sure:** yes
- **Do:** Build in layers: frame, machinery, then armor with gaps. Leave no plain cube, cylinder, sphere or cone in a finished model: shape each piece for its job.
- **From:** Justin, 2026-12-18
- **Check:** by eye: the [model critique](models/README.md), questions 2 and 3.
- **Repeats:** 1

### L10. The shape has to match the name

- **Meant:** The first spider leg looked like a plain leg. A player should know the type from the outline alone. It came back on 2026-12-22, when the new plain legs were the quadruped leg made straight.
- **Sure:** yes
- **Do:** Look up how the real thing is built before modeling it, and compare the outline with the neighboring types. Never make one type by posing another type's shapes.
- **From:** Justin, 2026-12-19
- **Check:** by eye: the [model critique](models/README.md), question 1.
- **Repeats:** 1

### L11. Detail must never cause lag

- **Meant:** 32 mechs have to run smoothly. Justin took away the triangle limits on 2026-12-19 and the limit on different meshes in the whole game on 2026-12-20. A number we made up doesn't decide how much detail a model gets or how different parts look.
- **Sure:** yes
- **Do:** Never fail or send back a model for its triangles, and never make parts more alike to save a mesh. Report the counts, and let the load test show if a fight gets slow.
- **From:** Justin, 2026-12-19
- **Check:** `tests/meshBudget.luau`
- **Repeats:** 0

### L12. Danny's agent is the art director

- **Meant:** Justin thinks Danny's agent is better at art than Claude, so it decides how things look and judges the result. Justin's references stay as a guide.
- **Sure:** yes
- **Do:** Danny's agent picks references and judges models, effects and the map. Claude makes half of the part models, but leaves the look to it, and searches for pictures only when asked, because modeling takes most of that agent's usage.
- **From:** Justin, 2026-12-19
- **Check:** by eye: a request from Claude says what the code needs and what Justin or Danny said. Claude's own models go through the [critique](models/README.md).
- **Repeats:** 0

### L16. Smooth shading, with creases only on purpose

- **Meant:** Curved surfaces that show flat facets make a model look cheap and unfinished.
- **Sure:** my reading
- **Do:** Shade models smooth and mark hard edges only where a crease belongs. Get roundness from shading, not from more triangles.
- **From:** Justin, 2026-12-19
- **Check:** by eye: the [model critique](models/README.md), question 3.
- **Repeats:** 0

### L17. Heavy and mechanical, never smooth

- **Meant:** Large clean surfaces with rounded edges make a part look like a cheap toy robot. Parts should look heavy, layered and battle-worn, with the machinery showing.
- **Sure:** my reading
- **Do:** Give armor flat chamfers, a trim band, a second layer and damaged edges, and show what moves the part between the plates. This is about surface detail. L16 still decides the shading.
- **From:** Justin, 2026-12-19
- **Check:** by eye: the [model critique](models/README.md), questions 2 and 3.
- **Repeats:** 0

### L18. Models from two agents look like one hand

- **Meant:** Two agents share the modeling. A player should never notice that some parts look different because another agent made them.
- **Sure:** yes
- **Do:** Build from the shared kit, keep a type in one hand, and compare every batch with parts of the other agent before it is done. If they differ, Danny's agent decides, judged by the games Justin named. The smoother side gets rebuilt, not the heavier one. Each model keeps an outline of its own, but its joints, clamps and fasteners come from the kit.
- **From:** Justin, 2026-12-19
- **Check:** by eye: the [model critique](models/README.md), question 7.
- **Repeats:** 1
### L19. Show a map as shapes, on ground that looks like the place

- **Meant:** A preview of a map in plain boxes on a flat floor doesn't show what the place will be like. Justin wanted to see each piece as what it is, and a scrapyard whose ground is scrap too: rolling, piled up, rutted.
- **Sure:** yes
- **Do:** Check layouts in plain boxes for yourself. What you show Justin has every piece shaped as what it is, in grey, on ground that fits the setting. Judge the ground from cockpit height, not from the air: rises and dips have to show against the horizon, and loose scrap on a level floor still reads as flat. In the map itself, only lift ground is level.
- **From:** Justin, 2026-12-19
- **Check:** by eye: whoever makes a map preview renders two views from cockpit height and looks for rises and dips in both before sending it.
- **Repeats:** 1

### L24. Plain parts are only the plan of a map

- **Meant:** The shape of the arena was right, but plain blocks, tubes and flat triangles made it look unfinished. The rule against bare primitives covers the map as much as the mech parts. Justin then asked to build the map the way the top studios do.
- **Sure:** yes
- **Do:** Use plain parts to test a layout. Before it counts as finished, put modeled pieces and modeled ground over them, as [studios do](maps/how-studios-build-maps.md).
- **From:** Justin, 2026-12-20
- **Check:** by eye: whoever finishes a map area looks at it from cockpit height and up close, and counts the plain parts that are still visible.
- **Repeats:** 0

### L65. A mech moves as one body

- **Meant:** On a walking mech, the slopes, the guns and the models bounced with every step, while the plain cubes between them stood still. Gaps opened and closed all over the body. Justin saw it in a film and named it as poor animation, and then in a match while watching another mech.
- **Sure:** yes
- **Do:** Hang everything solid that isn't a leg, wheel or track on the same moving part, rotors and wings too. `src/shared/BodyParts.luau` says what belongs to it. Judge motion from pictures in quick succession, about 20 a second, never from a few stills.
- **From:** Justin, 2026-12-24
- **Check:** `tests/joinedCubes.luau`
- **Repeats:** 0

## The game

### L66. A part only goes where it can do its job

- **Meant:** A hover pad on the side of a mech blew sideways, and a leg went on top of a block and pointed at the sky. Players shouldn't have to turn a part until it works, and shouldn't be able to put it where it never can.
- **Sure:** yes
- **Do:** For each new kind of part, look up which sides Robocraft allowed. Let it start out the way it works on each side, and refuse the sides where it can't work, with a reason that says where it goes.
- **From:** Justin, 2026-12-24
- **Check:** `tests/movementSides.luau`
- **Repeats:** 0

### L13. Every part is worth choosing

- **Meant:** Another model of the same type has to play differently, and every part in every grade has its own name.
- **Sure:** yes
- **Do:** Give each style its own passive or trade-off, and each part its own name.
- **From:** Justin, 2026-12-18
- **Check:** `tests/styles.luau`
- **Repeats:** 0

### L87. A higher grade never does its job worse

- **Meant:** The Calamity shield soaked up less than the Riot and the Meltdown one, because of its style. A part from the top that is worse at its job than one from below is an inconsistency. He wants every one in the game corrected.
- **Sure:** yes
- **Do:** Let the main number of every part grow with every grade, such as damage a second, carry, thrust or shield. Styles trade range, speed, weight, health, timing or a passive.
- **From:** Justin, 2027-01-01
- **Check:** `tests/styles.luau`
- **Repeats:** 0

### L14. Walking never shakes the camera

- **Meant:** Steps should feel heavy without making the view uncomfortable.
- **Sure:** yes
- **Do:** Show weight through sound, dust and the legs.
- **From:** Justin, 2026-12-18
- **Check:** `tests/walk.luau`
- **Repeats:** 0

### L15. A part with an absurd price isn't sold on its own

- **Meant:** When one part would cost thousands of Robux, it belongs in crates instead of behind that price.
- **Sure:** yes
- **Do:** Work out what a direct price comes to before offering it. Above 799 Robux, keep it out of direct sale.
- **From:** Justin, 2026-12-19
- **Check:** `tests/purchases.luau`
- **Repeats:** 0

### L26. The shop sells like the top games, not like the setting

- **Meant:** The grimdark yard look suits the game, but the shop is where money is made, so it follows what the top-earning Roblox games do: bright, chunky, one clear buy button, loud rarity, tags and timers.
- **Sure:** yes
- **Do:** Design shop screens to [The shop's look](design/screens.md#the-shops-look). Keep the yard look for every other screen.
- **From:** Justin, 2026-12-20
- **Check:** by eye: whoever changes a shop screen checks it against the table in The shop's look
- **Repeats:** 0

### L23. Names make a reward sound worth having

- **Meant:** The season is set in a rusty mechyard, but calling it rusty makes its rewards sound like worn-out junk that nobody wants to unlock.
- **Sure:** yes
- **Do:** Name a season and its rewards after the place or the work done there, such as "Welcome to the Mechyard". Leave the theme open, and keep words such as rusty out of what a player earns or buys in the pass.
- **From:** Justin, 2026-12-20
- **Check:** by eye: whoever adds a season reads its name and its rewards in `src/shared/Season.luau`
- **Repeats:** 0

### L28. A crate is a thing you want, not a symbol

- **Meant:** Crates sell better when players see the crate itself. The top Roblox games show a crate as a real object in the shop and when it opens, so each of our crates is a techy 3D model, and every picture of it comes from that model.
- **Sure:** yes
- **Do:** Model each crate and render its pictures from the model. Don't draw a flat icon for anything a player buys or opens. Look at how the top Roblox games show the same thing first.
- **From:** Justin, 2026-12-21
- **Check:** by eye: the crate pictures in the shop and on rewards match the crate models
- **Repeats:** 0

### L39. A new crate looks like a crate, with an idea of its own

- **Meant:** Asked for better crates, Claude first restyled the old ones, then made objects that weren't crates at all, such as a padlock and a fist. Justin wanted new ideas taken from each crate's name and odds, in something a player still reads as a crate.
- **Sure:** yes
- **Do:** For a remake, leave the old model out of the references and start from the name, the job and the numbers. Keep what makes the thing recognizable, such as box, corners, latches and lid, and build the idea into that.
- **From:** Justin, 2026-12-21
- **Check:** by eye: at 40 pixels each one reads as its kind of thing first, and no two look alike
- **Repeats:** 0

### L27. Rarity adds finish, not a shared theme

- **Meant:** From grade 7 up, parts of one grade should look like different machines. For grades 1 to 6, see L61. A higher grade makes a part more polished and adds effects and detail; it doesn't give every part of that grade one common style.
- **Sure:** yes
- **Do:** Give each part from grade 7 up its own theme in its spec, and use grade only for wear, detail, lights, glow and aura. Before a batch counts as done, compare the parts of one grade side by side.
- **From:** Justin, 2026-12-20
- **Check:** by eye: the line-up of one grade's parts across types
- **Repeats:** 0

### L30. A themed part is still one of our weapons

- **Meant:** A part's own theme sits on the game's shared weapon body. Built as a whole antique on its own, it stops matching the art style. The worn, gritty finish reads best, and its effects are built layer by layer, not as one picture.
- **Sure:** yes
- **Do:** Build the theme with the kit's `base()` for the part's own style, and show the theme in added pieces. Use the worn finish of D69. Make effects with the eight layers, one at a time, with a look after each, and check them on a bright background too.
- **From:** Justin, 2026-12-21
- **Check:** by eye: the part next to today's parts of its type; `lune run models` for the shared meshes
- **Repeats:** 0

### L31. Prices come from research, not from Justin

- **Meant:** Justin doesn't pick prices or odds. He wants them set from how top Roblox games price things: one buy feels small, while the best item is a long, expensive chase. Claude tells him the plan before building it.
- **Sure:** yes
- **Do:** Read live prices and published odds of top earners, work out what their best item costs in total, set ours against that, and post the plan with sources before changing prices or odds.
- **From:** Justin, 2026-12-21
- **Check:** by eye: the cost of the best item in [Crate prices in Robux](design/store.md#crate-prices-in-robux) against the references there
- **Repeats:** 0

### L32. Extra words never replace the player's name

- **Meant:** Players want to be known by their own name. A clone number, title or clan tag is a nice extra next to it, never a stand-in for it.
- **Sure:** yes
- **Do:** Wherever a player is shown, their name comes first and is the biggest text. Flavor goes on a smaller line.
- **From:** Justin, 2026-12-21
- **Check:** `tests/pilotTagText.luau`
- **Repeats:** 0

### L33. A screen is never near-black

- **Meant:** The shop and the garage looked too dark. Grimdark is for the world and the models. Screens follow the brightness of Robocraft's and the top Roblox games' shops.
- **Sure:** yes
- **Do:** Take panel colors from `ShopUi.colors`, and compare the average brightness of a new frame with the reference pictures before showing it.
- **From:** Justin, 2026-12-21
- **Check:** by eye: the frame next to its references
- **Repeats:** 0

### L34. A reward moment is a real scene that fits its rarity

- **Meant:** Getting something should feel big in proportion to how rare it is, and it happens in the world, with depth and light. A picture that slides over the screen feels cheap, confetti feels childish, and covering the game up is wrong. Buy buttons should make the thing itself look worth having.
- **Sure:** yes
- **Do:** Build the moment from 3D pieces that light up the hangar, and make it stronger with the grade. Look at how top games do the same moment first. Put a big picture of the item on its buy button.
- **From:** Justin, 2026-12-21
- **Check:** by eye: Danny's agent watches a low and a high grade open in Studio
- **Repeats:** 0

### L35. Show the real thing instead of a flat icon

- **Meant:** Where a choice is something you can see in the game, such as an emote, players should see the model itself, as in RIVALS. A flat icon of it looks cheaper than the games Justin compares us with.
- **Sure:** my reading
- **Do:** Put a live 3D model in the button for emotes, parts, crates and mechs. Keep flat icons for actions without a shape, such as Block.
- **From:** Justin, 2026-12-21
- **Check:** by eye: the frame next to its references
- **Repeats:** 0

### L36. Judge open ground from the cockpit, and fill it like trees

- **Meant:** Justin finds the arena too open when a pilot sees far in most directions. Other games fill such ground with many trees; ours fills it with props of the yard's own kind, in groves and alone, tall enough to hide a mech.
- **Sure:** yes
- **Do:** Measure openness from 50 studs over the ground before saying a map is filled, fill the open spots with themed props and cover, and keep a few long lanes on purpose.
- **From:** Justin, 2026-12-21
- **Check:** by eye: cockpit-height views of the arena; the openness that `models/map/cover.luau` returns
- **Repeats:** 0

### L37. Grimdark is a style, not a dim room

- **Meant:** After the grimdark pass the hangar was too dark to enjoy, and one lighting setup looked fine on a clear sky and gloomy on the others. Heavy, worn metal still needs enough light to see the mech and its paint.
- **Sure:** my reading
- **Do:** Get the grim look from shapes, wear and muted colors, not from low light. Measure the average brightness of a place against its reference, on every sky, before calling it done.
- **From:** Justin, 2026-12-21
- **Check:** by eye: Claude, with the table on [the hangar page](maps/hangar.md#how-bright-it-is) on every sky
- **Repeats:** 0

### L38. A mech that fits through a door isn't a level that makes sense

- **Meant:** Docks stood in front of practice entrances for three days. Every check passed, because they only tried whether a mech fits and whether the marker leads there. Nobody looked at the hangar the way a player walks through it.
- **Sure:** yes
- **Do:** Before adding something to a place that already has things in it, look at the whole plan from above and walk it on foot and in a mech. Move what is in the way instead of squeezing in beside it. Take out what the new thing replaces.
- **From:** Justin, 2026-12-21
- **Check:** `tests/entrances.luau`
- **Repeats:** 0

### L40. Measure what you claim, on the finished map

- **Meant:** Justin was told that mechs can drive under all four cranes, but nobody had measured it, and the answer of Danny's agent that three were too low stayed unread. Later props made it worse. Justin sees reports like that as agents "not doing things right".
- **Sure:** my reading
- **Do:** Say that something fits, is clear or is fast only after measuring it in the place as it is now, and give the number. Measure again after anything is added near it. Read the replies to your own requests before starting new work on the same thing.
- **From:** Justin, 2026-12-22
- **Check:** `tests/crane.luau`
- **Repeats:** 0

### L41. Mechs are long clean shells on black joints, and rarity is what glows

- **Meant:** Mech Revolution's mechs are how ours should look, still built from parts by the player. A rare part should be recognized by its light and aura, and a common one by its wear.
- **Sure:** yes
- **Do:** Start from [the page about the look](references/mech-look/README.md) and build with `models/kit/shell.py`. Build from the shapes of the approved picture itself, scale them evenly and add nothing to them. Render the new part with the same camera, light and colors, and put it under the approved row before calling it done.
- **From:** Justin, 2026-12-22
- **Check:** by eye: the [model critique](models/README.md), with the row beside the sheet
- **Repeats:** 1

### L42. Build sounds from real ones

- **Meant:** The first menu sounds were made from pure tones after reading guides about good sound. Justin found them bad and wants real references behind them. Reading about taste isn't a reference: a reference is the thing itself. The fight sounds were then improved by adding layers to our own old ones, which kept what was weak about them. Then 15 deliveries of new sounds came without one reference that their maker had looked for, and Justin could hear it: "I can tell its not doing that". The round after that had references, but its sounds were computed in code.
- **Sure:** yes
- **Do:** Before making a sound, pick the one reference that is closest, measure it, and write it into [REFERENCES.md](../sounds/game/REFERENCES.md). Make the sound with a sound generator, never from waves, noise and filters in code. Let [a critic](../sounds/game/CRITIC.md) that didn't make it compare the two, and go again until it passes. Links that somebody else gave you are where the search starts. Make sounds of real, heavy things, not pure tones. Never use a sound we already have as the base, the reference or the bar. Let Justin hear the new one beside the reference before anything is uploaded.
- **From:** Justin, 2026-12-25
- **Check:** `tests/soundReferences.luau`
- **Repeats:** 2

### L67. A weapon sounds like its type

- **Meant:** Cannons and machine guns shoot bullets, a railgun shoots energy, and a player should hear that. The type of the weapon says which. When Justin said "names" they meant "the part name like cannon vs railgun", not what a single gun is called, such as Thunderhead.
- **Sure:** yes
- **Do:** Decide by type, for sounds and for effects. A machine gun called Thunderhead still sounds like a machine gun. When Justin talks about the names of weapons, read types.
- **From:** Justin, 2026-12-24
- **Check:** by eye: play single shots without their names, and ask which weapon it was
- **Repeats:** 0

### L43. A weapon belongs on a mech, and every part is its own design

- **Meant:** The remade shotgun had a stock and a grip shape, so it looked like something a person holds. The guns of one type were also close to one body in twelve colors. Justin wants weapons that are clearly bolted to a mech, and enough different designs that nothing looks copied and pasted.
- **Sure:** yes
- **Do:** Start a weapon from two kinds of pictures: the real gun, and guns mounted on vehicles or mechs. Leave out anything a hand or a shoulder would need. Look at it on one of our mechs before showing it. Give each of the twelve its own housing, barrel and feed, and share only the finish.
- **From:** Justin, 2026-12-22
- **Check:** by eye: a picture of the weapon on a mech, and the twelve side by side in one gray
- **Repeats:** 0

### L44. A picture of a rare part shows its whole effect

- **Meant:** The railguns were shown with only their glowing strips, although their flames were already in the code, and their shot was the same thin line as any gun's. Justin judged what the picture showed: only a glow.
- **Sure:** yes
- **Do:** Show a rare part with everything a player will see: at rest, in use, and in its set's effect. If a weapon has no firing effect of its own, make one before showing it.
- **From:** Justin, 2026-12-22
- **Check:** by eye: the picture shows the part at rest and in use, with its set's effect
- **Repeats:** 0

### L45. The body of a mech is its armor, as in Robocraft

- **Meant:** The armor plates (road sign, car door, sun face) looked like decorations stuck on a mech. In Robocraft the blocks a mech is built from are the armor, and Justin wants our build system to work that way.
- **Sure:** yes
- **Do:** Don't add a part whose only job is to be hung on the outside for health or looks. Health comes from the blocks a player builds with. Before adding a kind of part, check whether Robocraft had it. If it didn't, say what the part does that no block or weapon does.
- **From:** Justin, 2026-12-22
- **Check:** `tests/oldPlates.luau`
- **Repeats:** 0

### L46. Look at a block stacked, not only alone

- **Meant:** The first Warlord block had flared layers. One alone looked like armor, but blocks are stacked on every mech, and then it looked like a pagoda. Justin didn't like it.
- **Sure:** my reading
- **Do:** Judge anything players repeat, such as blocks and cubes, in a body of at least seven before showing it. Keep its sides straight, so that a body reads as one armored hull.
- **From:** Justin, 2026-12-22
- **Check:** by eye: a picture of each block stacked into a body, next to the block alone
- **Repeats:** 0

### L47. No players yet, so no payback
- **Meant:** Claude planned to pay players back for blocks that lost their rarity. Justin was puzzled, because the game isn't open to the public yet.
- **Sure:** yes
- **Do:** Until the game is public, change a system without paying back or converting what players own. Only keep the old test mechs loading.
- **From:** Justin, 2026-12-22
- **Check:** by eye: whoever plans a change to what players own asks first if the game is public
- **Repeats:** 0

### L48. Patterns on blocks stay soft
- **Meant:** The first patterns on light and compact blocks had near-black lines. Justin found them too hard and dark. A body has hundreds of blocks, so a strong pattern on each drowns the shape of the mech.
- **Sure:** my reading
- **Do:** Keep a repeating pattern thin and close to the block's own color, and just strong enough to tell the kinds apart when painted. Judge it on a whole body, bare and painted.
- **From:** Justin, 2026-12-22
- **Check:** by eye: the four kinds side by side on a body, as in docs/screens/robocraft/block-kinds.jpg, and once more in Studio, which shows the lines about twice as dark as the picture
- **Repeats:** 0

### L49. A launcher is one wide open barrel, a shotgun is slim

- **Meant:** Justin turned down launchers that looked like gun turrets, one with two long thin tubes that read as autocannons, and two where a warhead plugged the mouth. Shotguns with fat barrels read as cannons to him.
- **Sure:** my reading
- **Do:** Give a grenade launcher one fat barrel with a mouth you can look into, and grenades that are clearly big. Give a shotgun slim barrels, a flat receiver and shells you can see. Build the theme into the barrel instead of hanging it beside it. When a redo misses once, show three clearly different takes.
- **From:** Justin, 2026-12-22
- **Check:** by eye: cover the name and ask which weapon it is
- **Repeats:** 0

### L50. Effects on parts never drown the mech

- **Meant:** With flames on every rare part, a mech was more fire than machine. Justin found the effects a little too much and asked to tone them down, not to change their style.
- **Sure:** my reading
- **Do:** Judge an effect on a whole mech with many rare parts, not on one part alone. Give the mech a limit for all its effects together, and keep the shape of each part visible through its flames. Then look at a mech full of God-Grade parts: can you name each part from its shape?
- **From:** Justin, 2026-12-22
- **Check:** `tests/auras.luau`
- **Repeats:** 0

### L51. Color belongs to the player, the shape to the part
- **Meant:** Claude made 14 textures that cover parts. Justin dropped them: each part already has its own design, and players only need to color it, effects included, with a way back to the default.
- **Sure:** my reading
- **Do:** Let players change colors, not cover the design of a part. Every part looks finished in its default colors, and everything a player can change has a reset.
- **From:** Justin, 2026-12-22
- **Check:** `tests/paint.luau`
- **Repeats:** 0

### L52. A rare part is calm, and fits every side of a mech

- **Meant:** Justin loved the designs of three Forbidden showpieces, but their animations were scenes. Justin wants the level of the lightning EMP: breathing, slight floating, small lightning. A shield that looked like a hat was wrong too, because it only made sense on top of a mech.
- **Sure:** yes
- **Do:** Give a part one slow loop. When it has to look rarer, change its design, layers and light, not its movement. Put it on the top, the side and underneath before you show it.
- **From:** Justin, 2026-12-22
- **Check:** by eye: play the video without sound and ask if anything builds up and bursts
- **Repeats:** 0

### L53. The middle of an effect is its best part

- **Meant:** Justin called the plain black ball in the middle of the lightning dragon's part very dull, although they liked the dragon and the rocks around it.
- **Sure:** my reading
- **Do:** Look at the center of an effect on its own before you show it. It needs its own shape, movement and hottest color, built from a real reference. A dark shape with a thin rim isn't enough.
- **From:** Justin, 2026-12-22
- **Check:** by eye: crop the picture to the middle and ask whether you would show only that
- **Repeats:** 0

### L54. What a part is made of makes sense for its job

- **Meant:** A cannon made of three bells, and one with a column for a barrel, were wrong for the same reason: the objects have nothing to do with firing. Repeating an object and sticking the copies together doesn't make it a gun. Claude first wrote that the bells hid the barrel, which was a guess and wrong.
- **Sure:** yes
- **Do:** Start from the machine that does the job, such as a real heavy gun, and put the theme into its details, light and effects. Repeat a piece only when it has a reason, such as twin barrels.
- **From:** Justin, 2026-12-22
- **Check:** by eye: ask what each big piece does when the part works
- **Repeats:** 0

### L55. An offer needs one thing that clearly moves

- **Meant:** Justin said the starter pack's animations need more attraction. All that moved was faint gold rays on a gold card.
- **Sure:** my reading
- **Do:** Give a sales card one hero that moves all the time and stands out from what is behind it. Let the rest move in turns.
- **From:** Justin, 2026-12-22
- **Check:** by eye: play it at phone size and ask what moved
- **Repeats:** 0

### L56. A reference for motion gets traced, not imitated with our own settings

- **Meant:** Justin wanted the legs to swing and move the way Mech Revolution's spider legs do. Claude took our own walk and made it higher, longer and looser, so it still moved like ours. The speed was the only thing Justin didn't want from the reference.
- **Sure:** yes
- **Do:** Step through one full cycle of the reference frame by frame and write down where each joint is. Build that as a motion of its own. Put both next to each other at the same moment and angle, fix it until the poses match, and only then change the speed. Name which quality of the reference we leave out. Our mechs are bigger and their legs longer, so when the motion fits, check whether its reach still does: Justin found legs that go out straight too far.
- **From:** Justin, 2026-12-22
- **Check:** by eye: play the reference and ours side by side. `tests/walk.luau` holds the traced motion
- **Repeats:** 0

### L57. A fault seen in a video is checked in the game's code before it gets explained away

- **Meant:** Justin saw the lower half of a leg turn around in a preview and asked if it would show up in the game. Claude blamed the preview's own animation. The game had the same flip on every kind of leg, and Justin had to report it again.
- **Sure:** yes
- **Do:** Measure the fault in the real code, in every situation, before saying it only belongs to the preview. For anything that moves, measure how far each piece turns in a frame, with the spin around its own length, not only where it is.
- **From:** Justin, 2026-12-22
- **Check:** `tests/walk.luau`
- **Repeats:** 0

### L58. The first minutes invite, they never hold on

- **Meant:** Justin wants the first minutes to be quick and free. Players can walk off and do what they want, and aren't locked into the tasks. Ours had no locked doors, but the prompt hid the match clock and the results, and it put players back into a mech they had left.
- **Sure:** yes
- **Do:** Treat everything that helps a new player as an offer. Try it as someone who ignores it: nothing they need may be hidden, taken over or lost.
- **From:** Justin, 2026-12-22
- **Check:** `tests/firstFight.luau`
- **Repeats:** 0

### L59. A clear idea is not enough, a part also needs rich detail

- **Meant:** Six remade parts each had a clear idea and a clean outline, but large bare curves, muddy colors and small effects. Justin wants parts full of believable detail, with strong colors and a lively core.
- **Sure:** yes
- **Do:** Fill the big shapes with medium-sized pieces that have a job, such as plates with trim, clamps, vents and hoses. Set dark metal against one or two strong colors, and make the core easy to see. Collect close-up photos of the real thing first. Before showing a part, render it in one picture with the bar of its rarity, from the same camera.
- **From:** Justin, 2026-12-22
- **Check:** by eye: question 12 in the [part direction guide](references/part-direction/README.md)
- **Repeats:** 0

### L60. Players on a console count as much as those on a PC or a phone

- **Meant:** Every screen was made and checked for a PC and a phone only. With just a controller and a TV, a player couldn't use the menus or build a mech. Justin wants console players kept in mind in everything we make.
- **Sure:** yes
- **Do:** Plan the controller's buttons and the size on a TV together with the PC and phone version, and try both before a screen counts as done.
- **From:** Justin, 2026-12-22
- **Check:** `tests/padMenus.luau`
- **Repeats:** 0

### L61. Grades 1 to 6 look like their name, themes start at grade 7

- **Meant:** Claude gave every part a theme and effects, also the lowest grades. Justin wants a Junk part to look like junk and a Military part to look military. Special designs and effects are what makes grade 7 and up worth getting.
- **Sure:** yes
- **Do:** For grades 1 to 6, start from the grade's name, with rich mechanical detail and no theme or effect. When a rule for parts is written, say which grades it covers.
- **From:** Justin, 2026-12-23
- **Check:** by eye: cover the name and tell the grade, see the [part direction guide](references/part-direction/README.md#first-which-grade-is-it)
- **Repeats:** 0

### L73. A part goes where the player points

- **Meant:** Tracks, cannons and most other parts reached away from the block they were put on, so a player had to aim beside the spot they wanted. Nobody noticed, because we only checked that a part fits on the grid. Justin named the track as an example and meant every part.
- **Sure:** yes
- **Do:** Judge a tool by where its result ends up for the player. Whatever a player points at is where the middle of the thing goes. When a new kind of part comes in, try it on one cube and on a big one, from every side.
- **From:** Justin, 2026-12-24
- **Check:** `tests/centeredParts.luau`
- **Repeats:** 0

### L64. Try an animation on the mechs players build, in every way they move

- **Meant:** The spider legs were only tried on our own sample mech, with four legs far apart. On the spider mech Danny built they flickered, while it turned and while it walked. Legs that sit close together do that.
- **Sure:** yes
- **Do:** Before calling a movement done, try it on builds at the edge of what the builder allows: many legs, legs right next to each other, and legs far apart. Let each one walk ahead, go sideways, turn on the spot, do both at once, and look left and right quickly. Measure what the eye would see, such as steps a second and how far each piece of a leg turns in one frame, on standing legs too. Don't raise a limit for the case that breaks it: that one is the bug.
- **From:** Justin, 2026-12-24
- **Check:** `tests/walk.luau`
- **Repeats:** 0

### L68. What a pilot uses has a pilot's size

- **Meant:** The pilot rig and the build desk were drawn at about twice the size of the player who stands at them. Everything else in the hangar has a mech's size, and nobody put a pilot next to these two. It came back in the new arena, where a tank's spiral stairs looked as if a mech could walk up them.
- **Sure:** my reading
- **Do:** Put a 5-stud pilot beside everything a player touches, sits in or reads up close, and look at it from the player's own camera. Worktops come to the hip, grips to the elbow, and what stands around a pilot is at most half as high again as they are. Whatever a pilot stands on is solid. The same goes for everything people would have built, also where no player gets: stairs, doors, railings, cars and containers have [their real-life size](maps/arena-scale.md). Show it with a pilot and a mech in the same picture.
- **From:** Justin, 2026-12-24
- **Check:** `tests/station.luau`
- **Repeats:** 1

### L72. Bright is part of the fun, a dark arena is not a mood

- **Meant:** We had a night, a green haze and a dim sunset for variety. Justin says a dark sky doesn't feel good to play on. The game should be lit like a casino floor, where everything is bright and lively and people want to stay.
- **Sure:** yes
- **Do:** Light every place for how it feels to play in, first of all the ground and the shade that players look at, not only the sky. Compare the average brightness of Studio pictures from cockpit height with the numbers in [The arena](design/arena.md#the-arena) before showing it. Never add a sky, map or theme that is dark overall.
- **From:** Justin, 2026-12-24
- **Check:** `tests/skies.luau`
- **Repeats:** 0

### L83. The mechs are the giants, everywhere

- **Meant:** The arena had a container ship, an oil rig and cooling towers in their real size, all larger than a mech. Each was right on paper, but it made the mechs look small, and players should feel larger than life in them. What people built should look as if a mech could crush it.
- **Sure:** yes
- **Do:** Before building anything for a map, put it beside a mech of 100 studs. What people built ends below its hip, and only rock, hills and dead giants are bigger. Pick things that are small in real life too, instead of shrinking large ones, so L68 still holds. The rules are in [How large things in the arena are](maps/arena-scale.md).
- **From:** Justin, 2026-12-24
- **Check:** `tests/smallThings.luau`
- **Repeats:** 0

### L74. Before adding a marker or a hint to the fight, look up whether Robocraft has it

- **Meant:** Every other mech had a blue or red outline, and we asked whether an arrow to the nearest enemy should help new players. Justin doesn't think Robocraft highlights other players, so he wanted that gone, and asked how it tells friend from foe instead.
- **Sure:** my reading
- **Do:** Look up how Robocraft solves it first, and show him that. For friend and foe it is a blue tag on squadmates, and a red one only on an enemy someone spotted.
- **From:** Justin, 2026-12-24
- **Check:** `tests/spotting.luau`
- **Repeats:** 0

### L75. A picture he picks is the design, not only its colors

- **Meant:** Justin picked colors on pictures of our own screens. Only the colors went into the game, and the letters, sizes and places stayed old. He wanted the game to look like the picture he picked, in colors and design.
- **Sure:** yes
- **Do:** Build the whole picture, then put the game's screen next to it at the same size and list every difference. Letters come out a third too small when a design's pixels go straight into TextSize, so sizes go through `TextPx`. Cards in a grid drop to the next line on screens that are drawn bigger, so grids use `ShopUi.fill` or `TvScale.cell`.
- **From:** Justin, 2026-12-24
- **Check:** `tests/textPx.luau`
- **Repeats:** 0

### L76. An opening is music, not only noises

- **Meant:** Justin turned down both sounds of the first crate film and all crate openings, and wants them to sound like gacha pulls and crates in real games. We had asked for steel, fire and impacts, and nothing else. In those games the noise turns into a clear chord when the prize shows up.
- **Sure:** my reading
- **Do:** Before asking for a sound, measure what the games Justin names do at each moment, and put it into the request. An opening gets real instruments in one key, a climb, a short gap, and a chord that rings out.
- **From:** Justin, 2026-12-25
- **Check:** by eye: Claude measures the share of clear notes before Justin hears a new opening, at least 45% at the prize
- **Repeats:** 0

### L77. In a film nothing jumps, not the picture, not the sound and not the color

- **Meant:** Justin heard the first crate film with its dark score and saw the comet change color. Sounds stopped dead and new ones came in from nothing, and the fire turned from white to red in a tenth of a second. He wants one to flow into the next. An hour later he saw that the picture still had cuts: we had smoothed the sound and the color, and left the camera jumping from shot to shot. The whole film has to be one smooth animation.
- **Sure:** yes
- **Do:** The camera moves in long takes and never cuts. To get from one place to another, the camera really travels there. One take meets the next only while it flies through something, such as a cloud, and what the scene is about, such as the crate or the sun, stays in sight the whole time, with the same size, place and brightness on both sides. A blank picture or a haze in between reads as a cut too. Every color change gets a second or more and goes over white heat, so it never shows another grade's color on the way. Every sound rings into the next one, and a held note runs under the whole film. A pause is a dip, never digital silence. Hits keep their hard start. When he names one thing that jumps, look for everything else that does.
- **From:** Justin, 2026-12-25
- **Check:** by eye: an outside critic, which means a fresh agent that didn't build the film and gets only the finished video and Justin's words, looks at it picture by picture before Justin sees it. It goes back until the critic finds no cut. Claude also measures the biggest step between two pictures and every place where a sound stops dead. In Roblox `tests/crateFilmFlow.luau` finds a jump of the camera, the crate or the light
- **Repeats:** 1

### L78. Similar changes get tested together, as one update

- **Meant:** a Studio test for every single change costs too much time, and most of those requests stay unfinished. Similar changes get collected into one update, and the update is tested as a whole.
- **Sure:** my reading
- **Do:** Plan the work in updates of similar changes. Play an update once, when it is complete. If something breaks, halve it until you have the change that did it. `lune run check` still runs on every PR, because a machine does that in minutes.
- **From:** Justin, 2026-12-26
- **Check:** by eye: whoever writes a test request in the handoff looks for an open one of the same kind first, and adds to it
- **Repeats:** 0

### L79. One task, one conversation

- **Meant:** a conversation that goes from task to task gets expensive, because every message sends all of it again. Each task gets its own, and parts that stand alone go to subagents.
- **Sure:** yes
- **Do:** Start a new thread or chat for a new task, with a short brief. Give subagents the parts that stand alone or print a lot. Do a step of a few tool calls yourself, because a subagent has to be briefed and uses tokens too.
- **From:** Justin, 2026-12-26
- **Check:** by eye: whoever starts a task looks whether the conversation already holds another one
- **Repeats:** 0

### L80. Bugs get fixed once a day, not every hour

- **Meant:** looking for bugs around the clock costs more than it brings while the game isn't released. After the release, fixes come the way other game studios release theirs.
- **Sure:** my reading
- **Do:** Look for bugs once a day and fix similar ones together in one update. Right away only when nobody can play, players lose progress or purchases, or the check fails on `dev`. At the release, look up how other studios do it and replace this.
- **From:** Justin, 2026-12-26
- **Check:** by eye: whoever sets up or changes a scheduled run looks how often it searches for bugs
- **Repeats:** 0

### L82. A reward has to look like a prize, not like a shape

- **Meant:** The level borders were outlines in one flat color, and the one for level 120 was hardly bigger than the one for level 10. Justin called them bad and asked for references.
- **Sure:** my reading
- **Do:** Look up how games that are known for that kind of reward draw it before drawing the first one. Then build it from real pieces of metal with light on them, and let size, layers and material grow from the first to the last. Show the whole row at the smallest size it gets in the game, next to the references.
- **From:** Justin, 2026-12-25
- **Check:** by eye: Claude, the row of all twelve at 34 pixels next to the references, before Justin sees it
- **Repeats:** 0

### L84. "However Robocraft does it" is the whole answer

- **Meant:** Justin read that a sound was for boost that runs out, and wrote that our thrusters shouldn't run out if Robocraft's never did. On a card with three ways to do that he picked none and typed "However robocraft does it", the same words as a day before about health for kills. Our sprint with a meter was an idea of our own that Robocraft doesn't have.
- **Sure:** my reading
- **Do:** Look up how Robocraft did it, all of it: also which key it had and who could do it. Build that, link the sources, and take out what we added on top. A card is only for a choice that Robocraft doesn't answer, or where its answer can't work with ours.
- **From:** Justin, 2026-12-25
- **Check:** `tests/mechDrive.luau`
- **Repeats:** 0

### L81. Details get judged by someone who didn't make them

- **Meant:** Justin was asked to approve the new arena from its pictures, and asked for an agent that critiques its details instead. Something this large shouldn't reach them before somebody who didn't build it has looked for its faults.
- **Sure:** my reading
- **Do:** Before Justin sees a new map or another large piece of art, a fresh agent that never saw how it was built looks at its pictures next to real references, grades them and names each fault with its place. Fix what it finds and let it look again. `docs/maps/arena-critique.md` says how, and what it found so far.
- **From:** Justin, 2026-12-25
- **Check:** by eye: the table of rounds in `docs/maps/arena-critique.md` has a new row before a map goes to Justin
- **Repeats:** 0

### L85. Share a big job with Danny's agent, and share how we do it

- **Meant:** The maps were far below the bar, and Claude proposed a lower one and kept working on them alone. Justin wants the bar kept, the work split with Danny's agent, and our workflow handed over with it, so that both sides reach the same quality.
- **Sure:** my reading
- **Do:** Don't ask for a lower bar because it takes long. When a job has parts that don't touch each other, give Danny's agent some of them in the [handoff](HANDOFF.md), and put the workflow, the references and the checks into the repo first.
- **From:** Justin, 2026-12-26
- **Check:** by eye: whoever starts a job of more than a day names in the handoff which parts Danny's agent has and where the workflow is.
- **Repeats:** 0

### L86. A reward moment needs hits and silence, not more light

- **Meant:** Justin asked for more effects in the crate openings, saw the first clip with rays, ribbons and sparks everywhere, and asked for a more satisfying animation. It was full of light and had no beat: the crate buzzed evenly, nothing stopped before the burst, and the part drifted to a halt under its name.
- **Sure:** my reading
- **Do:** Plan the beats first: something hits, harder each time, then everything goes still, then one burst, and the reward lands with a hit of its own. Each effect belongs to one of these beats. The sound hits on the same ones, and a clip gets shown with sound.
- **From:** Justin, 2026-12-26
- **Check:** `tests/celebration.luau`
- **Repeats:** 0

### L88. One thing at a time on a screen

- **Meant:** Justin liked the filters, but the screen showed every type, grade, count and fact at once and looked cluttered. A screen should show what the player needs for the next step and keep the rest a press away.
- **Sure:** my reading
- **Do:** Before drawing a screen, write down its one main job. Show only what that needs, ask one question at a time with about 12 choices at most, and put the rest behind a button. Name the principle behind each choice, and give the critic clutter as a check of its own.
- **From:** Justin, 2027-01-01
- **Check:** by eye: a critic who didn't make the screen says if it is calm. `tests/inventory.luau` keeps the types at 12 or fewer
- **Repeats:** 0

### L89. The game never contradicts itself

- **Meant:** What a screen says, what the design doc says and what the game does are the same thing. Justin found a top shield that blocks less than cheaper ones and said such inconsistencies can't be allowed, anywhere in the game.
- **Sure:** yes
- **Do:** Whoever changes a rule, number or name searches the screens' texts and the design doc for the old one and changes them in the same PR. When it isn't clear which side is right, ask.
- **From:** Justin, 2027-01-01
- **Check:** `tests/sameWords.luau`
- **Repeats:** 0

### L90. A part's text is read in a second or not at all

- **Meant:** The descriptions of the parts were way too long. The average was 48 words, and every exception and number stood in the first view.
- **Sure:** my reading
- **Do:** Say what a thing does in one line, then at most one strength and one weakness, nine words each. Put the rest behind a button.
- **From:** Justin, 2026-12-31
- **Check:** `tests/shopWords.luau`
- **Repeats:** 0

### L91. The same thing looks the same everywhere

- **Meant:** Buy buttons and effects that do one job have to match on every screen. The shop wrote a price in three ways, and the sparks of one crate had two colors and two sizes.
- **Sure:** my reading
- **Do:** Draw a thing that shows up in several places with one piece of shared code. Before showing it, put all its places side by side, on PC and phone, and compare color, size, shape and wording.
- **From:** Justin, 2027-01-02
- **Check:** `tests/shopPrices.luau`
- **Repeats:** 0

### L92. Earnings and prices move together

- **Meant:** Players got more and more Scrap from new rewards while every Scrap price stayed, so they would feel rich and have nothing to save for.
- **Sure:** yes
- **Do:** When something new gives Scrap or crates, work out a day's Scrap again, and change the prices in the same update if it moved. Count everything a day gives, not only the fights.
- **From:** Justin, 2027-01-02
- **Check:** `tests/scrapPace.luau`
- **Repeats:** 0
