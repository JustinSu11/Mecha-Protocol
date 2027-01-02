# Tracking

## Tracking

**Justin, 2026-12-20: "we need extensive funnel tracking so we know where we are lacking to improve this game and future games."** The game reports each step a player takes to Roblox's own analytics, so the Creator Hub shows where players stop. Research behind it: [Roblox player funnels](https://claude.ai/artifact/PZoG8ut4mrDsxTN1qiVFCc). Which steps, events and names are tracked is Claude's choice.

Roblox only takes these events from the server and in a published game, so nothing shows from Studio. Set the Workspace attribute `PrintTracking` to true in Studio to see every event in the output instead. Roblox allows 10 funnels, 100 custom events, 5 currencies and 20 kinds of transaction per game. This plan uses 9, 36, 3 and 8, leaving room. Two more [limits](https://create.roblox.com/docs/production/analytics/event-types#event-tracking-limitations) (read on 2026-12-22) decide how events are made:

- **Combinations:** Roblox shows 8,000 different combinations of an event's three fields and calls the rest "Other". Ours can reach about 7,300, counting the funnels' details as if they shared the limit (Claude's choice, to be safe). `tests/tracking.luau` adds them up, so a new event with many details fails there.
- **Events a minute:** Roblox takes 120 and 20 more for each player online. So what a player can press again and again counts once a match, or once a shop visit. A device may report 10 things a second and 60 a minute. Of those, 20 screens go out as `ScreenOpened` and on the player's path, and 10 closings of the shop count, each of which lets a new visit begin.

**For future games:** `src/server/Tracking.luau` knows nothing about this game. A new game copies it with `src/shared/TrackingPlan.luau`, writes its own plan, and calls it from its own code. `src/server/Funnels.luau` is this game's part.

### Funnels

A funnel is a row of steps in order. Roblox counts how many players reach each step. If a later step comes first, Roblox counts the steps before it as done, so each row only has steps that always come in that order. A funnel marked "once" counts each player once. The others count again for each match, visit or day.

| Funnel | Counts | Steps |
|---|---|---|
| Onboarding | once, new players only | Joined, In mech, Reached practice arena, Hit the target, Destroyed the target, Opened the Rustbox, Ready in an airlock, First match launched, First match finished, Reached level 2 |
| Match | each match | In an airlock, Launched, Finished, Dealt damage, Destroyed a mech |
| Shop | each tab opened in a shop visit | Opened the shop, Looked at an item, Asked to buy, Bought |
| ShopItem | each kind of item looked at in a shop visit | Looked at it, Pressed buy, Bought it |
| RobuxPurchase | each purchase window | Purchase window opened, Paid |
| Builder | each time the builder opens | Opened the builder, Saved a build, Took it into a match |
| Daily | each day | Played today, First match today, First contract done, All contracts done |
| Social | each time the Invite window opens | Opened invite, Friend joined, Played a match together |
| Season | each season | Earned season XP, Season level 5, Season level 20, Last season level |

- A new player is one with no XP, so someone who leaves before their first match still counts as new when they come back. Players who skip the first fight still reach the match steps.
- Roblox counts the steps before the one a player reached as done too. So a player who walks past the first fight looks as if they finished it. The event `NewcomerStep` holds only the steps they really did.
- The Shop funnel starts on every screen that sells something: Featured, Parts, Crates, Black Market, Extras and Season. How the shop is counted is under [The shop](#the-shop).
- In Solo, two friends played a match together when both went up in the same one, because every squad there is one pilot.
- "First match today" counts matches with damage dealt, like the [match rewards](progression.md#match-rewards).
- The Shop funnel's first step names the tab, so each tab's sales can be compared. ShopItem's first step names the kind of item. Roblox [only splits a funnel by what its first step carried](https://create.roblox.com/docs/reference/engine/classes/AnalyticsService) (read on 2027-01-01), which is why there are two funnels.
- Roblox counts skipped steps as done, keeps one of each step for a session, and [follows only a player's 10 latest sessions of a funnel](https://create.roblox.com/docs/production/analytics/funnel-events), so a visit that goes through more than 10 kinds of item can count one of them twice.
- The game isn't public yet, so adding or moving a step costs nothing now. Later, the chart has to be read [from the day of the change](https://create.roblox.com/docs/production/analytics/funnel-events), and the pages don't say what happens to older numbers.

### The shop

**Claude's choices,** to show where players back out of buying.

- **A visit** lasts from opening the shop until closing it, changing tabs included. The shop stepping aside for a crate's film doesn't end it.
- **An item** is a part's or crate's page, or a mech look's. It is counted by kind and grade, such as "Weapon grade 8", by the crate's name, or as "Look", never by part: there are about 600. The other products (packs, palettes, the season pass and so on) have no page, so pressing their card counts as looking and pressing at once.
- **`ShopFrom`** says what opened the visit: Shop button, Saved part card, Starter card, Level card, Mech list, Builder, Try it, or Other.
- **`ShopEnd`** goes out once a visit: the furthest it got and the tab where it got there, such as "Crates: Window closed". From least to most: Tab only, Looked, Too little Scrap, Refused (the server said no, such as sold out), Pressed buy (Roblox's window opened and nothing more was heard), Window closed (closed or failed with nothing bought), Bought.
- A Robux purchase counts for a visit only if this server opened its window from that visit. One that arrives on another server, or long after, only counts in `RobuxSpent`.
- Roblox's window closing is heard from `PromptProductPurchaseFinished`, which [a cheater could fake](https://create.roblox.com/docs/scripting/security/client-server-boundary), so it only counts. Purchases are only granted from `ProcessReceipt`.
- Buying outside the shop (the builder's missing parts, the clan window) is in RobuxPurchase and not in the shop's funnels.

### Economy

Every change to Scrap, crates and parts is reported with what caused it, so the Creator Hub's economy page shows where they come from and go.

| Currency | Comes from | Goes to |
|---|---|---|
| Scrap | match pay, match rewards, the season pass, selling parts, Robux purchases | parts, Black Market offers, crates |
| Crates | levels, match drops, contracts, match rewards, weekly rewards, the first fight, Scrap, Robux | opening them |
| Parts | crates, achievements, the season pass, the store, fusing | selling, fusing |

### Balance

Justin asked on 2027-01-02 for data that makes balancing easier, and chose adding to Roblox's charts over saving a record of every match. Everything below is Claude's choice.

| Event name | Its value | Split by |
|---|---|---|
| `MatchDamage` | damage dealt in the match | main weapon and its tiers |
| `WeaponOutlived` | percent of the other mechs that fell before this one | main weapon and its tiers |
| `PowerOutlived` | the same | Power group |
| `SecondsInMatch` | seconds until the mech is destroyed or the match ends | Power group |

- **Reading it:** on the Creator Hub under Analytics, Custom events, pick the event, show its average and break it down by the third field. The count says how often players bring each weapon. Across every mech in a match, bots included, the average outlived is about 50%, so a weapon far above the other weapons is too strong, and one far below them too weak.
- **Compare within a level group.** New players meet more bots, so their numbers are higher.
- **Wait for enough matches.** At 100 matches for a weapon, luck alone still moves its average outlived by about 6 points either way, and at 400 by about 3.
- **Tiers** are grouped as 1 to 4, 5 to 8 and 9 to 12, because all 12 for each weapon wouldn't fit in Roblox's 8,000 combinations. **Power groups** are Rookie up to 2,500, Contender up to 7,500, Heavyweight up to 20,000 and Mega above.
- **A mech counts under one weapon,** the type with the most Power on it, and under the tier with the most Power among those. So a mech with mixed weapons says little about the smaller ones.
- Bots' own mechs send nothing, because Roblox only takes events for a player.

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
  - **Matches:** the seconds waited in an airlock, how many real players went up, the seconds in the match, damage, [how long the mech lasted](#balance), kills, Scrap, won or lost with the main movement part, dying, what a player did after it (watch, practice or stay in the hangar), and leaving during a match. The main part is the type with the most Power on the mech.
  - **Building:** what was wrong with a build the server refused, and parts fused.
  - **Daily rewards:** finishing the day's match rewards, and each time played reward.
  - **First steps:** each of the six starter jobs, when a player finishes it.
  - **Friends:** each match with a friend, friends who joined, squad signs, squad invites and teaming up, clans founded, clan invites, joining and leaving a clan, and gifts sent.
  - **Shop:** each screen opened, what opened each shop visit and how far it got, crates opened, Robux spent, and whether the player's country allows paid crates.
  - **[Match servers](match.md#matches-on-their-own-servers):** each move to a match's server or back to a hangar server that was sent, arrived or failed (`ServerMove`), and the seconds from leaving for a match until the lift is up in the arena (`SecondsToArena`).
- **Levels:** each account level reached.
- **The player's path:** where each player goes next (hangar, a screen, the builder, a practice arena, an airlock, a match, leaving the game). Coming back to their dock after a match or a death counts as the hangar. Roblox draws it as a flow chart.
- Every event carries the player's level group (1-4, 5-9, 10-14, 15-24, 25+) and the place (Solo, Duo or Trio), so any chart can be split by them.

### What Roblox measures without us

The Creator Hub already has these, so the game sends nothing for them: visits, players a day, retention after 1, 7 and 30 days, playtime, Robux earned, frame rate, memory and crashes. Every chart there, ours too, can be split by device (computer, phone, tablet, console), age and country.
