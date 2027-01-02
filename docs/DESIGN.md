# Mecha Protocol design doc

First written Dec 15, 2026. These pages are the working copy: change them in a PR.

**All questions under [Decisions needed](design/plan.md#decisions-needed) are settled.** Numbers called proposals or starting guesses can still change in playtests. The Robux deals of the Black Market and the reroll upgrade have no Robux price yet.

Players build a giant mech from parts they earn, paint it part by part, and fight other squads of one to three in a free-for-all arena on Roblox. The riskiest piece is making free-form mechs move well, so the build plan tests movement first.

## How to use these pages

- **This page is only the index.** Find your section below and read that page, or just that section. Don't read them all.
- **Can't find a rule?** Search for it, for example `grep -rn "Getting there" docs/design`. A comment in the code that names a section of this doc means a section on one of these pages.
- **Each fact stands in one place.** Every other page links to it and never repeats it. Rules and numbers belong on the pages, never in this index.
- **A new page or section gets a line here.** `lune run check` fails when a page is missing below, or when a link to a page or section is broken.

## Pages

### [The direction](design/direction.md)

What the game should feel like, the story and the pillars.

- [At a glance](design/direction.md#at-a-glance)
- [Story](design/direction.md#story)
- [Design pillars](design/direction.md#design-pillars)

### [Matches](design/match.md)

Squads, servers and the match from launch to results.

- [Match modes](design/match.md#match-modes)
- [Match cycle](design/match.md#match-cycle)
- [The arena closes in](design/match.md#the-arena-closes-in)

### [The hangar](design/hangar.md)

The ring of docks and what stands in it.

- [The hangar ring](design/hangar.md#the-hangar-ring)

### [Screens](design/screens.md)

What the HUD shows and how every screen looks.

- [HUD](design/screens.md#hud)
- [Look of the screens](design/screens.md#look-of-the-screens)

### [The arena](design/arena.md)

The land, the cover and the maps.

- [The maps](design/arena.md#the-maps)

### [First session and bots](design/first-session.md)

The first hour, tips and bots.

- [The first hour](design/first-session.md#the-first-hour)
- [The first fight](design/first-session.md#the-first-fight)
- [First-time tips](design/first-session.md#first-time-tips)
- [First steps](design/first-session.md#first-steps)
- [Bots](design/first-session.md#bots)

### [Pilots and mechs](design/pilots.md)

Piloting, emotes, outfits, clones and sizes.

- [Piloting](design/pilots.md#piloting)
- [Emotes](design/pilots.md#emotes)
- [Pilot outfits](design/pilots.md#pilot-outfits)
- [Clones](design/pilots.md#clones)
- [Scale](design/pilots.md#scale)

### [Builder](design/builder.md)

Building a mech and what makes it valid.

- [Builder and validity rules](design/builder.md#builder-and-validity-rules)
- [Build mode](design/builder.md#build-mode)

### [Movement and controls](design/movement.md)

How mechs move and every control.

### [Combat and damage](design/combat.md)

Weapons, damage, sounds and Scrap in a fight.

- [What a fight shows](design/combat.md#what-a-fight-shows)
- [What the game sounds like](design/combat.md#what-the-game-sounds-like)
- [Health and Scrap in a match](design/combat.md#health-and-scrap-in-a-match)

### [Progression](design/progression.md)

Ways to earn parts, levels, contracts and rewards.

- [Parts and progression](design/progression.md#parts-and-progression)
- [Levels](design/progression.md#levels)
- [Daily contracts](design/progression.md#daily-contracts)
- [Match rewards](design/progression.md#match-rewards)
- [Time played](design/progression.md#time-played)

### [Parts](design/parts.md)

Passives, the roster, grades and how models look.

- [Passives](design/parts.md#passives)
- [The part roster](design/parts.md#the-part-roster)
- [Part grades](design/parts.md#part-grades)

### [Crates](design/crates.md)

Crates, their odds and how they open.

- [Loot boxes and store](design/crates.md#loot-boxes-and-store)

### [Store](design/store.md)

Everything that is sold, and what Robux buys.

- [A part to work toward](design/store.md#a-part-to-work-toward)
- [Shop plan](design/store.md#shop-plan)
- [Mech looks](design/store.md#mech-looks)
- [Server boosts](design/store.md#server-boosts)
- [Season pass](design/store.md#season-pass)
- [Titles](design/store.md#titles)
- [Pilot ranks](design/store.md#pilot-ranks)
- [Season themes](design/store.md#season-themes)
- [Small items](design/store.md#small-items)
- [Packs](design/store.md#packs)
- [Limited palettes](design/store.md#limited-palettes)
- [Gifts](design/store.md#gifts)
- [Holiday items](design/store.md#holiday-items)
- [Paid-only parts](design/store.md#paid-only-parts)
- [What Robux buys](design/store.md#what-robux-buys)

### [Painting](design/painting.md)

Paint, colors and who is friendly.

- [Friendly and hostile mechs](design/painting.md#friendly-and-hostile-mechs)

### [Build archive and leaderboard](design/builds.md)

Shared builds, the leaderboard and player numbers.

- [Build archive](design/builds.md#build-archive)
- [Leaderboard tablet](design/builds.md#leaderboard-tablet)
- [Server rules](design/builds.md#server-rules)
- [Player statistics](design/builds.md#player-statistics)

### [Settings](design/settings.md)

The settings players can change.

### [Clans](design/clans.md)

Clans.

### [Tracking](design/tracking.md)

What the game counts, and why.

- [Funnels](design/tracking.md#funnels)
- [The shop](design/tracking.md#the-shop)
- [Economy](design/tracking.md#economy)
- [The signals behind Roblox's recommendations](design/tracking.md#the-signals-behind-robloxs-recommendations)
- [Events and the player's path](design/tracking.md#events-and-the-players-path)
- [What Roblox measures without us](design/tracking.md#what-roblox-measures-without-us)

### [Plan and decisions](design/plan.md)

Lessons from similar games, risks, the build plan, decisions and sources.

- [Lessons from similar games](design/plan.md#lessons-from-similar-games)
- [Technical risks on Roblox](design/plan.md#technical-risks-on-roblox)
- [MVP build plan](design/plan.md#mvp-build-plan)
- [Decisions needed](design/plan.md#decisions-needed)
- [Sources](design/plan.md#sources)
