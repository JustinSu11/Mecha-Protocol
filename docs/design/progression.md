# Progression

## Parts and progression

Every type of part can be earned by playing, up to Meltdown-Grade (9). The top three grades come from Robux crates, with a tiny chance in the best free crate and a very long road through fusing. Paid-only parts are slightly better versions of normal ones. A new player starts with a kit that already passes the three checks.

**Testers in Studio have everything.** Justin asked on 2026-12-21 that testers can try every part and screen. Every player in a Studio playtest gets a save with 40 of every part, 50 of every crate, every palette and finish, account level 120, the level of the last title and border, every achievement and 10 million Scrap, and goes straight to the hangar. Their real save is neither read nor written, so nothing reaches a live server. To play with a normal save, such as for the first fight or a test of real saving, set the Workspace attribute `TesterKit` to false. That goes for Justin's and Danny's accounts too: the live grant below never runs in Studio. The amounts are Claude's choice.

Justin asked on 2026-12-21 to test the published game too, while it is private. The accounts in `src/server/Admins.luau` (Justin's Conbano01 and Danny's GummyChamp7) get the same kit in their real save each time they join: it tops up what they used and never takes away what they have more of.

**The admin panel.** Justin asked on 2026-12-21 for an admin panel for him and Danny, with tester tools and moderation, and approved [its design](../screens/README.md#admin-panel). Only the accounts in `src/server/Admins.luau`, and anyone in a Studio playtest, see the ADMIN button. On foot it is the last one in the menu at the left edge (Claude's choice). In a mech and in a match it is purple at the top left, moves out of the way of the match lines and the other buttons, and hides while a window or the builder is open. The server checks every press again. It has three tabs:

- **Players:** give parts, crates, Scrap and XP; go to, bring, heal, god mode and freeze; kick, ban for 1 day, 7 days or forever, and wipe a save. Kick, ban and wipe ask once more first. A ban covers every server and the player's other accounts.
- **Match & me:** start the fight now, skip the break, end the fight with the normal pay; set how many squads of bots join each match, or none; announce to this server or every server, which shows a banner near the top of the screen, also in a match, with the word ANNOUNCEMENT before the text, no sound, for 6 seconds or longer for a longer text; shut down the server; god mode and hiding for yourself; refill your kit, or play one visit as a new player: nothing you do or buy in it is kept, and your own save is back the time after.
- **Bans:** ban someone who isn't here by username or user ID, and a list of who is banned with Unban.

**Testing a move between servers.** TEST MOVING, under Match & me, moves the admin to a new server and back ten times and shows how long it took, before each match gets a server of its own. With the 6 second lift ride, 9 of 10 moves into the arena within 20 seconds is fast enough and over 40 is not worth it, as Justin approved on 2026-12-24. In between it is slower than hoped but still worth it (Claude's choice, like the whole tool).

Claude's choices: the button's place, the amounts the panel can give at once (100 parts or crates, 10 million Scrap, 1 million XP), and that bots follow the match's own bracket (the design's bracket list was left out).

| Source         | What it gives                                                                                   | Costs             |
| -------------- | ----------------------------------------------------------------------------------------------- | ----------------- |
| Starter kit    | 2 legs, 1 cannon. Body blocks are free                                                      | Nothing           |
| Account levels | A crate at every level, without end. See [Levels](#levels)                                     | XP from matches   |
| Match rewards  | Scrap every match, for time survived, damage, support, kills and the win | Nothing           |
| Achievements   | A specific part for a feat, such as 100 ram kills                                               | Nothing           |
| Daily contracts | A crate for each of three small jobs a day. See [Daily contracts](#daily-contracts) | Nothing |
| Match rewards | Scrap and crates for the 1st, 2nd, 4th, 6th, 8th and 10th match of a day. See [Match rewards](#match-rewards) | Nothing |
| Free crates | Mostly parts up to grade 6. Grade 7 and up is very rare. See [Crates](crates.md#crates) | Earned by playing. All but the Doomsday Crate can also be bought with Scrap. The Doomsday Crate is sold for Robux instead |
| Store | A specific part of your choice. See [Store](store.md#store) | Scrap for grades 1 to 4, Robux for grades 5 to 10 |
| Paid crates | Random parts of grade 8 to 12, including paid-only ones | Robux |

- **One earned currency:** Scrap. It comes from match rewards and from selling spare parts, and it buys specific parts of grade 1 to 4 in the store, and every free crate except the Doomsday Crate.
- **Achievements** count what a player does in matches where they dealt damage, never in practice arenas. Each gives one fixed reward, once. Starting values:

| Achievement | Feat | Reward |
| --- | --- | --- |
| First Blood | Destroy 1 mech | Salvage blade |
| Yard Boss | Destroy 100 mechs | Military machine gun |
| Reaper of the Yard | Destroy 1,000 mechs | Doomsday Crate |
| Sharpshooter | Destroy 100 mechs with guns | Military cannon |
| Fender Bender | Destroy 10 mechs by ramming | Street ram plate |
| Battering Ram | Destroy 100 mechs by ramming | Military ram plate |
| Chop Shop | Destroy 100 mechs with blades | Military blade |
| Knuckle Sandwich | Destroy 10 mechs with fists | Street fist |
| Giant Slayer | Destroy 10 mechs with at least twice your Power | Military thruster |
| Last One Standing | Win 1 match | Street shield |
| Cell Block Champion | Win 10 matches | Military shield |
| King of the Junkyard | Win 100 matches | Doomsday Crate |
| Lifer | Deal damage in 100 matches | Riot cannon |
| Wrecking Crew | Deal 100,000 damage | Riot machine gun |

- **Levels are the main path** to crates, and every level is one more. Achievements and the store give a specific part. See [Levels](#levels).
- **Rarity:** every part has one of 12 grades. See [Part grades](parts.md#part-grades).
- **Duplicates are kept,** because builds need every copy. Players can sell spares for Scrap.
- **Basic parts are cheap.** Body blocks are free, and low-grade structure parts cost very little Scrap.

### Levels

Justin decided on 2026-12-24 how account levels reward: "how overwatch does it with infinite levels pretty much and crates for rewards every level with the rarity climbing up every 10 and capping at the highest free crate. Also every 10 levels should give like a border or something on their profile and a title." Before that, there were 41 levels and each gave a fixed Junk-Grade part.

- **Levels never end.** Every level gives a crate, and Junk parts no longer come from levels:

| Levels | Crate for each level |
| --- | --- |
| 2 to 10 | Rustbox |
| 11 to 20 | Lockbox |
| 21 and up | Warden Crate |
| Every 50th | Doomsday Crate |

- **Every 50th level gives a Doomsday Crate,** the highest free crate, in place of the Warden Crate. Justin chose this on 2026-12-24. That the rarity changes after levels 10 and 20 is Claude's reading of "every 10", which the three crates below Doomsday allow twice.
- **Level crates are free crates** with their normal odds, so the rules for paid random items don't apply to them. A Doomsday Crate can hold a part of grade 10 to 12.
- **An [XP boost](store.md#server-boosts) costs Robux,** so for players who may not buy paid random items, the XP it adds counts for the season but not for their account level (Claude's choice, to be safe).
- **XP for each level** (starting values, Claude's choice): level 2 takes 200 XP, about one decent fight, and each level after it takes 50 more, up to 2,150 XP at level 41. Every later level takes 2,150 too, about 11 decent fights, so the next one is never out of reach. At about 2,900 XP a day, which is 90 minutes of play, that is level 10 on the second day, level 41 after 16 days and level 120 after 75.
- **The first match always reaches level 2.** Justin chose this on 2026-12-23 as part of [the plan for a new player's first hour](first-session.md#the-first-hour). A first match that would pay less than the 200 XP it takes is topped up to 200, also without damage dealt. It still pays no Scrap then. Level 2 gives a machine gun next to its Rustbox, because Justin chose that gun on 2026-12-23, so the first match changes how a new player fights. Keeping both is Claude's choice.
- **Every 10th level gives a border for the profile.** A new one each 10 levels, named and colored after the 12 [part grades](parts.md#part-grades): level 10 is Junk and level 120 is Calamity. From level 130, each further 10 levels add one star, as Overwatch does. `Borders.at` in `src/shared/Borders.luau` says which one a level has. The grades and stars are Claude's choice. Justin approved [their look](../screens/ten/borders.jpg) on 2026-12-25, after he turned down a first set of flat outlines. They are metal frames that `models/borders/` builds, after Overwatch's portrait frames and League of Legends' level borders. The opening for the number is the same in all twelve, and the pieces around it grow with the level. Levels 10 to 60 look like their grade's name, and light starts at level 70. The stars after level 120 hang in an arc below the number, five at most. Awards has a second tab, Borders, with all twelve, their titles, your own marked and the ones you lack dimmed. The level in its border also stands beside a pilot's name over their head in the hangar and yard, and on their stats page. Over mechs in a fight the tags stay as they were.
- **Every 10th level up to 120 gives a [title](store.md#titles).** The names are Claude's choice.
- **Levels already paid are never paid again.** A player who was at level 41, the last one until now, with more XP gets each further level once. Players who already passed a title's level get the title when they join. Both are Claude's choice.
- **A new level says what it gave.** Back in the hangar, a [small card](../screens/ten/level-card.jpg) at the right names the level and its crate, and at a 10th level the new border and title. Several levels at once are one card. Its button opens the crates page of the shop, never a crate by itself. It goes after 12 seconds, at its X, or when the player queues, opens a window or gets into a match. It never shows during a fight or the results (Claude's choice). The results say it under the level's bar too.

### Daily contracts

Three small jobs a day give players a reason to come back tomorrow. Justin agreed on 2026-12-19 to three contracts a day, with no streaks and no penalty for a missed day, and decided that they give crates, not Scrap. The details below are Claude's choices and starting values.

- **Everyone gets the same three,** and new ones come at 00:00 UTC, when the [Black Market](store.md#store) changes too.
- **One easy, one medium and one hard.** The three of a day never count the same thing, and the days differ.

| Tier | Contracts |
| --- | --- |
| Easy | Deal damage in 2 matches. Deal 2,000 damage |
| Medium | Destroy 3 mechs. Deal 5,000 damage. Deal damage in 4 matches |
| Hard | Win a match. Destroy a mech by ramming. Destroy 6 mechs |

- **Each gives one Rustbox, once.** A Rustbox can't hold a part of grade 7 or higher, so those stay as rare as [Crates](crates.md#crates) wants. Justin chose the Rustbox on 2026-12-19. The crate arrives by itself at the end of the match that finishes the contract, and the match results name it.
- **Only matches count,** and only ones where the player dealt damage, as for achievements. Practice arenas don't count. Destroying a [bot](first-session.md#bots) counts like destroying a player.
- **Nothing carries over and nothing is lost.** Unfinished contracts go away at midnight. There is no streak, no bonus for days in a row and no reminder that a day was missed.
- Every contract can be done with the starter kit. None needs a certain weapon or a stronger enemy.
- **The DAILY button** in the hangar opens them on the Contracts tab of the [DAILY window](#match-rewards), with a bar for each, the crate it gives and the time until the next three.

### Match rewards

A row of rewards for playing more matches in a day, so there is always a reason for one more. Justin asked for it on 2026-12-20 and chose a daily row all year over a December-only calendar. He wants players to see every reward and the match that earns it up front, not hidden behind doors, so they want to reach the next one.

**How much it gives.** On 2026-12-21 Justin chose the share that Clash Royale and RIVALS use: a match pays the ordinary currency, and crates come from the day's goals. In [Clash Royale](https://support.clashroyale.com/hc/ms/articles/49484956220443-Daily-Battle-Rewards) the rewards for the first 10 wins of a day are where battle gold and cards come from. In [RIVALS](https://timesaver.gg/blog/how-to-get-keys-in-roblox-rivals) a match gives no keys, and the daily tasks do. So single fights no longer drop crates, every match up to the 10th gives something, and this row plus the [daily contracts](#daily-contracts) were about 60% of what a day of 10 decent fights pays: 23,900 in Scrap and the Scrap prices of that day, next to 16,000 Scrap from the fights. Crates cost [twice as much](store.md#how-fast-scrap-is-spent) since 2027-01-02, and the rewards stayed the same. The amounts below are Claude's choices. The other option was [Tower Defense Simulator](https://tds.fandom.com/wiki/Playtime_Rewards), whose playtime chests are about 3% of what its matches pay.

| Match of the day | Gives |
| --- | --- |
| 1st | 300 Scrap |
| 2nd | Rustbox |
| 3rd | 500 Scrap |
| 4th | Rustbox |
| 5th | 800 Scrap |
| 6th | Lockbox |
| 7th | Rustbox |
| 8th | 1,500 Scrap |
| 9th | Rustbox |
| 10th | Lockbox |
| 15th, 20th, 25th and every 5th after | 500 Scrap |

- **After the 10th a small reward keeps coming,** so a long day never runs out. Justin approved it on 2026-12-24. Every 5th match and the 500 Scrap are Claude's choice.
- **Only matches count,** and only ones where the player dealt damage, as for contracts. Nobody earns it by standing still.
- **Each reward comes by itself** at the end of the match that earns it, and the match results name it.
- **It starts again at 00:00 UTC,** with the contracts. Missing a day costs nothing, and nothing carries over.
- **The DAILY window** has three tabs, and [First steps](first-session.md#first-steps) before them for new players: Matches, [Time played](#time-played) and Contracts, in the shop's look. Matches shows today's count out of 10, or out of the next reward's match after that, with a bar, the time until the reset, and all ten rewards as cards in one row, each with its match underneath. Earned ones get a tick. The next one gets a gold ring and a "1 MORE!" tag, because people push harder the closer the next reward looks (goal-gradient effect). Lockboxes are gold. The 10th is bigger, purple and glowing, with a FINAL tag. Green stays for buying only. The Contracts tab shows the three contracts as cards, and has a red dot until the player has looked at the day's three. The DAILY button itself shows today's matches, such as 3/10, or 12/15 after the 10th. On a controller, L1 and R1 go through the tabs. What comes next and the weekly crate stay in sight at the bottom while the cards scroll, and only a little of the hangar shows through the window, so small text stays readable (both Claude's choice). The design is in [docs/screens](../screens/README.md#daily-match-rewards-and-contracts).
- **After a match that earns one,** a card pops in with light rays behind it, once the results have closed, so the card and the results table never lie over each other (Claude's choice): "MATCH 5 REWARD!", what it gave, the bar and what comes next. It closes when the player gets into the mech, and waits while they are in it, because the mouse steers there (Claude's choice).
- References: Roblox's [Engagement Rewards](https://create.roblox.com/docs/resources/feature-packages/engagement-rewards) package, which lists every reward and its state; [daily reward calendars](https://www.gamedeveloper.com/business/the-science-craft-of-designing-daily-rewards-and-why-ftp-games-need-them) such as Cookie Run, which show the whole schedule ahead; and the backlash when [Fortnite's Winterfest](https://www.altchar.com/game-news/fortnite-winterfest-rewards-now-require-daily-logins-to-unlock-everything-aBtl87r0EEIf) made missed days lost, which is why nothing is lost here.
- Not decided: a holiday part on the last reward in December. See [Holiday items](store.md#holiday-items).

### Time played

A second daily row, next to the one for matches, for the minutes a player plays that day. Justin asked for it on 2026-12-22. The steps, the amounts and what counts are Claude's choice.

| Minutes of the day | Gives |
| --- | --- |
| 5 | 100 Scrap |
| 10 | 200 Scrap |
| 20 | Rustbox |
| 30 | 300 Scrap |
| 45 | 500 Scrap |
| 60 | Rustbox |

- **The steps** follow [Tower Defense Simulator](https://tds.fandom.com/wiki/Playtime_Rewards), which used 5, 10, 20, 30, 45 and 60 minutes until October 2025. The row ends at 60 because [Roblox counts at most 60 minutes per player a day](https://create.roblox.com/docs/discovery). The first crate comes at 20 minutes, about where the longest 1% of sessions on Roblox end.
- **The whole row is worth 7,500 Scrap,** less than a fifth of what matches and contracts give in a day, so fighting stays the best way to earn.
- **Time counts everywhere in the game:** the hangar, the builder, practice, watching and fights. It pauses when the player has touched nothing for 2 minutes, so standing still doesn't earn it.
- **Each reward comes by itself,** with a small alert in the top right corner. During a match the alert waits until the player is back in the hangar.
- It starts again at 00:00 UTC. Missing a day costs nothing, and nothing carries over.
- The design is in [docs/screens](../screens/README.md#daily-match-rewards-and-contracts).
