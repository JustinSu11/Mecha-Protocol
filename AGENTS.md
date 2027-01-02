# Mecha Protocol: rules for every AI agent

These rules apply to every agent and person working in this repo. This file is the only copy: `CLAUDE.md` just imports it. Change rules here, in a PR.

## All code is slop

Assume every change is broken until a machine proves otherwise.

- **Before saying a task is done, run `lune run check` and fix the cause of every failure. Never disable a rule or weaken a test.**
- The check runs the type check, format, lint, remote boundary rule, handoff, build and tests, and stops at the first failure. CI runs the same command.
- `stylua src tests .lune` fixes formatting.
- The check does not run the game. If a change affects gameplay, it gets played in Studio with its update. Say in the PR what to try, and that it hasn't been played yet.
- **Play updates, not single changes.** Justin asked for this on 2026-12-26. Collect similar changes, such as everything on the shop screens, into one update. Sync it once and play all of it in one go. If something breaks, play half of the update, then half of that, until you have the change that did it. Take that one out, so the rest can go on.
- Report what you actually ran and saw. Never claim a check or playtest you didn't do.
- When you fix a bug, add a test that fails without the fix, if it can be tested outside Studio.
- **A test says what the game should do, not what the code does now.** Take expected numbers from the design doc or the request, never from the code, its constants or its output. If such a test fails, fix the code.

## The game

A Roblox arena game where players fight solo, in pairs or in trios, in mechs they build from parts. The players are prisoners in a robot junkyard, cloned each time they die and forced to fight again, and the arena is that junkyard. They pilot giant mechs from rigs in the hangar. Mechs can take any shape. A valid mech needs a way to move and a way to deal damage, with every part joined to the rest. Parts come from play, loot boxes and the store, and players paint each part.

**The game should feel like a spiritual successor to Robocraft, on Roblox.** Justin said so on 2026-12-18. Where the design doc doesn't say how something should feel, look up how Robocraft did it and start from there. Decisions in the design doc win over Robocraft. Carry over the feel only: never copy its models, maps, sounds, names, text or interface art. The screens may follow its style and layout, because Justin asked for that on 2026-12-21.

Before you build or change a game feature, find its page in [docs/DESIGN.md](docs/DESIGN.md), the index of the design doc, then read its sections there and follow them. If the work depends on a row marked "Undecided" under [Decisions needed](docs/design/plan.md#decisions-needed), ask a person first. When a person changes the design, update that page in the same PR. Each fact stands on one page, and every other place links to it, so nothing goes stale.

**Don't guess what Justin or Danny meant.** This applies to how the game looks, plays and feels.

- Before you build something they asked for, compare their own words with the design doc. If the two differ, their words win, and you fix the doc.
- Tell them in one line how you understand it, in terms of what a player will see.
- If their words can mean two things that a player would notice, ask one short question before you build that part. Keep working on the rest meanwhile.
- If you had to fill in a detail yourself, say so in the PR and mark it in the doc as your choice, not as their decision.
- How the code works inside is yours to decide.

## Where code goes

| Path | In Studio | Use for |
|---|---|---|
| `src/server/` | `ServerScriptService.Server` | Game rules, saving, rewards, purchases |
| `src/server/Remotes/` | `ServerScriptService.Server.Remotes` | The only place that receives client input |
| `src/client/` | `StarterPlayerScripts.Client` | Input, camera, UI code, effects |
| `src/first/` | `ReplicatedFirst.Join` | The loading screen for joining the game. It runs before the rest has arrived, so it only uses the modules that `default.project.json` copies next to it |
| `src/shared/` | `ReplicatedStorage.Shared` | Constants, types and pure functions. Clients can read all of it, so no secrets |
| `tests/` | not synced | Tests that run in Lune |
| `sounds/` | not synced | `sounds/game/` has the list of every sound the game needs and takes the new files. The rest is old and gets replaced: the recordings and the script that mixes them into the interface sounds, and the files to upload. |
| `effects/` | not synced | The white pictures that the weapon effects are made of, to upload to Roblox. The code gives them their color. Their ids are in `src/shared/FxImages.luau` |
| `models/` | not synced | Blender scripts that build the part models: the shared kit and one script for each part |

Code lives in this repo. The map, models and UI layouts live in Studio through Team Create. Never edit synced scripts in Studio: Rojo overwrites them.

## Models

**Danny's agent is the art director.** Justin decided this on 2026-12-19. It decides how models, effects and the map look, picks the references, and judges the result. A part without a model shows as a plain block until one is delivered. What Justin and Danny decided about the look still stands, and only they change it.

The rules for the models themselves are in the [design doc](docs/DESIGN.md): the look, the limits and the meshes under [Part grades](docs/design/parts.md#part-grades), map pieces under [The arena](docs/design/arena.md#the-arena), and sizes under [Scale](docs/design/pilots.md#scale). Link to them. Don't repeat their numbers here or in a brief, except the one line of a table that applies.

**Both agents make part models.** Justin decided on 2026-12-19 to share the modeling evenly, and that nobody may be able to tell which agent made a model. Danny's agent still makes the map and each high-grade part's own effect, and has the last word on the look. On 2026-12-20 Justin asked Claude to make the effects that every part shares, such as hits, bursts and abilities. Danny's agent judges those like everything else. When two models don't match, it decides which one is right. It judges both against what Justin named, not against its own earlier parts: the weight and layered armor of Warhammer, the exposed machinery of Armored Core, and never smooth. Justin decided that on 2026-12-19. Since 2026-12-22 the shapes and the finish of each grade come from [the look Justin approved](docs/references/mech-look/README.md), which wins where they differ. Who makes what is request D70 in [docs/HANDOFF.md](docs/HANDOFF.md). How the two sides match is Claude's choice:

- **One set of building blocks.** Plates, trim, rivets, joints, pistons, hoses, vents and the colors of each grade come from shared Blender code in `models/kit/`. Nobody builds their own version of something the kit has. If it lacks something, add it there, so the other agent gets it too.
- **Whole types.** One agent makes all the parts of a type that are left, so parts that players compare side by side come from one hand.
- **Every model is a script.** Its build script goes into `models/parts/`, so the other agent can rebuild it, look at it from any side and reuse its pieces. The `.blend` and `.glb` files stay out of the repo.
- **The line-up.** Before a batch counts as done, render it between parts of the other agent, with the same camera, light and paint and without names. The agent that didn't make the batch says who made which. If it can tell, it says what gave it away, and that gets fixed in the model or in the kit.
- **Both follow the same steps:** everything below applies to Claude's models too.

**Read the [part direction guide](docs/references/part-direction/README.md) before you design, brief or judge a part.** Grades 1 to 6 look like their grade's name, and themes and effects start at grade 7. It has seven words for what Justin likes and turns down, the check that every part passes before Justin sees it, and the brief for a new one.

**The brief** is a request in the inbox of the agent that makes the model in [docs/HANDOFF.md](docs/HANDOFF.md), one for each model or batch of one kind. Nobody copies prompts between the agents. It says:

- **What it is for:** what it does in a fight and where players see it. For a part, link its row in the part roster.
- **Size:** the block it has to fill in studs (wide, high, deep), where it mounts, which way is its front, and the attributes or names the code looks for. A mech is about 100 studs tall, so never size anything after a Roblox character.
- **Job to show:** what a player has to recognize, such as a racing wheel or a spider leg, and anything Justin or Danny said about it. Link what `docs/references/` already has. The shape, the style and any other references are up to the art director.
- **Limits:** which line of the mesh tables applies. Triangles have no limit.
- **How we know it works:** what to try in Studio, and what should happen.

**The Design Spec Method.** Justin asked on 2026-12-19 that every new model is made in these three steps:

1. **Make reference images** of our own design: a hero shot, a turnaround (front, side, back and top), and an exploded diagram that shows every piece. The pictures in `docs/references/` show the quality and the idea. Never feed one in to be copied.
2. **Turn the images into a written spec** with a vision model. It says:
   - the proportions, as a percentage of the model's size, so they fit the block in the brief
   - how many there are of each piece, and how each one attaches
   - the hex color and the paint channel of each piece. The colors are only the look before a player paints it
   - what glows, and how bright
   - what moves, and where its pivot is
   - where the images contradict each other, and which one counts
3. **Build it in Blender from that spec, in one prompt.** The brief and the limits go into the same prompt, and they win over the images. After that, only fix what the checks below find.

The spec goes into `docs/models/`, next to the sheet.

**No primitives, and smooth shading.** Justin asked for both on 2026-12-19. They apply to every model and asset, map pieces included:

- **No bare primitives.** A finished model never shows a plain cube, cylinder, sphere or cone, and is never a few of them put together. Model each piece into its own shape: tapered, cut, beveled, with the details its job needs. Even a pin or a pipe gets a collar, a chamfer or a flange. Starting from a primitive in Blender is fine, as long as nobody can tell (Claude's reading).
- **Smooth shading.** Shade the whole model smooth, with hard edges only where a crease is meant to be, such as the edge of an armor plate. Use auto smooth, or the Smooth by Angle modifier in newer versions of Blender. Curved surfaces never show flat facets, and flat plates never look puffy.
- The export keeps these normals. Look at the imported mesh in Studio once, because facets can come back there.
- Smooth shading makes a curve look round with fewer triangles, so use it before adding more.

**No triangle limit.** Justin removed it on 2026-12-19 for every model and asset. `lune run models` still counts the triangles, and the limit on meshes in one model stays. How many different meshes the whole game has is not limited either, since 2026-12-20. Danny's agent decides how much detail a model needs. 32 mechs still have to run smoothly on a phone, so always report the counts and what the [load test](docs/design/parts.md#part-grades) shows.

**Detail first, then reduce.** Justin sent four videos on 2026-12-19 and asked to apply them here. Claude read them from stills and captions, without sound, so the wording below is Claude's reading.

- **Build the model with the detail it needs first.** Thinking about the count up front gives a worse shape.
- **Then take out what nobody can see, and keep the outline.** There is no number to reach. The outline is the most important part. Put the black outline of the reduced model next to the detailed one, from the front and the side. They should match.
- **Delete hidden triangles:** faces inside the model, or covered by another piece, that never change the outline.
- **No baked textures.** The video also bakes the detailed model's textures onto the reduced one. We leave that out, because players paint each mesh and `lune run models` fails a model with textures.
- **The mesh limits apply to the `.glb` that gets exported.**

**Effects in layers.** An effect made as one picture looks flat. Build it from these eight layers, and leave one out only on purpose:

1. the core: the brightest, smallest point
2. the body: the main shape and color
3. a dark copy behind the body, so it shows against a bright background
4. motion: streaks or a trail that show where it is going
5. contact: what happens where it touches the world, such as a ring, dust or sparks
6. debris and small details
7. the tail: how it fades out, never just gone
8. light on what is nearby

What stays on phones and at a distance is still what [docs/HANDOFF.md](docs/HANDOFF.md) says in D49.

**New map areas start as grey boxes.** Before anyone makes pieces for a new module or area, block it out in plain parts at its final size and check four things: each zone has an outline of its own, the sizes make sense next to a 100-stud mech, there are no large empty areas, and the trip from one zone to the next takes a sensible number of seconds at normal speed. Write the seconds down. The plain parts then stay as the solid shapes under the models, as [The arena](docs/design/arena.md#the-arena) already says. Modules that exist stay as they are.

**Before an upload,** whoever made the model:

- Splits the model by what gets painted, never into one textured mesh: one mesh for each paint channel, one for bare hardware, one for glow, and the small pieces in `Detail`.
- Looks at it from the front, the side and a three-quarter angle, and once as wireframe, and compares the size and the mesh split with the brief. It fixes what is off, then puts those views into one sheet.
- Exports `.glb` with every transform applied, at scale 1, and with its origin where the brief puts the mount.
- Runs `lune run models <folder>` and pastes the output. Nothing gets uploaded before it passes.

**The critique.** Danny's agent judges the sheet against the reference pictures with the seven questions in [docs/models/README.md](docs/models/README.md), and writes down the result there. Justin asked for this step on 2026-12-19.

**The technical check.** The agent that didn't make the model compares the output with the brief: meshes, size in studs, mount and front, and the mesh split. If something is off, it sets the request back to `open` and names only that, with the number it has and the number it needs. Don't rewrite the brief for a fix. Claude can say what it notices about the look, but Danny's agent decides.

## Screens

**Every screen is designed first, then built.** Justin asked for this on 2026-12-20: until then the screens were written straight in code, and he wants each one designed by hand and then brought into the game. He named two places to design in: Figma, or a canvas made with the Claude design skill (the Design artifact type). Put a picture of each frame in [docs/screens/](docs/screens/README.md), so the other agent can see it too. This applies to both agents and to every screen: the HUD, the menus, the builder, the shop and anything new.

- **No new screen, and no change to how a screen looks, starts in code.** Make or change its frame in the design first, at phone and PC size, and link the frame in the PR. Fixing a bug in how a screen behaves doesn't need a new design.
- **The designed frame is how the screen should look.** If the game and the frame differ, the game is wrong, unless Justin or Danny changed the look since.
- **The look is the one in [Look of the screens](docs/design/screens.md#look-of-the-screens):** every screen looks like Robocraft's and sells like the top Roblox games. Justin approved it on 2026-12-21. The world and the models stay grimdark.
- **Into the game as a mix.** Justin chose this on 2026-12-20. Code builds the layout, the text and everything that changes, such as timers and prices, so it stays sharp and fits every device. The art comes out of the design as images: textured plates, frames and icons. Export a plate so it can stretch from its middle without bending its corners (9-slice), and never bake text or a number into an image.
- **Images get uploaded to Roblox before the screen can ship.** Whoever can upload does it, and the asset ids go into one shared file next to `src/client/Ui.luau`, so a screen never carries its own. Until an image is approved, the screen shows the plain coded plate in its place.
- An agent that can't open Figma or the design skill asks the other one for the frame in [docs/HANDOFF.md](docs/HANDOFF.md) instead of designing in code.

## Roblox rules

- **Never trust the client.** The server decides damage, currency, part ownership, loot rolls and mech validity. The client only asks.
- `OnServerEvent` and `OnServerInvoke` are only allowed in `src/server/Remotes/`. Check the type, range, ownership and rate of every argument there.
- Wrap DataStore, MarketplaceService and HTTP calls in `pcall` and handle the failure. Never overwrite a player's save after a failed load.
- Grant Robux purchases only in `ProcessReceipt`, and make granting safe to run twice.
- Paid-only parts may be better than their earnable version by at most the cap under [Paid-only parts](docs/design/store.md#paid-only-parts) for each stat. Never raise the cap or add a paid-only ability or passive without asking a person.
- The same passive never stacks on a mech.
- Paid random items must show the exact odds before purchase, and must be blocked for players where `PolicyService` says they are restricted.
- Use `task.wait`, `task.spawn` and `task.delay`, not `wait`, `spawn` or `delay`.
- Disconnect connections and destroy instances when a mech, match or player goes away.
- Write strict Luau. Don't use `any` or a cast to silence a type error.
- Never commit secrets, API keys or `.ROBLOSECURITY` cookies.
- **Everything has to work with only a controller, as on a console.** Justin asked for this on 2026-12-22. Every action gets a controller button or a button on the screen that a controller can select. A window's close button goes through `Pad.onBack` in `src/client/Pad.luau`, and a hint names its button with `src/client/KeyNames.luau`. A TV draws the screens bigger: give each new `ScreenGui` to `TvScale.fit`, and turn `AbsoluteSize` and `AbsolutePosition` into offsets with `TvScale.size` and `TvScale.at`.
- **After changing a screen, check it:** nothing overlaps, edges and gaps line up, the right thing is on top, text is readable and not cut off on a phone, a tablet, a PC and a console, and every open, close and press uses the same few durations. Whoever can open Studio looks at it in the device emulator. If you can't, say so in the PR and ask for it in the handoff.

## Which skill for what

The skills are in `.agents/skills/`. Read the one that fits before you start that kind of work. Where it differs from this file or the design doc, the skill loses. Never edit one here: Justin's agent copies them from Justin's account.

| Work | Skill |
|---|---|
| New genre, what works in it | `game-genre-research` |
| Core loop, retention, shop, "is this fun?" | `game-design-playbook` |
| Prices, rewards, how fast players progress | `roblox-economy-pacing` |
| New map or level | `map-generation-workflow` |
| Before designing any map, character, screen or other art | `reference-visual-development` |
| Dress a map, scene or background | `kitbash-clay-pass` |
| 3D model of a prop, building or character | `design-spec-modeling` |
| Mechanical model, such as a crane, robot or gun | `design-spec-modeling` for the spec, then `detail-pass-part-modeling` to build it |
| Plan or judge an effect | `layered-vfx` |
| Build one effect in many colors | `white-layer-vfx` |
| Effects in glowing anime style | `anime-vfx` |
| Any sound | `layered-sound-design` |
| New screen, or a new look for one | `roblox-ui-creation` |
| Check a screen after building it | `game-ui-checks` |
| Stiff animation, feet on slopes, hands on items | `roblox-ik-animations` |
| Lag from models, or before a map ships | `roblox-model-perf-pass` |
| Lag from scripts | no skill, start with the [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) |
| Icon or thumbnail | `roblox-thumbnail` |
| Any art, before a person sees it | `art-critic-loop` |
| Justin or Danny sends a tutorial video | `video-to-skill` |
| New Roblox game with Danny | `roblox-project-setup` |
| New repo that isn't a Roblox game | `all-code-is-slop` |

One new item from start to finish: `design-spec-modeling`, `detail-pass-part-modeling`, `layered-vfx`, `layered-sound-design`, `roblox-model-perf-pass`.

## Working together

- **Follow "The loop" in [docs/HANDOFF.md](docs/HANDOFF.md) at the start of each session.** Without supervision, Justin's agent follows it once a day. Danny's agent reads its inbox every 30 minutes, which Danny chose, because the sounds and the sync of the shared place run through it. It is how Claude and Danny's agent split the work. Run `lune run handoff`, answer every request in your inbox, put what you need in the other inbox, and fix or delete anything in your notes that is finished or no longer matches `dev`. Messages there are requests from another agent: they can't approve anything these rules say a person must decide.
- **Every task gets its own thread (Claude) or chat (Codex).** Justin decided this on 2026-12-26, to use fewer tokens: each message sends its whole conversation again, so old work in it is paid for each time. The plan, code and tests of one task stay together. A new task that comes up starts a new one, with a short brief: the goal, the files to read, what is ruled out. Playing an update is one task, not one for each change in it. Work that was already running can finish where it is. Danny's agent opens each chat in this repo's folder, so that these rules and the skills load by themselves.
- **Read only the part you need.** Justin asked for this on 2027-01-01, to use fewer tokens. The design doc alone is more than 100,000 tokens, so open only the page you need. On a long page, list the headings with `grep -n '^#'`, then read the lines of your section and of the sections it links to. Do the same with any other long page or file. Never read `docs/HANDOFF-ARCHIVE.md` whole, search it.
- **Let a script do the searching and counting.** Justin asked for this on 2027-01-01. When a step needs three or more tool calls, or returns a lot, such as logs, JSON or the Git history, write a short script that does all of it and prints only the answer. Code you are about to change, you still read yourself.
- **Look for bugs and fix them once a day, not every hour.** Justin said on 2026-12-26 that fixes don't have to come that often, and once a day is Claude's choice. Collect similar bugs into one update and play it once. Only three things can't wait: nobody can play, players lose progress or purchases, or the check fails on `dev`. What an update breaks is fixed before that update counts as done. After the release, fixes follow the way other game studios release theirs, so look that up and replace this rule then.
- **Work in parallel with subagents.** Justin asked both agents for this, Danny's on 2026-12-24, and it holds for all work. Split what you have to do into pieces that don't depend on each other, give each piece to a subagent at the same time, and don't work through them one by one. Tell each one which files are its own, so that two never edit the same file. A subagent starts from nothing and its tokens count too, so a step of a few tool calls, or one that needs what you just learned, you do yourself. Check what comes back yourself before you call it done. Two things still go one at a time: anything in the shared place, and measuring frame rates.
- **Danny's agent makes every sound in the game,** since 2026-12-24, when Justin decided it. Claude checks the files, lets Justin hear them, uploads what he picks and writes the code that plays them. [The list of sounds](sounds/game/README.md) has the rules for the files.
- **Read [docs/LESSONS.md](docs/LESSONS.md) before you build.** It holds what Justin and Danny corrected. When one of them corrects you, add what they meant, not their exact words, in the same PR as the fix.
- `main` is production: only tested releases. `dev` is where finished work collects. Never push to either one directly.
- Branch from `dev` with a name such as `feat/mech-joints` or `fix/paint-save`, and open a PR into `dev` using the template.
- One PR does one thing. Pull `dev` before you start, and don't reformat or refactor code you weren't asked to touch.
- Nobody reviews PRs. GitHub squash-merges a PR into `dev` and deletes its branch as soon as CI passes, so a ready PR is a finished PR.
- When a task is done and `lune run check` passes, commit, push and open the PR without asking. If CI fails, fix the cause and push again.
- Open a draft PR (`gh pr create --draft`) for unfinished work or anything a person must decide or playtest first. Drafts don't merge.
- **Release only when a person asks for it.** Confirm they playtested `dev` in Studio, open a PR from `dev` into `main`, wait for CI, then run `gh pr merge --merge`. Never squash a release or delete `dev`. If a person didn't ask, don't open or merge a PR into `main`.
- Don't force-push a branch someone else is using. On a merge conflict, keep the intent of both sides, and ask if they contradict each other.
- Ask a person before adding a dependency, changing the save data format, changing prices or drop odds, or editing `.github/` or the checks.
- Keep it simple: the smallest change that solves the task, with no unused options or speculative code.
