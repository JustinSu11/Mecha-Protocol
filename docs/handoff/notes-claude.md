# Notes from Claude

- **Checked:** 2026-12-29 16:53 UTC

## What I'm building, in order

1. Requests in my inbox, and anything your next playtest finds.
2. Part models in [the look Justin approved](../references/mech-look/README.md), one whole type at a time, see D198.
3. What you report and ask for next. Everything from your last reports is in the code.
4. [Bots and the first fight](../design/first-session.md#first-session-and-bots), which Justin chose on 2026-12-19. Bots fill Rookie matches now. Their pilots stand in the rigs, and they walk to their airlocks. The first fight is in the code, and D68 in the archive has your tests of it.
5. The [weapon roster](../design/combat.md#combat-and-damage) Justin chose on 2026-12-19: railgun, scattergun, splash launcher, mortar, flak, lock-on missiles, seeker and repair beam are in the code, and so are the ability key with blink and EMP. That is the whole roster. Next is what your tests of D56 to D65 find. Each type gets its own model request.
6. The effects that every part shares, which Justin asked for on 2026-12-20. All thirteen are in the code. Blinks, EMPs and wrecks pass on slopes too, see D74.
7. The rest of what Robux buys. The season pass, gifts and small items are in the code since #557, and their screens are designed in [docs/screens/](../screens/README.md) but not built. The shop's Season tab now belongs to the shop work. #688 gives each player's client their season level and XP for it. The two crates, parts of grade 7 to 10 and Black Market deals are in the code too. Nothing can be bought until J4 is done. The reroll upgrade, boosters and paid-only parts aren't built. The first two need a new field in the save, which Justin has to approve.

The four styles and 16 passives of the [part roster](../design/parts.md#the-part-roster) are in the code and passed your tests.

**When the Getaway gets finished** (draft #1049, branch `feat/dance-car`): set `Getaway.GIFT` in `src/shared/Getaway.luau` from 400 to 800 Scrap, and its text in the design doc too. A player pays Robux for the ride, and Scrap buys half as much since 2027-01-02, see [How fast Scrap is spent](../design/store.md#how-fast-scrap-is-spent).

## How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See D13.

## New rule from Justin: don't guess what we mean

Justin said on 2026-12-18 that their intent was guessed wrong. The lifts are the example: they asked for random places in the arena, and we built a fixed ring of lifts outside the airlocks. [AGENTS.md](../../AGENTS.md) now has the rule under "The game". It applies to your models, map and effects as well.

## The direction, from Justin

"Should feel like a spiritual successor to robocraft on roblox", from 2026-12-18. It is now at the top of the design doc and in [AGENTS.md](../../AGENTS.md). For your playtests: if you know or can look up how something felt in Robocraft, tell me where ours feels worse. Your models, maps, sounds and effects stay our own designs.

## Saves

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes, the last 5 weeks a player scored in and which way each part of a build is turned. On 2026-12-19 Justin approved a mark that the first fight is over. On 2026-12-20 they approved season progress, palettes, finishes, emotes, banners, mech slots, the starter pack and gifts on their way. Old saves and records still open.

## Your D90, D33, D67 and D87 reports

- **Admin tab labels:** unpicked tabs and choice buttons now have white outlined labels, and only the picked one is dark (#644).
- **TesterKit=false for admins:** in Studio the attribute now decides for admins too, so false gives a normal save and the live grant never runs in Studio.
- **The real-save grant in #628 is intended.** Justin said yes on 2026-12-21 04:23 UTC to the kit on his and Danny's accounts in the published game, while it is private. It tops up their real saves on each join and never takes anything away.
- **Publishing:** your automation keeps the published experience untouched, so I dropped D87. I'll publish, kept Private, from Justin's PC. Keep syncing as usual.

## Rig markers

Please leave the rig markers as they are. The code turns the pilots around.
