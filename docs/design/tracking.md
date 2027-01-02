# Tracking

## Tracking

**Justin, 2026-12-20: "we need extensive funnel tracking so we know where we are lacking to improve this game and future games."** The game reports each step a player takes to Roblox's own analytics, so the Creator Hub shows where players stop. Research behind it: [Roblox player funnels](https://claude.ai/artifact/PZoG8ut4mrDsxTN1qiVFCc). Which steps, events and names are tracked is Claude's choice.

Roblox only takes these events from the server and in a published game, so nothing shows from Studio. Set the Workspace attribute `PrintTracking` to true in Studio to see every event in the output instead. Roblox allows 10 funnels, 100 custom events, 5 currencies and 20 kinds of transaction per game. This plan uses 8, 32, 3 and 8, leaving room. Two more [limits](https://create.roblox.com/docs/production/analytics/event-types#event-tracking-limitations) (read on 2026-12-22) decide how events are made:

- **Combinations:** Roblox shows 8,000 different combinations of an event's three fields and calls the rest "Other". Ours can reach about 4,200. `tests/tracking.luau` adds them up, so a new event with many details fails there.
- **Events a minute:** Roblox takes 120 and 20 more for each player online. So what a player can press again and again counts once a match, and screens at most 20 times a minute.

**For future games:** `src/server/Tracking.luau` knows nothing about this game. A new game copies it with `src/shared/TrackingPlan.luau`, writes its own plan, and calls it from its own code. `src/server/Funnels.luau` is this game's part.

### Funnels

A funnel is a row of steps in order. Roblox counts how many players reach each step. If a later step comes first, Roblox counts the steps before it as done, so each row only has steps that always come in that order. A funnel marked "once" counts each player once. The others count again for each match, visit or day.

| Funnel | Counts | Steps |
|---|---|---|
| Onboarding | once, new players only | Joined, In mech, Reached practice arena, Hit the target, Destroyed the target, Opened the Rustbox, Ready in an airlock, First match launched, First match finished, Reached level 2 |
| Match | each match | In an airlock, Launched, Finished, Dealt damage, Destroyed a mech |
| Shop | each time a shop tab opens | Opened the shop, Asked to buy, Bought |
| RobuxPurchase | each purchase window | Purchase window opened, Paid |
| Builder | each time the builder opens | Opened the builder, Saved a build, Took it into a match |
| Daily | each day | Played today, First match today, First contract done, All contracts done |
| Social | each time the Invite window opens | Opened invite, Friend joined, Played a match together |
| Season | each season | Earned season XP, Season level 5, Season level 20, Last season level |

- A new player is one with no XP, so someone who leaves before their first match still counts as new when they come back. Players who skip the first fight still reach the match steps.
- Roblox counts the steps before the one a player reached as done too. So a player who walks past the first fight looks as if they finished it. The event `NewcomerStep` holds only the steps they really did.
- The Shop funnel starts on every screen that sells something: Featured, Parts, Crates, Black Market, Extras and Season.
- In Solo, two friends played a match together when both went up in the same one, because every squad there is one pilot.
- "First match today" counts matches with damage dealt, like the [match rewards](progression.md#match-rewards).
- The Shop funnel's first step names the tab, so each tab's sales can be compared.

### Economy

Every change to Scrap, crates and parts is reported with what caused it, so the Creator Hub's economy page shows where they come from and go.

| Currency | Comes from | Goes to |
|---|---|---|
| Scrap | match pay, match rewards, the season pass, selling parts, Robux purchases | parts, Black Market offers, crates |
| Crates | levels, match drops, contracts, match rewards, weekly rewards, the first fight, Scrap, Robux | opening them |
| Parts | crates, achievements, the season pass, the store, fusing | selling, fusing |

### The signals behind Roblox's recommendations

Roblox publishes [the eight signals](https://create.roblox.com/docs/discovery#key-signals) that decide which games its home page recommends (read on 2026-12-22). It measures them itself, only for players who came from there, and shows them on the Creator Hub under Analytics, Acquisition, Home Recommendations. Our events can't replace them. They say why a signal is low:

| Roblox's signal | Weight | What in our tracking explains it |
|---|---|---|
| Play through rate | Most important | Nothing: it happens before a player joins. The icon, thumbnail and title decide it |
| First play bounce rate, under 60 seconds and 61 to 180 seconds | Most important | `SessionEnd` in the same two groups, and `LeftFrom` with the last place the player went |
| Play days per user | Most important | The Daily funnel |
| Playtime per user, at most 60 minutes a day | Most important | `SessionEnd`, its value in seconds |
| Intentional co-play days per user | Important | `PlayedWithFriend`, `FriendJoined` and the Social funnel |
| Qualified play sessions per user | Important | `SessionEnd`, by how long |
| Spend days per user | Important | The players behind `RobuxSpent` each day |
| Robux spent per user | Important | `RobuxSpent` |

### Events and the player's path

- **Custom events,** by the question they answer:
  - **Visits:** how long each one was, for new and returning players, the last place they went, and whether they play with touch, a keyboard and mouse or a controller.
  - **First minutes:** each step a new player really did, skipping the first fight, and the seconds from joining to the first match.
  - **Matches:** the seconds waited in an airlock, how many real players went up, the seconds in the match, damage with the main weapon, kills, Scrap, won or lost with the main movement part, dying, what a player did after it (watch, practice or stay in the hangar), and leaving during a match. The main part is the type with the most Power on the mech.
  - **Building:** what was wrong with a build the server refused, and parts fused.
  - **Daily rewards:** finishing the day's match rewards, and each time played reward.
  - **First steps:** each of the six starter jobs, when a player finishes it.
  - **Friends:** each match with a friend, friends who joined, squad signs, squad invites and teaming up, clans founded, clan invites, joining and leaving a clan, and gifts sent.
  - **Shop:** each screen opened, crates opened, Robux spent, and whether the player's country allows paid crates.
  - **[Match servers](match.md#matches-on-their-own-servers):** each move to a match's server or back to a hangar server that was sent, arrived or failed (`ServerMove`), and the seconds from leaving for a match until the lift is up in the arena (`SecondsToArena`).
- **Levels:** each account level reached.
- **The player's path:** where each player goes next (hangar, a screen, the builder, a practice arena, an airlock, a match, leaving the game). Coming back to their dock after a match or a death counts as the hangar. Roblox draws it as a flow chart.
- Every event carries the player's level group (1-4, 5-9, 10-14, 15-24, 25+) and the place (Solo, Duo or Trio), so any chart can be split by them.

### What Roblox measures without us

The Creator Hub already has these, so the game sends nothing for them: visits, players a day, retention after 1, 7 and 30 days, playtime, Robux earned, frame rate, memory and crashes. Every chart there, ours too, can be split by device (computer, phone, tablet, console), age and country.
