# Crates

## Loot boxes and store

### Crates

**The goal is to earn money.** Grades 10 to 12 (Extinction, God and Calamity) are the Robux grades. Players buy crates to get them, and the best free crate has only a tiny chance of one. The odds and guarantees are settled as starting values (decision 9). Crates, parts and small items have their Robux prices. The Robux deals of the Black Market and the reroll upgrade don't yet.

Robocraft moved its progression to loot crates in 2016 and [removed them all in 2018](https://www.moddb.com/news/no-more-crates-community-feedback), because players disliked random progression and the pay-to-win feeling. Three things guard against that here:

- Grades 1 to 9 never need luck or money. Scrap buys grades 1 to 4, free crates and the Scrap crates give grades 5 and 6, and fusing reaches grades 7 to 9.
- Power brackets match mechs by total Power, so a mech full of Robux parts fights mechs that are just as strong.
- Higher grades cost more Power to match their strength, so they are cooler and more compact, not free wins.

**The four free crates**

Each crate holds one main part, rolled from the table, and three smaller parts of the crate's lowest grade. Each of the three is a ram plate, a thruster or a hover stabilizer, all equally likely. Until 2026-12-22 they were structure parts, but body blocks left the crates when they became free, and beams, hinges, ball joints, arms and tails left the game. The new list is Claude's choice. The chance of each grade stays the same.

| Grade | Rustbox | Lockbox | Warden Crate | Doomsday Crate |
| --- | --- | --- | --- | --- |
| 1 Junk | 40% | | | |
| 2 Salvage | 30% | | | |
| 3 Street | 18% | 38% | | |
| 4 Riot | 9% | 31% | 34% | |
| 5 Military | 3% | 21% | 36% | 35% |
| 6 Siege | | 9.5% | 27% | 53% |
| 7 Warlord | | 0.5% | 2.5% | 7% |
| 8 Colossus | | | 0.5% | 3% |
| 9 Meltdown | | | | 1.4% |
| 10 Extinction | | | | 0.4% |
| 11 God | | | | 0.15% |
| 12 Calamity | | | | 0.05% |

**Grade 7 and up is very rare in free crates,** because that is where parts start to look transcendent. Seeing one in the arena should turn heads. Fewer than 1 in 100 of the free crates a player earns hold one.

**How players earn them**

- **The [match rewards](progression.md#match-rewards) give the day's crates:** four Rustboxes and two Lockboxes for 10 matches. Single fights don't drop crates. Until 2026-12-21 every third fight dropped a random one.
- **15 fights in a week give a Warden Crate.** The Matches tab of the [DAILY window](progression.md#match-rewards) shows how many are done, since 2026-12-22.
- **Each finished [daily contract](progression.md#daily-contracts) gives a Rustbox,** up to three a day.
- **Hard achievements give a Doomsday Crate.**
- A fight counts only if the player dealt damage, so nobody earns crates by standing still.
- XP and Scrap boosters don't speed up crates from match rewards.

**Buying crates with Scrap**

| Crate | Price, in Scrap from decent fights |
| --- | --- |
| Rustbox | About 2 fights: 3,200 |
| Lockbox | About 6 fights: 9,600 |
| Warden Crate | About 24 fights: 38,400 |
| Doomsday Crate | Never sold for Scrap |

- **Doomsday Crates can't be bought with Scrap at any price.** They come from hard achievements, a top 3 place on a weekly leaderboard, every 50th [level](progression.md#levels), and Robux. Justin asked on 2026-12-21 for the Doomsday, Contraband and Kingpin Crates to be bought with Robux. Like the paid crates, the Doomsday Crate doesn't show a Robux price to players where paid random items are restricted. Its Robux price is under [Crate prices in Robux](store.md#crate-prices-in-robux).
- **Buying one keeps its page open.** The page goes to the top, says it was bought and has the button to open it. If it can't be bought, the reason shows right above the buy button (Claude's choice). The page never asks the player to buy another one.
- **There is no limit on how many a player can buy. The price is the limit.** At 5 fights a day, one Warden Crate costs 2 to 3 days of Scrap and ten cost 3 to 4 weeks, so buying a lot of them takes a fortune that a player saved up. That counts everything a day gives, not only the fights. See [How fast Scrap is spent](store.md#how-fast-scrap-is-spent).
- **Ten Warden Crates opened at once always hold a Siege part or better.** Justin approved it on 2026-12-23. If the first nine main parts are all below Siege and the tenth would be too, the tenth is a Siege part of the picked kind. The chances of Warlord and Colossus don't change. Fewer than ten promise nothing, and no other crate does this. The Warden Crate's page says so.
- Selling everything from a crate always gives back much less Scrap than the crate cost.
- The prices are starting values, twice as high since 2027-01-02. A decent fight pays about 1,600 Scrap.
- Scrap boosters cost Robux, so a crate bought with Scrap could count as a paid random item. To be safe, these crates show their exact odds before purchase, and restricted players can't buy them. Restricted players still get crates from match rewards.

There is no Doomsday guarantee for free crates since 2026-12-21: it counted the random crates from fights, which are gone.

**Each crate has a 3D model of its own,** and that model is what players see of it: in the shop, on a reward and when it opens. Justin decided this on 2026-12-21, after flat icons for the Rustbox and Lockbox were drawn. The top Roblox games show their crates this way: [RIVALS](https://robloxrivals.fandom.com/wiki/Standard_Weapon_Crate), [Blade Ball](https://bladeball.fandom.com/wiki/Crates) and [Arsenal](https://robloxarsenal.fandom.com/wiki/Cases) all show a crate or case as an object, not a symbol.

- **They look like crates.** Justin asked for this on 2026-12-21: a box with corner armor, latches and a lid comes first, and the idea from the crate's name and odds is built into it. They follow the part models' rules (no bare primitives, smooth shading, made from the kit in `models/kit/`).
- **The six ideas,** which Justin approved on 2026-12-21: the Rustbox is welded from a wrecked car, the Lockbox hangs on a huge padlock, the Warden has a helm for a lid and a barred cell in front, the Doomsday Crate carries two rockets and a clock whose lit hours are the grades it can hold, the Contraband Crate has a cut customs seal and a false bottom, and a hand with a ring on every finger holds the Kingpin Crate shut. The details are in [the spec](../models/crates.md). They replace the Split Seal cases Danny had chosen earlier that day.
- **One model for each of the six crates:** Rustbox, Lockbox, Warden Crate, Doomsday Crate, Contraband Crate and Kingpin Crate. Each one looks clearly different from the others, also small on a phone, by its shape and not only its color. A better crate looks more valuable.
- **Pictures of a crate come from its model.** Where the screen needs an image, it is a render of the model, not a separate drawing. Scrap isn't a crate and keeps its icon.
- Claude's choices, not Justin's: that a better crate looks more valuable, and that the opening shows the model.

**Choosing a type:** before opening a crate, the player picks weapon, movement or utility, and the main part is of that type. Ram plates are utility here, in the shop and in the builder (Claude's choice, since 2027-01-01 everywhere). Every kind of part within the type is just as likely, and so is every [design](parts.md#several-designs-in-each-grade) of that kind.

**What free players can expect from crates,** from a simulation of 4,000 players for each row. It leaves out achievements, daily contracts, levels, the Scrap store and crates bought with Scrap:

| Fights a day | First part of grade 7 or higher (half of players) | Got a Robux-grade part within a year | Got a Calamity part within a year |
| --- | --- | --- | --- |
| 3 | Day 49 | 7% | 0.6% |
| 5 | Day 36 | 12% | 1% |
| 10 | Day 22 | 22% | 2% |

**The two paid crates**

| Grade | Contraband Crate | Kingpin Crate |
| --- | --- | --- |
| 8 Colossus | 62% | |
| 9 Meltdown | 28% | 65.75% |
| 10 Extinction | 8.5% | 30% |
| 11 God | 1.4% | 4% |
| 12 Calamity | 0.1% | 0.25% |

- The Contraband Crate is the cheaper one. The Kingpin Crate costs more. See [Crate prices in Robux](store.md#crate-prices-in-robux).
- When the rolled part has a paid-only version, there is a 50% chance to get that version.
- **Guarantee:** at least every 300th Kingpin Crate holds a Calamity part. Crates are counted since the player's last Calamity part, and any Calamity part starts the count again. The crate screen shows the counter and the rule before purchase.
- **The chance climbs near the end.** Justin approved it on 2026-12-23. Kingpin Crates 1 to 280 give a Calamity part 0.25% of the time. From crate 281 on, the chance rises by 2 points with each crate: 2.25% for crate 281, 4.25% for crate 282, up to 38.25% for crate 299, and crate 300 is certain. What the climb adds comes off Meltdown, so Extinction stays at 30% and God at 4%. A chase takes 205.7 crates on average, and 0.56% of chases reach crate 300. Without the climb it was 211.2 crates and 47.3%. That the climb starts from crate 280, with 2 points a crate, is Claude's choice.
- **Players mark the Calamity part they chase.** Justin approved it on 2026-12-23. Each player has one mark, which is saved, and can change or clear it at any time, also after winning the part. Any Calamity part a Kingpin Crate can hold can be marked. From crate 281 on, a Calamity part from a Kingpin Crate is always the marked one, whatever kind of part the player picked. Before that the mark changes nothing, and without a mark any Calamity part of the picked kind can come. A marked part that is held back counts as no mark. That the mark counts from crate 281 is Claude's choice.
- **The odds on the screen are those of the player's next crate,** with their counter and mark, and it says how many crates are left until the chance rises and until one is certain. Crates opened at once count one by one.
- The odds screen lists every item with its exact odds, including the three smaller parts.
- **Parts without a model can be kept out of crates and the Black Market.** Claude's choice, 2026-12-22, off by default. With the attribute `HoldPartsWithoutModel` on Workspace, both skip parts that would show as a plain block. The chance of each grade stays, and the other parts of that grade share theirs. The odds screen shows the new exact odds.
- **Restricted players can't open paid crates.** They can buy parts up to grade 10 directly in the [Store](store.md#store) instead. Grades 11 and 12 only reach them through Doomsday Crates and fusing.
- There is no limit on how many paid crates a player can buy.
- **They are sold in bundles of 1, 3 and 10,** with the bigger ones a little cheaper for each crate. Justin agreed to the bundles on 2026-12-20.
- Robux grades are never sold for Scrap or given outright on the level track. Besides crates, which include the Doomsday Crates of the later [levels](progression.md#levels), and the store for grade 10, only fusing reaches them.

**The reroll upgrade**

Players can buy a permanent account upgrade for Robux that lets them reroll up to 3 crate openings a day.

- After the crate opens, the player keeps the main part or rerolls it. A reroll uses the same crate's odds, and the new part replaces the old one for good.
- The 3 rerolls are shared by all crates, reset at 00:00 UTC and don't add up. Several can be used on the same crate.
- A reroll doesn't move the guarantee counters, and a part that came from a guarantee can't be rerolled.
- The server counts the rerolls and rolls the result. A server alert goes out only for the part the player keeps.
- **It follows the rules for paid random items,** because Roblox lists paid reroll tokens as one. The purchase screen explains it in numbers, and players with the upgrade see the exact odds on every crate, including free ones. Restricted players can't buy it or use it.
- The price is not set.

**Opening a crate**

- Crates slam into the player's dock at mech scale, knock from inside on a lit pad and burst open, and the real 3D part shoots up out of them. Each grade has its own color and sound.
- **Openings are quick and full of effects.** Justin asked for "quick opening animations" on 2026-12-26 instead of more long films, and for "more effects" in them. He approved the Kingpin opening on 2026-12-27, and all six crates open that way. How is Claude's choice, after the loot boxes of Overwatch 2, the drops of Rocket League and the chests of Clash Royale:
  - Drop: streaks of light behind the crate, a flash, two waves, dust and sparks that skid away. The crate hops once. The camera never shakes.
  - Knocks: something inside hits the crate, one to four times by rarity, each time harder and sooner. The crate jumps and tips, the lid pops up a little, light shoots out of the seam, a wave runs over the deck and the camera moves a step closer. Ribbons of light circle the crate and it draws in motes. The light turns to the color of the grade once, with the last knock, and never shows another grade's color.
  - Breath: then the crate sinks into the pad and stands still, all light goes out and the view gets darker, for up to 0.2 seconds.
  - Burst: the light turns on at once with the bolts, and the scene stands still for up to 0.09 seconds. Then one white flash and the sparks go off, the lid flies off to the side, rays shoot up around the pad, and the part comes out as a shape in the color of its grade, with a white edge, that spins. The camera stays on the explosion until the white flash is over, follows the part up and looks straight at it, so nothing of the open crate is in the picture any more.
  - Reveal: the part draws back, slams into place with its broad side to the player and turns into itself, with a small white flash behind it whose spikes reach past it, a thin white ring, golden splinters and its own effects. Behind it stands a soft pillar of light in the color of its grade, as in Overwatch 2, with a round glow in it, as in Clash Royale. The hangar behind it is blurry, so nothing there competes with it. The beam gets weaker at that moment for the same reason. The name of its grade is stamped onto the screen at the same moment, below the part.
  - Justin asked on 2026-12-26 to "make the animation more satisfying". Claude's reading: it needed hits with a silence before them, and not more light. The knocks, the breath, the stop and the slam come from that. The squeeze before the pop is from Clash Royale, the silence from the makers of Overwatch, who took light out of their box [because it hurt the suspense](https://gamedeveloper.com/business/what-makes-a-great-in-game-loot-box-devs-weigh-in), and the stop from fighting games.
  - The light of the hangar goes down meanwhile, by a fifth for common parts and by 70% for the best, a little more during the breath and right after the burst, and comes back at the end. In the first recording, white light could hardly be seen in front of the bright walls.
- **The show matches the rarity, and the hangar stays visible behind it.** Justin decided both on 2026-12-21, wants no confetti because it looks childish, and approved [the design](../screens/README.md#a-crate-opening). It is a real scene in the hangar that lights it up, never a picture over the screen. The grade of the best part sets the strength. The four groups are Claude's choice:
  - Junk to Street, 1.4 seconds: dust, a few sparks and four shafts of light.
  - Riot to Siege, 2.6 seconds: a short beam, more sparks, flying scrap, one ribbon and a glow behind the part.
  - Warlord to Meltdown, 3.8 seconds: a tall beam, two shockwaves, embers, fire, two ribbons and scrap that floats up.
  - Extinction to Calamity, 5 seconds: a beam to the roof, lightning, three shockwaves and three ribbons.
- With Reduced Motion the camera cuts to the part instead of moving, the lid is simply gone, and nothing knocks, spins, circles or floats. With "Fewer flashes" there is no lightning, no flicker, no white flash and less light, and the light in the seam grows evenly. Phones get about half of the pieces.
- **A top part from a Kingpin Crate gets a film of its own.** Justin asked for crate cutscenes like the ones of Genshin Impact, Wuthering Waves, Zenless Zone Zero and Where Winds Meet on 2026-12-23, and approved the first one, for the railgun, on 2026-12-25. It fills the screen, so for these openings it replaces "the hangar stays visible".
  - It starts on a bright day in our yard that turns smoothly into a dark sky while the crate falls, and the crate falls in a straight line. Justin decided this on 2026-12-24 and 2026-12-25.
  - Sky and yard look the same whatever is inside. Only what comes out of the crate shows the weapon: for the railgun, a black hole. A dark outline of a part only comes before the part itself is seen.
  - Nobody can see a cut in it. Justin asked for one smooth animation on 2026-12-25. Claude's choice: the camera never stops traveling. It flies up through the clouds, drops ahead of the burning crate back into the yard, rises out of it with the black hole, and comes back through the hole.
  - Nothing in it jumps. The comet's fire turns smoothly from white to the color of the grade, and every sound flows into the next one. Justin asked for both on 2026-12-25. Claude's choice: the color takes 1.45 seconds and goes over white heat, so it never shows another grade's color, and a pause in the sound gets quieter but never silent.
  - It is built in Roblox, not uploaded as a video: Justin chose that on 2026-12-25. It plays in our real yard, in front of the player's own gate. The crate, the railgun and the letters are models, and fire, smoke, clouds, dust and the black hole are animated pictures between them.
  - The list of films is in `src/shared/CrateFilms.luau`. The other parts get films later, and until then they have the short opening.
  - The film is switched off since 2026-12-26. Justin said they should have stopped it sooner, and asked for quick opening animations instead. Until they decide whether it still comes, every crate has the short opening.
  - Claude's choices: it can be skipped like every opening, whoever turned on Reduced Motion on their device gets the short one, and so does anyone for whom it hasn't loaded after 4 seconds. The screen is black while it loads, and it only starts once every picture that is still on its way comes before its turn. Phones and tablets get its large pictures at half the size, and each picture is only in memory shortly before it shows, because all of them together would fill 1.7 GB. In the yard, only every second gate has a floodlight mast where the film has it, so the other players see it at the gate beside their own. The number over the gate is always that gate's own, also where the black hole bends it. Practice targets and mechs that stand in its way can't be seen until it is over.
- The server rolls the result before the animation starts. The animation never fakes a near miss.
- Players can skip it, and can open several crates at once.
- When the bright shape turns into the part, 0.1 to 0.75 seconds after the burst, its grade shows in big letters with its name below. Until then, only the color of the light gives the grade away.

**Server alerts**

When a player gets something good, a card slides in at the top in the middle for everyone in that server who is in the hangar or a practice arena. It has a small picture of the part, the grade's name in big letters, then the part's name, then who got it and how, such as "Dana pulled it from a Doomsday Crate · 0.05% chance · all servers" or "Dana made it from 10 parts". Justin asked for this on 2026-12-25: "No sound, just a notification near the top somewhere with an attention-grabbing rarity related border".

| How they got it | Grades that trigger an alert |
| --- | --- |
| Free crate, earned or bought with Scrap | 7 and up |
| Fusing | 7 and up |
| Paid crate | 11 and 12 |

- Paid crates need a higher grade, because every one holds at least grade 8 and alerts for all of them would become noise.
- Parts bought directly in the store or the Black Market don't trigger an alert, because there was no luck or work involved.
- **The border is in the grade's color,** thicker than any other panel's, with a light that runs slowly around it. It grows in three steps: up to grade 9, grades 10 and 11 with a thicker border and a brighter light, and Calamity with the thickest, a soft glow and a band of light across the card. Nothing flashes, and the light stands still with Reduced Motion on. The steps are Claude's choice.
- Calamity stays 10 seconds and the others 6. One card shows at a time, and the rest wait. It takes no clicks.
- **Alerts stay out of the way.** Justin found the first ones too obstructing on 2026-12-21. They never reach the middle of the screen, and wait while a window, the builder or the match results are open. The card stands below the match text, the FIGHT button and the cards at the top, and waits where there is no room above the middle. On a phone there is no room for all of it, so the tip, the goal and the match text hide while a card or an announcement is up, and a small alert waits while a thumb button is where it would be. The sizes and times are Claude's choices.
- The card for a part has no sound. Of the small alerts in the corner, only rewards have one.
- It appears after the crate's opening animation ends, so it doesn't spoil the result.
- **Players in a match never see alerts,** from the moment the hangar door shuts until they are back in the hangar. Alerts they missed are not shown later.
- Boosts for the whole server show above the small alerts with the time left, and buying one shows an alert too. See [Server boosts](store.md#server-boosts).
- If a player opens several crates at once, the server sends one alert for the best part.
- The server sends the alert. A client can't trigger one.
- **It shows the odds** of the grade from that crate, such as "0.25% chance". For a Calamity part from a Kingpin Crate it is the chance that this crate had, after the climb. Justin approved rare-drop alerts with their odds on 2026-12-21, after Sol's RNG, whose server messages say "CHANCE OF 1 IN N". Fusing has no odds, so its alert has none.
- **A Calamity part from a crate goes to every server,** through MessagingService, and says so. Lower grades stay in their own server. Claude's choice: one Calamity pull is rare enough that every player hears of it.

The grades in the table are a proposal.

When the crates exist in code, keep the odds in one table and add a test to `lune run check` that fails if any crate doesn't total 100%.
