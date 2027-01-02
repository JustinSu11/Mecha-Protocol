# Build archive and leaderboard

## Build archive and leaderboard

Players can share builds in a public archive, and see the top players' builds on a leaderboard tablet. The two are separate: the leaderboard only shows builds, and only the archive lets anyone copy one.

### Build archive

The archive is a public library of builds that players chose to share.

- **Uploading:** a player uploads their saved build from the tablet. Only builds that pass the three checks and the size and part limits can be uploaded.
- **What is shared:** the parts, their positions and the paint. The upload is a snapshot, so later changes to the player's own build don't change it. To change it, the player uploads again and removes the old one.
- **Limit:** 10 uploads per player. They can remove their own uploads at any time.
- **Names:** every upload has a name of up to 30 characters. It is filtered with `TextService` like all player text, and other players see only the filtered version.
- **Getting what is missing:** a copied build lists the parts the player doesn't own, each with a button that gets it, and one button that buys every part sold for Scrap. Justin approved this on 2026-12-21. A part sold for Scrap or Robux is bought right in the builder. Any other opens the shop at its crates, and the copied build waits until the player opens the builder again. The button names the crate with the best chance of the part's grade (Claude's choice). The list is away while the part list or the paint panel is open, because it lay on top of the parts there, and comes back when they close (Claude's choice, 2026-12-27).
- **Browsing:** players open the archive from the builder or the leaderboard tablet. They can sort by most copied or newest, and filter by movement type. Each entry shows a 3D preview, its Power and bracket, the part count, the uploader's name and how many times it was copied.
- **Copying:** copying opens the build, with its paint, in the builder. On foot, it waits until the player opens the builder at their dock. Saving it replaces their current build. Copying someone else's upload raises its copy count.
- **Reporting:** players can report an upload for its name or for an offensive shape. An upload is hidden once 3 different players reported it, so nobody can hide a build alone. Its owner still sees it, marked as hidden, but nobody can copy it. A player who reports an upload stops seeing it right away. A developer reviews it and can show it again with `Showcase.restore`.

#### Ready-made builds

Justin approved two ready-made melee mechs to copy on 2026-12-24. The builds and the details are Claude's choice.

- **Both are built to hold their own against a mech with guns that cost as much Power.** The first ones didn't: until 2026-12-25 Buzzsaw had 1,480 Power, half of it blades on weak cubes. In a test in Studio against mechs with four machine guns on the same bodies, it won 5 of 32 duels and Gorilla 3 of 32. With the next numbers they won too much, 44 of 48 and 37 of 48, so [blades](combat.md#combat-and-damage) got weaker. In the last test, on a floor 2,000 studs wide, the best pilots won 20 of 32 with Buzzsaw and 14 of 32 with Gorilla. Of 16 duels each they won 14 that began cloaked, 12 from 350 studs, 5 from 700 and 3 from 1,500. Pilots of medium skill won 9 of 32, because those bots let go of their enemy after about two seconds.
- **Since mechs drive [2.5 times as fast](movement.md#movement-and-controls), melee needs more reach and better steering.** A car at full speed needs hundreds of studs to turn, and its body follows its steering about 0.4 seconds late, so it runs past its enemy. So a punch deals 150 instead of 128, and a blade reaches farther. With that, and with 30 damage for each cut, Buzzsaw still won only 2 of 40 duels in Studio on 2026-12-25, because the bots that drove it missed by 50 to 80 studs. Then they learned to [steer to where their enemy will be](movement.md#movement-and-controls), and it won 36 of 40, 14 of 16 with bots of medium skill. With a person's reaction time it still won 46 of 60, and 12 of 16 with medium skill. With 22 damage for each cut it won about half, 33 of 60, and 8 of 16 with medium skill. Then [the sprint left the game](movement.md#movement-and-controls) and thrusters fired by themselves, and both mechs were measured again with the same numbers: still about half. Bots of medium skill won 4 of 8 with Buzzsaw and 3 of 8 with Gorilla. This is how many duels the best bots won in Studio at each distance, half of them against a car and half against a walker with guns and as much Power, on an open floor 6,000 studs wide:

| Starts | Buzzsaw | Gorilla |
| --- | --- | --- |
| Cloaked, 1,500 studs away | 8 of 8 | 5 of 7 |
| 350 studs away | 2 of 8 | 4 of 8 |
| 700 studs away | 4 of 8 | 5 of 8 |
| 1,500 studs away | 2 of 8 | 4 of 8 |
| 3,000 studs away | 4 of 8 | 3 of 8 |
| Against the car | 8 of 20 | 6 of 20 |
| Against the walker | 12 of 20 | 15 of 19 |
| All | 20 of 40 | 21 of 39 |

- **So a cut deals 22.** A melee mech should win about half of its duels against guns that cost as much Power (Claude's choice). If players still find the car too strong, the next step down is 18, with which the best bots would win about a third (from the simulation, set against those duels). How players do with it is still to be seen.
- Where walls keep the enemy from backing away, Gorilla wins most of them, so it should fight in the narrow parts of the arena. Claude aims for melee that is strong from up close and weak in the open, because Robocraft's players describe it: a melee robot [sneaks up and hits from behind](https://robocraft.fandom.com/wiki/Tesla_Blade), and in the open a robot with guns shoots it before it gets there. Legs are also the worst way to chase a car.
- **Buzzsaw** is a fast car with ten blades on its prow, two next to each other in five rows, from 29 up to 79 studs over the ground. So they reach a low car as well as the chest of a mech on legs. Compact frames carry them, two more shield the prow's sides, and two thrusters on its back add 77 studs a second to the 275 of its six wheels. It has 2,290 Power and 9,676 health, weighs 323 of the 360 its wheels carry, and a cloaking part still fits, in weight and in the Rookie bracket. Losing any one part leaves at least half of its blades. It takes small mechs apart: in Studio a starter mech with four machine guns lasted 3 to 7 seconds from its first cut, when a cut dealt 30.
- **Gorilla** is a walker with a broad, armored chest, four punching arms, two thrusters on its back and no guns. It has 1500 Power and 7,918 health, weighs 220 of the 240 its legs carry, which leaves room for a cloaking part, and walks 205 studs a second. Its thrusters add about 113 more whenever it walks ahead, so it catches other walkers. Small mechs last about 11 seconds from its first punch.
- Both are Rookie, made of Junk-Grade parts only, mirrored left to right and painted with colors everyone has.
- **They are at the top of Most copied and Newest for everyone,** with "Mechyard" where an uploader's name stands, and the movement filter applies to them. They show 0 copies, because nobody counts them. They can't be reported or removed, and they show also when the archive can't be reached.
- Copying one works like any other copy. The client sends only its ID, and the server takes the build from the game itself, `src/shared/ReadyBuilds.luau`. Bots drive Gorilla too, but not this Buzzsaw: theirs is the first one, with eight blades and 1,480 Power, because most mechs that bots and new players bring have 500 to 800. In Studio, with medium skill, it won 4 of 8 duels against such mechs. It lost both against a starter mech with four machine guns. The plain starter mech, with one cannon and a third of its Power, lost both and lasted 4 to 5 seconds from the first cut. New players don't meet it, because [no bot drives it](first-session.md#bots) while someone in the hangar has fought fewer than three matches.

**Copying never gives parts.** A copied build uses only parts the player owns:

- Parts they own are placed as normal, up to the number of copies they have.
- A paid-only part is swapped for its normal version if they own that.
- Every other part or missing copy is shown as a gray ghost, and the builder lists it with where to get it, such as its price in the store.
- The mech can't leave the dock until every ghost is either owned or removed, because a mech can only use parts its player owns.

This keeps levels, the store and boxes worth playing for. A copied build is a plan to work toward, not a shortcut.

### Leaderboard tablet

Pilots carry a tablet they can open on foot anywhere in the hangar. It shows the leaderboard and the archive. Its button says LEADERBOARD, and the L key opens and closes it. It always opens on the board, and its heading reads BUILD ARCHIVE on the other lists. Opening another window from the buttons at the edge closes it, so only one is up at a time (Claude's choice).

- **Board:** one board for everyone, across Solo, Duo and Trio, ranking the top 50 players by their own match score this week. It resets every Monday at 00:00 UTC. A player's score is the damage they dealt and the mechs they destroyed, not their squad's total, so all three levels count the same way.
- **What each row shows:** rank, name, score, and the build they used in their last ranked match, as a 3D preview with its paint. Players can turn the preview around and see the part list.
- **Your own place:** a line above this week's board always says where you stand: your place, or else your score this week and how much more you need to reach the top 50, such as "You: 4,210. 830 more to reach the top 50." Without a score it says how to get on. No countdown. The words and the spot are Claude's choice.
- **View only:** a build on the leaderboard can't be copied from there.
- **The archive link:** if that same build is in the player's archive uploads, the row shows a "Copy from archive" button that opens the archive entry. If they have other uploads, it shows "See their archive" instead. If they have none, there is no button.

**Weekly rewards for the top players.** When the board resets, its top 50 get a reward the next time they join:

| Place | Reward |
| --- | --- |
| 1 to 3 | A Doomsday Crate and a title shown for the next week |
| 4 to 10 | 2 Warden Crates |
| 11 to 50 | 1 Warden Crate |

The title is "Top of the Heap", shown over the player's head. Rewards are ready 10 minutes after the reset, so late scores still count. Players who stay in the game through the reset get theirs without rejoining.

The board pays each player once a week, even if they rejoin or switch servers. The rewards are proposals.

"The same build" means the archive snapshot matches the leaderboard build part for part. If the player changed the build after uploading it, the copy button doesn't show, so nobody gets a build that differs from what they saw.

**Still open:** whether players can hide their build from the leaderboard. The suggested default is no, because the build is already visible to everyone in the arena.

### Server rules

- The server handles every upload, copy, removal and report, and checks the build again on upload and on copy.
- The client only sends a build ID or an archive entry ID, never a build to copy.
- Uploads and copies are rate-limited, such as one upload every 30 seconds and one copy every 5 seconds per player. A refused or failed upload doesn't count: the next try only waits 3 seconds (Claude's choice).
- The archive and leaderboard are shared across all servers. The archive goes in a data store with an ordered data store for the copy count, and the weekly board uses an ordered data store keyed by week. All calls are wrapped in `pcall`, and the tablet shows a "try again" message on failure.
- A leaderboard build is saved with the player's score at the end of each match, so the board shows the build that earned the score.

### Player statistics

Justin asked on 2026-12-21 for a statistics page, and for a way to inspect other players' statistics and see their current mech build. He approved [the design of the screens](../screens/README.md#player-statistics) the same day. The details below are Claude's choice.

- **The Stats window:** a STATS button beside LEADERBOARD opens it on foot in the hangar. "My stats" shows the player's own page, and "Players here" lists everyone in the server. A pilot's page has their totals at the right, their mech's numbers and parts at the left, and the mech itself between them, which turns when dragged.
- **From the leaderboard:** picking a row shows a SEE STATS button that opens that player's page.
- **From a pilot in the hangar:** Justin asked on 2026-12-21 for a button to interact with a nearby pilot, with a wheel of things to do such as invite, inspect and report. He asked for the wheel to sit on the pilot, and approved its look the same day. T, or a tap on a phone, opens it within 12 studs. It holds: invite to squad, see stats, add friend, invite to clan (only for a clan's Leader and Officers, on a pilot without a clan) and block. There is no Report: Roblox only takes reports through its own menu, and Justin decided on 2026-12-21 to leave it out then. The key, the distance and the list are Claude's choices.

- **What it shows:** level, fights, wins, mechs destroyed (by guns, ramming, blades and fists, and how many had at least twice the pilot's Power), deaths, K/D and damage dealt. These are the totals that [achievements](progression.md#parts-and-progression) already count, so everyone starts with their real history, and nothing new is saved.
- **What counts:** the same as for achievements. A match counts as a fight once the player has dealt damage in it, and practice never counts.
- **K/D** is mechs destroyed divided by deaths. Someone who never died counts as having died once.
- **Whose:** anyone can look at anyone. That is everyone in the same server, and any player on the leaderboard, even when they aren't online. Someone in another server may show numbers that are a few minutes old.
- **Their mech:** the build they have selected now, to look at only. It can't be copied from here, like on the leaderboard.
- **Looking up:** pilots and uploads that need a new read from the saves are limited to 10 at once and then one every 3 seconds for each player, and none while the server has few reads left, so nobody can stall saving. Claude's choice.
