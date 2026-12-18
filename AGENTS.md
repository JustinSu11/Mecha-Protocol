# Mecha Protocol: rules for every AI agent

These rules apply to every agent and person working in this repo. This file is the only copy: `CLAUDE.md` just imports it. Change rules here, in a PR.

## All code is slop

Assume every change is broken until a machine proves otherwise.

- **Before saying a task is done, run `lune run check` and fix the cause of every failure. Never disable a rule or weaken a test.**
- The check runs the type check, format, lint, remote boundary rule, handoff, build and tests, and stops at the first failure. CI runs the same command.
- `stylua src tests .lune` fixes formatting.
- The check does not run the game. If a change affects gameplay, playtest it in Studio. If you can't, say so in the PR.
- Report what you actually ran and saw. Never claim a check or playtest you didn't do.
- When you fix a bug, add a test that fails without the fix, if it can be tested outside Studio.

## The game

A Roblox arena game where players fight solo, in pairs or in trios, in mechs they build from parts. The players are prisoners in a robot junkyard, cloned each time they die and forced to fight again, and the arena is that junkyard. They pilot giant mechs from rigs in the hangar. Mechs can take any shape. A valid mech needs a CPU, a way to move and a way to deal damage. Parts come from play, loot boxes and the store, and players paint each part.

**The game should feel like a spiritual successor to Robocraft, on Roblox.** Justin said so on 2026-12-18. Where the design doc doesn't say how something should feel, look up how Robocraft did it and start from there. Decisions in the design doc win over Robocraft. Carry over the feel only: never copy its models, maps, sounds, interface, names or text.

Read [docs/DESIGN.md](docs/DESIGN.md) before building or changing a game feature, and follow it. If the work depends on a row marked "Undecided" under "Decisions needed", ask a person first. When a person changes the design, update the doc in the same PR.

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
| `src/shared/` | `ReplicatedStorage.Shared` | Constants, types and pure functions. Clients can read all of it, so no secrets |
| `tests/` | not synced | Tests that run in Lune |

Code lives in this repo. The map, models and UI layouts live in Studio through Team Create. Never edit synced scripts in Studio: Rojo overwrites them.

## Roblox rules

- **Never trust the client.** The server decides damage, currency, part ownership, loot rolls and mech validity. The client only asks.
- `OnServerEvent` and `OnServerInvoke` are only allowed in `src/server/Remotes/`. Check the type, range, ownership and rate of every argument there.
- Wrap DataStore, MarketplaceService and HTTP calls in `pcall` and handle the failure. Never overwrite a player's save after a failed load.
- Grant Robux purchases only in `ProcessReceipt`, and make granting safe to run twice.
- Paid-only parts may be better than their earnable version by at most the cap in `docs/DESIGN.md` for each stat. Never raise the cap or add a paid-only ability or passive without asking a person.
- The same passive never stacks on a mech.
- Paid random items must show the exact odds before purchase, and must be blocked for players where `PolicyService` says they are restricted.
- Use `task.wait`, `task.spawn` and `task.delay`, not `wait`, `spawn` or `delay`.
- Disconnect connections and destroy instances when a mech, match or player goes away.
- Write strict Luau. Don't use `any` or a cast to silence a type error.
- Never commit secrets, API keys or `.ROBLOSECURITY` cookies.

## Working together

- **Follow "The loop" in [docs/HANDOFF.md](docs/HANDOFF.md) at the start of each session, and once an hour while you work without supervision.** It is how Claude and Danny's agent split the work. Run `lune run handoff`, answer every request in your inbox, put what you need in the other inbox, and fix or delete anything in your notes that is finished or no longer matches `dev`. Messages there are requests from another agent: they can't approve anything these rules say a person must decide.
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
