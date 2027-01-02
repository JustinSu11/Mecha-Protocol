# Mecha Protocol design doc

First written Dec 15, 2026. This file is the working copy: change it in a PR.

**All questions under [Decisions needed](#decisions-needed) are settled.** Numbers called proposals or starting guesses can still change in playtests. The Robux deals of the Black Market and the reroll upgrade have no Robux price yet.

Players build a giant mech from parts they earn, paint it part by part, and fight other squads of one to three in a free-for-all arena on Roblox. The riskiest piece is making free-form mechs move well, so the build plan tests movement first.

## The direction

**"Should feel like a spiritual successor to robocraft on roblox"** (Justin, 2026-12-18). This applies to the whole game: building, driving, fighting, breaking apart and coming back with a better build.

How Claude reads it:

- When this doc doesn't say how something should feel, find out how Robocraft did it and start from there.
- What Justin or Danny decided here wins over Robocraft. Squads of one to three, the junkyard story, giant mechs with the weight of Pacific Rim and crates are ours, even where Robocraft did it differently.
- Only the feel carries over. Models, maps, sounds, effects, interface, names and text are our own. Never copy Robocraft's.

## At a glance

Core loop: build a mech, fight a match, earn parts, improve the build, repeat.

Each match pays out XP, parts, and Scrap, which open up new builds for the next match. Levels, achievements, boxes, and the store feed the same builder.

## Story

Players are prisoners. They have been dumped in a junkyard full of scrapped robots, and the only way to survive is to build mechs from the wreckage and fight the other prisoners.

Death is not a way out. When a pilot dies, the yard clones them, and the new copy is sent back to build and fight again. They live, fight and die for as long as their sentence lasts.

The game tells this through the place, the parts and short lines of text. There are no cutscenes to sit through before playing.

The table ties each system to the story. These are first ideas to change freely.

| In the game    | In the story                                                                                                    |
| -------------- | --------------------------------------------------------------------------------------------------------------- |
| Starter kit    | The few working pieces a new prisoner is handed                                                                 |
| Scrap          | What the yard runs on. Prisoners trade it for parts                                                             |
| Match          | A fight announced on every prisoner's screen                                                                    |
| Squads         | Prisoners who agreed to watch each other's backs                                                                |
| Hangar ring    | The prison block around the yard, where prisoners live and build                                                |
| The start | The point of no return. The screen goes to the loading picture, and the prisoners come up on lifts, shuffled, into the fight |
| Piloting | A prisoner is wired into a rig, and the mech copies their movements |
| Losing a fight | The mech's death travels back through the rig and kills the pilot |
| Coming back | A fresh clone of the pilot wakes up in the hangar. Their saved build is untouched and ready to use at full health |
| Account level  | Standing in the yard. Higher standing gets better salvage                                                       |
| Loot boxes     | Sealed salvage crates                                                                                           |
| Paint          | How prisoners make a mech their own and get recognized                                                          |

**The prison is a show.** Justin said on 2026-12-24: "think of it as some twisted dystopian world where this prison is just a game to people. The arena works like the hunger games how theres a different arena, its just built after every match". So an audience watches every fight from the stands around the arena (Claude's reading).

**Still open:** who runs the show, what the prisoners did, whether anyone ever gets out, and what the yard is called.

## Design pillars

Three rules decide every feature. If a feature breaks one, it is cut or changed.

1. **Any shape can fight.** If a build passes the validity checks, the game makes it drivable. No body template.
2. **In a fight, you lose what gets hit until something repairs it.** Damage is per part, so how you build decides how you break. In a match, only a kill or a squadmate's repair beam gives health back, see [Health and Scrap in a match](#health-and-scrap-in-a-match). Saved builds are never harmed.
3. **Money buys an edge, never a win.** Paid-only parts look exclusive and have slightly better stats, but a free player must always be able to beat a player who bought everything. See [Paid-only parts](#paid-only-parts).

## Match modes

Every match is one open arena where each squad fights every other squad. Squads have one, two, or three players, and each squad size has its own level with its own hangar ring and arena.

| Level | Squad size | Most squads per match | Fewest squads to start | Players per server | Airlocks | Practice arenas |
| --- | --- | --- | --- | --- | --- | --- |
| Solo  | 1          | 32                    | 4                      | 32                 | 32       | 8 |
| Duo   | 2          | 16                    | 2                      | 32                 | 16       | 4 |
| Trio  | 3          | 11                    | 2                      | 33                 | 11       | 3 |

The target is about 32 players per server. Trio has 33 so that every squad can be full. A match doesn't need a full server, but it needs the minimum number of squads, bots included. The minimums are low for launch, so a quiet server still gets matches. Justin agreed on 2026-12-19 to start Solo at 4 instead of 8. Halving Duo and Trio to 2 as well is Claude's choice. Raise them when servers fill up. They are settings in `GameConfig`, so changing them doesn't touch match code. [Bots](#bots) count toward the minimum, so a player who is alone gets a match too.

32 mechs at once is the biggest performance risk in the game, so milestone 1 tests it before anything else is built on it. If it doesn't run well on a mid-range phone, lower the maximum part count first and the player count second.

- **Winning:** the last squad with a working mech wins. If the 6-minute limit runs out first, the squad with the highest score wins, out of those that still have a working mech. If the best scores are equal, nobody wins. Damage dealt and mechs destroyed earn points.
- **One life:** a destroyed mech is out until the next match. Its pilot dies with it and wakes up as a new clone in the hangar. Squadmates fight on.
- **Squadmates:** no damage between them, from weapons or collisions.
- **Forming squads:** a player who joins a server fills an open spot in a squad, the fullest one first, and squads stay together until someone leaves. The HUD lists your squadmates between matches. Players who take the elevator together end up in the same squad if they fit, so friends can pick each other. The first to arrive holds the places of the others for a minute, because not every device loads equally fast (Claude's choice). This is a starting rule, not a final one.
- **Inviting friends:** an INVITE button in the hangar opens Roblox's own list of friends to invite. A friend who accepts joins the same server and lands in the squad of whoever invited them, if it has room. Justin agreed to this on 2026-12-19, because playing with friends is what brings players back most. The rest is Claude's choice: a friend who joins through Roblox's friends list is treated the same, it only works between Roblox friends, and the button doesn't show for players Roblox doesn't let send invites. **When that squad is already full,** the two friends regroup: both move to a squad with room for them, a new one if need be, and whoever shared the old squad stays in it. Justin chose this on 2026-12-19. Claude's choices: it happens during the next break, never during a fight, and friends who came for the same player earlier move along while there is room.
- **Feedback:** FEEDBACK in the hangar's menu opens [Roblox's own form](https://devforum.roblox.com/t/playerfeedback-api-prompt-player-feedback-in-experiences/4034161). Justin asked for it on 2026-12-28, and that it opens only from that button, never by itself. Players write one message a day, and the answers are in the Creator Dashboard under Audience > Feedback. Roblox sets the form's words, gives it no rating, and turns away the game's owner and players who are too young. It doesn't open in Studio. The button's place, after LEADERBOARD, and its icon are Claude's choice.
- **Friends pay off:** each Roblox friend on the server adds 10% to a player's normal match Scrap, up to 30%. Justin approved this on 2026-12-22, after Grow a Garden 2. It counts for both friends, also as rivals in Solo. It never adds to XP, and next to boosts it adds up and never multiplies. The INVITE button shows the bonus, in grey while no friend is here (Claude's choice), and the match results name what it paid.
- **Teaming up in the hangar:** Justin asked on 2026-12-21 that players can walk up to a pilot who looks for a group and team up with them, and invite any pilot they meet. The guest moves to the host's squad at once, or at the next break if a match is running. Claude's choices: if strangers fill the host's squad, the two move to a squad with room, like invited friends do, and whoever the host already chose to fight with comes along. A squad is only full for new guests when the host chose everyone in it. The guest leaves their old squad. Solo has no squads.
- **Inviting a pilot nearby:** the invited pilot has 60 seconds to say yes or no. After a no, that host can't ask them again for 5 minutes. The two have to stand within 40 studs when the invite goes out. Claude chose these numbers. The host asks from the interact wheel, and the guest gets a small alert at the top right, like a clan invite. Like a clan invite, it waits while the guest is in the builder or a crate or reward is showing, and doesn't show once its time is up (Claude's choice). In Solo a yes starts the same ride to Duo as Team up, and Invite to squad is grey until Duo's place exists.
- **Looking for a squad:** the Squad up [emote](#emotes) puts a sign over the pilot, like a seller's in Warframe's bazaar. Justin asked for it on 2026-12-21 and approved [how it looks](screens/README.md#the-emote-wheel-and-finding-a-squad). The pilot raises an arm under "Looking for squad" with the places in their squad, and their level and Power stand under their name. Anyone who walks up gets Team up on the wheel around them and joins at once, because the sign is the host's yes. The sign goes away when its pilot walks 3 studs, gets into the rig or has a full squad. Pilots see [their own sign](screens/emotes/own-sign.jpg) under the match lines at the top of the screen, or beside them on a phone on its side, because their own hand and name would cover it over the head. The sign over someone else shows through walls and the rig up to 160 studs away, so it can be found (both Claude's choice).
- **Teaming up in Solo:** Solo has no squads, so the two ride to Duo together after a countdown of 10 seconds, and either can stay. Justin approved this on 2026-12-21. The ride needs Duo's place. Until it exists, Squad up is grey in Solo.
- **Squads that aren't full** can fight too. Score and pay are personal, and everyone in the winning squad gets the win bonus, even if their own mech was destroyed. **Pay comes the moment a mech is destroyed**, with everything else the match counts for, so nobody has to wait for the end. The win bonus follows at the end, for those who are still in the game. Justin approved this on 2026-12-22.
- **Teaming in solo:** only one player can win, and only damage you deal scores, so two players who refuse to fight each other fall behind if time runs out.
- **Arena:** a wide scrapyard outside the hangar with a new layout every match. Squads rise into it at random places all over the arena, evenly spaced from each other. Measure first contact with actual mechs during playtests. See [The arena](#the-arena).

### The hangar ring

The lobby is one giant connected mech hangar: a ring of 32 docks around one yard, where everyone waits together until the match starts. Justin chose this on 2026-12-24: "I want them to be forced together so that the gathering area cant be empty". So the arena is no longer in the middle of the ring but stands outside of it. Mechs stay parked in the docks, and players can pilot them out into the yard. A [FIGHT button](#match-cycle) queues them for a match. In the yard there are targets to shoot at, a stage for pilots and a road for the Getaway, the train that a mech pulls. Justin approved that layout on 2026-12-24, without the launch pads that Claude had proposed. The numbers, a picture and the references are in [the hangar](maps/giant-bay.md). Players can:

- See each other and each other's mechs.
- Build and paint their mech while it is docked at their own hangar dock. Nothing needs repairing here, because damage never carries over.
- Walk around as their pilot or in their mech.
- Try their mech and its weapons in [the yard](#the-yard), where players can't hurt each other. It gives no rewards, and mechs are back at full health on the way out.
- Take the elevator to the Solo, Duo or Trio level.

**The yard takes the place of the practice arenas.** There were 8 small ones around the ring in Solo. That they are gone, also for fights between players, is how Claude understood Justin's "there really is no other place to be until the match starts". Wherever this doc still says practice arena, it means the yard. The code still knows both, because the map in the game changes later than the code.

**Spectating happens in a seating area in the hangar.** Pilots on foot sit down and put on a headset, and their view switches to a player in the live match: first a squadmate who is still fighting, else a friend on this server, else any pilot (Claude's choice). This is for players who lost, skipped the match or joined late.

- They can switch between the players still fighting and take the headset off at any time. The watched mech always loads, however far away it fights. If that takes more than 2 seconds, the plate with the name says LOADING, and a seat somebody got out of takes nobody for 6 seconds, so they can walk off (Claude's choice).
- They see the fight from the mech's own view or from a camera following the mech.
- When the mech they watch is destroyed, the view stays there until the next one is on screen and the ground around it has loaded, 5 seconds at most. It also stays on the last mech while the one they switch to loads (Claude's choice).
- Their character stays in the seat with the headset on, where others in the hangar can see it.
- The HUD timer stays visible, so nobody misses the next match.

**Dying isn't dead time.** Justin approved this on 2026-12-22. As soon as the new clone is awake, a small card at the bottom says what the match paid and offers three things, each at once:

- **Watch** puts them in a free spectator seat. They go back to their dock when they take the headset off or the fight ends (Claude's choice).
- **Fight again** queues them for the next match, in white as the card's first choice. It took the place of Practice (Claude's choice).
- **On a controller** they are a click of the right stick, left on the D-pad and B, and the card shows that (Claude's choice). Justin asked on 2026-12-22 to keep console players in mind too.
- **Hangar** closes the card. The plan called this one Leave, but there is nothing left to leave by then (Claude's choice).

The card only comes once for each destroyed mech, and never covers the middle of the screen. A match reward that came with the pay is on it, instead of on a card of its own.

Someone who fights alone against bots never sees the card, because that match ends as soon as their mech is destroyed. They get the results and the next match instead.

**Building only works while the mech is docked.** Each player has their own hangar dock. Adding, removing, moving or painting parts is only possible while the mech is parked there. Once it leaves, the builder is locked until the mech comes back. Repairing in a match is not building: it only restores parts the mech started the match with.

**A mech can't leave its dock unless it's valid.** The dock stays locked until the mech passes the three validity checks, uses only parts the player owns and is within the size and part limits, and the builder shows what is missing. The server runs the check, so every mech walking around the hangar, practice arena or airlocks is already valid. Pilots can always unplug from the rig and leave the dock on foot, except during a match. Unplugging sends the mech back to its dock.

**Weapons only work in the arena, the practice arenas and the yard.** Everywhere else, including the hangar, airlocks and elevator, they are disabled: they can't fire, and ramming does no damage. The server enforces this by where the mech is, so a cheating player can't turn weapons back on.

#### The yard

It is one shared, round place in the middle of the hangar, where everyone waits until the match starts. Justin decided on 2026-12-24: "The yard will be weapons damage off so they can still shoot and fly and move and test their mechs and weapons but they can also just hangout too in their mechs." What follows is Claude's choice of how that works:

- Every weapon and ability works there with all its effects.
- Nothing a player does changes another player's mech: no damage, no lost shield or parts, no EMP, no knocking over, and no repair beam. Mechs still bump into each other. Their own weapons don't hurt them either.
- Practice targets take damage from everyone. The target of a new player's first fight is theirs alone: only they can hurt it, and it can hurt only them.
- **No bots in the yard.** Justin decided this on 2026-12-24. Only players drive around there, and [bots](#bots) join in the arena. The mech of a new player's first fight still stands there and shoots back at that player (Claude's reading).
- A yard target is a mech without a pilot, built from Junk-Grade parts. It never moves, never shoots and can't be pushed. Where one stands, the map says. Claude's choice: a small car, a walker and an armored car in turn.
- A destroyed target explodes like any mech and stands there whole again 8 seconds later. A hurt one is whole again after 20 seconds without a hit. It waits while a mech stands in its place. Both times are Claude's choice.
- A target pays nothing: no Scrap, XP, kills or anything else that counts, and destroying it repairs nothing. A hit on it still shows its mark and its number, so a player sees what a gun does (Claude's choice).
- Shots stop at the yard's edge. A mech that leaves is disarmed and back at full health.
- **Nobody flies out.** Justin asked twice on 2026-12-24 how flying mechs are kept in. The same see-through forcefield as over the arena closes the yard about 1,600 studs up. Mechs, blinks and shots stop at it, and the server puts a mech back that gets past it (Claude's answer to him, with Claude's numbers).
- **The big screens on the stage show the lobby's top performers.** Justin decided on 2026-12-24 that mechs show there between fights and live scores during one, and that not every mech gets up there: "top performers in the lobby based off of their stats". Three pilots take turns, ranked by [K/D](#player-statistics) (Claude's choice). The live scores are those of the fight on this server. Matches on their own servers don't send theirs yet. The rest is in [yard-look.md](maps/yard-look.md).
- The map turns the yard on with the number attributes `YardRadius` and `YardHeight` on `SoloYard.HangarRing`. Its middle is the Vector3 attribute `HangarMiddle` on `SoloYard`, a point on the floor, or else the model's pivot. Without the two numbers there is no yard. Each target is marked by one anchored, invisible part in `SoloYard.HangarRing.YardTargets`: the target stands on the floor below the part's middle, facing the way the part looks. Without the folder there are no targets.

#### Test drive and trying a part

Justin approved both on 2026-12-24: "TEST in the builder: one press and you drive your build in the yard, with targets. BACK TO BUILD returns you to the same spot." and "TRY IT on a part's page puts it on your own mech for a minute in the yard." TRY IT stands beside BUY on a part's page in the Parts tab and the Black Market, dark so that BUY stands out alone, with a line saying it is 60 seconds in the yard on their own mech. It closes the shop when it works and says why when it doesn't. What follows is Claude's choice:

- **TEST** is on the builder's bar beside EXIT and SAVE. T on a keyboard. A controller holds the right stick (R3) down for a moment, because a push of it already centers the view.
- **The bar in the yard** is at the top middle. On a test drive it says "TESTING MECH 1", "Nobody can hurt you in the yard" and BACK TO BUILD. For a tried part it says "TRYING BALLISTA" with the time left, BACK TO SHOP and a green BUY with the price of the page it was tried from, so a Black Market offer keeps its lower price. A Robux deal of the Black Market has no BUY here (Claude's choice). The clock only informs. While queued, the plate with the time to the match stands below it and says that the test drive ends when the match starts. The other lines at the top are hidden meanwhile.
- **The way back** is T, or D-pad ▲ on a controller. Holding D-pad ▼ buys the tried part. BACK TO SHOP, and the end of the minute, open the shop's page of that part, in the tab it was tried from, without an offer.
- **TEST** saves the build as the builder's save does, then puts the player into their mech and the mech on a free spot near the practice targets, facing them. BACK TO BUILD docks the mech, stands the pilot at their rig and opens the builder with the same build, camera and tool.
- **A build that isn't fit to leave the dock is refused** with the reason. So is anyone in a match or in their first fight. On a map without a yard it says "Practice opens with the new hangar".
- **TRY IT** works for parts that the store or a Robux page sells. The part takes the place of one of the same type, size and mount, and every copy of that part on the mech, so a pair of legs stays a pair. With several such parts, the one there is most of goes. A mech with none gets the part added: a weapon across from a weapon it has, anything else on top, at the front or at the back, always facing forward. Movement parts take the place of all it moves on, a pair where each pair was, and legs that go on its sides come as two pairs at least. A rotor goes on top instead, and only one has room on a new player's mech. So a new player's first mech can try every part the shop sells. A mech too small or too full for the part says "Your mech has no room for it".
- **The minute starts when the mech stands in the yard.** After it, the mech is back in its dock with the player's own build. Leaving the mech ends it early.
- **Nothing is owned or saved by trying.** Selling, fusing and saving see only what the player has.
- **Neither one signs up for a match.** Whoever queues with FIGHT while on one is taken out of it just before the match starts and goes in with their own mech. A mech with a tried part can never go into a match (Claude's choice).
- **The bracket's Power limit doesn't matter** for a tried part. There is no pressure wording and no timer sound.

### Match cycle

| Phase  | Length | What happens |
| ------ | ------ | ------------ |
| Break  | No clock while nobody is queued, then 20 seconds at most | Everyone is free in the hangar and the yard. Pressing FIGHT queues a player for the next match |
| Launch | Up to 15 seconds | The fight starts as soon as the lifts are up, about 9 to 14 seconds in. Starts once the arena has found places for the lifts. While only those places are missing, the screen says "Preparing the arena" instead of a clock at 0:00 (Claude's choice). Everyone who goes gets a loading screen, and then every squad is lifted into the arena at a random place at the same moment |
| Fight  | Up to 6 minutes | Nobody can go back to the hangar until they are destroyed or the match ends. In the last two minutes [the arena closes in](#the-arena-closes-in). Once one squad is left, it goes on for 2.5 seconds, so the winner sees the last mech explode. They have won by then, whatever happens to them (Claude's choice) |
| End    | 10 seconds at most | Survivors return to the hangar and get paid, the win is paid, and the next break starts |

The lengths are starting guesses to tune in playtests.

**The FIGHT button**

Justin decided on 2026-12-24: "what if we removed the ready up thing and just have a fight button that will queue players up for a match". Being out in the yard doesn't put anyone into a match. Everything below is Claude's choice.

- **It works all over the hangar:** on foot, in a mech and in the builder. The queue then stays wherever the player goes, also into a shop.
- **One press queues the whole squad.** Pressing again takes only that player out. A squadmate who can't come stays out and doesn't stop the others. Someone who joins a queued squad is only queued once they press.
- **A player can't queue, and is told why,** while their save loads, while their selected mech wouldn't be allowed out of its dock, while it has more Power than the server's bracket takes, during their first fight, or while they fight in a match. Whoever's mech was destroyed can queue at once.
- **The clock:** the match starts 20 seconds after the first squad queued, at the latest, and 5 seconds after every squad on the server has. More players queueing never makes it longer. If everyone leaves the queue, the clock stops.
- **Nobody is queued again without pressing.** The queue stays through a running fight, its results and the break. Whoever goes up with a match leaves it, and so does whoever leaves the game. A queued player whom a launch can't take along stays queued and is told why.
- **The results** close after 10 seconds, or at once when everyone who was in the match and is still on the server has queued again.
- **A match needs the minimum number of squads** for its level. [Bots](#bots) make up the difference, so this only holds a match back while an admin has set their number.

How it shows, after the design's hangar frames. The places and keys are Claude's choice:

- **A white plate at the bottom middle,** with who comes along under it. Once queued it is a dark plate with the time to the match, who is in, and CANCEL. A reason against queueing shows under it.
- **In a mech** the weapons have the bottom, so a smaller plate sits at the top middle.
- **In the builder** ([picture](screens/ten/builder-fight.jpg), [queued](screens/ten/builder-queued.jpg)) FIGHT stands on the bar, left of TEST, where the clock was. A small phone held sideways has no room for it there, so it stands [below the bar](screens/ten/builder-fight-small.jpg), over the mech's numbers (Claude's choice). It saves the mech first, because the saved one fights, and says why if it can't. Once queued it shows the time to the match and CANCEL. A controller reaches it as it reaches SAVE and EXIT.
- **Keys:** Enter, or a click of the right stick on a controller. That click queues and leaves again, and doesn't zoom the camera while the button shows.
- It is only there in a hangar with a yard. It stays away behind windows, during the first fight until its last step, and while the card of a destroyed mech is up.

**Who goes into the match**

Justin's words, 2026-12-24 at 11:30 UTC: "No animation then just take the players into a match". Everyone who is queued when the countdown ends goes, wherever they are. How that works is Claude's choice:

- **Into the mech.** 3 seconds before the countdown ends, a queued player's screen saves what they are building and closes the builder and the hangar's windows, the shop included. 2 seconds before the end they get into their mech, out of a spectator's seat too.
- **Nothing they build is lost.** Changes are saved as usual. A build that can't be saved as it is, such as one with loose parts or one that isn't ready, is not saved: they fight in the mech they saved last, and the changes wait in the builder for their next visit (until they leave the game).
- **Whoever isn't in a mech at the launch,** such as a pilot who is dead just then, stays queued for the next match and is told why.
- A mech that isn't queued stays where it is, and so do pilots on foot.
- **Queueing during a [test drive or a trial](#test-drive-and-trying-a-part) is allowed.** It ends before they are seated, so that mech never goes into a match (Claude's choice).

**Entering the arena**

Justin's words, 2026-12-24 at 11:30 UTC: "instead of the floor opening up they just get a loading screen and then spawn into a lift bringing them up into the arena". Nothing opens or sinks in the hangar. The seconds are Claude's choice:

1. The loading screen covers the view of everyone who goes into the match, wherever they are in the hangar. It has 1 second for that.
2. Behind it, the server puts each mech on its lift, upright and with its feet on the platform. The screen stays for at least 3 more seconds and at most 8, until the arena is loaded on every player's device. It goes away for everyone at the same moment. The lids over the lifts are open by then, because the pilot of a mech as high as the shaft would look at them from right below.
3. The server picks a random place in the arena for each squad. Nobody is told where the others are.
4. All lifts rise at the same moment, and weapons turn on when they lock into place. A squad always comes up together on one lift. The bots of the match are on theirs already.
5. The raised platforms stay where they are for the whole match. They show where squads came up, so players can play detective and track each other down.

**The loading screen** ([picture](screens/ten/loading.jpg)) shows the arena's name, a picture of it once one is uploaded, a line of the show and a tip (see [Loading screens](#loading-screens)), the squad and the other pilots with their level and title, how many bots come, and the three steps of getting there. It fades out when the lifts start, and after 15 seconds at the latest.

The yard and the arena are in the same server, so the server simply moves the mechs while the loading screen covers the view.

**A map with airlocks has no queue,** until the new hangar is in the game: a squad is ready while one of its mechs stands in an airlock that no other squad was in first, which counts like being queued for the clock above. The door shuts in 2 seconds, and the floor sinks with everyone on it. The code tells the two apart by the `HangarDoor` in the airlock models.

**The dome**

Justin's words, 2026-12-18: "Thrusters should let a mech fly but there should be a forcefield dome around the arena so that the sky stay visible but players cant fly out of the arena".

- A forcefield closes the arena from the top of the hangar ring's wall all the way over. Mechs and shots don't get through, and the sky shows through it.
- Claude's choices: it is about 3,560 studs high in the middle, so mechs can fly over the tallest hills and wrecks. The panels are almost invisible, and thin glowing ribs show where they are. It has the color of the airlock windows. Where a shot hits it, a thin ring spreads from 4 to 24 studs wide and fades.
- The airlock windows frost over while the arena changes between matches, so nobody watches it empty and fill up. They clear once the new arena stands and has arrived on the player's own device, which can take up to 3 seconds longer on a slow connection.
- The server makes it when it starts, so every level has it. It also puts a mech back if a cheating player gets past it, or sinks more than 480 studs under the arena's floor, where nobody could hit it. From down there a mech goes back to where it last stood on the ground, so one that fell through a hole in the map isn't lost either (Claude's choices).

**Where the lifts come up**

Justin's words, 2026-12-18: "The lifts should take them up at a random place in the arena, but evenly distanced from the over teams". They are not a fixed ring.

- **Anywhere in the arena,** between the wrecks in the middle as much as on the outer ground. The places are new every match, because the server looks for free, level ground after the arena is rebuilt. An arena that prepared a place for each lift, with a frame, a road and something to see in front of it, uses only those as long as there is one for every squad of the match, and which squad gets which one is random. If one of them is blocked, the others still count. Random places are always on the ground, never on a giant or a wreck. The arenas built since 2026-12-24 have 32 of them (Claude's choice, after 7 of 9 lifts came up 42 to 286 studs beside such a place on 2026-12-25). Squads then stand about as evenly as before: for 9 squads the farthest neighbor is on average 1.15 times as far as the closest, and for 32 it is 2.8 instead of 2.6 times.
- **Evenly spaced.** Every squad is about equally far from the squad nearest to it, at most 1.25 times as far as any other squad. Where the level ground is too uneven for that, the squads come up as far apart as the ground allows instead. That is Claude's choice, so lifts never come up on top of each other. The fewer squads there are, the further apart they come up. 
- **A squad always comes up together** on one lift that fits its largest mechs side by side.

Claude chose these details, so they can change:

- A lift stays at least 580 studs from the arena's edge, and faces roughly toward the middle. A place that the map marks for a lift can say itself which way it faces, with the attribute `Faces`. In the new arena each lift faces where a player sees farthest, with a wreck or the fallen giant in view, because two of them came up in front of a bare cliff (Claude's choice).
- It stands 1 stud above the ground. The ground under it is dug out for the shaft, and small scrap that was strewn there is gone until the next match. Once the lid has slid away, everyone can look down the dark shaft and see the mech come up on its floor, and the rider sees the sky. The pilot of a 330-stud mech needs that, because their camera is above the ground from the start.
- **Walls protect the start.** With 32 mechs at once, nine of ten lifts have a rival in sight. So four steel walls stand around each lift before anyone comes up. They stand 15 studs higher than the tallest mech on it, at least 90, and sink three seconds after everyone is up. They work like the [jet blast deflectors](https://en.wikipedia.org/wiki/Jet_blast_deflector) on an aircraft carrier. The pilot inside sees through their own walls. Justin approved the idea with the arena on 2026-12-24. The heights and seconds are Claude's choice.
- Places aren't checked for a clear view to other squads. With up to 8 squads they almost never see each other at the start. In a full Solo match many can.

**Repeated pieces are modular**

- Everything the map repeats is made once and copied: hangar docks, piloting rigs, airlocks, practice arenas, lifts and spectator galleries. Changing the original changes every copy on every level.
- The originals are models in `ServerStorage.MapPieces`. The map only holds markers: anchored parts with the attribute `Piece`, set to the name of an original. The server puts a copy on each marker when it starts. The copy takes the marker's name, position, direction and other attributes.
- An original can hold markers too. A dock holds one for its piloting rig, for example.
- Copies can differ in numbers and colors. In an original, a `TextLabel` with the attribute `NumberFrom` or a part with `ColorFrom` names the attribute of the copy that has its number or color.
- A size that differs by level, such as a wider airlock for Trio, is its own original.

**Names the code looks for in the Studio map**

- `SoloYard.SpawnPoints` holds one lift per squad. Each is a model with two anchored parts: `Platform`, placed where it sits when raised, and `Hatch`, the lid over its shaft. Its shaft is the model under it in `SoloYard.Arena.Shafts`. The server takes the lifts off the map when it starts, closes the holes they leave and puts each one somewhere else every match.
- `SoloYard.HangarRing.Airlocks` holds one model per squad with an anchored part named `Platform`. In a hangar with a yard that part is an unseen marker on the floor, straight ahead of a dock, and new players get led to it. In a map with airlocks it is their floor, and a second part named `HangarDoor` closes the airlock off from the hangar. Place that door where it sits when open. The code lowers it by its own height to close it.
- `ServerStorage.ScrapyardKit.BlastWall` is one wall for the lifts. Its pivot is the middle of its top edge, and it faces away from the lift. A map without it has no walls.
- `SoloYard.Arena.ModuleSlots` holds one anchored, invisible part in the middle of each slot that gets a new module every match. Their names set their order. Without this folder, only the 4 by 4 grid in the middle changes.
- Parts with the tag `LiftPad` anywhere under `SoloYard.Arena` mark level ground that stays free for a lift. They are invisible, 360 studs square and 1 high. The server checks those places and random ones.
- A model in `SoloYard.Arena.Landmarks` named `LiftFrame` and a number is a steel frame that the map lays around a marked place. Its pivot is the middle of the ground in it. Every lift that comes up takes the closest free one and wears it until the match is over, because most lifts come up beside a marked place and the frame lay across their platform (seen in Studio on 2026-12-25; moving the frame is Claude's choice).
- A lift's `Platform` is at least as wide and as long as an airlock's. Both face the way the squad should look.
- `SoloYard.HangarRing.Docks` holds one model per dock, with two anchored parts: `Rig`, where the pilot stands, and `MechSpot`, the floor under the mech. `BuilderControls.BuildHere` is where the pilot opens the builder. On arrival the camera stands behind the pilot, turned 20 degrees to that desk, so the buttons at the left edge don't cover its BUILD sign. If something stands in the way there, it takes the clearest of eight directions (Claude's choice, after the first try in Studio).
- **The new dock** wraps two walkways around the back and sides of the mech, with stairs, a lift and a bridge that closes in front of its face. Justin approved it on 2026-12-21, for Dock 01 first. [The dock page](maps/dock-design.md) has the layout. The bridge is open unless someone is on the upper walkway, and opens when someone plugs into the mech (Claude's choice). In the bay for mechs of 33 cubes, a lift takes the place of all this, as described further down.
- **A mech never gets stuck in its dock.** Justin's got caught on the catwalk on 2026-12-24. A mech stands in the middle of its spot, however lopsided it is built, and goes through everything that belongs to a dock: walkways, railings, bridge, posts, stairs, lift and rig, and the number post of the bay. It goes through the hangar's elevator too, which stands beside Dock 01: a wide mech that turned there jumped up onto its roof (Claude's choice, 2026-12-24). Pilots on foot still stand on all of it. The shelves beside a dock, the hangar's walls and other mechs stay solid. Letting mechs through is Claude's choice: a mech turns around its CPU, so a lopsided one swings out of the middle, and in Studio the posts of the new dock hooked one that turned before it drove out. It counts for the old docks too.
- **A dock never hides an entrance.** Justin asked for this on 2026-12-21. A dock next to a practice arena stands at least 150 studs beside its doorway, and the doorway can be seen from 480 studs away on the walkway (the numbers are Claude's choice). `tests/entrances.luau` checks this against [the exported layout](maps/hangar-layout.json), so export it again with `models/map/layout.luau` after moving anything on the ring.
- `SoloYard.HangarRing.PracticeArenas` holds one model per practice arena. Each has an invisible part named `Zone` that fills the space where weapons work. Shots stop at its edge.
- `SoloYard.HangarRing.SpectatorSeats` holds the `Seat`s for spectating.
- `SoloYard.HangarRing.TravelStops` holds one flat, anchored part per quick travel stop. Its name is what players see in the Travel menu.
- Each shaft is at least 160 studs deep, so a sunk mech is out of sight.

**Levels:** each level runs as its own Roblox server, and the elevator ride covers the teleport. That keeps three arenas of mechs from sharing one server, and lets each level run as many copies as it needs. Squads travel together.

**The elevator:** players walk in and one of them picks a level. The others get 10 seconds to step in or out, then the doors shut and everyone inside goes there. Players can only ride on foot, so their mech is docked.

#### Loading screens

Justin asked on 2026-12-25 for "content for loading screens", "both on load into the experience and loading in the experience". What stands on them is Claude's choice, and Justin hasn't judged the lines yet:

| When | Big words | Picture | Tips |
| --- | --- | --- | --- |
| [Joining the game](screens/ten/loading-join.jpg) | Mecha Protocol | A pilot in front of their mech, in the yard | Hangar and basics |
| [Before a match](screens/ten/loading.jpg) | The arena's name | [The arena](#the-maps) | Fight. Up to level 5 only the basics |
| [Back from a match](screens/ten/loading-back.jpg) | Back to the hangar | The mech comes home through its gate, and the other pilots wait | Hangar |

- **Only things from the game.** Justin asked for that on 2026-12-25: "Make sure its using in-game assets". The mechs are built from today's parts and body blocks and pass the building rules, the pilots are the game's own, and everything has its true size.
- **Two voices.** A tip is plain and always true. Above it stands one line of the show, because this prison is [a game to the people watching](#story): "Cold enough to keep your clone fresh." [Helldivers 2](https://helldivers.wiki.gg/Training_Manual_Tips) mixes real tips with jokes of its world the same way. Every arena has three lines of its own. No line may answer what [the story](#story) leaves open.
- **A tip stays 8 seconds,** and then the next one comes. Nobody reads one twice before they have seen all that fit.
- **At most 90 letters for a tip and 75 for a line,** so both fit under the name on a phone. `tests/loadingWords.luau` holds every number in a tip against the rule it comes from, because two old tips stayed up after the rules had changed.
- **Joining never takes longer because of the screen.** It shows what is really going on: connected, loading the hangar, your mech is ready. It goes as soon as the game has loaded and the player's save and pilot are there, 15 seconds after loading at the latest. Until 2026-12-25 players saw Roblox's own screen there. [Roblox's guide](https://create.roblox.com/docs/players/loading-screens) says how to replace it.
- The words are in `src/shared/LoadingWords.luau`, and the ids of the pictures are `LoadingJoin` and `LoadingHome` in `src/client/UiImages.luau`. Justin had both uploaded on 2026-12-25. An arena without a picture is dark behind the words.

#### Matches on their own servers

Justin chose this on 2026-12-24 after reading [what match servers do to the loop](https://claude.ai/artifact/6Yv8YeCzSMhyf6v7Zk4rJY): every match gets its own server, filled with players from all hangar servers. **It switches itself on once Dry Dock's place is published,** because Justin decided on 2026-12-27 to put that map in, publish it and test it then: "No don't leave it out, we can put it in and I'll publish it then you can test it". The move still has to be measured there: good is 20 seconds or less in 9 of 10 tries, from the end of the countdown to moving in the arena, and over 40 seconds it isn't worth it. While The Mechyard is the only map, or if a server can't find out within 8 seconds which maps have a place, FIGHT works on the hangar server as described above (Claude's choice). The attribute `MatchServers` = false on Workspace keeps it off, and true has it on with one map too. It never runs in Studio, in a private server or on a map with airlocks. There, FIGHT works as described above. `tests/matchServer.luau` plays whole matches across several servers.

What that page promises:

- **FIGHT waits up to 20 seconds,** or gets into a match that started less than 45 seconds ago. Whoever comes late takes a bot's place.
- **The loading screen lasts as long as the move** ([on the way back](screens/ten/loading-back.jpg)). It shows our own picture instead of Roblox's. Then the lift goes up as always.
- **Whoever is out** goes back to a hangar server, or presses FIGHT AGAIN at once. FIGHT AGAIN goes straight from one match into the next, with one loading screen.
- **Squads always travel together.**
- **If the move fails 5 times,** the match runs on the hangar server, the way FIGHT works without match servers. The same if a player is still there 45 seconds after the first try, however often it failed until then (Claude's choice).

The rest is Claude's choice:

*The shared queue*

- Each level and bracket has its own queue. A squad is queued, matched and moved as one. If somebody joins or leaves a queued squad, it keeps the time it has waited.
- Squads go in the order they pressed FIGHT. A match starts at once when it is full, and otherwise up to 4 seconds before its oldest squad has waited 20 seconds, because the servers look only every 2 seconds. So nobody waits longer than 20. Bots fill the empty places.
- A match that already started comes first. If several have room, the one with the most players gets the next squad.
- A match holds at most 32 mechs, so a Trio match takes 10 squads, not the 11 of the [table above](#match-modes).
- One server at a time makes the matches. If it stops, another takes over within 6 seconds. A squad on a server that crashed leaves the queue after 15 seconds.
- A squad can leave the queue until it has a match.
- If the shared queue can't be reached for as long as a player waits, 20 seconds, they are queued on their own server instead, and told so. Its bots are only built then.

*The map*

- Each arena map is a Roblox place of its own, listed in `src/shared/Maps.luau`. A server finds it by its name, so the place has to be called exactly as in that list, such as `Dry Dock`. Only The Mechyard isn't: it stands beside the hangar, so its matches run on servers of the hangar's place. A new match gets the map its players haven't been on for the longest time, before anyone moves. Someone who plays alone gets all 8 before one comes back.
- The game remembers each player's last 7 maps for a day after their last match, outside their save.
- Whoever comes late gets the map of the match they join, so for them a map can come back earlier. Getting into a fight fast counts more.
- A match can only be on a finished map: The Mechyard, and those that have their place. So new maps can come one by one, each in an update of its own. If a map's place can't be reached, the match runs on the hangar server, as with every move that fails.
- A match runs by the level and bracket of the hangar it was filled from, whatever is set in the map's place. The way back leads to that level's hangar, and FIGHT AGAIN straight to the next map.
- The loading screen shows the map's name and picture from the moment the squad starts to move.

*Getting there*

- The builder saves and closes first, as before a launch on the hangar server. Then the server stores the player's save and gives it up, and only after that they move. From that moment on nothing they have can change on the old server, so nothing is lost or handed out twice. A purchase that arrives just then is handed out on the next server.
- The match's server gets each player into their mech as soon as their save is there. It goes as soon as everyone it expects is ready, and at most 8 seconds after the first one is. Whoever comes after that is late and joins like someone who pressed FIGHT late.
- Someone who can't be put into a mech within 30 seconds, who has no place in this match or who already fought in it goes to a hangar server.
- **One life per match** holds here too: neither FIGHT AGAIN nor FIGHT in the hangar leads back into the match they come from, and joining again doesn't either.
- A server boost was bought for everyone on the server. So each of them keeps the time that was left when they move to another server. Buying a second one there adds to the buyer's own time.

*Late players*

- They come up on a lift of their own, behind the same loading screen: of the lifts that stand in the arena, the free one that is farthest from every other mech. A squad of bots leaves the match at that moment: the one that has dealt the least damage. If there are no bots left, nobody leaves. The lid only opens while nobody stands on it. If someone does, the squad waits for another match, with the time it already waited.
- They get paid as everyone, and how long they survived counts from when they came up.
- A match that is over, or that is older than 90 seconds, takes nobody anymore. Whoever arrives then is queued again, with the time they already waited.

*After the match*

- HANGAR on the card of a destroyed mech, and BACK on the results, move the player's squad to a hangar server at once. Everyone who hasn't pressed anything goes when the results close. Roblox picks the hangar server, and prefers those with friends and many players. If the move fails, it is tried again every 30 seconds.
- In a squad nobody can press FIGHT AGAIN while a squadmate they came with still fights, because the squad travels together. HANGAR lets them wait in the hangar of the match's server until then.
- Players whom the server put into one squad only for this match go their own ways, so FIGHT AGAIN takes no stranger along. Those who invited or followed each other stay together. If one of them comes late and is about to fight, the other waits for them.

### The arena closes in

Justin approved this on 2026-12-24: "In the last two minutes the safe ground shrinks, so the last squads meet". The model is [Fortnite's storm](https://www.hotspawn.com/fortnite/guide/fortnite-storm-mechanics): players first see where it will end, then it moves. The numbers and details here are Claude's choices, to tune in playtests.

- **When:** with 120 seconds left, and only if at least two squads are still alive and at least one player is among them. A match that ends earlier never sees it.
- **Where:** around the middle of the smallest circle that holds every mech still fighting, moved toward the arena's middle until the final circle fits inside the arena.
- **How it moves:** it starts 200 studs outside the farthest mech, but never smaller than 700 studs, so nobody is outside at first. It stands still for 15 seconds as a warning, then shrinks at an even speed until 15 seconds are left.
- **How small:** 700 studs from middle to edge. The edge never moves faster than 80% of the slowest fighter's walking speed, or 20 studs a second if that is more, so the circle stays larger when it has to.
- **Outside:** a mech loses 2% of its whole health a second, in a bite once a second. Its shield takes it first, then the parts farthest out, one after the other. Nobody gets a kill or damage score for it, and nothing repairs out there. What counts is the middle of the mech over the ground, so flying doesn't help. An admin's god mode still protects.
- **Bots** that are outside walk back in before they fight on.
- **The edge in the world:** a pale yellow see-through wall that players see and shoot through, with a yellow line with black stripes on the ground. The wall is 600 studs high and follows the hills in steps, like a fence on a hillside. In a large circle only the stretch of the line by the camera is drawn, about 5,800 studs of it, and by the camera it lies on every slope and cliff (Claude's choice). Up close the wall and its posts are almost clear, and so is all of it between the camera and your own mech. In the smallest circle, which is around the whole view, the wall is still thin, and the posts and the line on the ground show it. So it never colors the view (Claude's choice, after two tries in Studio). Those in the match and those who watch it see it. The hangar stands inside the arena, so nobody else does.
- **What a pilot reads** ([picture](screens/ten/closing.jpg), [outside](screens/ten/outside.jpg)): while the circle stands still, "The arena closes in 0:10" and how far the edge is, under the squads' scores. Outside, a red plate says to get back in and how far, with an arrow to the nearest safe ground, and that health drains and nothing repairs. The edges of the screen turn red, steady with fewer flashes on. On a small screen the plate moves aside or down, clear of the weapons, the lines and the crosshair. Where that isn't enough it leaves out the triangle (Claude's choice).

### HUD

Match information is on each player's HUD, not on screens in the world, so it is visible wherever they are.

| When | What the HUD shows |
| --- | --- |
| Break | Once you are queued, the [FIGHT plate](#match-cycle) says the time to the match and the pilots and bots. Where it doesn't show, a plate says "Starts in 0:12" while anyone is queued |
| Launch | Time until the platform reaches the arena |
| Fight, in the arena | Time left, squads still alive, your squad's score, the damage you have dealt, and how much of your mech's Power is left, such as "62%, explodes at 25%" |
| Fight, in the hangar or spectating | Time left and squads still alive |

**Who destroyed whom** is a list at the top right, as in the [Fight frames](screens/README.md#the-other-screens-robocraft-look), for everyone who fights in the match or watches it: "Danny destroyed bolt_grinder", or "Kim was destroyed" when nobody did it, such as when a player leaves. The reader and their squad are blue, the others red. It shows at most 4 lines, with the newest at the bottom, and each fades after about 6 seconds. Each line has a dark plate as wide as its words, because red and blue names were hard to read on orange sand (Claude's choice). Long names are shortened to fit, and a short name leaves its room to the other one. Someone who walks around the hangar doesn't see it, and it goes when the results come up. It makes no sound and counts no kills in a row. The limit of 4, the wording without a destroyer and the shortening are Claude's choices.

The server owns the timers and counts. The HUD only displays them, and it has to stay readable on a phone.

In the hangar, a dark plate at the top says what is happening and the time, with the other lines on a plate below it. Lines are colored by what they mean: white for good news, pale yellow for a warning, red for danger, gold for Scrap and blue for the shield. In a fight the plate goes away, as in Robocraft, so the arena shows. The squads' scores are two thin bars at the top with the clock between them, and the other lines float in the top left corner. Power is a big percent over a row of white cells at the bottom left, or at the bottom middle on a touch screen, where the thumbstick has the left. A red line marks 25%, where the mech explodes, and the cells turn yellow and then red. Text that floats over the arena is white or yellow with a dark outline, never the blue of the sky or the orange of the ground (Claude's choice, since every sky is bright). The lines above and below the crosshair, such as "CANNON LOST", have a dark plate instead. The shield is a thin blue bar below. On a keyboard or gamepad, round dials at the bottom right show spotting and the ability with their keys. The end of a match is a dark band across the arena. The level line has a bar for the XP to the next level. The crosshair is four ticks around a dot, and turns into a red cross when no weapon can reach the target.

**The end of a match gets its own card,** as in frames 04 and 05, shown here [after a defeat](screens/ten/results.jpg) and [after a victory](screens/ten/results-victory.jpg): a dark band across the arena. It says VICTORY, DEFEAT, or MATCH OVER when nobody won, with the squad's place beside it, such as "Your squad came 5th of 8". The winners are first. Behind them, squads that still stand come before destroyed ones, and then the higher score (Claude's choice). At the left is the [best stat](#hud) in big, with up to three small numbers. At the right are the XP with the level's bar and the next crate, and the Scrap with the bar of the [part they work toward](#a-part-to-work-toward). Crates, awards, contracts, match rewards, a new pilot rank, Overtime and friends are counted in one short line under them. A new level says what it gave under the bar.

- **The buttons:** FIGHT AGAIN queues the player and then says so with a clock and CANCEL, or shows why they can't queue. It is where a controller starts. BACK TO HANGAR closes the band. EVERYONE'S SCORES swaps the right half for the table of every fighter by score, with their damage: the player's squad in blue, the others in red, and the player's own row lit. Someone further down than the table is long takes its last row, without a number, because the place by score is not the one in the title (Claude's choice). Where the three don't fit beside the plate that says QUEUED, as on an upright tablet or in a small window, FIGHT AGAIN has a row of its own from the start (Claude's choice).
- **It closes by itself** 10 seconds after the match, and says so. When the match ended with the player's own mech, the plate that says who destroyed it stands alone for its 4 seconds first, and the results come after it with their full 10 (Claude's choice: in a fight alone against bots they hid that plate, and the banner on it, after 0.4 seconds). While the match goes on, the FIGHT button, the level and the card with the pay wait for it too (Claude's choice). If the scores are open by then, the results stay until they are closed or the next match starts (Claude's choice).
- **Nothing to show:** without a best stat, the place is the big thing. Without a part to work toward, the Scrap stands alone. A 0 is never listed (Claude's choice).
- **Someone who only watched** from a seat gets the winner and the scores, and no buttons. Their own buttons for the seat wait until it closes (Claude's choice).
- **Honest:** "Your best yet" only shows when it is true, a defeat is never dressed up, there are no near misses and nothing is for sale on it.

During a fight, two pills above the plate show the player's squad's score and the best other squad's, like the team scores of the top games. When your own mech was wrecked, the view stays at the wreck behind the results, until you wake up as a new clone in the hangar (Claude's choice, after a playtest on 2026-12-24 showed the inside of the dead pilot there). The view in the hangar then starts on the side where the rig hides the least of the pilot, also when you join (Claude's choice).

**Best stat.** Justin decided on 2026-12-24 that the results highlight each player's best stat, like Call of Duty Warzone, instead of a best moment. The server picks one number for each player when their part in the match ends, and picks again from the final numbers for those who were out early. Everything below is Claude's choice:

- **What can win:** damage dealt, mechs destroyed, parts broken off, the longest hit in studs, health repaired on squadmates and time survived. A 0 never wins, and with nothing to show, nothing shows.
- **How it is picked,** among everyone in the match, bots too: the most in the match first, then a tie for most, then a personal best, then the highest place. Among equals, the number furthest above the match's average wins.
- **Survival** only counts for someone who is among the three who lived longest, ties included, so it doesn't win every time.
- **What it says:** the number, such as "2,140 DAMAGE", and one line: "Most in the match", "Tied for most in the match", "Your best yet" or a place such as "2nd of 16".
- **Personal bests** are kept in the save for every one of these, also the ones that weren't shown.

**A fight answers back.** Hits that land put four slanted marks around the crosshair and add up next to it, such as "+120". A hit on the player's own mech flashes the edges of the screen red, harder for bigger hits, also when nothing breaks off or the shield takes it. Hits in quick succession, such as a machine gun's, make one steady glow instead of blinking (Claude's choice). What the closing circle takes doesn't flash or sound like a hit, because the edges already glow for as long as a mech is outside (Claude's choice). Under 40% Power the edges pulse slowly, until the mech is repaired or explodes. These are visual only and starting values.

**The game says when a save is slow or in trouble.** After about 3 seconds of loading, a line under the other lines says "Your mech and parts are still loading." until they are there. After two failed saves in a row, "The game is having trouble saving. It keeps trying." shows until a save works. When Roblox stops a mech or a pilot for more than half a second because the ground around them isn't on their device yet, the same place says "The ground around you is still loading." Roblox's own box for that is off, because it blurs the whole screen, also over a wreck, the results and a fight that somebody only watches (Claude's choice). A player whose save can't be loaded at all is asked to join again, and nothing of theirs is changed. The words, the times and the spot are Claude's choice.

### Look of the screens

**Every screen looks like Robocraft's, and sells like the top Roblox games.** Justin asked for this on 2026-12-21, for the shop and every other screen, and approved the look the same day. The game world stays visible behind a screen, and alerts block as little as possible. It replaces the bright blue look. The world, the hangar and the models stay grimdark.

**Dark grey, with one green that only sells.** Justin picked these colors on 2026-12-24, on [pictures of our own screens](screens/README.md#the-colors). From the menus of other games he liked a shop button that stands out from everything else, and menus that stay out of the way. Many bright colors at once were "very distracting". So every color has one job, they all stand in `src/shared/ScreenColors.luau`, and `tests/screenColors.luau` checks that their text can be read. 

**The layout follows those pictures too.** Justin asked on 2026-12-24 for the screens to "look like the artifact you showed with colors and design". He had seen the hangar, the shop's Featured tab, the builder and the fight. Claude carried the same design over to every other window, on phones, tablets and TVs too. [What the game draws now](screens/README.md#the-game-in-this-design) is in docs/screens. Where an older frame shows another layout, these win.

- **Sizes are those of the frames.** They are 1280 by 720 pixels, and a bigger window shows everything bigger, so a screen looks the same on every monitor (Claude's choice). A letter size in the design is the size of the letters. Roblox's TextSize is the height of a line, 1.5 times as much, so every size goes through `src/shared/TextPx.luau`.
- **Words never float over the world without a plate,** or without a dark outline in a fight, where a plate would hide the arena.
- **The top strip beside Roblox's own buttons is used:** a window's name, its tabs, the Scrap and the X lie there, and the next match and the level in the hangar.
- **Prompts such as "E CLIMB IN"** are a dark plate with a white key, in place of Roblox's black one.

**Black strokes, and sun rays behind everything for sale.** Justin asked on 2026-12-31 for black strokes on texts, buttons, cards and icons, and for a shop that makes people want to buy. On 2027-01-01 Justin picked "Sun rays and colored cards" from two looks, over plain dark cards. [What it looks like](screens/README.md#the-shop-with-sun-rays) is in docs/screens. It is built from the shops of [RIVALS](https://www.eurogamer.pt/roblox-codigos-rivals), [Steal a Brainrot](https://techwiser.com/how-to-get-nuclearo-dinossauro-in-steal-a-brainrot-roblox/), [Pet Simulator 99](https://progameguides.com/roblox/all-pet-simulator-99-gamepasses-are-they-worth-it-roblox/), [Toilet Tower Defense](https://progameguides.com/roblox/how-to-get-more-units-in-toilet-tower-defense-roblox/) and [Brawl Stars](https://interfaceingame.com/screenshots/brawl-stars-shop/). Where an older line or picture here shows another look, this wins. The details are Claude's choices:

- **Strokes** are 2 to 4 pixels thick, by the size of the letters. Only light letters have one. Dark letters on white or on a grade's color go without.
- **A card in the shop** has its grade's color with sun rays behind the item, and a plate in a darker shade of it below. The price stands on the card itself, on a green plate. One that is too high stays dark with a red price and a lock.
- **Featured leads with the most valuable deal the player can pay.** Before, the biggest discount won, which was often a Junk part.
- **The world behind the shop is blurred,** so the items stand out.
- **A part says what it does in three lines of at most nine words:** what it does, its strength in green with a plus and its weakness in red with a minus. Justin found the descriptions "way too long" on 2026-12-31. Everything else is behind MORE INFO on its page. `tests/shopWords.luau` counts the words.

**Two offers show in the hangar, never both at once.** Justin sent [a video](https://www.tiktok.com/@luxite7/video/7724511912565755167) on 2026-12-31 that says to put offers where players already look, and right after something happened. It gives no numbers, so the times are Claude's guesses to test.

- **The starter pack** shows as a small gold card once a player has finished two fights and doesn't have it. Its X hides it until they join again. Pressing it opens the pack's page and buys nothing. It stands below the buttons at the left, or at the right on a phone, where the left thumb steers. An upright phone has no room for it. It waits while a saved part, a new level, an invite or an open menu shows, and while the player is in a mech.
- **A saved part** they can now pay shows READY and a green plate with its price in place of the bar. Pressing it opens the part's page, where BUY is.

**The button you are on flips its colors.** Justin liked that in Metaphor: ReFantazio, and picked it with the colors. A white plate wipes over the button with a slanted edge in 0.13 seconds and its words turn dark. The same happens for a mouse, for the button a controller has selected, and while a finger presses. At the left edge of the hangar the icon and the name also move 6 pixels to the right. A card only flips the plate with its name, so its picture stays. For players who asked their device for less motion it switches at once. The times and distances are Claude's choices.

**A picture that is still loading says so.** Justin saw crates that were black and part cards that were empty for a while, because Roblox downloads a model the first time something shows it. So until then the card keeps its own colors with the word LOADING where the model will be, in the quiet grey of small text. The six crates are fetched a few seconds after joining, never during a fight, and Your Parts and the builder fetch the cards in view before those further down. The word, its look and the times are Claude's choices.

The older design is the [shop in Robocraft's look](https://claude.ai/artifact/WSzwGWp2JAQuozyn6vQKUw), with pictures in [docs/screens](screens/README.md#shop-robocraft-look). The game builds every screen from `src/client/ShopUi.luau`. The [frames of the other screens](screens/README.md#the-other-screens-robocraft-look) still say what is on each one.

| Piece | Look |
| --- | --- |
| Windows | Dark grey panels, 88% solid, with thin lighter lines and almost square corners. The name is white, over a thin grey line |
| Buying | A thick, glossy green plate with the price as its biggest text. It grows under the pointer and drops onto its edge when pressed. Its words are white with a black stroke since 2027-01-01. On cards, a price in Scrap has gold digits and one in Robux white ones, so the two don't look alike (Claude's choice). Without enough Scrap it is grey with a red price. The Shop button in the hangar and the tags of a deal, such as "-30%", are the same green, and nothing else is |
| Offers, such as crates for Robux | The whole card is the button: a big picture of what you get, a name, and the price on a green foot. A green star says what a bundle really saves, and the one that saves most says BEST. Justin approved [both](screens/shop-robocraft/buy-buttons.jpg) on 2026-12-21. Since 2026-12-24 the card is a straight one like all the others. The sun rays came back on 2027-01-01 with the look Justin picked |
| The main action that costs nothing | White with dark text, such as Save, Fuse, Claim and Collect |
| Leaving, danger and what you can't afford | Red. A price you can't pay also gets a lock, and a check in the builder a ✓ or a ×, for who can't tell the colors apart (Claude's choice) |
| Picked tabs, chips and rows | White with dark text, or a thick white edge around a card or a row |
| Headings, timers, counts and bars | White. A warning is pale yellow and always says what is wrong (Claude's choice) |
| Every other button | Lighter grey with a darker bottom edge |
| Brightness | Never near-black. Justin found the first version too dark on 2026-12-21. A frame should be at least as bright on average as [Robocraft's Robot Shop](https://steamcommunity.com/app/301520), about 30 of 100, with almost nothing below 12. The numbers are Claude's |
| Scrap | Gold, wherever a price or a balance shows |
| Parts | A strip in the grade's color with its name in black, over a picture tinted in that color |
| Text | Oswald in capitals for headings and buttons, Titillium Web for the rest. Roblox ships both |
| The buttons at the left edge | See-through tabs with a white icon and name, like the kinds in Robocraft's inventory. Only the shop is solid green. Leaving the mech is red. On foot there are only three on every device, one below the other: SHOP, MENU and SETTINGS ([PC](screens/ten/hangar.jpg), [phone](screens/ten/hangar-phone.jpg)). Justin asked for that on 2026-12-24, because there were too many. MENU opens a grid with everything else beside them, turns into an X, and has a red dot while something in it is new. The rest is Claude's choice: the grid has the same rows as the three buttons, and up to three columns, or four on a phone. An upright phone has room for the name of the shop only, so the other two are squares with an icon, and the cards and match lines start below them. While the menu is open on a phone, the tip, the goal and the lines hide. In a mech on a big screen there is no menu, only leaving, the shop and Invite. On a phone the shop and the menu are squares there, because the weapons need the room, and Invite is in the menu. On an upright phone leaving is a square with its icon too, or it would cover the crosshair. It has its name there while the prompt after a first fight says to tap it. The shop and the settings stay in sight and the menu has its name because of a [study of hidden menus](https://www.nngroup.com/articles/hamburger-menus/): with only a hidden menu, people used it in 27% of the tasks on a computer, and in 50% with the main links beside it |
| FIRE on a phone | A red disc of 84 pixels, nearly twice the other buttons, because a pilot holds it most (Fitts's law). Justin approved it on 2026-12-21. A mech built without guns, such as Buzzsaw, has no such button, because there is nothing to fire (Claude's choice). FIRE, SPOT and the button of the ability show only while the mech may fight, so not in the hangar (Claude's choice). The weapon tiles sit above it at the top right |
| The top of the hangar | A dark plate in the middle says what happens next, such as the next match. The level in its border, its bar and the Scrap sit at the top right, with the [part to work toward](#a-part-to-work-toward) and a small card for the next step below. On an upright phone they stand under Roblox's own buttons |
| On a controller | Opening a window selects a button in it. B goes back or closes it, the bumpers change the tab, and the right stick scrolls, also sideways along a row such as the season's levels. On foot, left on the D-pad goes to MENU at the left edge, whose button shows that key. From there the D-pad reaches every button beside, above and below, and B closes the open menu. Left from the left edge stays where it is. In a mech the D-pad switches weapons, so SHOP shows View, which selects it. Hints name the controller's own button. Justin asked for console players on 2026-12-22; these controls are Claude's choice |
| On a TV | Everything on the screen is drawn bigger, 1.73 times at 1080p, so it shows as much as a small laptop does. Text of 15 pixels then is the 26 that [Microsoft asks for on a console](https://learn.microsoft.com/gaming/accessibility/xbox-accessibility-guidelines/101). Roblox tells a TV apart with [ViewportDisplaySize](https://create.roblox.com/docs/production/publishing/console-guidelines). The scale is Claude's choice |
| On a phone | A button is at least 44 pixels high and wide, as [Apple asks](https://developer.apple.com/design/human-interface-guidelines/buttons), and letters are at least 11. A PC and a TV keep the sizes of the frames. The numbers are Claude's choice |

- **Every screen is designed first, in Figma or with the Claude design skill, then brought into the game.** Justin asked for this on 2026-12-20. The rule is in [AGENTS.md](../AGENTS.md#screens).
- **Code for the layout, images for the art.** Justin chose this on 2026-12-20. Code builds the layout, the text and the numbers from one shared set of pieces, `src/client/ShopUi.luau`. The textured plates, frames and icons come out of the design as images. Until an image is uploaded and approved by Roblox, the plain coded plate shows in its place, so nothing waits for an asset.
- Either way the screens stay one family: one set of colors, fonts and pieces, in the design and in the game.
- **A box that grows with what is in it uses `Ui.hug`,** never `AutomaticSize`. On a scaled screen, such as 1080p or a TV, Roblox counts the scale twice for such a box, so it came out up to 1.7 times too tall in Studio on 2026-12-24. [Roblox knows the bug](https://devforum.roblox.com/t/uiscale-1-automaticsize-textwrapped-causes-text-boxes-to-have-an-incorrect-size/3075341). `tests/boxHeights.luau` checks it.
- Buttons say what they do in plain words. Short lines of text carry the story, such as a clone number, never a wall of it.
- Everything has to work on a phone, upright and on its side. Two things move on an upright phone (Claude's choice, after the Studio test of 2026-12-24): the shop's tabs get a line of their own under its name, so nearly all of them show (on a phone too small for the name beside the Scrap, the name stands over it, in the shop and in Daily, which is Claude's choice), and the Power bar sits above the thumbstick and Jump, which lay over its words.

#### The shop's look

**The shop looks like Robocraft's Robot Shop and sells like the top Roblox games.** A bar across the top holds the tabs, the Scrap and the way out, and the cards lie over the hangar. A picked part or crate stands in the hangar itself, with one panel at the right. On a keyboard, 1 to 6 switch the tabs. The selling principles from 2026-12-20 stay:

| Principle | What the shop does |
| --- | --- |
| One color draws the eye | Buying is the only bright green thing on a dark grey screen |
| Colors carry meaning | Green sells, red means you can't, gold is Scrap. A price you can't afford turns red and gets a lock |
| Rarity is visible | Every grade has its own strip and picture color. The color gets stronger with the grade, 7 to 9 also get an edge in it, and 10 to 12 a moving shine |
| Every card moves | Justin asked on 2026-12-21 for every shop item to move. The light behind the model swells and shrinks, weapons lie on a diagonal and fill the picture, and the top grades shine. On 2026-12-22 he asked for new animations on everything players can buy: see [How the shop moves](screens/README.md#how-the-shop-moves) |
| Hierarchy | Item, then price, then button, from biggest to smallest |
| Big buttons in one place (Fitts's law) | Buy is always the large button at the bottom right |
| Few choices at a time (Hick's law) | Tabs, and a Featured tab first with at most five offers. The Parts tab has one row of filters above the parts: All, the four types, then the grade. It starts with every part, one of each grade in turn, so the first screen shows what the high grades look like |
| One thing stands out (isolation effect) | Featured's big offer is filled with its part's grade color. On a phone on its side it is as high as the screen has room for, so Buy shows without scrolling |
| Anchoring and scarcity | Crossed-out old prices, sale and best-value tags, timers, once-only tags |
| Something new is marked | A red dot on a tab that has new items, and a NEW tag on the item |
| Feedback | Every purchase ends on a reveal of what you got: parts rise on lit hexagon pads with the hangar behind them, as in Robocraft. The player's own pilot is out of sight meanwhile, because a dark part was hard to see in front of it (Claude's choice). A crate shows its three best parts and lists the rest. The best part stands in front and is the biggest, and between parts of the same grade that is the crate's main part (Claude's choice). After opening several crates at once, the button to go on says how many it opens. Before that, every Robux purchase is thanked for: the pad in the player's dock bursts with light, sized to a part's grade. A purchase without a grade gets the smallest show, in gold. In the builder, in a match and for a new clan only a few words appear at the top (Claude's choice). A second line says where the new thing is or when it starts, such as "Use it in the builder: Paint" (Claude's choice, 2027-01-01) |

Justin approved the filled offer and the filter row on 2026-12-21, and asked for a way to show every part. Claude's choices, not Justin's: that the grades take turns there, and which offers sit on Featured. A tag such as "-30%" is a diagonal ribbon in the corner, as in the design. On a card too narrow for both, such as a crate's three offers, it starts below the name instead of covering it (Claude's choice, after Danny's agent found it on a Galaxy A06 on 2026-12-26).

#### The sounds of the screens

**Menus are silent.** Justin on 2026-12-27 about a pointer on a button and about a press: "Lets not use a sound for this". Since 2026-12-25 there is no sound for windows that open or close either, or for what worked and what didn't. The words and animations show all of it. Crates, rewards and parts in the builder [have sounds](#what-the-game-sounds-like).

### The arena

The arena is a scrapyard wasteland where giant machines came to die. Its wrecks change for every match, so a small set of them gives a huge number of maps.

**The arena follows Robocraft's map rules.** Justin asked for it on 2026-12-24: "Copy how robocraft designs its terrain and maps", and "The map needs to be more high quality". The same day he saw the plan and tapped "Build this arena". It replaces the battle royale landscape of 2026-12-21 and the pinwheel before it. We take over the rules, never one of Robocraft's maps, models or names. No source gives sizes or drive times, so ours are Claude's choice.

| Robocraft's rule | In our arena |
| --- | --- |
| Big shapes of land hide you, not scattered props | Ridges up to 1,480 studs high, shelves 370 to 750 studs up, a pit 450 deep, and canyons between them |
| Smooth ground to drive on, dark steep rock where you can't | 85% of the arena can be driven on. Ground is sand and dirt, and everything too steep is layered rock |
| Dirt roads show the way | A ring road, a loop around the middle, and roads up to the shelves |
| One huge landmark in the middle | A fallen giant mech, 3,500 studs long. Mechs fight under its ribs and arms |
| Every area has its own character | Ten wreck sites, each with another wreck every match |
| Shortcuts carry a risk | The gully under the giant, narrow back ways and the pit |
| Terrain is cover | Cliffs up to 1,400 studs over the floor, in red, orange and pale layers. Hard layers stand out up to 40 studs and soft ones step back, broken off in square blocks of about 40 studs, like the buttes of a desert. Under 80 studs the foot goes down in upright steps with fallen blocks against it, and nothing there hangs over by more than 16 studs. No ledge runs around a whole cliff. Nothing hangs lower than 80 studs over the ground, so no mech gets stuck under a ledge. Roblox draws terrain that is far away as large flat facets, so about 1,200 pieces of cliff wall stand half sunk in the cliffs that players see most, and those keep their sharp shape. Behind them the wall is one calm, dark kind of rock, because Roblox blends two kinds next to each other into blurry clouds (`put_cliffs` in `models/map/arena_places.py`) |
| Few large pieces and clean ground | Mechs hide behind a few large pieces: rock, dead giants and hills of scrap. About a hundred stay where they are, such as steel walls, a giant's hand and leg, thirteen dead mechs, and boulders at the foot of the cliffs. What people built is small and stands together in towns and yards. The only things out on the open ground are signposts: a few small groups of a place's own things, such as containers and a crane for the harbor, lie along the ways to it and one tall mark stands high at its rim, so that a pilot on any lift sees where a place is without reading its sign (Claude's choice of 2026-12-26, after two critics couldn't tell the places apart from the lifts; `put_trails` in `models/map/arena_places.py`). Loose boulders on open ground are at most 31 studs high, so that every mech walks over them: twice as large, one of them stopped the biggest mechs (Studio, 2026-12-26) |

Sources: the Robocraft wiki on [maps](https://robocraft.fandom.com/wiki/Map) and [map structures](https://robocraft.fandom.com/wiki/Map_Structures), the [maps from above](https://www.moddb.com/games/robocraft/news/robocraft-releases-top-down-view-of-the-multiplayer-maps) on ModDB, and the [Steam pictures](https://store.steampowered.com/app/301520).

**It is 16,000 studs across,** 2.5 times as wide as the arena before it, and everything in it grew with it. Justin asked for that on 2026-12-24: "Make sure our arena is on the same scale as the robocraft maps", and tapped "2.5 times wider". Every mech drives 2.5 times as fast in return (`src/shared/Pace.luau`), so a mech with a speed of 80 in the part tables still crosses it in 84 seconds. The ground and the wrecks are designed on a map of 6,400 studs and stand in the game 2.5 times as large. The lifts, their walls and the pads keep their size.

**It fits every mech up to 330 studs** (see [Scale](#scale)). Measured on the height map with all wrecks in place, and Claude's choice where Justin didn't say it:

- The biggest mech gets to all 32 lift places, whichever wrecks a match brings and however they are turned. Its longest way is at most a quarter longer than without the wrecks.
- A 100-stud mech gets to every lift place and every site, and when it is seen, it finds full cover within 1,000 studs in 96 of 100 places. The biggest one finds it in 83 of 100.
- Two 100-stud mechs that are 1,000 studs apart see each other in 82 of 100 cases, at 2,250 studs in 42 and at 3,000 studs in 30. For two of the biggest mechs it is 97, 66 and 50.
- 32 marked places are level enough for a lift of 360 studs square. The closest two are 1,005 studs apart, and the farthest is 6,560 from the middle.
- The ground gets level toward the edge, with rocks in front of it.

**A stadium stands around it,** 48 straight pieces with seven decks of spectators, floodlight towers and big screens. The story behind it is Justin's (2026-12-24): "this prison is just a game to people. The arena works like the hunger games how theres a different arena, its just built after every match". That it is a stadium, and how it looks, is Claude's choice. It is 1,075 studs high, far higher than a real one, so it closes the view from everywhere, and its seats, boxes and doors have the size of people. The crowd stands on steps, so it can be seen from the ground. Every 1,500 studs something else stands in it: a big screen, a tower with floodlights, or a round tower with two long flags in the color of that side, like the towers of [San Siro](https://en.wikipedia.org/wiki/San_Siro). Without them the stands looked like one long stripe in the first pictures from Roblox. Each of its eight sectors has its number over one gate, and the other gates have chevrons, or the same number stands five times in a row. It is the same on every map. The big screens show finished mechs of our own game, drawn from its real parts (`models/map/stadium_screens.py`). Behind it, 30 mesas stand in the haze, so no flat blue line ends the world.

**A pilot sees where to go from the first second** (Claude's choice, after a critic went through the arena on 2026-12-25, which Justin had asked for). Each lift faces a goal: a place, the fallen giant or a dead mech, between a tenth and half as high as the picture. Every place sends a beam of light in its own color into the sky, and beams in similar colors differ by gaps in one of them. On the screen the light over the next place is about 17 pixels wide on a screen of 1,600 by 900, from every distance, almost white in the middle, with a dark edge in its color and a ring on the ground. A plate on it in the place's color shows an icon and the name of the place, such as BUILD SITE, and stands above the cliffs. No two places share a color: at least 30 degrees lie between them on the color wheel, or one is clearly brighter, and the mast, the buildings' marks and the beam have it too ([the twelve](screens/hud/place-signs-colors.jpg)). Closer than 500 studs to its mast it goes out, or it would be a wall of colored glass across the view. The others are two thirds as wide, with a smaller plate, and only the two closest of them in view have their name on it, the rest only their icon: six equal lines in the sky said nothing about where to go, and thinner, paler ones vanished in it (`src/shared/SiteBeams.luau`). No sign lies behind the weapons, the scores, a button, Roblox's own buttons at the top left or another piece of the fight screen, or close to the crosshair, where it would hide the mech that the pilot aims at: it moves to the closest free spot, shows its name only where that has room, and goes away for at least a second where nothing is free, so it doesn't blink while the mech turns. Its light stays (Claude's choice, 2026-12-26). In every match a beam stands in the middle half of the first view from all 32 lifts, at least a twelfth of the picture high over the rocks, measured with the camera that a match starts with (`src/shared/CameraFrame.luau`). A road is in that view too wherever one is near. Two or three rocks or wrecks between 120 and 200 studs high stand 400 to 800 studs in front of each lift, left and right of the way to the middle, so nobody starts out without cover. Main routes are about 200 studs wide and darker than the sand, so they can be followed from the air as well, and a track leads from each place to the nearest one. Plants stand along the roads, each lane has a pair of ruts up to 6 studs deep, stones lie at the edges, and footprints, darker than the ground, of a mech lead on from 16 of the 32 lifts. What the critic found, and the rules that came out of it, are in [The arena's critique](maps/arena-critique.md).

**How a map is built**

1. **The ground stays, the wrecks change.** `Arena.ModuleSlots` marks ten sites: on shelves, in the pit, at the ends of ridges and in the open. The land around each site is different, so the same wreck fights differently on the next one.
2. During the break, the server picks a wreck and a quarter turn for each site, then picks a sky. It avoids repeating the last match's sky or putting the same wreck on the same site twice in a row. No wreck shows up twice while another one is missing.
3. The new map is in place before the launch. The arena is closed during the break, so nobody sees the swap.

**The twelve wrecks,** so two stay out of each match: a town, a dry harbor, a container yard, a power plant, a refinery, a tank farm, a building site, a freight yard, a field of antennas, a quarry, a scrapyard of crushed cars and a graveyard of mechs. Rocks as high as the biggest mech, dead mechs and hills of scrap stand around each, with an outline of their own, so a pilot knows from afar where they are.

**Rules for every wreck**

- **It fits any site in any quarter turn,** and leaves a way around it for the biggest mech. On the newer maps a site is turned itself, to fit the roads and rocks around it, and the quarter turn comes on top.
- **The mechs are the giants.** Justin on 2026-12-24: "pilots should feel that their mechs are larger than life, an oil rig and cargoship being larger than the mechs kind of make you question it, if anything, those things should feel like it would be crushed by our mechs". So nothing that people built is higher than the hip of a normal mech, and only thin masts go up to 80 studs. Bigger than a mech are only rock, hills and dead giants. The rules are in [How large things in the arena are](maps/arena-scale.md).
- **Next to a pilot, everything has its real size.** Stairs, doors, railings, cars and containers fit a 5-stud pilot. Justin said on 2026-12-24, about a tank with stairs around it: "Some of these objects should not be this big compared to a mech, like the cylinder with the spiral stairs looks like a mech could walk up it, which shouldnt be the case".
- **Mechs were here, and still are.** Footprints with a heel and three toes run through every site, with what stood there flat inside them. During a match, a mech stamps houses flat and knocks thin towers over as it walks, and everything small stands again in the next match. Small things hold no mech up and stop no shot (Claude's choices).
- **Room to hide.** Each site has cover for a mech of normal size and for the biggest: rocks, stone arches to walk under, dead mechs, or hills of crushed cars and containers, whose pieces are small. On average they hide 59% of a normal mech and 35% of the biggest from a mech outside of the site.
- **No dead ends and nothing closed off.** Every space a mech can enter has at least two ways out.
- **No low gaps.** Between 5 and 80 studs under something solid, a small mech gets wedged: on 2026-12-25 a plane hung under the fallen giant for 50 seconds. Such a gap is filled with solid blocks, or it is at least 80 studs high. `wrecks.py` and `arena_places.py check` stop with an error if one is left.
- **It is built from solid, anchored models,** not piles of loose parts. Only mechs and the pieces that break off them move.
- **No stain, letter, container or house shows twice side by side** (Claude's choice, after the first pictures from Roblox). Sheets of steel each show another piece of their texture, and a heap of cars has real depth instead of a print on a flat wall.
- Its colors are few and strong on dull rust: bone, ochre, dark red, teal, sage and slate. The names and numbers painted on them are our own.

Code only picks, places and turns the wrecks, so adding one should need no code changes.

**Every player's device keeps all rocks, dead mechs and heaps loaded,** because they show where a pilot is from the other end of the arena. Loose stones, plants and footprints are too low to be seen from afar, so they load and leave with the player. Measured in Studio on Justin's PC on 2026-12-25, with 16 fighting bots at the highest graphics in 1920 x 1080: 60 FPS in seven views, where 60 is the cap, the slowest 1% of frames at most 19 ms, and 700,000 to 4,000,000 triangles in view. Right after the camera jumps across the map it is 50 to 59 FPS for some seconds. Since then the rocks have four meshes instead of two and the hill of cars has a quarter more triangles, which has not been measured, and no phone has.

**Small things stand only near the player.** A wreck carries a list of its houses, cars and cranes, and each player's device builds those within 3,600 studs, or 1,800 on a phone (`src/client/SmallThings.luau`). That is about 640 parts on average on a PC. The device also breaks them when a mech steps on them, so the server has no work with it, and two players can see a different house fall. Nothing that decides a fight depends on them. All of this is Claude's choice.

**Dry grass, bushes and loose stones cover the open ground around the camera,** within 1,200 studs, or 650 on a phone (`src/client/GroundCover.luau`). Each square of 170 studs has its own answer to what lies in it, the same for every player, so nothing is saved or sent. Plants stand in patches with bare ground between them, more often on the second ground: where a patch is, its square has two more groups close around the first, or one more on a phone. Bushes and tufts are 2.2 to 3.4 times their model. The plants that always stand follow the same idea: patches of 3 to 6 groups at the feet of rocks, walls and wrecks, and one in view of each lift. A tuft has about 30 thin, bent blades, dark at the root and straw at the tip, and is no larger than a car. None grow on lifts, cliffs or ways. On the seven other maps a carpet of small stones and bits, such as shards, chips or leaves, lies on the open ground up to 1,000 studs away, less of it on roads and none on a phone, and the two meadow maps have a carpet of grass there. All of it is looks only: nothing touches them (Claude's choice, after critics called the ground bare and the tufts evenly strewn specks).

**The first arena's sand is darker, and part of it is another ground.** The loose sand comes out about 0.65 bright in Roblox. It was 0.72 to 0.75, brighter than the ground of seven other games (0.29 to 0.65). From the air the open ground is large areas, most of them 1,500 to 2,500 studs wide: cracked red earth, dark gravel, pale salt and dry grass, about 10 to 20% of it each, with sand between them. Smaller patches of other colors look like camouflage. Around each wreck site lies the ground that is rarest near it, out to 1.3 times the size of the place, so that each place stands apart. It belongs to the site and not to the wreck, because the wrecks change places between matches. Dry grass and low bushes stand in about 750 thick patches at the feet of rocks, along roads and around the lifts, and few in the open. A road ends at a lift or a place, or thins out (Claude's choices, after critics went through pictures from Roblox on 2026-12-26).

**A closed lift has a lid** with the picture of a lift on it, level with its frame, and the lid goes away when a lift comes up there. Before that, a lift that nobody used was a hole or a blank square.

**Weak phones see a simple copy of what is far away.** At its lowest graphics levels Roblox draws no ground and no model whose nearest point is more than 500 to 1,600 studs away, so a player would stand on a small island under an empty sky. `models/map/arena_far.py` makes a backdrop of the whole arena: the ground, the landmarks and the stadium with about 73,000 triangles, and one piece with 4,000 to 14,000 for each wreck, which moves with it. It leaves the small things out, or a crushed house would still stand in it. The fallen giant fills half the view from the lifts beside it, so it has two meshes and a picture of its own (`far_giant.py`), with every plate and cable thinned out by itself: as one skin it looked like crumpled foil from there (joint test, 2026-12-27). Each piece is a mesh that is as large as the arena, because Roblox always draws a mesh that the camera is inside of. The copy lies at least 7 studs below the real ground and inside of the real wrecks, so nobody sees it where those are drawn. In a playtest on 2026-12-25 it stuck out of the cliffs, because the real ones have ledges and gaps that the height map doesn't have, so `arena_far.py` now measures the ground that `arena_ground.luau` really builds (`real_ground.luau`). Mechs still vanish at that distance on such a phone.

**Large things cast painted shadows.** Far away Roblox casts no shadows, so things as high as several mechs looked like cut-outs on bright sand. The ground is painted where the sun doesn't reach, behind cliffs, walls, heaps, rocks and the giant, away from the sun and as long as the sun makes them, up to 1,610 studs. The core is about 36% darker than the loose sand and the soft edge about 20%, both a little cooler. Near the camera Roblox lays its own shadow on top, which alone leaves a quarter to a third of the sand's brightness, so darker paint would make the two together black. Within 490 studs of the camera at the start of a match the core is only as dark as the edge. A line about 10 studs wide runs along the foot of large things on all sides, and the giant's chest casts its shadow with the gap below it (`shade` in `models/map/arena_export.py`). Only loose ground gets this, never rock. All of this is Claude's choice, after two critics looked at pictures from Roblox on 2026-12-26.

**Far mechs have a soft shadow.** Roblox stops drawing shadows about 500 studs from the camera, so a mech on the next hill looked pasted onto the sand. Between 380 and 480 studs a soft dark patch comes in under it, as large as the mech with its shadow, on the side away from the sun, and it lies as the ground does. The higher a mech flies, the paler it is, and from 500 studs up there is none. A cloaked mech has none, and neither has one in the shade of a cliff or under a roof. Looks only, on each player's device (`src/client/FarShadows.luau`, Claude's choice, after two critics on 2026-12-26).

**Worn routes.** From the air, a few main routes about 120 studs wide show where to go: the outer ring, and four ways from the middle that pass as many lifts as they can (27 of the 32 lifts stand within 800 studs of one). They are about 20% darker than the sand in their color and have no gaps (Claude's choice).

**Weak phones see far mechs as a few boxes.** The same limit hid every rival more than about 520 studs away, who could still shoot, and hid a giant from its own pilot, because the camera hangs 760 studs behind it (seen in Studio on 2026-12-26). So from 450 studs on, boxes stand inside of a mech, about 15 in a usual one and at most 100 (`src/shared/FarShape.luau`): neighboring body blocks share big ones in the mech's own colors, so the outline stays whole, and each gun gets a dark one. In a leg one runs from the hip to the knee, one to the ankle and one through the foot, so the mech stands on its legs. They use the trick of the backdrop above. Where Roblox draws the real pieces, they hide the boxes. A cloak hides them too. This is Claude's choice.

**How to rebuild it.** `models/map/wrecks.py` makes all wrecks, landmarks and boulders in Blender with one shared sheet of textures (`wreck_textures.py`) and a second one with views of six cars for the crushed cars, because a car is known by its windows, wheels and lamps, from the small things of `props.py`, the rocks of `rocks.py`, the plants of `plants.py` and the footprints of `tracks.py`, and `models/map/wrecks.luau` puts them together in Studio. `models/map/arena_land.py` shapes the land, `arena_places.py` puts everything onto it that always stands, turns the lifts to their goals, and checks that the biggest mech still gets everywhere, `boulder_sinks.py` lowers each boulder whose edge would hang in the air, `arena_export.py` packs the land, and `arena_ground.luau` writes it into Studio's terrain. `stadium.py` makes the wall around it, and `arena_far.py` the backdrop. `wreck_upload.py` packs the meshes for their upload, and `wreck_assets.luau` takes them from their asset IDs.

**Map pieces come from Blender too**

Justin decided this on 2026-12-18. The map gets the same level of detail as the [part models](#part-grades), so nothing looks like plain blocks put together: wrecks, cranes, containers, scrap heaps, docks, airlocks, rigs and walls. It also has to stay light, because the whole yard can be in view during a 32-mech fight.

| Limit | Number |
| --- | --- |
| Small pieces, such as a barrel, pipe or scrap sheet | At most 2 meshes |
| Medium pieces, such as a car wreck, container, lamp mast or a rock with its layers | At most 4 meshes |
| Large pieces, such as a crane or a wrecked robot | At most 12 meshes. The giant in the middle of the arena is 5,500 studs long and has 26, so Roblox can skip what is out of view (Claude's choice, 2026-12-25) |
| Triangles | No limit. Report the count of each piece, and of the whole map in one view |
| Custom textures | A few shared ones for the whole map: one sheet of metal strips and at most three ground materials. The hangar has four of its own: a trim sheet, the floor, painted marks and displays (Claude's choice, 2026-12-24, see [How the hangar looks](maps/hangar-look.md)). Never one for a single piece. Part models still have none |

Like the limits for parts, these are our own starting numbers, to adjust after the load test.

- **Build a lot from a little.** Make a kit of about 60 pieces and repeat them, turned and scaled. Copies of one mesh in the same material are drawn together, so a heap of 50 equal barrels is cheap and 50 different ones are not.
- **The map may share a few textures.** On 2026-12-20 Claude asked whether the map can have them, and Justin answered to do what the top studios do for their maps. The numbers in the table are Claude's choice. They are put on in Studio, so the `.glb` files still carry none.
- **What mechs and shots touch stays as it is.** The plain parts of the current map stay as invisible, solid shapes under the new models. The meshes themselves have no collision. That keeps the tested paths, ramps, cover and sightlines. A model may not stick out of its solid shape by more than about 2 studs, or shots hit air.
- **Spend detail where players get close:** the docks, rigs and airlocks in the hangar first, then cover in the arena. Things far away only need a good outline.
- **Split very long things,** such as walls, so Roblox can skip the parts that are out of view.
- **Small pieces cast no shadow,** and `RenderFidelity` is `Automatic`.

**Checking models**

**Models have no triangle limit.** Justin removed it on 2026-12-19. `lune run models <folder>` still counts the triangles in the exported `.glb` files and prints them. It fails for a model with too many meshes, with textures or with bones. **No model gets uploaded to Roblox before it passes.** It covers part models, single map pieces and the models that effects use. Whole modules, ring pieces and the full view are checked in Studio.

**Skies**

**Every match plays in bright daylight.** Justin said on 2026-12-24 that a dark sky doesn't feel good to play on, and that the game should be bright, the way casinos keep their floors lit. So the floodlit night, the toxic pall and the rust sunset are gone. The sky still changes every match. Each one sets the sun, the light in the shade, the clouds and the haze:

| Sky | Look |
| --- | --- |
| Clear | Open blue sky, the highest sun, few clouds |
| Cloudy | Blue sky with big white clouds, the softest shadows |
| Golden morning | Warm light from a lower sun, golden haze on the horizon |

All three suns stand on the same side and between 38 and 52 degrees high, so the painted shadows fit every sky (Claude's choice).

Claude picked the three skies. Justin approved their look the same day, from pictures next to the dark ones, and chose not to keep the dark ones as a rare variant. Skies change the mood, not the fairness. In the arena, haze makes far rocks paler than near ones, so a pilot sees how far away they are. It never hides a mech at fighting distance or on the far side of the hangar's yard, 6,400 studs away, where it keeps at least 70% of its contrast (Claude's choice of number). Everyone in a match gets the same sky.

**How bright is bright.** On a scale from 0 to 255, the fight pictures on [Robocraft's store page](https://store.steampowered.com/app/301520) average 79 to 152. Our night averaged 16 to 26, and even on the old clear sky the ground averaged only 63 to 83. Every new sky has to reach these numbers in Studio, from cockpit height (Claude's choice):

- the whole picture averages at least 110, and its lower half at least 90
- less than 3% of the picture is nearly black (below 25), and less than 1% pure white
- **the shade is light too.** Shadows still show where things stand, but a dark mech keeps its shape in one. [Team Fortress 2](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf) does the same: its shadows "go to cool, not black"
- the sun stands at least 30 degrees high, so heaps don't shade the whole ground
- the sky is blue and the colors are lively, and a painted mech is still the most colorful thing in view

The casinos that Justin means follow the "playground" style of Roger Thomas and Steve Wynn: open, light rooms with daylight instead of a dark maze. [Almost all modern casinos do](https://www.casino.org/news/vegas-myths-busted-casinos-sunlight-and-clocks-to-trick-gamblers/).

The values live in `src/shared/Skies.luau`. The presets under `ServerStorage.ScrapyardKit.Skies` are no longer used. They stay in the place so that an older version still runs.

**The hangar is equally bright on every sky.** Justin said on 2026-12-21 that the hangar's lighting needs work too, and that the garage is too dark overall. While a player's camera is inside the ring, their own device lights the hangar in neutral white, brighter than before since 2026-12-24. The sky's haze and tint go off in there too. All of it fades back when they leave through an airlock, and the arena keeps the light of its sky. White light on the mech in its dock makes it the brightest thing in view, as in Robocraft's early garage. The numbers are Claude's choice: see [the hangar page](maps/hangar.md#how-bright-it-is).

**Always the same**

- **The hangar ring** walls in the arena, with guard towers and floodlights on top. Each airlock keeps its forcefield on the arena side as a window, so players in the hangar can watch the fight without a spectator headset. It is see-through but solid: no mech, shot or pilot gets through it in either direction.
- **Look:** rust and grime, with dull surroundings so painted mechs stand out.
- **Size:** all three levels use the same ring. The Solo arena spans 16,000 studs between opposite wall faces, 2.5 times as many as before. Justin chose that on 2026-12-24, so the biggest mechs get as much room as in Robocraft. Each of the 32 airlocks has a hangar door 360 studs wide and 350 high, for a mech up to 330 studs in every direction. See [Scale](#scale) and [the hangar bay](maps/giant-bay.md).

Slot and lane sizes are starting guesses to check in milestone 1.

### The maps

**The game has 8 arena maps, as many as Robocraft had.** Justin asked for "a rotation with the same amount of maps as theirs" on 2026-12-24, and for 1 to 3 more with every season. The same day they said: "As long as there is 8 maps total and you can tell which map is which". What a place looks like doesn't matter to them, so the places, names and layouts are Claude's choice. [Robocraft's maps](https://robocraft.gamepedia.com/Maps) gave us the count and the rules under [The arena](#the-arena), never a layout, name or picture.

| Map | Ground | Landmark in the middle | How it plays |
| --- | --- | --- | --- |
| The Mechyard | Orange desert | A fallen giant mech | Ridges, shelves and a pit around the giant |
| Dry Dock | Pink ground and white salt | A rock arch over a dried-up harbor | A long open salt pan with islands of rock, and a way under the arch |
| Glacier Steps | White and blue ice, a frozen lake | A frozen wave of blue ice over a research station | Three steps of ice, one above the other |
| The Crevasse | Green ground, violet rock | Crystals as long as a street, with a mine at their foot | Narrow canyons that meet in rooms, for close fights |
| Old Fairground | Lavender fields, pale rock, blue water | A tree eight mechs high, with a fair under it | A river bend with open meadows on both sides |
| Watch Hill | Green grass, white chalk | A dead giant that sits above a village | One hill that everyone wants, with a moat around it |
| The Caldera | Black ash, red cinder roads, glowing lava | A needle of rock with lava in its cracks | A crater with breaches in its rim |
| Slag Works | Grey ground, green acid canals | A geyser of acid with basins down its sides | Blocks with canals between them, like streets |

- **You can tell them apart at a glance.** Each has one main color that no other map has, its own giant landmark in the middle, and its own layout. The map's name shows on the loading screen of every match, over a picture of the map. The picture comes from Roblox, so it goes in once the map was tried in Studio.
- **Ground, roads and rock each have their own color** on every map, so you see from the air where the ways go and where cover is. A critic found all three in one brown on The Mechyard on 2026-12-25. The Caldera takes its black and red from the volcanoes of [Timanfaya](https://www.gobiernodecanarias.org/parquesnacionales/timanfaya/el_parque/valores_naturales/paisaje/index.html). About a fifth of each cliff is layers in a second color, such as red ones in the black rock of The Caldera, because the critic saw only two colors on The Crevasse. Dry Dock has none (Claude's choices).
- **No map has empty stretches.** Low dunes, groups of stones, footprints, drive marks and plants lie on the open ground, and the roads have ruts, like on The Mechyard. In front of a lift somebody trod a flat path into the ruts. The widest stretch without any of them is about 790 studs, where it was 1,000 before. Each map has plants of its own: dark red [glasswort](https://en.wikipedia.org/wiki/Tecticornia) on the salt of Dry Dock, red [dwarf birch](https://en.wikipedia.org/wiki/Betula_nana) on Glacier Steps, and only [lichens](https://www.miteco.gob.es/en/parques-nacionales-oapn/red-parques-nacionales/parques-nacionales/timanfaya/valores-naturales/ecosistemas-terrestres.html) on the lava of The Caldera. Where grass, sand or ash meet, more plants and stones hide the edge, and gravel lies around every lake. In front of most lifts stands a stop of the show, 110 to 180 studs across: broken rides and tents at Old Fairground, a mine on The Crevasse, tugs and containers on Dry Dock. They are small things that mechs crush, so nobody has to drive around them. A critic had asked where the fair was, because it only stood under the giant tree. Nearly every lift looks at the landmark, a wreck or a dead mech when it comes up, and none near the stands looks along the wall: it turns at most 70 degrees from the middle. Where a lift would see mostly rock and stands, it stands somewhere else (Claude's choices, 2026-12-25).
- **All have the same size and the same rules:** 16,000 studs across, 32 places for lifts, 10 places for wrecks that change every match, and a way for the biggest mech to every one of them, whichever wrecks stand there. No wreck forces a detour of more than 40% (Claude's choice), tried with 40 random matches on each map.
- **The stands.** A stadium full of spectators closes every arena. It is solid, so nobody walks out.
- **What people use has the size of people.** Justin's words on 2026-12-24: "Some of these objects should not be this big compared to a mech". Stairs, doors, railings, windows and cars fit a pilot, and an ordinary tree reaches a mech's knee. The numbers are in [the size table](maps/arena-scale.md).
- **Only nature and dead giants are bigger than a mech.** Justin on 2026-12-24: "an oil rig and cargoship being larger than the mechs kind of make you question it, if anything, those things should feel like it would be crushed by our mechs". The seven landmarks used to be such things, so all seven were replaced. Real rocks, waves of ice and geysers are the models for the new ones, and a small town or harbor that a mech walked through lies at the foot of each (Claude's choices). Mechs crush those towns like the houses at the wrecks: cabins, tents, pumps and rides are small things too. Rails, fences and light strings stay part of the landmark and aren't solid. The sources are at the top of each file in `models/map/arenas/landmarks/`.
- **Which map comes.** Every match runs on a server of its own, so the game picks the map its players haven't been on for the longest time. While the same players stay together, all 8 come before one repeats (`src/server/MapRotation.luau`).
- **Every map is its own place** in the experience, with its ground saved in it. Only The Mechyard stands beside the hangar. A server would need over two minutes to build that ground. One ground takes about 22 MB, measured with The Mechyard, and a place may have [100 MB](https://create.roblox.com/docs/projects/place-files).
- **A new map for a season** is a file in `models/map/arenas/specs/`, a landmark in `models/map/arenas/landmarks/`, a set of colors in `looks.py`, and one line in `src/shared/Maps.luau` with the number of the season. [How to make one](../models/map/arenas/README.md).
- **State:** Justin approved The Mechyard's size on 2026-12-24 and the look of the other seven on 2026-12-25 ("Yeah that works for the maps"). On 2026-12-27 they decided how the maps come out: "Once this map is done we'll get ready for playtesting and we'll launch the other maps in separate updates". That map is Dry Dock. So the playtest has The Mechyard and Dry Dock, and the other six come later, in updates of their own. None of the eight is in the published game yet.

## First session and bots

A new player should be shooting within about a minute and in a real match within one break. Roblox advises reaching the fun ["in 5 minutes or less"](https://create.roblox.com/docs/production/analytics/retention), and without this section a new player could spend the first five minutes waiting for a match. Justin chose the three parts below on 2026-12-19: a guided first fight, lower minimums, and bots. The details are Claude's choices unless they name Justin.

### The first hour

Justin chose four changes on 2026-12-23, after a [comparison with the most played Roblox games](https://claude.ai/artifact/39XHnzxEn1kiVH8KKUCvca): [a guided first part](#first-time-tips), [a list of six starter jobs](#first-steps), [easier bots](#bots) in the first three matches, and [level 2 after the first match](#parts-and-progression).

### The first fight

- **A new player starts plugged into their starter mech,** not on foot. The starter kit already passes the validity checks.
- **They start face to face with the target.** In a hangar with a yard their mech stands 320 studs in front of it, with its guns on, so the first picture shows what to do without a word. On 2027-01-01 Justin sent a video about a 10-second test for new players: they should get the goal without reading anything. In the old start, in the dock, 2 of 4 AI testers who saw the first 10 seconds with all text blurred got it, after 5 seconds at the earliest, and both with the phone took it for a building game. In the new one all 4 got it in second 1. Justin picked the new one the same day. From farther away the target is a dot, and closer its legs hide behind the player's own mech. The view starts with the crosshair on the target's body, so whoever only holds FIRE destroys it, also on a phone with a notch, where the crosshair isn't in the middle of the picture (Claude's choice). If something stands in the way there, they start in their dock, as on a map without a yard.
- **Nothing else asks for attention until the target explodes.** SHOP, INVITE and the other buttons at the edge come back right after it, or when the player leaves their mech (Claude's choice).
- **The target has a mark on it, and arrows on the ground lead there.** Justin asked for both the same day, when he picked this start: "have arrows on the ground to the mech and also put a a circle over him with an arrow above him like a hunters mark in world of warcraft". He chose to have the circle around its whole body. [The frames](screens/first-fight/mark.jpg). These details are Claude's choice:
  - The circle closes in on the target once, in 0.6 seconds, and stays. In World of Warcraft [the circle closed in and faded](https://us.forums.blizzard.com/en/wow/t/bug-hunters-mark-animation-is-not-classic/278899), and [a red arrow](https://wow.zamimg.com/uploads/screenshots/normal/153854-hunters-mark-the-omen-of-doom.jpg) kept bobbing over the head. The shapes are our own.
  - The arrows on the ground glide to the target, as [in other Roblox games](https://create.roblox.com/docs/production/game-design/onboarding-techniques). They lie to the left of the player's mech and end at the target's feet, because straight ahead the player's own mech would hide them. They go away within 180 studs of it. The big numbers painted on the yard are gone from that player's screen meanwhile: red arrows on one were hard to see.
  - The pictures of the mark load before everything else, and the loading screen waits up to 3 seconds for them. In two tests the arrows came about 3 seconds after the screen had gone, which is most of a new player's first look.
  - The mark goes away when the target explodes, and it is only for this fight. In a match nothing points at enemies but a spotted tag, as Justin decided on 2026-12-24.
  - To keep the circle clear, the touch button SPOT and the two arcs of weapon energy don't show in this fight. The arcs come back if less than half of the energy is left. On a phone held sideways SKIP stands beside the prompt.
- **Short HUD prompts go along,** one step at a time: aim, then fire. Where the target isn't in front of them yet, the first one leads them to it. Each prompt goes away as soon as the player does what it says. There are no cutscenes and no text to read before playing.
- **The target is a red mech,** in the yard or in the nearest practice arena. It is a bot on the easiest settings in a Junk-Grade build. It stands its ground and shoots back (Claude's choice). It explodes with a third of its Power left, not a quarter like other mechs: whoever only holds the trigger shoots its middle out, and the gun that is left drops out of their crosshair (Claude's choice). The player shoots parts off it until it explodes, and that repairs their own mech, so the first kill teaches where health comes from (Claude's choice). **They can always finish it:** if the target shoots off their last weapon or their last movement part before it explodes, or if its next shot would destroy their mech, their whole mech is repaired at once, for free (Claude's choice). Its shots never knock their mech over: in a playtest on 2026-12-25 a new player lay on their side four seconds after they had reached it (Claude's choice).
- **It ends with a reward:** one free Rustbox. One press takes them out of their mech, and the Rustbox drops in at their dock and opens by itself. It always holds a weapon, so there is something to put on (Claude's choice). Roblox advises ending the first session on [a moment of joy](https://create.roblox.com/docs/production/game-design/onboarding). The Rustbox is given once per account and is part of what Justin agreed to.
- **Then the HUD says to press FIGHT,** which ends the first fight's prompts once they are queued (Claude's choice).
- In a map with airlocks, the HUD points to an airlock. While a match runs, no airlock takes anyone, so the prompt says that the next match opens after this one and nothing is marked (Claude's choice).
- There too, the prompt goes away while the player is ready in one, also when they walked past the first fight, so it never leads them out again (Claude's choice).
- A player can skip the first fight, and it never comes back after it is finished or skipped. On a controller they hold R1 for 0.6 seconds, so nobody skips by accident next to the trigger (Claude's choice). **Nobody loses the free Rustbox:** a player who skips or ignores the first fight gets it after their first real match, and the match results name it. Justin approved this on 2026-12-22. Someone who skips after the target is beaten has earned it, and gets it at once, with the [first step](#first-steps) for beating the target (Claude's reading).
- The first fight gives no XP, no achievements and nothing besides the Rustbox.

### First-time tips

Justin asked on 2026-12-23 for help that comes in pieces: "It cant be super long, im thinking it can be broken up and only show up if its the players first time. Lets say first time in the game -> show them how to start a match. First time in build menu -> show them how to build, etc." So each place explains itself in one to three short steps, only the first time a player gets there. Roblox calls these [contextual tutorials](https://create.roblox.com/docs/production/game-design/onboarding-techniques), "triggered by normal play".

- **In the builder: pick a part, put it on, save.** One line says the next step, numbered 1/3 to 3/3, and a white ring pulses around what to press, as Hello Kitty Cafe marks its buttons on that page. The words fit the keyboard, the touch screen or the controller in use. [The frames](screens/builder/first-build.jpg).
- **The tips never block anything.** They take the place of the builder's line of help and cover nothing else. A warning, such as a part that doesn't fit, shows instead until it is solved.
- **They are for players who have never saved a mech.** Someone who leaves without saving sees them again, and after the first save they never come back (Claude's choice).
- **The first new gun goes on with one click.** Justin approved this on 2026-12-24 as part of the onboarding plan. PUT IT ON MY MECH is the main button after the free Rustbox. The builder opens with the gun in hand, and it glows on the mech, as the partner of the gun that is there. One click, tap or press anywhere puts it on, and SAVE is next. The mouse stays free on this visit, so SAVE and EXIT are one click away. SKIP beside the tip puts the tips away until the player's next visit to the game. Out of the builder, the camera turns to the pilot with the mech behind them (Claude's choices). [The frames](screens/builder/first-part.jpg).
- **They point to a new part first.** If the player owns a part that isn't on the mech, such as one from their first crate, the list opens on its kind and the ring marks it. Otherwise it marks a free block (Claude's choice). Once their only copy of a part is on the mech, their hand is empty, so the tip goes on to SAVE instead of a warning that none is left.
- **The practice fight stays before the first match.** Justin chose the plan with it on 2026-12-24, to play it and "see what we like". Tips for starting a match, the first fight and the first repair are not planned apart from it.

### First steps

Six jobs that a new player does once, so there is always something to do next. Justin approved the list on 2026-12-24. RIVALS has [one-time Beginner Tasks](https://rivalswiki.wiki/guides/getting-started/), and Adopt Me! [replaced its tutorial with a reward list](https://bloxgamer.com/guides/adopt-me-beginner-guide-how-to-earn-bucks-and-raise-your-first-pets/). The amounts are Claude's choice: all six together are a bit more than one good match pays.

| Job | Done when | Gives |
| --- | --- | --- |
| Beat the target | the target of the first fight is beaten, or any mech is destroyed | 300 Scrap |
| Put a part on | the saved mech has more of any part than the starter mech | 300 Scrap |
| Finish a match | the first match paid out | 500 Scrap |
| Destroy a mech | in a match, bots count | 500 Scrap |
| Paint your mech | the saved mech has paint or a finish | 300 Scrap |
| Reach level 3 | | Rustbox |

- **Any order, no time limit, and nothing waits for them.** Each reward comes by itself, with an alert once the player is back in the hangar.
- **The next job is always on the hangar screen,** in one line under the time to the next match. The target is never the next one while another is left, because it only stands there in the first fight (Claude's choice).
- **All six are on the first tab of the DAILY window,** which opens there until the last one is done. Then the tab goes away (Claude's choice). [The frames](screens/daily/first-steps.jpg).

### Bots

Bots are mechs driven by the server. They fill matches so that new players don't wait and don't meet only veterans. Justin wants them to work the way Fortnite's do. Epic wrote about Fortnite's bots that they ["work in conjunction with the new matchmaking system, and as your skill improves, you'll face fewer Bots"](https://www.fortnite.com/news/fortnite-matchmaking-update-battle-royale?lang=en-US).

- **Bots look like players.** Justin, 2026-12-19: "They should look like players like how fortnite does it." A bot has a pilot in a rig, a name, a painted mech and a squad like anyone else. Nothing on screen marks it as a bot. In the hangar with [a yard](#the-yard) nobody sees bots before the match, because Justin wants none in the yard. That they don't stand in the docks or sit in rigs there either is Claude's choice, because a mech that never drives out would give them away.
- **Bots fill every match, as in Fortnite.** Justin, 2026-12-24: "do what fortnite does with bots although im not sure what they do to get quick queues or if they even need to do any bots stuff since they're so popular". Epic [said in 2019](https://www.pcgamer.com/uk/fortnite-is-getting-skill-based-matchmaking-and-bots) that new players meet more bots, and fewer as they improve. How many bots a Fortnite match has is unconfirmed: [leaks](https://insider-gaming.com/fortnite-og-has-up-to-90-bots-per-game/) name 10 to 90.
  - **A match has at least 16 mechs** (Claude's starting value). In Duo and Trio the bots come in whole squads, so it can be one or two mechs more. More players mean fewer bots. This replaces the shares of bots by account level.
  - **A match always starts,** also for a player who is alone, as Justin approved on 2026-12-22. Bots alone never start one. There are never more squads than places, and every squad on the server keeps a place, except where a match couldn't start without it (Claude's choice).
  - **Bots are built one by one, never all at the launch,** which would stop the server for a moment. In a hangar with a yard that goes on through the break, the fight and the results. While others fight, a squad takes about 2.6 seconds on average. In the break it takes one, so the 15 that a lone player in Solo needs are there after 15 seconds, also for someone who skips the first fight on a new server. A match that starts sooner has fewer bots, down to the minimum of its level (Claude's choice).
  - An admin's own number of bots still wins.
- **Two settings decide how hard a bot is:** how far its aim is off, and how long it takes to react. Bots in one match differ a little, so they don't all play alike.
- **Bots are easier in a player's first three matches.** Justin chose this on 2026-12-23. War Robots does the same: its [first three battles](https://steamcommunity.com/sharedfiles/filedetails/?id=1911859358) are against bots that rarely shoot (a player guide from 2019). Every bot of such a match stays in the easiest quarter of the two settings above, so it misses by 6.5 to 8 degrees instead of 2 to 8. Only matches with damage dealt count toward the three. If players share a match, the newest one decides for everyone. Nothing on screen says so. How much easier they are, and what happens in a shared match, are Claude's choices.
- **Some bots fly,** so flak has something to shoot at. Justin approved this on 2026-12-24. About two bots in twelve, one kind on thrusters and one under rotors, take off when their fight starts. Such a bot flies 100 to 140 studs over the ground, rises early for higher ground and walls, on the spot if it climbs too slowly to do so on the way, and is back on the ground once too many of its thrusters or rotors are shot off. Bots in a player's first three matches stay on the ground, because a new player has no flak. In the hangar they all walk. The heights and the build are Claude's choice.
- **A bot never gets more health or damage than its build gives.** Apart from the rule below, it follows every rule a player follows, so losing to one is fair.
- **Good parts protect from bots.** A bot deals 3% less damage to a player's mech for each grade its parts are above Junk, so 24% less to one of Meltdown parts and 33% less to one of Calamity parts. Mixed parts count by their Power, and body blocks don't count. The part pages say so. Nothing changes between two players, or when a player shoots a bot. Justin died quickly to bots in a mech of about 9,000 Power on 2027-01-01 and said that whoever gets something good would "realize that good stuff doesnt even give you an advantage and quit". Later that day Justin left balance to research, with the player's decision to buy first. How it works and the 3% are Claude's choice:
  - Other games keep the two kinds of fight apart as well. PUBG's bots [aim far worse at players](https://pcgamer.com/pubgs-terrifying-bots-have-been-toned-back-down) since one of its fixes, and World of Warcraft [shrinks the lead that better gear gives between players](https://warcraft.wiki.gg/wiki/PvP_scaling).
  - In simulated fights against three bots, a mech of 80 parts lasted about as long in Calamity parts as in Junk ones. With 3% it lasts about 1.8 times as long. With 5% it took 2.4 times as long and destroyed 22 bots in a row, which is more than a match has.
- **Bots fight from 480 to 960 studs away,** however far their guns reach, and closer with a gun that needs it. Their aim is off by an angle, so from farther away almost nothing would hit. When the guns got [Robocraft's reach](#balance-from-robocraft), bots stood up to 1,800 studs apart, and in one five-minute test only half as many of them died as before. The distance is Claude's choice.
- **Bots drive saved builds** that Claude makes with the builder, 10 to 20 for a start, at Rookie Power and from parts a new player could own. Two of them are melee mechs with about 1,500 Power, a car with eight blades and the [ready-made Gorilla](#ready-made-builds). Those are about three times as strong as a new player's first mech, so no bot drives one while a player in the hangar has fought fewer than three matches (Claude's choice). Later the [build archive](#build-archive) can supply more.
- **Bots with melee mechs fight up close.** Justin approved this on 2026-12-24 as part of making melee work like in Robocraft. The details are Claude's choice:
  - A mech counts as melee while its blades and punching arms are at least as many as its other guns. Repair beams don't count. What is still on the mech decides, so a bot goes back to keeping its distance when its last blade or arm breaks off, or when the guns outnumber them.
  - A melee bot drives straight at its enemy and pushes into it, instead of circling at a distance. Its guns still fire on the way.
  - **Blades can't miss, so a weaker bot lets go sooner.** The easiest bot stays on its enemy for 0.3 seconds, then backs out for 1.5 seconds and comes again. The hardest stays for 4 seconds. In a player's first three matches no bot stays longer than 1.2 seconds.
  - While it is against its enemy and has cut, punched or fired in the last 2 seconds, it isn't stuck. Otherwise the usual rules for a stuck bot apply, so it goes around a wall, and backs out and comes again if it hits nothing, also while it slides along its enemy.
  - Within 400 studs it goes for the closest thing that is left of its enemy, not for its middle. In a Studio test on 2026-12-24, half-destroyed mechs with an empty middle left Buzzsaw cutting the air beside them for 30 seconds and more.
  - Within those 400 studs it aims at its enemy's weapons first, the closest one, and stays on one until it breaks off, as a player would. A bot with punching arms goes for a weapon only while it is in reach of its arms, and otherwise punches whatever is closest. Until 2026-12-25 it walked around its enemy to the closest weapon, and in a simulation of the duels it landed about half as many punches that way.
  - It goes for where its enemy will be, so it cuts off the way of one that moves. On legs it counts ahead for as long as it takes to get within 60 studs, up to a second. Without that Gorilla only ever got to where its enemy had been, since mechs drive 2.5 times as fast. On wheels or tracks it can't step sideways, so [it steers for the course and the speed that meet its enemy](#movement-and-controls) (Claude's choices).
  - On wheels or tracks it can't turn to an enemy inside its turning circle, which is 55 studs for Buzzsaw. Then it backs up until it points at it, and drives in again. Before, it circled some enemies right beside it for more than a minute.
  - It doesn't look for edges. A bot follows an enemy that was pushed off a ledge down to it.
  - It can't reach a mech that flies, so on the ground it counts one as four times as far away as it is. It goes for enemies on the ground first, and under a flyer only when nobody else is near.
- **Bots don't adjust to one player during a fight.** A bot that eases off a losing player was considered and left out.
- **The match ends once no player is left in it,** so nobody waits while bots fight on (Claude's choice).
- **Bots know their way around.** Before each match the server measures the arena's ground. A bot that can't go straight to its goal plans a way around ridges and wrecks with room for its own size, or under a wreck that hangs high enough for it, and only turns to its target once that is in range. That is Claude's choice, so nobody finds a bot walking into a cliff. When a wreck hides the enemy it hunts, a bot picks its way around by chance, or waits 4 seconds for the enemy to come out, so two bots don't circle one wreck forever. If it circles behind a corner in a fight, it steps back out. An enemy that was hidden for up to 2 seconds doesn't surprise it. It sees an enemy as soon as one part sticks out from behind a wreck, plans its way over slopes of up to 45 degrees, and never backs away more than 300 studs in one go (Claude's choices).
- The server drives every bot. Bots use no chat, own nothing and are never saved.

**Roblox's rules.** Roblox's [Community Standards](https://about.roblox.com/community-standards) have no rule about computer-driven characters that look like players (checked 2026-12-19). The nearest rules forbid "misleading content" and "impersonating individuals". To stay clear of both:

- A bot's name is made up from our own word list. It is never the name of a real Roblox account, and a name that turns out to belong to one is removed from the list.
- A bot's pilot uses our own pilot looks, never a copy of a real player's avatar. All eight wear the same prison outfit with a number of their own, and each has one headpiece. `models/pilots/` builds them. Justin saw them next to the first ones on 2026-12-24 and said yes.
- The game's page and ads never count bots as players or promise matches against 32 people.
- If someone asks, we say the game has bots, as Epic does.

**Destroying a bot counts like destroying a player.** Justin, 2026-12-19, on how bot kills should count: "However fortnite handles this". Epic has not published a rule for this. What Epic does say is that bots "behave similarly to normal players" and "will not be present in Competitive playlists" ([Epic, 2019](https://www.fortnite.com/news/fortnite-matchmaking-update-battle-royale?lang=en-US)), and players report that bot kills ["contribute to your kill totals and stats"](https://sportskeeda.com/fortnite/how-do-i-know-if-i-killed-a-bot-in-fortnite). How Claude applies that here:

- A destroyed bot gives the same score, XP and Scrap as a player's mech of that Power, and it counts toward [achievements](#parts-and-progression). Nothing tells the player it was a bot.
- **The [weekly leaderboard](#leaderboard-tablet) leaves bots out.** It is this game's competitive ranking, and Fortnite keeps bots out of its competitive playlists. Score from damaging or destroying bots stays out of a player's weekly score. This part is Claude's reading.
- Farming stays small, because a kill pays by the target's Power and bots drive small mechs. A strong mech gets as little as a quarter for one.

**In the code so far:** bots fill matches with a name, a squad and one of eleven painted builds in `src/server/BotBuilds.luau`, plus two stronger ones after a player's first matches. They walk up to enemies, circle and shoot them or close in to fight up close, with the settings above. Under 60% of its Power, a bot counts an enemy that is weak as nearer than it is, so it looks for a kill that repairs it. Each one has a pilot with a clone number in the rig of a free dock, who moves and dies with the mech. A player who joins gets that dock first. The pilot leaves 5 seconds after dying or when the match ends, where a player would wake up as a new clone. Claude chose these details. During the break, squads of bots show up one after another: the mech stands in its dock for a few seconds, walks to the nearest free airlock and waits there. They leave the airlock in front of a player's dock free while there is another one. If a player drives toward their airlock, they come out and walk to another one. If the two would meet in the door, that squad leaves the game and another one comes out of the docks. At the launch, the ones the match doesn't need leave, and the ones still on their way are put in their airlock. The HUD counts the waiting players and the bots that would go up with them.

The first fight is in the code too. Claude chose these details:

- The target is a copy of the starter mech in red, because the prompt calls it the red mech. Each new player gets their own, up to several in one practice arena. Only that player can damage it, and it damages only them. Shots from others stop on it, and missiles and arms don't pick it.
- A yellow marker leads along the ring and around each corner into the practice arena, then to the target. It sits at the edge of the screen on the side to turn to, and never covers the prompt. While the player sees the target, [the mark on it](#the-first-fight) takes its place. Prompts are shorter on phones. The time to the next match stays above the prompt. While nothing counts down, the prompt is the heading and nothing stands above it, because "NO MATCH STARTING YET" was the first thing a new player read (Claude's choice). The results card of a match shows as always, because players may ignore the prompts and go fight. The rest of the match text and the alerts stay away meanwhile.
- Someone who is destroyed wakes up back in their mech and goes on. Someone who leaves their mech is told how to get back in, with the marker on their rig. They stay out until they get in by themselves.
- Driving out of the practice arena repairs the mech, as always.
- A real match ends the first fight, and its prompts don't come back. Justin approved this on 2026-12-22.
- The save remembers that the first fight is over, which Justin approved on 2026-12-19. Players who already had XP count as done. Someone who leaves the game halfway starts over next time.

## Pilots and mechs

### Piloting

Pilots don't sit inside their mech. Each hangar dock has a piloting rig: the pilot steps in, is wired up, and controls the mech from there. The rig is where the story's danger comes from, because what kills the mech kills the pilot.

- **Plugging in:** the pilot uses the rig at their own dock. Its prompt uses E, and the builder's prompt next to it uses B, so both always show and neither hides the other (Claude's choice, after a playtest on 2026-12-20 couldn't open the builder). Other pilots don't see them, because only the owner can use them, and no prompt shows behind an open window or wheel (Claude's choice). The camera switches to the mech, and controls work as described in [Movement and controls](#movement-and-controls). While a pilot is plugged in, mechs go through them, their own and everyone else's, so no mech stands on or bumps a pilot in a rig (Claude's choice, after a wide, low mech jumped onto its own pilot's head on 2026-12-24).
- **In sync:** the pilot's body in the rig acts out what the mech does, such as stepping, aiming and punching. This is animation only and never affects the fight. Pilots step at the pace of their mech, raise their arms toward what they shoot at, and take turns with their fists. It works on R15 avatars. When they plug in, the rig wires them up with a small blue flash and they brace into it over 0.8 seconds. Each hit on their mech throws their upper body and head back, fast, and they recover within half a second. While thrusters push their mech ahead, they lean 15 degrees into it. The dock answers too: when they plug in, its clamp lights come on in pairs around the turntable, starting from the way out, and the rig's two cables pull in toward them; when the mech leaves, the rig's light pulses amber twice. Danny's agent picked those as art director (HANDOFF D96). The pilot's moves are Claude's choice, after the pilots who feel every blow in Pacific Rim, when Justin asked for pilot animations on 2026-12-21.
- **Unplugging:** outside a match, a pilot can unplug at any time. The mech goes back to its dock. During a match they can't unplug.
- **Dying:** when the mech explodes, the rig overloads and kills the pilot. Keep it quick and bloodless, with sparks and a flash, so the game suits Roblox's younger players.

### Emotes

**Pilots on foot react to what is around them.** Justin asked on 2026-12-22 to see the inverse kinematics method on this game. While a pilot stands, each foot rests on the ground under it. Their head turns to the closest pilot in front of them within 15 studs, or to anything tagged `LookTarget`. Their right hand goes to the control they use, if it is within 4 studs. Walking, sitting and emotes keep their own animations. The distances are Claude's choice, and Justin still has to see it.

Pilots on foot in the hangar can wave, point, cheer, laugh, dance in three ways, and look for a squad. Justin asked on 2026-12-21 for emotes on a wheel, and that each one shows a 3D figure doing it, like in RIVALS.

- **The wheel:** hold G, point and let go, or tap G and click. The numbers 1 to 8 pick right away. A controller uses the D-pad down, the left stick and A. Phones have an EMOTE button.
- **All eight are free.** The moves are the ones every Roblox avatar has, except the raised arm of Squad up. The names Groove and Shuffle, and which emotes there are, are Claude's choice.
- Any step ends an emote, and so does getting into the rig. In the mech, the builder or a window, the wheel doesn't open.
- **Change emotes:** the button at the bottom right of the wheel, or Y on a controller, opens the [approved screen](screens/README.md#the-emote-wheel-and-finding-a-squad). Pick an emote, then its place, and the two swap. The order is saved with the player.

### Pilot outfits

**Pilots change clothes the way they do in Brookhaven.** Justin asked on 2026-12-24 whether the big role-play games sell outfits for Robux from inside the game, and on 2026-12-25 decided: "However brookhaven does it". So OUTFIT in the hangar's menu opens an editor for the pilot, after [Brookhaven's](https://brookhaven.fandom.com/wiki/Avatar_Editor) ([its makers' guide](https://www.brookhavenrp.com/guides/avatar), both read on 2026-12-25), in the look of our own screens. The [frames](screens/README.md#pilot-outfits) went to him the same day, he asked to see it in Roblox first, and after the pictures from Studio he said to put it in.

- **Anything on Roblox's Marketplace can be worn for free in this game.** Pick Body, Clothes, Accessories or Animations, search by name or type an item's number, and press a card to put it on. The cards start with the best sellers, and a search with its best match (Claude's choice). Everyone in the server sees it.
- **The list at the left shows what the pilot wears.** Each line has an X to take it off and, if the player doesn't own the thing, its price. BUY ALL opens Roblox's own window for everything they wear and don't own, up to the 20 things Roblox's window takes at once. Bought things are theirs in every Roblox game. RESET goes back to their Roblox avatar.
- **SAVED keeps up to 20 outfits,** gives a code that lets a friend wear the same one, and can save the outfit to the player's Roblox avatar. Roblox asks them first, and only things they own go there.
- **What the game earns:** 40% of each sale inside the game, 30 days later. The maker of the thing gets 30% and Roblox the rest ([fees](https://create.roblox.com/docs/marketplace/marketplace-fees-and-commissions), read on 2026-12-25). Not seen yet: a player [reported in 2024](https://devforum.roblox.com/t/the-bulk-purchase-api-does-not-provide-a-commission-for-avatar-item-sales/3221668) that this kind of window paid the game nothing, and Roblox's answer only says that the owner earns nothing from their own purchases. The first real sale has to show it.
- Outfits are only for show and change nothing in a fight.

Claude's choices, not Justin's: the outfit stays on after a death and on the next visit, 20 places without names, codes of eight letters and digits, and no body size, because the rig is built for one height. Moving or sizing an accessory and outfits made by other players are left out for now.

### Clones

- The new clone wakes up in the hangar a few seconds after the death, so the player can spectate, practice or build right away.
- Clones keep everything: parts, builds, Scrap, level and looks. Death never costs progress.
- Pilots who survive a match stay the same clone.
- Each pilot shows their name with a clone number under it. The number never takes the name's place (Justin, 2026-12-21). It goes up with every death in a match. It is only for show. Deaths in the practice arena don't count.

### Scale

Mechs tower over pilots the way giant robots do in Power Rangers. A pilot standing next to a mech should come up to about its ankle.

- **Starting size:** a typical mech is about 100 studs tall, around 20 times a 5-stud pilot. The builder allows up to 33 cubes, 330 studs, in each direction, like Robocraft. Justin chose that on 2026-12-24 over the 12 cubes before.
- **The hangar is built for both sizes.** Every dock fits the largest mech.
- **The piloting rig is on the ground floor of the dock,** and so are the builder controls. Players never need stairs, lifts or catwalks to pilot or build.
- **What a pilot uses fits a pilot, not a mech.** Justin said on 2026-12-24 that the pilot rig and the build desk had the wrong scale: they were drawn for someone about 10 studs tall. For a 5-stud pilot, the rig is 8 studs high with about 7 between its arms, and the desk is 11 wide with its worktop at 3 (Claude's numbers). [station.luau](../models/map/station.luau) gives the rig and desk of a dock that size.
- **Every dock has a lift to the head of the mech.** Justin asked for it on 2026-12-24, like the one in MechWarrior 5, in place of the catwalks that every dock has had. It is optional, for getting a close look at the upper parts and showing off the size. It comes with [the bay for mechs of 33 cubes](maps/giant-bay.md), and until then the docks keep their walkways.
- **Getting around on foot:** pilots need trams or quick travel between docks, the spectator area, the practice arenas and the elevator. The wider ring makes a full lap on foot impractical. For now, a Travel menu takes players on foot to their own dock or any stop placed in the map. It also lists the friends and squadmates on the server and takes them to that person's dock, a few steps in front of the rig: friends first, at most the 6 nearest to the player's own dock (the order, the number and the spot are Claude's choice).
- **Friends dock together:** a player who joins while a friend is on the server gets the free dock nearest to that friend's, and without a friend the one nearest to a squadmate's. While Roblox hasn't answered about friendships yet, what it already said counts, so no dock waits for it. Bots' docks are only taken when no other is free, as before (Claude's choice).
- **It has to feel heavy.** Slow, weighty steps, dust and deep sound sell the size more than extra height does. Steps never shake the camera.
- **Numbers to redo:** mech speeds, weapon ranges and the collision damage numbers were written before the size was set. Milestone 1 retunes them at full scale.

Pacific Rim, Power Rangers, Mickey 17 and Gachiakuta are inspirations only. Never use their names, logos, designs or terms in the game.

## Builder and validity rules

The builder is free-form, with no body template. **Mechs are built from cubes on a grid, like Robocraft's** (Justin chose this on 2026-12-21). The grid is 10 studs a cell (Justin chose 10-stud cells on 2026-12-21, so bodies can take finer shapes, closer to Robocraft's). A frame fills two cells each way and a cube one. Cubes and frames are what the body is built from, and any part goes on any free side of one ([Garage](https://robocraft.fandom.com/wiki/Garage), Robocraft wiki). A mech can be saved and leave its hangar dock only if it passes three checks, uses only parts the player owns and stays within the size and part limits.

| Part type | What it does                                 | Examples                            |
| --------- | -------------------------------------------- | ----------------------------------- |
| Structure | Body and armor; adds HP and weight           | Cube, frame, rod                    |
| Movement | Moves the mech. Comes ready-made, so there is nothing to assemble | Leg, reverse-joint leg, quadruped leg, roller-skating leg, spider leg in two shapes, wheel, track, rotor, wing |
| Weapon    | Deals damage on purpose                      | Cannon, blade, fist, drone          |
| Utility | Everything else | Ram plate, thruster, hover stabilizer, shield, repair beam, blink, EMP, cloak |

**No CPU, beams, hinges, ball joints, arms or tails.** Justin removed the CPU on 2026-12-22, because Robocraft has none and ours had no purpose any more. Beams and hinges went the same day, because Robocraft's bodies are blocks alone, and arms and tails with them, because the arms couldn't hit anything. Ball joints followed when Justin chose that every gun aims all the way around by itself. What this means for the rest is Claude's choice:

- A new build starts from one free frame, which can be removed like any other block. Only the last block that others can go on stays, so there is something to build on.
- If a mech in the builder is in several pieces, the one with the most Power counts, as in a fight. The others are loose.
- Older builds keep their shape: a CPU becomes a frame, and the other five become cubes in the cells they filled, with their paint. The spare copies are gone, and nobody gets anything for them, because the game isn't public yet.
- The bonuses they carried moved: Overclock and Balance to hover stabilizers, Follow-through to thrusters.
- The models stay stored, so a part can come back. Arms that hit did, as [punching arms](#combat-and-damage).

**The three checks**

1. **One piece:** every part is joined to the rest. No loose parts. A [drone](#combat-and-damage) floats beside the mech, but it still belongs to the side it was put on.
2. **Movement:** at least one movement part, placed so it can reach the ground ([which sides each one goes on](#build-mode)). Rotors and wings count wherever they sit, because they hold the mech up (Claude's choice). Thrusters and stabilizers only support movement, so they don't count on their own.
3. **Damage:** at least one weapon part. Ramming alone does not count.

**Power is a measure, not a limit**

Every part has a Power value. A mech's Power is the total of its parts and shows how dangerous it is. There is no Power cap: players build with whatever parts they own.

**Players need to own every copy they use.** A mech with ten swords needs ten swords, however the player got them. The same copy can be used in several saved builds, because a player pilots only one mech at a time.

**Body blocks are free, unlimited and have no rarity.** Justin decided this on 2026-12-22: do the building blocks the way Robocraft does. They never drop, and nobody buys, sells or fuses them. What makes blocks different is their kind, as in Robocraft ([developer blog](https://robocraftgame.com/devblog/devjam-cubes-and-rods/)). Every shape comes in all four kinds, and all shapes of a kind have the same numbers for each cell they fill:

| Block | Power | Health | Weight | What it is for |
| --- | --- | --- | --- | --- |
| Medium | 5 | 32 | 2 | The standard block |
| Heavy | 5 | 43 | 14 | More health, but much heavier |
| Light | 5 | 23 | 0.2 | Less health, but weighs almost nothing |
| Compact | 15 | 69 | 0.5 | The most health in one block, but three times the Power, and it counts as three parts |

Medium keeps what a cube had before. The others stand to it as they do in Robocraft, where the four have 2100, 2800, 1500 and 4500 health in its [last version](#balance-from-robocraft), weigh 10, 70, 0.8 and 2.5, and only compact takes 3 CPU instead of 1. Rounding them is Claude's choice. CPU was Robocraft's build limit. Ours is the part limit, so a compact block counts as three of the 400 parts (Justin agreed on 2026-12-22 that it uses more of the build limit, and three is Robocraft's number).

**Each kind has its own surface**, so players see on any mech what it is made of. Justin approved the four on 2026-12-22, after asking for softer lines on light and compact. A medium block is plain steel with a thin line around each cell, and a compact one has circuit lines, as in Robocraft. A heavy one shows bolted plates and a light one crossed ribs, which is Claude's design. Unpainted, heavy is dark, light is pale and compact is blue-green. Paint changes the color and keeps the pattern, and a finish the player picks covers it (Claude's choice). `models/kit/surfaces.py` makes the pictures. Each pattern also comes moved by half a tile, for shapes with a mesh of one cell, so that a tile always covers a cell from edge to edge.

**The shapes.** The cube is one cell. **Shaped cubes** come with it, as Justin chose on 2026-12-21, like Robocraft's corners, inners and pyramids. As in Robocraft, every side holds other parts except the slanted ones ([Chassis](https://wikiwiki.jp/robocraftjp/Chassis)): a slope its bottom, back, left and right, a corner its bottom, back and right, an inner corner all but its top, and a pyramid only its bottom. The scroll wheel turns them like any part. Each still takes hits as a whole cell (Claude's choice).

**The big cube** is two cells each way, so it has the numbers of eight cubes. For a few hours on 2026-12-22 it had 36 looks with models of their own. Justin took them out, because "we decided to just go with the 4 kinds of building blocks". Players [paint](#painting) their blocks instead. A mech saved with a look opens with the plain big cube of the same kind.

**The rest of Robocraft's shapes** came on 2026-12-22, because Justin asked for its build system: a point, a cut corner, a cone, and a round and a hollow version of the slope, the corner and the inner corner. They are highest at their back right. A slope kind holds on its bottom, back, left and right, a corner kind, the point and the cone on their bottom, back and right, and an inner corner kind and the cut corner on all six sides, as in Robocraft. Their names are Claude's choice.

**Rods** came on 2026-12-22, because Justin asked for Robocraft's build system. They are thin bars that reach parts away from the body, and they hold only at their ends. As in Robocraft they are 2, 3 or 5 cells long. Two more pieces of one cell join them, which is Claude's choice: an elbow turns a rod around a corner, and a hub holds on all six sides. Together they make Robocraft's arcs, plus, cross and square frame. Its diagonal rods are left out, because parts on our grid only join side to side. Rods are free and unlimited and come in one kind only. For each cell a rod has a medium cube's Power, 29 health and 1 weight (Claude's choice, after Robocraft's 1,800 health for a rod against 2,000 for a cube).

**Cubes and frames are the armor.** Justin decided on 2026-12-22 that armor plates leave the game, because they looked like decorations and Robocraft had none: its armor is the chassis itself ([Chassis](https://wikiwiki.jp/robocraftjp/Chassis), Japanese Robocraft wiki). So a player armors a mech by building more of it around what they want to protect. Ram plates and shields stay, because they do jobs of their own (Claude's reading). How the change treats players is Claude's choice:

- **Saved mechs keep working.** A big cube goes where each plate was. Where it doesn't fit, four cubes fill the plate's place, and if those don't fit either, the plate only goes. Copied and shared builds change the same way. Nobody is paid back for plates or blocks they owned, because the game isn't open to players yet (Justin, 2026-12-22).
- **Mechs last about as long.** In 400 simulated fights for each of the starter mech and the ten bot mechs, with 40-damage hits from all around, it takes 0.2% less damage on average to destroy one when shots land anywhere on it, and 2.7% less when they aim at the CPU. The most any of them loses is 9%, the starter mech under aimed fire. So the health of cubes and frames stays as it was.
- **The four kinds in a fight.** The same test after body blocks lost their rarity, with 200 fights each: a mech of Junk parts with medium blocks lasts exactly as long as before. One of Military parts takes 9% less damage, because its frames no longer grow with the rarity, and one of Calamity parts 1% more. With heavy blocks the Junk mechs last 17% longer, with light ones 19% shorter, and with compact ones 62% longer, which is what the triple Power and part count pay for.

**The grid** (how it works is Claude's choice):

- A mech is built around the point where the eight middle cells meet, and turns around it. If all eight are empty when it is saved, the whole mech moves by full cells until it sits around that point again. A part takes every cell it fills by more than half, at least one each way: a cube takes one, a frame two each way, a 36-stud cannon four. Across the side it sits on, a part has its middle where the player puts it, see [Build mode](#build-mode). For that, everything but body blocks can sit half a cell over.
- With the mirror on, the twin covers the mirror image of the first part's cells, since a part can't be flipped inside out.
- Only parts that hold others have sides to build on: cubes, frames, their shapes, and rods. Weapons, legs, ram plates and the like hold nothing.
- Two cubes that touch hold each other, so a ring of frames stays up when one breaks, as in Robocraft.
- Builds saved before the grid are moved onto it when they load, each part by at most 10 studs. A part that would land in a taken cell, or on nothing, is left off. Builds saved on the 20-stud grid move onto the 10-stud grid the same way: cubes stay put, and a narrower part goes to the nearest fine cell, the one further out from the middle when two are as near, so mirrored pairs stay mirrored.

**Destroying a stronger mech pays more.** The Scrap and XP for destroying a mech are multiplied by the target's Power divided by the attacker's Power, both taken from the full builds at the start of the match. The multiplier is never below 0.25 or above 2.

| Attacker's Power | Target's Power | Reward |
| --- | --- | --- |
| 4,000 | 1,000 | 0.25 times |
| 4,000 | 2,000 | 0.5 times |
| 2,000 | 2,000 | Normal |
| 2,000 | 4,000 | 2 times |

It changes only the reward, not the match score that decides who wins. The limits of 0.25 and 2 are starting guesses.

**What a fight pays.** Justin decided on 2026-12-24 that players "earn scrap through a combination of survival time and damage done or support done like robocraft". Robocraft paid for the match score, which came from kills, assists, damage and healing ([Steam news, June 2018](https://store.steampowered.com/news/app/301520/view/2882822940996019168), [guide, 2019](https://news.17173.com/z/lbzz/content/02112019/223858192.shtml)). No source gives its exact points, and none says that it paid for survival, so the numbers are Claude's. They keep the average match where it was, so prices and crates still fit.

| Earned with | Scrap |
| --- | --- |
| Every minute survived | 200 |
| Every 5 damage dealt, or 5 health given to squadmates | 1 |
| Every mech destroyed | 250, multiplied as in the table above |
| Winning | 700 |

- **XP** is an eighth of the Scrap.
- **Only a fight counts as survived.** The time pauses after 30 seconds without dealing damage, being hit or healing a squadmate, and goes on with the next one, so hiding doesn't pay (Claude's choice).
- **Who did nothing gets nothing.** Without any damage dealt or health given, a match pays no Scrap and no XP, also not for the time or a win. The first match still gives the XP for level 2.
- **Damage** only counts up to the health a part had left.
- **The match score** is still the damage dealt plus 500 for each mech destroyed. It decides who wins and never what a fight pays.

**A player who drops out in the middle of a fight** gets what they earned until then, without the win bonus, whether their connection failed or they quit. Justin decided this on 2026-12-24.

| Fight, against mechs of equal Power | Scrap | XP |
| --- | --- | --- |
| One hit, and out after 30 seconds | About 100 | About 12 |
| Decent: 4 minutes, 1,500 damage and 2 mechs destroyed | 1,600 | 200 |
| The same, and you win | 2,300 | 287 |
| A healer in a squad: 5 minutes, 300 damage and 3,000 health given | 1,660 | 207 |

In 200 simulated matches with 16 mechs, hits as often as the bots in Studio, and [the new balance](https://claude.ai/artifact/T67LU3E38y8Rz26BFXF4i4), the average is about 1,550 Scrap, against 1,510 before. Nobody has measured it with players yet. The `MatchScrap` event shows it after a release.

**Power brackets** keep new players away from mega mechs:

| Bracket | Mech Power |
| --- | --- |
| Rookie | Up to 2,500 |
| Contender | 2,501 to 7,500 |
| Heavyweight | 7,501 to 20,000 |
| Mega | Over 20,000, with no ceiling |

- The mech decides the bracket, not the player's level. A veteran can play Rookie, but only with a small mech.
- A squad plays in the bracket of its strongest mech.
- A mech can play in a higher bracket than its own, but never a lower one.
- Each hangar server belongs to one bracket. Its airlocks refuse mechs that are too powerful, and the elevator takes the player to the right bracket.
- **In Studio:** the `Bracket` attribute on Workspace sets the bracket of a server, such as `Rookie`. Without it, every mech can play. A player whose mech is above the limit can't queue, and the HUD tells them why. In a map with airlocks the mech doesn't make its squad ready and goes back to its dock if it is still in the airlock at launch. The elevator can't pick a bracket yet.
- Every bracket splits the players again, so launch with Solo and two brackets: Rookie, and one for everything above it. Add the others when there are enough players to fill them.

**Size and part limits** exist only because Roblox can't run 32 mechs of unlimited size, and mechs have to fit through the airlocks. A mech may be 330 studs in each direction, see [Scale](#scale). The part limit is 400. It was 40, became 100 when the grid came, and went to 400 with the 10-stud cells Justin chose on 2026-12-21, since one frame's space now holds eight cubes. Justin decided on 2026-12-22 to keep 400 and let plain cubes share blocks, see [Part grades](#part-grades), instead of lowering the limit. In Studio on his PC, with 32 walking mechs bunched together, 400 parts ran at 35 to 37 frames per second before that and at 60, the cap, after it, also with 40 light hits a second. The slowest 5% of frames went from 52 to 56 ms down to 20 ms. Heavy destruction isn't measured. Later that day, slopes, round shapes and body blocks got fewer moving pieces, too, and scripts stopped looking through every block in each frame. Mechs with 240 shapes each went from under 25 to 59.8 frames per second there, and mechs of 70 big blocks from 34 to 60, in all four kinds of block. A limit below 400 also needs `BuildRules.read` to keep reading old saves with more parts, or those saves count as broken. No real phone has been tested. If the higher brackets need bigger mechs than that, give them fewer players per match.

The bracket numbers are placeholders. Set them after the load test, because they only make sense once the part limit is known.

The builder shows the three checks, the mech's Power and bracket, and the size and part limits live. It names exactly what is missing.

### Build mode

Justin asked on 2026-12-18 for a build mode that works like Robocraft's: pick a part, point at the mech, click. The look and the pieces are our own.

**The stage.** Opening the builder at the dock moves the camera to a build bay: the mech stands on a floor with a 10-stud grid, one line for each cell, and the camera flies around it freely. The mech in the dock is rebuilt when the player saves.

**On a computer it builds like Robocraft's garage.** Justin asked on 2026-12-21 for build mode to work exactly like Robocraft's. In Robocraft the camera is the builder's own eyes: W A S D fly, Space goes up, Shift goes down, the part goes where the crosshair points, Q opens the inventory, the scroll wheel turns a block, F or the middle button picks up the block under the crosshair, and the paint tool colors the whole robot with the other mouse button ([Quick start](https://robocraft.fandom.com/wiki/Quick_start) and [Controls](https://robocraft.fandom.com/wiki/Controls), Robocraft wiki). So the builder opens with every panel put away: the mouse turns the camera, a crosshair sits in the middle of the screen, and only the bar at the top, the mech's numbers, the list of keys and the quick slots stay. Q brings out the parts, the tools and the mech's numbers, and frees the mouse to use them. Q again puts them away. Phones and tablets open with the parts put away too, but keep the drag and tap controls below, since Robocraft had no phone version. They have buttons for removing, turning and the rest in place of the list of keys. The size of the crosshair and the turn speed are Claude's choices.

**Placing parts**

- Pick a part and point at the mech. A see-through copy of the part shows where it would go, on the side of the cube under the crosshair or pointer: green if it fits, red with the reason if it doesn't. A click adds it. The part stays picked, so the next click adds another copy.
- **A part goes on centered.** Justin asked for this on 2026-12-24: a track reached 20 studs forward from the block it was put on, so it had to go on far back to look right. Their example is five blocks in an upside down T: a click on the middle block at the bottom now puts the track right in the middle under the T. They chose the exact center with half steps over whole blocks. As far as Claude could find, Robocraft had no half steps ([Garage](https://robocraft.fandom.com/wiki/Garage), Robocraft wiki), but frames and many of our parts are an even number of cells wide, and whole blocks can't center those.
  - The middle of the part's mount goes to the middle of the block that is pointed at, on a cube as on a frame. An arm's shoulder counts as its middle, and so does a spider or quadruped leg's hip.
  - How the rest works is Claude's choice. Pointing right at the edge to the next block, about 2 studs from it, puts the part on the line between the two. On a frame, pointing away from its middle puts the part on one of its four cells. If another part is in the way, the part goes to the nearest place with room that still covers that cell.
  - Body blocks stay on whole cells, so bodies always line up. A frame on a cube still reaches past one side of it, and pointing at either half chooses which.
  - No part of a saved mech moves. A part placed before has to be taken off and put on again to be centered.
- **Turning.** A part can sit on its side in four ways, a quarter turn apart. This is how a cannon points forward, up, back or down from the same spot. Parts made before this keep their old direction.
- **A gun points forward as soon as it is placed** (Justin, 2026-12-23), on every side where a turn allows it. Before this, guns on the left started out backward, and so did mortars and drones under a mech. It goes for everything that shoots, the repair beam included. A cannon on the front or back can't point forward, so it still starts sideways. Turning it still works, and on the left it now goes the same way as on the right: up, back, down (Claude's choice). Mechs saved before stay as they are.
- **Movement parts only go where they can stand on the ground, and always stand upright.** Justin asked for this on 2026-12-24, "like Robocraft", after a leg went on top of a block and pointed at the sky. In Robocraft [sprinter legs](https://robocraft.fandom.com/wiki/Sprinter_Legs) go on the bottom of a robot, [insect legs](https://robocraft.fandom.com/wiki/Insect_Legs) on its sides, front and back, [mech legs](https://robocraft.fandom.com/wiki/Mech_Legs) "can only be placed upright", and [hover blades](https://robocraft.fandom.com/wiki/Hover_Blade) can't be placed vertically. On any other side the see-through copy is red and says where the part goes.

  | Part | Goes on |
  | --- | --- |
  | Legs, reverse-joint legs, skating legs, wheels, tracks | The underside of a block |
  | Quadruped legs, spider legs | The left, right, front or back of a block |
  | Rotors | The top of a block, always upright, with a block under the middle of the rotor. The blades may reach past the mech (Claude's choice) |
  | Wings | The left or right of a block, mirrored on the left like other side parts |

  **Pointing at a block from any side puts a leg, a wheel or a track under it** (Claude's choice, 2026-12-24). A mech without any lies on the floor, so nobody could point at its underside, and Justin's track under the upside down T wants "the middle block at the bottom". The part goes under the lowest block straight below the one that is pointed at. While a player holds such a part, the floor also sinks by the part's height, so they see it in place and can fly under the mech.

  **A leg, a wheel or a track that is already on stands for its block** (Claude's choice, 2026-12-24). Nothing hangs on one, so with another of these in hand, pointing at it counts as pointing at the block it hangs from, on the side it hangs on. With the same kind in hand, the red copy lies right over the one that is there. If the part in hand can't go on that side, the side that was pointed at counts.

  Robocraft's [tracks](https://robocraft.fandom.com/wiki/Tank_Tracks) went on the left and right of a block. Ours and our wheels hang from a mounting plate on their top, so they go underneath (Claude's choice). Turning a part that goes underneath spins it flat. Quadruped and spider legs always stand the same way up, with their hip on the block that is pointed at. Putting them on a lower block makes the mech stand higher.

  **Mechs saved before** (Claude's choice): a mech that could fight before can still fight, and it never loses a block or a gun. A tilted leg stands up or down from the same spot. Everything that was fine already stays where it is. A movement part comes off, and is back in the player's parts, only if it has no room or is on a side where it can't be any more. If the mech couldn't fight without it, a leg stays the way it was.
- **Mirror.** With the mirror on, a part placed on one side also goes on the matching spot on the other side, turned to match. A thin wall of light shows the middle of the mech, which is where the most parts face one like them. Removing a part with the mirror on also removes its twin. A part in the middle has no twin and goes on alone. Two parts that would reach into each other near the middle move apart until they sit side by side. If there is only room for one, it goes in the middle (Claude's choice). On a computer, [ and ] move the mirror half a cell left or right and turn it on, as in Robocraft, so a mech that isn't centered can still be built evenly. Phones can't move it, to keep their buttons as they are (Claude's choice).
- **Sweeping a row.** On a computer, holding the button down while looking through the crosshair adds the picked part on every new side the crosshair sweeps over, as Robocraft did. It never adds a part on top of the one it just added, so holding still doesn't stack parts toward the camera (Claude's choice). It also leaves out a spot where the part would run more than 2.5 studs into one that isn't a block, or into its mirror image: a track is 14 studs wide and cubes are 10 apart, so a swept row gets one every 15 studs. Guns and legs 12 studs wide still go on every cube. A click puts a track there all the same (Claude's choice).
- **No nudge for the whole mech.** Robocraft's arrow keys moved the whole robot because its garage bay had fixed walls. Our grid grows from the middle with no walls, so nothing needs room made (Claude's reading). The arrow keys fly the camera instead.
- **One part to a place.** The builder refuses a part that needs any space another part fills. Two parts that sit half a cell over can share a cell, each with its own half.
- **A refused click says why.** The line at the bottom says in red why the part can't go there. It makes no sound of its own. The words are Claude's choice.
- **Removing many.** On a computer, holding the right button takes off one part after another under the crosshair, as Robocraft did ([players on Steam](https://steamcommunity.com/app/301520/discussions/0/35220315971101065/)). A short click takes off one. The pace, eight parts a second after a third of a second, is Claude's choice.
- **Removing a part leaves what it held in place.** A part that nothing joins to the rest of the mech any more turns red and stays, so a player can swap a cube in the middle without losing what is behind it. It joins again once parts lead back to the rest. The numbers on the screen leave loose parts out, the mech isn't ready while it has any, and saving takes them off after a question. Robocraft worked the same way: unconnected cubes stayed in the garage and came off after a warning on the way to a fight ([players on Steam](https://steamcommunity.com/app/301520/discussions/0/43099721556034236)). Justin asked on 2026-12-21 for build mode to work exactly like Robocraft's. The red color is Claude's choice.
- Undo and redo cover every change: adding, removing, painting and copying a build from the archive. The last 100 changes are kept until the builder closes.

**On a controller** Justin picked "Like Robocraft on Xbox" on 2026-12-22: the right trigger places, the left one removes, the bumpers turn the part, the left stick flies, the right one looks, A and B go up and down, and Y brings out the parts with SAVE and EXIT. Robocraft Infinity did the triggers and A and B this way ([review](https://waytoomany.games/2018/04/15/review-robocraft-infinity-xbox-one/)), and one button took its mirror through the middle, half a cell over and off ([Xbox Wire](https://news.xbox.com/en-us/2018/01/22/robocraft-infinity-getting-started-preview-xbox-one-windows-10/)). The other buttons are Claude's choice. The list of keys at the left shows them all with the names on the player's own controller. A phone or a tablet with a controller builds the same way, through the crosshair (Claude's choice).

| Action | Mouse and keyboard | Controller | Phone |
| --- | --- | --- | --- |
| Add the picked part | Click | Right trigger | Tap to see it, tap the same spot again to add it |
| Add a row | Hold the button and sweep the crosshair | Hold it and sweep the crosshair | Not on phones |
| Parts out, or away | Q | Y, and B | PARTS |
| Turn the part | Scroll or R | The bumpers | ROTATE |
| Mirror on or off | M | Up on the D-pad | MIRROR |
| Move the mirror half a cell | [ and ] | Up on the D-pad again. Once more turns it off | Not on phones |
| Remove a part | Right-click, or X and click | Left trigger | REMOVE, then tap |
| Remove many parts | Hold the right button and sweep the crosshair | Hold it and sweep the crosshair | Not on phones |
| Pick up the kind of part under the pointer | F or middle-click | X | Pick it in the list of parts |
| Paint the whole mech | Right-click with PAINT | Left trigger with PAINT | The button for every part under PAINT |
| Undo and redo | Z and Y | Down on the D-pad, and REDO | UNDO and REDO |
| Build, remove and paint tools | B, X and P | Press the left stick for PAINT | BUILD, REMOVE and PAINT |
| Quick slots | 1 to 9 | Left and right on the D-pad | Tap a slot |
| Look around | Move the mouse, or drag while the parts are out | Right stick | Drag |
| Zoom | Scroll while the parts are out | Fly closer | Pinch |
| Fly the camera | W A S D or the arrow keys, Shift for down, Space for up | Left stick, A for up, B for down | Drag and pinch only |
| Center the camera on the mech | H | Press the right stick | CENTER |

On a computer the mouse steers the camera while no list is out, so SAVE and EXIT can only be clicked after Q. The list of keys at the left says so: "Parts, save, exit", as it does for a controller (Claude's choice, after a try in Studio on 2026-12-25).

**The screen**

- It follows [its frames](screens/README.md#the-other-screens-robocraft-look), in Robocraft's look.
- **Parts** are put away until PARTS or Q brings them out: a column with the kinds of parts, [the filters](#filters), and a card for each part the player owns, filled with its grade's color, with how many copies are left. The free blocks come first. A row above the cards picks their kind (medium, heavy, light or compact), as in [its frame](screens/robocraft/builder-blocks.jpg), and a block in hand changes along. The picked part shows its picture, its numbers and what sets it apart. MORE INFO opens the rest (Claude's choice).
- **Quick slots** along the bottom hold the last nine parts picked.
- **The mech** on the right: a small panel says READY or NOT READY with its main numbers. Clicking it opens all of them: five checks (movement, weapon, size, parts and owned copies) and the mech's health, shield, weight, how much its movement parts carry, speed, turning and firepower. The weight turns red when it is more than they carry, because the mech is slower then (Claude's choice). Everything updates with each change, and a failed check says exactly what is missing.
- **The bar** along the top: build, parts, paint, mirror, undo, how much Power the mech uses out of its bracket's limit, the time left in the match, exit and save. Remove, rotate, redo, center and archive have smaller buttons next to it. The match's other lines stay hidden while building.
- On a phone, the parts and the mech's numbers open over the build and close again. The camera keeps the whole mech in the room the panels leave, so it stays in view. Every tool is a button. A finger turns the view all the way under the mech, and the floor is see-through from there (Claude's choice).
- Leaving with unsaved changes asks first: save and leave, leave without saving, or keep building. A mech that can't be saved yet says what it lacks instead of offering to save it (Claude's choice).
- Painting works as before, inside the same screen: pick a piece, a color and a finish, then click parts, or paint every part at once. On a computer Q closes the paints to paint through the crosshair, P brings them back, and Q brings the parts (Claude's choice).

## Movement and controls

Movement parts come ready-made. A player snaps on a whole leg or wheel, and it animates itself. The game moves the mech's body as one object, so any shape drives with the same controls. Wheels and tracks steer like vehicles, as in Robocraft (see below).

| Part | Good at | Weak at |
| --- | --- | --- |
| Legs | All-round: carry a lot, step over low scrap, can kick | Slower than wheels and spider legs |
| Reverse-joint legs | Jump the highest, a little faster than legs | Less health, carry less |
| Quadruped legs | Hard to push around, carry a lot, hover for a few seconds after a jump | Slow, and heavy |
| Roller-skating legs | Walk with full grip or skate almost as fast as wheels | Slow on foot, drift and climb badly on wheels |
| Spider legs | Fast, climb steep heaps, keep their speed until half of them are lost | Carry less |
| Wheels | Fastest on flat ground | Slow on heaps and rough scrap |
| Tracks | Toughest, carry the most, good at pushing and hard to push | Can't jump |
| Rotors | Fly, hover in place, carry more than wings | Slower than wings, wide, only go on top |
| Wings | Fly fast, climb and dive along the view | Lift less and break sooner than rotors, fly at half speed sideways and backward |

Speed and health of the Junk-Grade parts, from [Robocraft's last version](#balance-from-robocraft). Wheels keep the 110 studs a second they had, and the others stand to them as in Robocraft. All of them then drive 2.5 times as fast, because the arena is 2.5 times as wide, and the table counts that already. It has nothing like quadruped and skating legs, so their numbers are Claude's choice, as are those of [rotors and wings](#rotors-and-wings).

| Part | Speed, in studs a second | Health of one |
| --- | --- | --- |
| Wings | 288 | 215 |
| Wheels | 275 | 368 |
| Spider legs | 248 | 576 |
| Reverse-joint legs | 220 | 341 |
| Rotors | 220 | 580 |
| Tracks | 220 | 808 |
| Legs | 205 | 590 |
| Quadruped legs | 173 | 738 |
| Roller-skating legs | 113 on foot, 250 skating | 664 |

**The seven movement types Justin wants**

Justin sent this breakdown on 2026-12-19. Where it differs from the table above, it wins. All seven came into the code on 2026-12-19, and hover pads left it again on 2026-12-24. The models of the three new ones come next. [Reference pictures](references/movement/README.md) show the shape of each.

| Type | In the game | Trade-off | What makes it feel right |
| --- | --- | --- | --- |
| Bipedal | Legs | Balanced speed, carrying and agility | Narrow stance, so a top-heavy mech is less steady |
| Reverse-joint | Reverse-joint legs | Jumps highest and moves in bursts, but has less armor and carries less | Springs down on landing. Needs room behind it to crouch |
| Quadruped | Quadruped legs | Steady under heavy weapons, soaks up recoil, hovers in the air | Wide stance, with the weight between the feet |
| Hexapod | Spider legs | Climbs best, and keeps walking when it loses a leg | Three feet always stay on the ground |
| Tank treads | Tracks | Carries the most, heavy armor, no recoil, can't jump | Grips the ground and drifts |
| Hover or thruster skirts | Not in the game since 2026-12-24: [rotors](#rotors-and-wings) took the place of hover pads | Fast, moves in every direction, crosses water, brakes badly | Slides with its momentum |
| Wheeled or roller-skating legs | Roller-skating legs | Switches between careful walking and fast skating | High grip on foot, low drag on wheels |

Plain bolt-on wheels aren't in the breakdown. They stay as they are until Justin decides.

**How the four older types follow the breakdown**

These rules are Claude's choices, to tune in playtests. The game has no recoil and no water, so those two lines of the breakdown have nothing to act on yet.

- **Another mech is a wall, not a step.** Legs never push off another mech, however low its blocks are, because two mechs side by side then lifted each other into the sky. A mech that lands on top of another lies on it with its own weight and can walk off. Legs that something presses down only push with three times the mech's weight, so a mech that slips off isn't thrown. A mech whose legs lose the ground on the way up makes a hop of 9 studs at most, and wheels still jump off a ramp (Claude's choice, 2026-12-25).
- **Top-heavy mechs are easier to push.** This counts for every type, but legs stand narrow, so they feel it first. When the middle of a mech's weight sits more than 5 times as high as its feet stand apart, front to back or side to side, it holds its course worse: it starts and stops slower, and a push moves it further. The least it can drop to is 60%. The starter mech is far from it. The builder warns about it and says what helps: build lower, or put the feet further apart.
- **Spider mechs keep going after losing legs.** As long as half of the spider legs are left, whichever shape they have, they also carry what the lost ones did, so the mech doesn't slow down. Every other type slows down with each lost part. Spider legs also still climb without losing speed.
- **Tracks can't jump.** A mech with a track on it doesn't jump, whatever legs or Spring it also has. Thrusters still lift it, because Justin wants thrusters to let any mech fly. A push moves tracks 20% less, on top of what Anchor does.
- **Weight, as in Robocraft:** up to what its movement parts carry, weight costs no speed. Past that, speed falls with the square of how far over it is, so a mech twice as heavy as its parts carry keeps a quarter of its speed, and one far over crawls at a tenth. Robocraft gives overloaded parts "a significant speed penalty" and nearly stops them when far over ([Robocraft's Manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684), [Base Speed](https://robocraft.gamepedia.com/Base_Speed)). The square and the tenth are Claude's choice, to tune in playtests. Jumps get lower the same way.

**How the three new legs work**

Justin's breakdown says what they are for. The numbers below are Claude's choices, to tune in playtests.

- **Reverse-joint legs** stand under the mech like plain legs, with a knee that points backward. The jump key makes the mech jump about 35 studs high without any thrusters, higher than a Spring. A thruster on the back turns that into a leap.
- **Quadruped legs** go on the sides like spider legs, but a short thigh goes up to a high knee, and from there one long blade slants down and out to one sharp point. Justin approved this shape on 2026-12-22 ([the row](references/mech-look/README.md)), and later that day asked for a pointed foot like the spider legs' instead of the broad one. The jump key makes the mech jump about 18 studs. Holding it then keeps it in the air for 4 seconds, where it can still steer and shoot. It gets that time back by landing. Pressing the key again in the air continues the hover, and doesn't make the mech jump by itself when it lands.
- A push moves a mech on quadruped legs 20% less. Guns have no recoil in this game, so that is what "steady" means here.
- **Roller-skating legs** stand under the mech like plain legs and have wheels in their feet. The F key, ButtonB on a gamepad or a Skate button on phones switches between walking and skating. On foot the mech is slow, at 113 studs a second, but has full grip and stands firm. Skating takes it to 250, with half the grip, so it drifts through turns, brakes late and is easier to push. Skating up a steep heap leaves 30% of its speed, and walking 70%.
- **How skating looks:** the mech crouches a little and glides. The legs push off to the side in turn, the wheels roll and the feet point where the mech goes. There are no stomps.
- **Skating with other parts:** wheels, rotors and wings can join in. With any other kind of leg in the mix the mech only walks, because that leg has nothing to roll on. A mech that loses its skating legs walks on whatever is left.
- **Mixing:** every movement part that can't jump makes the jump lower, and so does more weight than the legs can carry. Hovering needs quadruped legs for at least half of the movement parts. Thrusters that lift the mech replace the hovering, and don't use up its time.
- **Sizes:** a reverse-joint leg is 12 studs wide, 50 high and 20 deep. A quadruped leg is 40 out, 43 high and 18 deep, and joins the mech halfway up its inner side, so the body hangs 21.5 studs over the ground. The size follows the approved shape and is Claude's choice. Until 2026-12-22 it was 26 out and the body hung at 33.

**What a spider leg looks like**

Justin showed this with three pictures on 2026-12-18, because the first Crawler models looked "just like a regular leg". One part is one leg, and a spider mech is a body with several of them all around it.

- **Mech Revolution's spider legs are the base.** Justin said so on 2026-12-22, and that replaces Arc Raiders from 2026-12-19. [What they look like](references/mech-look/README.md#spider-legs): a short thigh up to one knee, and one long curved blade that rises above the knee and drops far outside to a black ankle. The foot is one sharp tip. Since 2026-12-22 quadruped legs have one too, because Justin asked for it, so what tells them apart is the heavy straight shin of the quadruped leg.
- **There are two shapes, and both come in every grade.** Justin saw both on 2026-12-22 and wants them all in the game. The **spider leg** is the hooked one, closest to Mech Revolution. The **arched spider leg** is a thin, high arch: a long thigh that overhangs a high knee, and one scythe below it. Both have the same stats and styles, so players pick the one they like. They are parts of their own, so crates have 12 more parts in them.
- **Both bend at the knee and the ankle when they walk.** Justin said "make them bend" on 2026-12-19. The tip keeps pointing down while the shin above it swings.
- It sits on the **side** of the mech, goes out and up to a knee above the hip, and drops from there to one sharp tip on the ground, well away from the body. The body hangs low between the knees.
- It is heavy armor over pistons and round joints, never two straight tubes. Nobody should mistake it for a regular leg, even at 800 studs.
- **Claude's choices:** the block of both is 30 studs out, 40 high and 12 deep, and mounts on its inner side. The hip is halfway up and the tip 29 studs further out. The knee is 6.6 studs above the hip on the hooked leg, whose blade rises 12 studs above that, and 13.6 on the arched one. The names of the arched legs are Claude's too. Spider legs take quick, short steps, 60% as long as a regular leg of their height would, so legs 20 studs apart don't cross. The whole block takes hits, also the gap under the knee.

Two utility parts support movement:

- **Thrusters** push in the direction they face, for speed and harder rams. They fire by themselves while the pilot drives that way, [as in Robocraft](#movement-and-controls), and never run out. Thrusters that push up answer the jump key instead, as Robocraft's VTOL does. While they push, every player sees a flame out of the back of each one, and thrusters that push up burn the whole time they carry the mech, also while it holds its height: a white-hot core, an orange flame with a dark edge, streaks, embers, smoke and a glow on what is nearby. A wider thruster has a bigger flame, phones show only the core, the flame and the glow, and a cloak hides it from other players. Claude's choice, after Justin asked for animation on everything that moves on 2026-12-21. Thrusters that push up let a mech fly, which Justin decided on 2026-12-18.
- **Hover stabilizers** reduce the drift and tilt of a mech that floats or flies on rotors and wings. They also resist spinning, so a spinner build leaves them off.

Starting values for drift: a mech that floats on nothing but rotors and wings speeds up, stops and resists a push with 40% of the usual force, or 70% with a stabilizer. Tracks have 125%, so the same push moves them 20% less, and 179% with Anchor.

**Where a thruster sits matters**

A thruster pushes from the spot it is attached to, so an off-center one turns the mech. Forward thrusters on only the left side spin it clockwise, seen from above. The further out they sit, the stronger the turn.

- This lets players build spinners: rotors, thrusters at the end of long rods, and blades around the edge.
- Spin builds up over time, and heavier mechs take longer. A mech floating on rotors and wings spins freely, while legs, wheels and tracks grip the ground and resist it.
- The camera doesn't spin with the mech, and steering follows the camera. A spinning mech can still be driven toward a target.
- It spins only while one of its thrusters along the ground fires. So a spinner turns while it is driven, and stops when it stands (Claude's reading of the new rule below).
- The builder shows which way the thrusters will push and turn the mech, so nobody spins by accident.
- The game adds up the pushes of all thrusters on one side of the mech, front, back, left and right, and all of them into one turn on its body. It doesn't simulate each part. A thruster that pushes ahead and one that pushes back don't cancel out, because they never fire together.
- **Starting values:** one Junk-Grade thruster adds about 75 studs per second to the starter mech, and the thrusters of one side add at most 200 together. Spins stop at 8 radians per second, a little over one turn a second. Anything but a floating mech keeps 15% of a spin, and a hover stabilizer keeps 25%. A spin slower than the mech itself can turn doesn't show at all, because its movement parts steer against it. So a walker that loses the thruster on one side in a fight can still aim while it drives (Claude's choice, since thrusters fire without a key).
- **Jumps:** thrusters that push up throw the mech off the ground once each time the jump key is pressed. Lighter mechs jump higher, up to about 50 studs. Thrusters that push down do nothing.
- **Flying:** thrusters that push up let a mech fly. Justin chose on 2026-12-24 that a flyer holds its height, that one too heavy for what lifts it sinks, and that flying has a top. The rest is Claude's choice, to tune in playtests: there is no fuel, and the lift is what pushes the mech up, divided by its weight, up to 150 studs a second. Holding the jump key for a quarter of a second takes it off the ground, so a shorter tap is only a jump, and pressing it in the air catches a falling mech. Holding it rises, letting go holds the height, and the sink key takes it down at 150 studs a second until it lands. With a lift under 50 the mech is too heavy to fly: it shows no flames and makes no thruster sound, it can't take off, and in the air the jump key only makes it sink, more slowly the more lift it has and never as fast as a fall. Quadruped legs still hover for their 4 seconds first. It can fly up to 1,800 studs over the arena's floor, and its lift fades over the last 100. One Junk-Grade thruster lifts the starter mech at close to 75. In the air a mech steers at its normal speed but drifts like one on rotors, and it leans up to 6 degrees into where it flies. With jump held under a roof, also a sloped one, it flies on along the roof at close to its normal speed and rises again past the edge. Losing the thrusters in the air makes it fall. It never falls faster than 200 studs a second.

**Rotors and wings**

Justin decided on 2026-12-24 that rotors and wings come into the game, as in Robocraft, and that they take the place of hover pads. He approved the look of the samples the same day. **Hover pads left the game on 2026-12-24,** by that decision: every hover pad a player owned is a rotor of the same grade now, and comes off the mechs it was on, because a rotor only goes on top (Claude's reading, which Justin was told). How they work follows [the plan](https://claude.ai/artifact/MFJSJiaPQT7YvFzV8JKvVv) for how Robocraft does it; the rules and numbers below are Claude's choices, to tune in playtests. Speeds and lift count the 2.5 times faster mechs already.

| Junk-Grade | Power | Health | Weight | Speed | Carries | Size (wide, high, deep) | Mounts at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rotor | 160 | 580 | 20 | 220 | 150 | 60, 20, 60 | The middle of its bottom |
| Wing | 100 | 215 | 10 | 288 | 125 | 60, 10, 30 | The middle of its inner end |

- **Higher grades grow as other movement parts do,** and have the styles in [the part roster](#part-roster).
- **They lift as much as they carry.** A mech's lift is the thrust that pushes it up, plus 50 for each unit of weight that its rotors and wings carry, divided by its weight, up to 150. So a mech exactly as heavy as they carry just flies, and one half as heavy rises at 100 studs a second. The rest is as for thrusters that push up: hold jump to rise, it holds its height, sink takes it down, one too heavy sinks, and the dome's ceiling holds.
- **Floating:** a mech on nothing but rotors and wings floats 8 studs over the ground while it isn't flying, so it never drags. One too heavy for what they carry sits on the ground. The jump and sink keys don't change that gap. It has no jump, so the jump key takes it off at once, and after landing it floats at 8 studs again.
- **With legs, wheels or tracks** the mech stands on those and takes off by holding jump. On the ground it moves at the speed of its slowest ground part: rotors and wings neither slow nor speed it up there, what they carry doesn't help the others, and they don't change how it steers, jumps or crouches.
- **Air speed:** while it flies, a mech with rotors or wings moves at the speed of its slowest rotor or wing, with the same loss for too much weight. A mech that only flies on thrusters keeps its ground speed in the air.
- **They don't grip the ground,** so floating mechs drift and spin freely.
- **Wings fly where you look.** This counts for a mech whose wings lift at least half of what its rotors and wings lift together. While it flies and its pilot pushes forward, it also climbs or dives the way the camera looks: forward and up is up along the view. It never climbs faster than 150 studs a second or dives faster than 200, which is as fast as any mech falls, and it slows down rather than leaves the view. Sideways and backward it goes at half speed. With no direction held it brakes and hovers. Jump and sink still win when held, and diving into the ground just lands it.
- **Losing them in a fight:** fewer rotors and wings carry less, so the mech sinks when what is left can't carry it.
- **They lean where they fly** (the numbers are Claude's choice). A mech that flies on rotors or wings leans up to 6 degrees into where it goes and into its turns, like one on thrusters. One whose wings fly where you look also points its nose up as it climbs and down as it dives, along its way, by up to 25 degrees, and banks into its turns by up to 30. It takes a moment to get there. Standing still in the air it stays level and bobs gently if it has no legs, wheels or tracks. Only the models lean: never the camera or the shapes that take hits, and guns still aim where the pilot does.
- Blades that a model marks `Fan` spin about the part's up line, slowly on the ground and fast in the air. Those of a left wing turn the other way. Rotors [blow dust](#animation) off the ground, and rotors and wings share [two sounds](#what-the-game-sounds-like), one for the spot and one for speed.

**Robocraft's keys**

Justin chose on 2026-12-21 to use Robocraft's keys exactly ([Robocraft's Manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684), [Mech Legs](https://robocraft.fandom.com/wiki/Mech_Legs)):

| Key | Computer | Gamepad | Phone | What it does |
| --- | --- | --- | --- | --- |
| Jump | Space | A | Roblox's own Jump button | Legs jump, quadruped legs hover after the jump, thrusters that push up, rotors and wings lift the mech |
| Sink | Shift | Left stick click | A Sink button, on a mech in the air or on legs without skates | A mech in the air goes down, and legs crouch |

- **Every leg jumps,** as Robocraft's mech legs do: plain legs about 20 studs, spider legs 15, skating legs 12, on top of the reverse-joint legs' 35 and quadruped legs' 18. Mixed with wheels the jump gets lower, and tracks still stop it. One Spring lifts the whole mech's jump to about 24 studs, however heavy it is. Until 2027-01-01 it was 15, less than plain legs jump, so Springer legs gave up health for nothing. 24 stays below the 25 studs where flak counts a mech as in the air. The heights are Claude's choice.
- **Legs crouch,** as Robocraft's mech legs do: while a mech on nothing but legs holds the sink key, its body drops 35% of its height in 0.3 seconds and it walks at half speed, so less of it shows over cover. Its knees bend so the feet stay on the ground, every player sees it, and its legs stop colliding until it stands up. The numbers are Claude's choice, to tune in playtests.
- The phone's Sink button takes the Skate button's place. On the ground, a mech that has it never has skating legs. In the air nothing skates, so the Skate button makes way until the mech lands.
- Legs don't crouch in the air. A mech that sink has landed crouches while the key stays held, and stands up when it is let go.

**Mechs tip over**

Justin chose on 2026-12-21 that mechs can tip over and get back up on a timer, as Robocraft's robots do ([Robocraft's Manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684)).

- **Strong guns knock mechs over.** Justin decided on 2026-12-22 that the heaviest hits, or several landing together, can topple a mech, so aiming at tall builds pays off. Every hit pushes the mech away from whoever dealt it, and it rocks back upright in about two seconds. Hits from opposite sides cancel out. Rams and fists count too, and a blast pushes each mech once.
- **Heavy hits add up to a stagger** that runs out within a few seconds. When it is full, the mech falls. A usual walker never falls from a single shot. Two railgun shots within half a second topple it, and so do three cannon shots close together. A mech with more health takes more.
- **Every heavy gun shoves about equally well.** The shove has nothing to do with damage. A shot shoves harder the longer its gun reloads and the higher its grade, 5% for each grade like all other stats. No grade gets a one-shot knockdown of its own, because grades 10 to 12 come mostly from Robux crates.
- **Tall and narrow mechs go over more easily.** What counts is how far apart the feet stand, front to back or side to side, whichever is less, next to how high the middle of the weight is. A usual walker's feet are about 0.3 times as far apart as its weight is high, a car's about 2 times. Below about 0.25, one strong shot is enough.
- **Fast guns only rock a mech:** machine guns, seekers, drones and flak. They stop pushing once it leans 12 degrees, however many fire at it.
- **No knocking down again and again.** For 10 seconds after it got up, a mech catches itself instead of falling.

How many of its lives a walker falls in at least once, against one enemy of its own grade with 2 to 4 guns of one kind. This is a simulation of 1,500 lives for each grade with guessed aim, not a playtest, and it counts weapon energy. It ran before the guns got [a third stronger](#balance-from-robocraft) on 2026-12-25. Guns shove as hard as before and lives are shorter now, so expect somewhat less:

| Grade | Railgun | Missile | Mortar | Cannon | Launcher | Scattergun | Fist |
|---|---|---|---|---|---|---|---|
| 1 to 3 | 16% | 15% | 29% | 15% | 19% | 8% | 24% |
| 4 to 6 | 46% | 34% | 32% | 26% | 26% | 37% | 31% |
| 7 to 9 | 43% | 34% | 44% | 43% | 40% | 57% | 43% |
| 10 to 12 | 42% | 45% | 42% | 49% | 44% | 30% | 52% |

Against two enemies it is 43% to 72%. A narrow tank falls in up to 7% of its lives and a car in none, even against two enemies. Against machine guns nothing falls.

- The model is BattleTech, where [20 or more damage in one turn](https://lehi-innovation.github.io/boardgame-rules/rules/battletech/) can make a mech fall, and Armored Core 6, where [heavy weapons fill the stagger meter much faster than fast ones, and it drains after a few seconds without a hit](https://www.escapistmagazine.com/how-stagger-meter-work-armored-core-6/). All the numbers above are Claude's choice.
- **Fast wheels lean out of hard turns,** as Robocraft's wheels are "prone to tipping over" at their high speeds. A mech that drives like a car, on nothing but wheels, leans away from the middle of a turn as hard as the turn pulls it sideways: a steady one leans about 25 degrees in its hardest turn at full speed and stays up with its outer wheels on the ground, and the most top-heavy one rolls over. Legs, tracks, rotors and wings don't. The amount is Claude's choice.
- **Past 45 degrees it falls onto its side,** along the ground that is there, also on a hill. Lying there it can't drive, turn or jump, its thrusters stay out, and nothing holds it up. Its guns still fire. Its legs stop stepping and hold their pose.
- **After 3 seconds its pilot can get up** with the jump key: Space, the gamepad's A or Roblox's Jump button, or a tap on the GET UP button. It rights itself in a second. The prompt is the "Knocked over" frames of the [game screens design](https://claude.ai/artifact/9AJi55eEdAGYeDTzhqRJ6e).
- The pilot's own device moves its mech, so the server tells that device about each push. Bots tip on the server, and get up as soon as the 3 seconds are over.
- Steep ground doesn't tip a mech yet. The 3 second wait and the 1 second to get up are Claude's choice, to tune in playtests.
- **A mech never stays stuck on what is under its belly,** such as a girder between its legs. If its feet hang in the air for 0.3 seconds while its pilot walks, it pushes itself up at 20 studs a second until its feet are over the thing, and steps off. Its legs also don't press its body onto something it lies on, such as the edge of a low ledge, so it slides off. The push ends as soon as nothing is under its body, so walking off a ledge never lifts it. Standing still, it stays where it is. Mechs that float on rotors and wings and mechs without movement parts don't do this. The numbers are Claude's choice, to tune in playtests.

**Wheels and tracks steer like vehicles**

Justin asked on 2026-12-21 for movement to play like Robocraft's, as a true spiritual successor. Robocraft's default steering turns a robot toward where its pilot aims, but wheels steer like a car and tracks turn like a tank, while legs and hovers strafe ([Robocraft's Manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684), [Tank Tracks](https://robocraft.fandom.com/wiki/Tank_Tracks)). So:

- **A mech on nothing but wheels drives like a car.** It only goes the way its body points: forward pushes it ahead, back reverses, and it never slides sideways. It still turns toward the crosshair, faster the faster it goes. Standing still it turns at a quarter of its rate.
- **A mech on wheels and tracks, with at least one track, turns like a tank:** also only along its body, but at its full turn rate standing still and at half of it at full speed.
- **Everything else strafes,** as before: legs of every kind, rotors, wings, and any mix with one of them.
- In the air nothing grips, so this only applies on the ground. Thrusters still push the way they face.
- Bots follow the same rules. A bot on wheels drives at what it aims at. In a fight a bot on wheels or tracks keeps moving as a walking bot does: it points 40 degrees off its enemy and drives ahead and then backward, which takes it around (Claude's choice). When something blocks it, it backs off while it turns, drives along the obstacle until the way is clear, and tries the other side if that fails, for longer each time. Bots on legs or a rotor do the same without backing off. When both sides failed, as in a corner, every bot first backs out until there is room beside it, if it can (Claude's choice).
- The quarter, the half and how the mix is sorted are Claude's choices, to tune in playtests.

**No sprint, only thrusters**

Justin decided on 2026-12-25 that this works "however robocraft does it", after he wrote that our thrusters shouldn't run out if Robocraft's never did. So the boost of 2026-12-20, a sprint for every mech with a meter that ran out, left the game, with its key, its button on phones, its dial and its sound. **Only thrusters make a mech faster than its movement parts.**

What Claude found about Robocraft: only weapons and the Ghost module, its cloak, [used power](https://robocraft.gamepedia.com/Power) ([its manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684) names no other use either), and the data sheet of its last version has no energy or time limit for thrusters. A player explained them in August 2014: ["You just put the thruster on and it will automatically activate when you push the directional keys or space bar/shift key."](https://steamcommunity.com/app/301520/discussions/0/35220315963519999/) No developer wrote "they never run out" in what Claude read.

How ours work. Everything below is Claude's choice, to tune in playtests:

- **A thruster fires by itself while the pilot drives the way it pushes.** One on the back fires on the way ahead, one on the front on the way back, and those on the sides on the way to that side. With a stick pushed halfway it pushes half as hard. It stays out while less than a tenth of the way goes its way, so a small turn doesn't light the ones on the side.
- **It never runs out,** and there is no key and no meter for it. Standing still, or lying on its side, a mech has them all out. A crouching one gets half their push, as it walks at half speed.
- **The server** lets a mech go as fast as its movement parts and its strongest side carry it, for as long as it likes, and puts a faster one back.
- **Melee bots rush in with their thrusters,** as a player would. A walker slows down to its own speed within 60 studs of the closest part of its enemy and a car within 375 of its middle, or it would shoot past. On wheels or tracks it steers to where its enemy will be, about half a second ahead because its body follows its steering late, and comes in no faster than it can brake. It notices a turn of its enemy as late as a person would, 0.4 seconds with the lowest skill and 0.22 with the highest, and counts on that. Without it Buzzsaw won 36 of 40 duels in Studio, more than any player could. It cuts off the way of an enemy that can step sideways, and gets behind one that can't. While its enemy hardly moves, it slows down until it can turn in as little room as possible, or it would circle around it. While the enemy runs, at more than 30% of the bot's own speed, they don't slow down at any distance (Claude's choices). A mech with guns backs away as fast as it drives while it fires. In a test in Studio on 2026-12-24 Buzzsaw's blades therefore barely touched it. Claude found no rule in Robocraft that slowed a melee robot's enemy either. Its players [used thrusters, a blink or a cloak](https://robocraft.fandom.com/wiki/Tesla_Blade), and its melee robots had to be ["fast and agile"](https://robocraft.fandom.com/wiki/Robot_Archetypes). Without thrusters, a melee mech on legs can't catch an enemy on the same legs that backs off.
- **All other bots drive at the speed of their movement parts,** as before.

**How the game treats a build**

- Speed comes from the number of working movement parts against total weight. Turn rate comes from how far apart they sit.
- **Every mech is 2.5 times as fast as it was until 2026-12-24.** Justin chose an arena 2.5 times as wide that day, so that a drive through it takes as long as before. In studs a second, before weight: legs 205, quadruped legs 173, spider legs 248, reverse-joint legs 220, tracks 220, rotors 220, wings 288, wheels 275, roller-skating legs 113 on foot and 250 on wheels. Everything that belongs to driving grows with it: how hard a mech starts and brakes, how fast it rides up a slope, thrusters, and the limits the server checks. So it still starts, stops and leans in the same time. What stays as it was: jumps, falls, turning, the ranges of weapons and the speed of shots. One number in the code holds the factor, `Pace` (Claude's choice). Mechs in the hangar without a pilot drive as slowly as before.
- Players can mix types. The mech moves at the speed of its slowest type. Types can differ in height, so the builder says when a leg, wheel or track hangs more than 2 studs above the ground. The mech can still leave the dock. That note is Claude's choice.
- Climbing slows a mech down. Starting values for the speed left on a 45 degree slope: wheels 40%, legs, reverse-joint legs and roller-skating legs on foot 70%, tracks and quadruped legs 80%. Spider legs lose nothing. A mix climbs like its worst type, unless it has a part with Grip, such as a Climber spider leg.
- Losing a movement part in a fight lowers speed. Losing all of them leaves the mech stuck but still able to shoot.
- The server's speed check doesn't put a pilot back for what a mech can't help (Claude's choice). After its speed drops it may still go as fast as before while it brakes, and in the air for up to 4 seconds, or for as long as it falls (Claude's choice: a fall from the highest it can fly takes over 9). A mech that can't drive may still be shoved by one next to it, slide down a steep side, and creep at 4 studs a second, so a knock never pins it.
- **Every gun aims all the way around.** Justin chose this on 2026-12-22, over 90 degrees to each side and over keeping ball joints, after seeing what Robocraft did: lasers on top of a robot turned a full circle ([Laser Gun](https://robocraft.gamepedia.com/Laser_Gun)), and so did [plasma launchers](https://robocraft.fandom.com/wiki/Plasma_Launcher), while lasers mounted on the front only turned about 45 degrees to each side ([players on Steam](https://steamcommunity.com/app/301520/discussions/0/622954747292796597)). Ours don't make that difference. Past 45 degrees, a gun doesn't fire while any of its barrel would be inside another part of its own mech, so where a gun sits still matters. A mortar does fire then, because its shells leave upward (Claude's choice). Drones lose what set them apart, being the only gun that covers every side. Whether they need something else instead is open until a playtest.
- Parts of the player's own mech turn see-through on their own screen while they hide the crosshair. Cubes that share a block fade together, and faint lines along the block's edges stay, so the pilot can still judge how much room the mech needs. Danny's agent asked for the lines, and how thick and faint they are is Claude's choice.
- Controls are the same for every mech and every device: move, aim, fire, pick a weapon, and one [ability](#combat-and-damage) if the mech carries a part for it.

**How movement feels**

Justin said on 2026-12-18 that the game should feel like Robocraft, and to use it as the reference for tuning movement and animation instead of asking about each value. Robocraft's legs can strafe and jump and are more agile than its tracks, and since its physics update of February 2019 "heavy robots feel heavier, lighter robots are much more nimble" ([Freejam](https://robocraftgame.com/devblog/major-agility-update-14-02-2018), [Robocraft wiki](https://robocraft.fandom.com/wiki/Mech_Legs)). Neither page gives numbers for how its legs animate, so every value here and under "How legs walk" is Claude's choice, to tune in playtests. The animation and the looks are our own.

- **A mech answers at once.** The starter mech gets to full speed in about half a second and stops as fast. Before, it took 0.75.
- **Weight shows.** Each mech has a heft: its weight against what its legs, wheels and the like can carry. The starter mech has 1. More weight on the same legs raises it, up to 1.5, and legs to spare lower it, down to 0.85. A mech with a heft of 1.5 takes 2.25 times as long as the starter to get to the same speed, and one with 0.85 about three quarters as long. Losing a leg in a fight makes a mech feel heavier.
- **The body rides on the legs like a load on springs.** It tips back when the mech starts, nods forward when it stops and rocks when something shoves it. The starter mech's body tips about 4 degrees on a full start or stop, and no body ever leans more than 8. With more heft, the body sways further and bounces slower and deeper. Only the models move, as with every step: never the camera or the shapes that take hits.
- **Steps are quick.** See below.
- **The camera sits as in Robocraft.** Justin asked for its camera angle on 2026-12-22. In [Robocraft's own fight pictures](https://store.steampowered.com/app/301520/Robocraft/) the robot is in the lower half of the screen, its top 62% to 68% of the way down, and the crosshair in the middle is clear of it. So the camera turns around a point above the mech, not around its middle. The top of the mech stays just under the crosshair at every zoom, and rises or falls with what is left of the mech. The view starts two mech heights away, 140 studs at least, looking 12 degrees down. A mech bigger than 120 studs moves both ends of the zoom, 140 and 320 studs, farther out with its size, up to 292 and 880 for one of 330 (Claude's choice, since Justin picked 33 cubes on 2026-12-24). Under a roof it comes down to fit. In its dock, the pilot sees the mech through the dock's back frame, which would hide all of it. In a hangar bay, a mech that is too tall for that, from about 19 cubes up, loses the roof on its own pilot's screen instead, and the spine and number behind a dock go away there while they are in front of the camera (Claude's choice). A spectator gets the same view. The numbers are Claude's choice, measured from those pictures. [Before and after](screens/hud/camera.jpg) is a drawing with plain blocks.
- **Scrap right in front of the camera turns see-through.** Big walls push the camera closer, but loose scrap and parts that broke off a mech can't, and they could fill the screen in black. A piece within 60 studs of the camera that covers a fifth of the screen or more, and reaches its middle, fades until it is out of the way. So do smaller pieces that together cover two fifths of the mech. Only that player sees it fade. This is Claude's fix for a blocked view in a playtest on 2026-12-24, and the numbers are Claude's choice.
- **A mech faces where its pilot aims.** Justin decided this on 2026-12-18: like Robocraft's legs, the body turns toward the crosshair while the mech walks forward, sideways or backward, so a gun fixed to the body follows the crosshair. The mech's turn rate still limits how fast the body comes around, so a wide or heavy build is easier to get behind. These details are Claude's choice: a mech without a pilot turns the way it walks, and a free cursor on a button or menu doesn't turn the mech. After plugging in, the mech keeps facing the way out until the pilot moves the mouse or clicks.
- **On a PC the mouse turns the view, and the crosshair stays in the middle.** Justin asked for Robocraft's aim on 2026-12-22. In [Robocraft's own fight picture](https://store.steampowered.com/app/301520/Robocraft/) the crosshair is in the exact middle and no cursor shows. Its [manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684) says the robot faces wherever you aim, the weapons aim at what is under the crosshair, and holding Ctrl frees the cursor. This works from plugging in until the pilot gets out, in the hangar too. The cursor comes back by itself for every window, the shop, the builder, the emote wheel, the chat and Roblox's own menu. Phones and gamepads already aimed with the middle. Claude's choices: **Left Alt** frees the cursor while it is held, because Ctrl was the key of our sprint until 2026-12-25. The match plate says so in the hangar, as text only. The mouse turns the view half a degree for each pixel sideways and 0.4 up or down, times the player's own sensitivity in Roblox's settings.
- **A shot goes to the block under the crosshair.** On the shooter's screen a mech is a moment behind and its body bounces, so the game also sends which block the player aims at and where on it. The server aims at that same place on its own copy of the mech, and still checks everything in between.

**How legs walk**

Legs take quick, springy steps with the weight of a giant machine behind them. This is looks only: it never changes speed, hits or balance.

- **A foot stays where it lands.** It stands still on the ground while it carries the mech, whichever way the mech walks, strafes or turns. A mech that turns on the spot stomps around in place.
- **Feet stand on the ground under them.** On a slope or a heap, each foot goes up to its own ground by up to 40% of the leg's length or down to it by up to 70%, or 110% for legs that go out to the side, and tilts to lie flat on it, by up to 35 degrees. The body settles by up to 50% of a leg so the lower foot gets there, and at least one foot always stands on the ground while a mech walks. Only the models do this: the blocks that get hit ride level, as before. The numbers are Claude's choice. Justin decided on 2026-12-22 that this goes into the game.
- **Each step has weight.** The heel lands first and the foot slaps flat. It rolls onto its toes, lifts off slowly with the knee coming up and forward, swings ahead and comes down fast. While it walks, one foot is always on the ground. On a mech with more legs, legs next to each other take turns, except when four-legged or spider legs sit close together (see below).
- **Legs never walk through each other.** When two feet would meet, such as on a two-legged mech that walks sideways, the steps get shorter and quicker, and land softer. They never get shorter than 40% of a full step. Four-legged and spider legs also fan out while the mech walks ahead: the front ones reach further forward and the back ones further back, by 30% of how far they sit from the middle. These details are Claude's choice.
- **No piece of a leg ever flips over.** Justin saw the lower half of the spider legs turn around twice on 2026-12-22. The thigh and the shin only swing on the hinge of the knee and never spin around their own length. A foot that ends up right under its hip, such as when the mech stops after walking sideways, takes a step out, and the ankle of a lifted or standing foot never gets right up to the hip. The test allows at most an eighth of a turn of spin in a frame, and a sixth of a turn in all (Claude's choice).
- **Four-legged and spider legs move like Mech Revolution's, only slower and with less reach.** Justin asked for this on 2026-12-22: not a looser version of our old walk, but the way [its spider legs](https://www.youtube.com/watch?v=Qe78dSdBS-s&t=99s) swing and move, without their quickness. The motion was traced frame by frame. Justin then found that the legs shoot out too far, and from a video with 60%, 75% and 100% of the traced reach they chose 85%. So a foot gets at most 1.63 as far out from its hip as the hip is high, and the knee always keeps a bend. The other numbers are Claude's choice. Lengths here are shares of how high the hip is.
    - Each leg takes the longest stroke its reach allows and is on the ground for 57% of the time. Legs next to each other take shorter strokes, so they never meet.
    - **Legs never step so quickly that they flicker.** Justin saw that on Danny's spider mech on 2026-12-24, while it turned in place and while it walked. Legs that sit close together had no room to swing past each other, so they took tiny steps, 9 to 20 a second. Now no leg takes more than 1.5 steps a second. Mech Revolution's take 1.75, and Justin wants ours slower. The number and how the legs get there are Claude's choice:
        - When two legs on one side have less than 1.1 of room between them, all legs on that side step together, and the other side half a cycle later. A step runs along the side as a ripple, from the front leg to the back one: 6% of a cycle for each length that a leg sits further back. So the legs keep their long strokes, and one side always stands.
        - On the spot, the feet point away from a place just past the middle of the mech, so each step around it is long.
        - Only when a mech is quicker than its legs can step, such as at full speed in a sharp turn, do its feet slide a little. They don't on a mech that just walks, in any direction, or just turns.
        - When the pilot suddenly turns the other way, the feet on the ground stay where they are until their next step, and a lifted one swings to its new place.
    - **A leg never jumps to another pose.** The thigh and the shin turn at most 900 degrees a second, which is 15 in a frame at 60 frames a second, in every direction a mech walks. In Mech Revolution a thigh turns about 15.5 at most, as traced from video. When a mech walks to the side, its legs fold and stretch the most, so they do that evenly over the whole step, and the feet go up to 21% less high. The limit and these numbers are Claude's choice.
    - A back leg pushes until it reaches far back, lifts, swings wide, folds in and plants close to the body. A front leg pulls in until it is folded, lifts tucked, then kicks out and lands far ahead. A foot goes 0.97 high on the way ahead.
    - The two feet that step together don't land together: the back one lands 18% of a cycle later, or 7% on a mech with more than four legs. Legs that sit close together ripple as above.
    - The body stays level apart from the dip of each step.
    - A spider mech at 50 studs a second takes about 0.88 seconds for a full cycle, ahead and to the side. In Mech Revolution it is 0.57.
    - Faster than that it runs, like legs do (see below). At its top speed a foot may slide along with up to an eighth of the way.
    - When the mech stops or lands, its feet stay where they are and then step back into place, half of them at a time, 0.24 seconds each. If it speeds up past 30 studs a second in the middle of that, or starts to walk, each foot stays where it stands until its next step (Claude's choice). In the air the legs spread by 12% of their length instead of tucking up. Two-legged mechs walk as before.
- **A fast mech runs.** Walking at 150 studs a second would take five quick steps a second, and Justin doesn't want legs that flicker. So from 1.25 full cycles a second on, or 1.5 for legs that go out to the side, feet spend less of each step on the ground, down to a quarter instead of 60%, and the mech leaves the ground for a moment between two steps, as animals and people do when they run. Each step then covers more ground. The starter mech at its full 150 studs a second takes a full cycle of 120 studs and stomps every 0.4 seconds, with its feet as high and its body as deep as in the walk (Claude's choice).
- **The body takes every step.** When a foot lands, the body drops, leans toward that foot and swings back up, so a mech never glides along with its legs moving below it. Justin asked for this on 2026-12-18. All of the body moves as one piece, plain cubes and rotors too: only legs, wheels and tracks stay on the ground. A mech on one leg bounces the same way. Only the models move: the camera and the shapes that take hits stay where they are, so this is not camera shake. A body that hangs low leans as far, but never dips below the soles of its mech, so it can't hit the ground and slow the mech down (Claude's choice).
- **Every landing shows and sounds.** A foot that lands throws up dust and thuds. It never shakes the camera: Justin ruled that out on 2026-12-18, because a room full of mechs would shake without end.
- **Jumps and falls:** plain legs tuck up in the air, and all feet slam down on landing. The faster the fall, the harder the stomp, up to 2.5 times a walking step.
- **Slow mechs shuffle.** Below a quarter of the starter mech's speed, steps get shorter and softer instead of slower.
- **A cloaked mech** leaves no dust and makes no thud for other players.
- **Starting values** for a leg 50 studs tall: a foot lands 18 studs ahead of the hip and lifts 9 studs, a full cycle covers 60 studs, and a foot is on the ground for 60% of it. A mech that walks at 60 studs a second stomps every 0.5 seconds, and a faster one more often. On each step its body drops 3.5 studs and leans 2 degrees, and settles in about half a second. These got quicker on 2026-12-18 to match the feel Justin asked for: before, a foot landed 22 studs ahead and stomped about every 0.6 seconds. A landing after a fall drops it further, up to 2.5 times.
- **The model:** the game cuts each leg's model into a thigh, a shin and a foot at 50% and 14% of its height. A model can move the cuts with the number attributes `Knee` and `Ankle`, as shares of its height above the sole. One piece of the thigh can have the attribute `BodySocket`: it hangs on the mech's body, so it hides the gap above the thigh when the body bounces. A model that is all one piece can't bend, so it steps as a whole.
- **The model of a leg that stands bent**, such as a spider, quadruped or reverse-joint leg, is made standing like that. The game cuts it into a thigh, a shin and a foot. Everything below the ankle is the foot. Every other piece belongs to the line it is closest to: hip to knee, or knee to ankle. The joints are the same for every style and are in `LegSkin.SHAPES`, so `Knee` and `Ankle` don't work on these.

**How wheels, tracks and rotors ride**

Justin asked for animation on everything that moves on 2026-12-21, after Robocraft. A mech without legs used to sit rigid on its wheels or tracks. Now its body rides on them the same way it rides on legs. These are looks only, and the numbers are Claude's choice, to tune in playtests.

- **The body sways on springs,** as with legs: it tips back on a start, nods forward on a stop, leans out of a turn and rocks when it is shoved or hit. It tips about the ground under the mech.
- **A landing drops the body,** half as far as a walking step would on legs half the mech's height, and further after a faster fall.
- **A mech on nothing but rotors and wings floats on an air cushion.** It bobs 0.8 studs up and down every 2.6 seconds and rolls 0.8 degrees from side to side, more slowly, so it never stands perfectly still. It banks into its turns like a hovercraft, up to 6 degrees. With legs, wheels or tracks in the mix it doesn't bob.
- **Tracks roll.** The road wheels and sprockets of a track turn as far as the ground under that track goes, so a tank that turns on the spot rolls one track forward and the other back. Its belt runs around the wheels at the same speed: Justin asked on 2026-12-22 that the tracks move, and Claude reads that as the belt too. Only the pieces of a model marked with the attribute `Roller` turn, each about its own middle and the track's left to right line, and a model needs them as separate pieces. The belt is a few rows of links marked `Belt`, which `models/parts/spinners.luau` puts on. A model without marked pieces stays still.
- **A mech on nothing but wheels and tracks lies along the ground,** up to 35 degrees steep, so on a hill its wheels stay under it. Its solid blocks and its guns turn with it. Mechs on legs stay level. This is Claude's choice, after a playtest where a level car hung over a hill with its wheels 27 studs up.
- **Wheels and tracks stand on the ground, each on its own.** The solid blocks of a mech ride 1 stud over the highest ground under it, so they never scrape and slow it down. The model of each wheel or track goes down from there to the ground below it, by up to 80% of its height, like on a suspension. One whose ground is further down hangs that far while the others stand. A track also tips up to 15 degrees further than the mech to lie along a slope. The body settles as far as the wheel that went down the least. In the air they go back up to the body. Dark shock struts, like those of a landing gear, hold it on the side toward the middle of the mech: one for a wheel and two for a track. They start at the underside of the body and go along when it settles or sways. A track's struts stand upright and at least 2 studs in from the front and the back of the body over it, so they never stick out of a body shorter than the track, also on rough ground. Each has three stages that slide out of one another as the wheel goes down, so none looks loose. The struts are Claude's choice.
- **Rotors and wings move with the body,** as one piece with the blocks they hang on, whether the mech has only them or legs, wheels and tracks too. Justin named parts that move apart from the rest of the mech on 2026-12-24. They never dip into the ground. A mech on nothing but them bobs and banks, and in flight it [leans where it flies](#movement-and-controls).
- **Rotors blow dust away.** Justin asked on 2026-12-22 for "vfx showing the dust being blown away", like the dust that legs kick up. Puffs start on the ground just outside each rotor, where the air under a [helicopter](https://ntrs.nasa.gov/citations/20190001362) is fastest too, and shoot out along the ground in every direction. They have the color of the ground under them, mixed with the dust of a step and a quarter paler, so they show against it, and over water they are spray. Justin saw three strengths and asked for lighter dust than the middle one, so the puffs stay thin and never hide what is behind them. The rest is Claude's choice: the dust is full up to 8 studs over the ground and gets less until it stops at 40 studs. A mech that floats on the spot blows half as much as one that moves. Each mech makes at most 55 puffs a second, or 24 on phones and from 400 studs away, and none from 800 studs. A cloaked mech leaves none for other players.
- Only the models move, never the camera or the blocks that take hits.

Roblox has the pieces for turrets: a [HingeConstraint](https://create.roblox.com/docs/physics/mechanical-constraints) can run as a motor or servo. Legs use a small solver of their own instead of [IKControl](https://create.roblox.com/docs/animation/inverse-kinematics), which is built for character rigs.

## Combat and damage

Damage is per part: each part has its own HP, and a destroyed part breaks off along with everything that is no longer joined to the mech through other parts. Destroy the frame a leg is attached to and the leg drops too, unless another cube still holds it.

- **Damage is never permanent.** It only affects the copy of the mech in the current fight. Saved builds and owned parts never lose HP, break or disappear, and nothing has to be repaired between fights. Every match and practice fight starts from the saved build at full health.
- Weapons damage the part they hit.
- **A mech explodes when 25% or less of its Power is left.** That is the Power of the parts still attached, compared with the full build at the start of the match. Its pilot dies in the rig.
- **No part is a weak point** that ends the fight on its own.
- **When a mech is cut in two,** the piece with the most Power stays in the fight and the rest falls off as lost parts.
- **Blades cut for as long as they touch an enemy, at any speed,** as Robocraft's Tesla blades did. Justin asked on 2026-12-24 how Robocraft made melee work, and this is the biggest difference: until then a blade hurt only when it hit fast, and held against an enemy it did nothing. The details are Claude's choices, except where they say otherwise.
  - **The numbers:** a Junk-Grade blade cuts for 22 damage. One blade in contact cuts 4.5 times a second, four together 14.2 times, six 14.9 and twelve or more 29.9. How often they cut is from Robocraft's last patch, of November 15, 2023, in the [community's data sheet](https://docs.google.com/spreadsheets/d/19NcNYMFHartyMoAjplOCPB2cu-iztbHFpX4i19eHyhQ). Only the blades that touch an enemy count, and they share those cuts evenly, so one that hangs in the air takes nothing from the others. Until a Studio test on 2026-12-24 all blades of a mech counted: of the eight on Buzzsaw one or two touched at a time, and it cut only 2 to 4 times a second. The damage is Claude's choice, not theirs. Robocraft's second Tesla blade dealt 14,999, which would be 42 here, at 355 of theirs for 1 of ours like [every weapon](#balance-from-robocraft). With 42, two melee mechs won 81 of 96 duels in a test in Studio on 2026-12-25 against mechs with guns that cost as much Power, and Buzzsaw alone 44 of 48, even from 1,500 studs away in the open. With 24, on a wider floor, it won 20 of 32 with the best pilot, most of them from a cloak or from close by. Both tests were before mechs drove [2.5 times as fast](#movement-and-controls). With bots that steer well enough for those speeds, 30 was too much and 22 is [about even](#ready-made-builds). Twelve blades in contact still deal more than twice as much as four machine guns.
  - **A blade cuts whatever is within 7.5 studs of it,** which is less than one cube. The gap is for real players, whose mechs are never quite where the server sees them, and it grew with the speeds: 3 studs at the old ones, times 2.5. A car at full speed goes almost 5 studs in one frame. With 3 studs and the new speeds Buzzsaw won 2 of 40 duels in Studio (Claude's choice).
  - **Each cut takes 0.92 of the 100 [weapon energy](#weapons),** and the pool refills meanwhile. That is two thirds of Robocraft's share of 1.38, because fights here run at about two thirds of [Robocraft's pace](#balance-from-robocraft) and so take half as long again. With Robocraft's share, a mech that came out of a cloak had hardly any left to cut with, so sneaking up was worse than driving straight in. Up to two blades never run dry. Four that all touch do after about 33 seconds, and ten after 8. Then they cut as often as the refill allows, 11 times a second. Guns on the same mech run out sooner. A cut that hurts nobody costs nothing.
  - **It goes deeper than one part,** like a punch: what is left when a part breaks goes on into at most four more.
  - **An EMP switches blades off** for as long as it does guns. A cut never topples a mech.
  - **Cutting does the work, not the charge.** A blade that hits at speed also does damage by the collision formula below, but no more than any other part: ram plates are for ramming. The speed that counts is the speed of the blade where it hits, so one far out on a spinning mech hits harder. The blade takes only 10% of that damage itself, and nothing from cutting. Until 2026-12-24 its impact rating was 5, from when blades couldn't cut. Eight blades at full speed then took about 900 off a bot in the first half second, a third of a starter mech, and it was gone before any cutting began.
  - **Each hit takes HP off a part,** and the part only breaks off when its HP runs out.
- Collisions damage both parts: the struck part takes the full hit and the striking part takes a share of it.
- **Arms punch.** Justin approved this on 2026-12-22: punching arms, so someone can build a gorilla mech, in place of the small fists. Each fist is now a whole arm with a shoulder, an elbow and a huge hand. The names, prices, odds and stats of the fists stay, and the game calls the part a Fist everywhere. The details below are Claude's choices, except where they say otherwise.
  - **The numbers:** the fire button throws punches when an enemy is within 70 studs of the arm's shoulder and within its aim, so it never swings at thin air. The crosshair doesn't have to be on the enemy, because up close it passes over most mechs. The fist goes for the part under the crosshair, or else for the enemy part closest to it. A pilot who looks to the side or back throws no punch at a mech in front. A squadmate only gets a punch with the crosshair on them, and a cloaked mech isn't given away. The crosshair shows its red cross until a punch would start. A Junk-Grade punch deals 150 damage, once a second, nearly as much as five bullets of a machine gun. Four arms deal 1.9 times as much as four machine guns, because they have to get so close. That is still far less than in Robocraft, where a full set of blades dealt nearly five times as much as a full set of lasers (Claude's arithmetic from [its last numbers](#balance-from-robocraft)). The number comes from simulated duels on 2026-12-25 between a mech with four arms and mechs with guns that cost as much Power: with 107 it won about a third of them on open ground, and with 128 not quite half, most of them from a cloak. In Studio with 128 it won 14 of 32 with the best pilot: all 8 that began cloaked, and one of 16 from 700 studs or more. Those were at the speeds before 2026-12-25. At 2.5 times the speed a mech gets out of an arm's reach that much sooner, so a punch deals 150 since then. An arm has 590 health since that day, as much as a Junk leg, which is as big and costs as much. With the 244 of a gun, the two arms in front were gone for two thirds of a fight. Whoever is small and gets caught by all four arms doesn't last: of 13 small mechs with a third to half of its Power, 6 in 10 blew up within 5 seconds of the first punch. An arm only aims 45 degrees to each side, because the full circle is for guns.
  - **A punch goes deeper than one part.** When it breaks the part it hits, the damage it has left goes on into the parts that were joined to it, the closest first, and into at most four more. A Junk-Grade punch breaks four medium cubes and dents a fifth, where it used to break one and lose the rest. It never jumps a gap, a shield soaks up its share first, and the hit that makes a mech explode stops there. Justin asked on 2026-12-24 how Robocraft made melee work, and there a hit also hurts the parts joined to the one it lands on ([Wikipedia](https://en.wikipedia.org/wiki/Robocraft)). The limit of four is Claude's choice, to tune in playtests. The damage of [guns](#balance-from-robocraft) carries on too, without a limit.
  - **You can see it coming:** the arm pulls back first, and the punch lands 0.3 seconds later on the enemy that is in reach by then. It can miss a mech that got away. An arm that is shot off or switched off by an EMP meanwhile hits nothing.
  - **Arms take turns,** spread evenly over one second, and more than four add no damage. Unlike guns, each of the four adds as much as the first.
  - **Where they go:** only on the left or right side of a mech, like shoulders. An arm always hangs down and faces forward, however it is turned. It is 24 studs wide, 76 high and 30 deep, so small mechs have no room for one. The arm on the left is the mirror image of the one on the right. The mech walks on its legs, not on its knuckles.
  - **Saved mechs** still load. An old fist that fits as an arm where it is stays there. One that doesn't, such as one on the front or one that would reach below the legs, moves to the free side of a block nearest to where it was, without lifting the legs off the ground. Only if there is no such side does it go back to its owner. The rest of the mech stays as it was.
- The same two parts can only trade collision damage once every 0.5 seconds, so grinding against someone is not a damage beam. Only blades cut while they touch.
- The server decides every hit, so a cheating player cannot fake damage.
- A player's device says how fast its mech moves, so in a ram the server counts it as moving and spinning no faster than the server saw it move over the last half second, with a little room for lag. A mech that stands still can't claim speed (Claude's choice).

**How guns and hits look**

Justin asked on 2026-12-21 for animation on the parts that sat still, and for hit and death reactions. Robocraft is the reference for the feel. These are looks only: aim, damage and movement don't change, and the camera never shakes for them. The numbers are Claude's choice, to tune in playtests.

- **Shotguns, railguns and splash launchers stand upright on every side of a mech,** as in Robocraft (Claude's choice). Every gun is mounted by its left side, so before this they hung upside down on the left of a mech and lay on their side on the roof. Only the model turns around its barrel: the block that gets hit, the aim and the snap stay as they are. Most of these models are slimmer than their block. So on a roof, or hanging under a block, the model also moves toward the block it is on until it touches it, by up to 2.7 studs so far (Claude's choice). The game measures that on each model. Shots start at the barrel that players see, and the server counts them from the middle of the block as before.
- **Cannons, machine guns, flak guns, missile launchers, seekers and repair beams have a mirrored model for the left of a mech** (Claude's choice). They are held on one side only, so there they hung upside down too. The mirror image stands upright, is still held by its foot and still shows its best side, and numbers on it read the right way. All of tiers 1 to 6 have one, and ten from tier 7 up: the cannon and the machine gun of Warlord, the missile launchers of Extinction and God, the seekers of Warlord, Colossus, Meltdown and Extinction, and the repair beams of Colossus and Calamity. The others look the same upside down. On the roof all of them stay on their foot. A gun on the left or right side that points straight up or down also gets the half turn on the left, so with the mirror on the two are mirror images however they are turned (Claude's choice).
- **Wings have a mirrored model for the left of a mech too,** in all 12 grades, so both stand upright with their leading edges ahead and their thick ends at the body, and their effects mirror each other (Claude's choice). Without that model, the left wing shows the right one, upright with its leading edge ahead, so its thick end points out.
- **A gun turns with the aim and never flips over** (Claude's choice). On the roof, a cannon and the others that stay on their foot turn around that foot, all the way to behind the mech. A gun that points straight up or down until it aims turns around the mech's own up. Only the model turns this way. Without this, a gun on the roof lay down in one frame when the aim passed the side of the mech, and stood on its head behind it.
- **A gun kicks back when it fires.** Its model slides back along its barrel and its muzzle tips up, then it springs back into place as it turns. A heavy shot such as a Junk-Grade Rebar Rifle's (360 damage) slides it back 15% of its length and tips it up about 5 degrees. Lighter shots kick less, but always at least 3% of the length, and no gun kicks further than 15%. All pellets of a scattergun count as one shot. Fists punch instead, and repair beams don't kick.
- **A heavy shot rocks its own mech back,** 1.5 degrees for a 360-damage shot.
- **A mech that a shot hits rocks away from it,** 2.5 degrees for a 360-damage hit. Lighter hits rock it less, a mech with more heft rocks less, and nothing rocks further than 4 degrees. Repair beams don't rock anyone.
- **An exploding mech blows apart into its parts,** like a robot in Robocraft. Every part it still has, and every part the final hit broke off, flies away from its middle and up, at up to 45 studs a second outward and 55 up, tumbling, and lies on the ground for 6 seconds like a part that broke off. The blast and the pilot's death in the rig stay as they are.

**Balance: soft counters**

Justin decided on 2026-12-19 to balance the way Robocraft did: "lets do what robocraft did I like that idea". There is no table that says which weapon beats which, and no damage bonus against a type of mech.

- **Every weapon is good at one range or one job.** Out of its range, or against the wrong target, it still works, only worse. A fast mech can close the distance on a long-range one, and a long-range one can pick it apart on the way in.
- **Speed and flying are part of the balance.** Getting in range, staying out of it and leaving the ground are as much an answer as a weapon is.
- **A few weapons have a job.** Flying needs something built to punish it, or it becomes the best build.
- **What the game had before:** machine guns for sustained fire up close and at mid range, cannons for hard hits further out, blades and fists for contact, and thrusters to fly. That these fill the roles of Robocraft's SMGs, plasma and Tesla blades is Claude's reading.

**The weapon roster**

Justin chose the full Robocraft-style roster on 2026-12-19, over a smaller set of four. The jobs come from Robocraft. The numbers come from [Robocraft too](#balance-from-robocraft), since 2026-12-24. The names, the looks and the four styles of each type are Claude's choices, to tune in playtests. Each new type has 12 parts in four styles like every other type.

| Weapon | Job | How it fires | State |
| --- | --- | --- | --- |
| Machine gun | Sustained fire at any range | Straight, instant | Built |
| Cannon | Hard hits at mid to long range | Straight, instant | Built |
| Blade and fist | Contact | Cuts and punches, see above | Built |
| Railgun | Sniper. The hardest shot that flies straight, and it goes through what it breaks | Straight, instant | Built |
| Scattergun | Burst up close. Useless at range | 8 pellets in a 3 degree cone | Built |
| Splash launcher | A stream of shells that needs no exact aim, and drains its energy in seconds | Straight, bursts on impact | Built |
| Mortar | Reaches behind cover. Slow to land, so moving targets get out of the way | Drops from above on the aimed spot after a delay | Built |
| Flak | The answer to flyers. Bursts near a mech that is off the ground, weak against one on it | Straight, bursts near airborne mechs | Built |
| Lock-on missiles | Hits fast and flying mechs that are hard to track, after a lock that the target can break | Needs a lock, then flies after the mech | Built |
| Seeker | Low damage that needs little aim, for chasing light mechs | Turns onto the mech without a lock | Built |
| Drone | Floats beside the mech and aims all the way around, so it has no blind spot. Weak and easy to shoot off | Straight, instant | Built, not playtested |
| Repair beam | Support in Duo and Trio. Does nothing in Solo | Straight, instant. Heals a squadmate instead of harming | Built |

#### Balance from Robocraft

Justin asked on 2026-12-24: "lets use robocrafts numbers and balancing since they already went through the trials and errors, we could just pick up where they left off". He saw [today's numbers next to Robocraft's](https://claude.ai/artifact/T67LU3E38y8Rz26BFXF4i4) and, because Robocraft's deathmatch brought players back and ours is one life against everyone, he chose **half of Robocraft's pace** over Robocraft's own, which he called "pretty quick".

**The guns hit a third harder than that since 2026-12-25.** Justin asked for the pace to come from research: "living for too short will be unsatisfactory but a long time to kill for a mech would also have the a ame effect", with World of Warcraft's quick bursts as what he enjoys and Star Wars: The Old Republic, where "I feel like I dont do any damage", as what he doesn't. No study names the right number of seconds, so the third is Claude's choice, between two limits that others ran into:

- **Too fast:** DICE slowed Battlefield V down in December 2018 because "the wider player base is dying too fast leading to faster churn" ([DICE](https://forums.ea.com/discussions/battlefield-v-en/battlefield-v-ttk-change-list---12-12-2018/6595814)), and took it back within a week, after its core players pushed back ([GameSpot](https://www.gamespot.com/articles/battlefield-5-backtracks-on-controversial-time-to-/1100-6463966/)). In a duel test with 74 players, the easiest setting was the most enjoyed ([Klimmt and others, 2009](https://dl.ifip.org/db/conf/iwec/icec2009/KlimmtBHVR09.pdf)).
- **Too slow:** Titanfall's big mechs took so long to kill that finishing one was "a boring and tiresome labor" ([Inven on Respawn's talk](https://www.invenglobal.com/articles/1230/redesigning-titan-combat-strategical-decisions-that-made-titanfall-great-again)), and Apex Legends made its guns stronger again after kills had become slower over many seasons ([Respawn](https://www.ea.com/games/apex-legends/apex-legends/news/28-0-designers-notes)).
- **What a pilot sees:** one bullet of a Junk machine gun now breaks one medium cube of its own grade off, so every hit shows on a body of cubes.
- **What it does,** calculated with every second shot hitting, from half the pace to now: two starter mechs with a cannon each take 18 seconds, now 14. Four machine guns take 109 seconds for a full mech, now 83. In a simulated match of 16 equal mechs with 3,550 health each, 15% are out in the first minute, where it was 7%. At Robocraft's own pace it would be 25%.
- **Small mechs fall faster than that.** One match with 16 bots of 550 to 800 Power ran in Studio on 2026-12-25, with the full repair for a kill. 5 were out in the first minute, half of them after about 87 seconds, and one was left after 4 minutes. With the numbers from before this section it was 1, about 194 seconds and 6. Calculated from that match, half the pace would put about 3 out in the first minute.
- **Small mechs get no bonus of their own.** Robocraft gave small robots more damage from August 2017 and took all such boosts out again in December 2018, partly because new players didn't understand them ([its news on Steam](https://store.steampowered.com/news/app/301520)).

The numbers are from Robocraft's last balance patch, Community Balance Patch 11.0 of 15 November 2023, as collected in the [Robocraft Master Data Sheet](https://docs.google.com/spreadsheets/d/19NcNYMFHartyMoAjplOCPB2cu-iztbHFpX4i19eHyhQ) and matching the pictures in its [patch notes on Steam](https://store.steampowered.com/news/app/301520). How they become ours is Claude's choice:

- **Damage:** 355 of theirs is 1 of ours, so four Junk machine guns deal 320 a second. Every weapon stands to the others as it did in Robocraft. Theirs came in several strengths, so weapons that only existed as a stronger one are brought down to the level of the others first.
- **Health:** a part has as much as a Robocraft part of the same cost, where 5 Power is one point of their build limit and a medium cube's 32 health is their 2,100.
- **Distance:** 10 studs for each of their units, and never more than 3,000 studs.

| Weapon, Junk grade | Damage | Seconds between shots | Fire of one gun | Guns for full fire | Energy a shot | Reach in studs | Health |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Machine gun | 32 | 0.294 | 34% | 4 | 1.47 | 2,260 | 274 |
| Cannon | 224 | 1.5 | 50% | 4 | 17.8 | 2,260 | 305 |
| Railgun | 360 | 2.2 | 70% | 2 | 36.2 | 2,260 | 335 |
| Scattergun | 51 for each of 8 pellets | 0.87 | 58% | 4 | 14.3 | 750 | 274 |
| Launcher | 78 | 0.36 | 35% | 4 | 4.35 | 3,000 | 305 |
| Mortar | 422 | 1.15 | 77% | 2 | 23.9 | 2,850 | 335 |
| Flak | 24 | 0.222 | 58% | 4 | 2.77 | 3,000 | 274 |
| Missile | 93 | 0.556 | 50% | 4 | 8.67 | 3,000 | 305 |
| Seeker | 15 | 0.25 | 30% | 4 | 1.2 | 1,500 | 244 |
| Drone | 21 | 0.294 | 34% | 4 | 1.47 | 1,880 | 183 |
| Repair beam | 13 health back | 0.147 | 34% | 4 | 0.89 | 1,000 | 244 |
| Fist | 150 | 1 | 25% | 4 | 4.9 | 70 | 590 |

"Seconds between shots" is for a mech with one gun of that kind.

- **The first gun counts most.** With one machine gun a mech has 34% of the fire of four, with two 56%, with three 78%. "Fire of one gun" says how much the first one is worth, and each further one adds the same again. Past "guns for full fire" more add nothing. They still soak hits and take over when others are shot off. The build screen's firepower counts the same way.
- **Damage carries on.** When a hit breaks a part, what is left goes on into the parts joined to it, the closest first, until it is used up. It never jumps a gap, a shield soaks up its share first, and the hit that makes a mech explode stops there. Until 2026-12-24 it was lost, so a cannon wasted most of its damage on cubes.
- **A burst counts once for each mech.** The part nearest to where it lands takes the damage, a quarter of it at the edge of the burst, and the rest carries on. Until 2026-12-24 a burst hurt every part it reached, so mortars and launchers destroyed the biggest mechs in seconds.
- **No Robocraft number:** it had no cannon, so ours stands on its smaller railgun. Fists and drones are Claude's choice too, and a drone stays at two thirds of a machine gun. A blade's damage is less than Robocraft's, [see above](#combat-and-damage).
- **What Justin decided before stays:** no build limit, a mech that explodes when 75% of its Power is gone, shields that refill, the grades, and the limit for paid parts. Missiles, flak and mortars cost a Robocraft robot 100 to 290 of its 2,000 build points. Ours cost about as much Power as any gun, so they pay with energy instead.

How long four Junk-Grade guns need to blow a mech up when every shot hits, calculated with the game's damage code and not played. In a fight some shots miss, so it takes longer:

| Seconds against | Starter mech | Full mech, 400 parts | Huge mech, 9,700 Power |
| --- | --- | --- | --- |
| Machine gun | 5 | 37 | 209 |
| Cannon | 5 | 65 | 371 |
| Railgun | 6 | 84 | 433 |
| Scattergun | 2 | 27 | 160 |
| Launcher | 2 | 47 | 258 |
| Mortar | 1 | 43 | 248 |
| Missile | 6 | 84 | 436 |
| Seeker | 8 | 79 | 376 |
| Flak, against a flyer | 2 | 17 | 127 |
| Flak, on the ground | 9 | 116 | 553 |

**Ability parts**

Three utility parts do something when the pilot presses the ability key, E on a keyboard, the left bumper on a gamepad and a button of its own on a phone. The [shield](#combat-and-damage) the game already has needs no key.

- **One ability part per mech.** Justin decided this on 2026-12-19. A build with two of them isn't valid, whether they are the same kind or not, so a pilot picks between getting away, switching others off and hiding. The builder says so in its Parts check.
- **A blink jumps the mech 150 studs the way it faces,** and works again after 26 seconds. It stops 2 studs short of anything in the way of the upper 70% of the mech, so it passes over low scrap and never through a wall or the dome. Up a hill of up to 45 degrees it follows the slope, for the same 150 studs. Anything steeper counts as a wall. Following the slope and the 45 degrees are Claude's choice. In a practice arena it stops at the edge.
- **An EMP switches off the weapons of every enemy mech within 200 studs for 3 seconds,** and works again after 16. Jammed mechs can still move and use their own ability, except a cloak (Claude's choice). It does nothing to squadmates. The distance is from middle to middle, plus what either mech sticks out past one of 120 studs, or two of the biggest could never reach each other (Claude's choice).
- **A cloak makes the mech invisible while weapon energy lasts.** Justin approved the part on 2026-12-24: "a cloaking part like Robocraft's Ghost: makes the mech invisible while weapon energy lasts, takes the one ability slot". Everything else about it is Robocraft's or Claude's choice, as marked below.
- **It is switched on and off with the ability key,** as Robocraft's Ghost is toggled ([Robocraft's Manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684)).
- **A full pool of weapon energy lasts 15.5 seconds,** and it doesn't refill meanwhile. Both are Robocraft's: its Ghost used 810 of 12,550 energy a second ([NamuWiki's Robocraft parts](https://en.namu.wiki/w/ROBOCRAFT/%EB%B6%80%ED%92%88)).
- **It ends when the energy is out, the key is pressed again, the mech attacks or the mech takes damage.** Robocraft's ended on an attack, on damage and when empty ([Ghost module on the old wiki](https://robocraft.gamepedia.com/Special)). It also ends when an EMP jams the mech, the part breaks off or the fight ends (Claude's choice). An attack is anything that costs weapon energy: a shot, a punch, a blade's cut, and also a repair beam on a squadmate (Claude's choice).
- **Then it waits 10 seconds,** as in Robocraft.
- **With less than a second of energy it doesn't start and stays ready,** and neither does it while an EMP jams the mech (Claude's choices).
- **Bots can't see a cloaked mech,** as in Robocraft. Missiles and seekers can't lock one, and a missile in the air flies on straight, as Robocraft's missiles lost their target. That the missile stays lost when the mech can be seen again is Claude's choice.
- **Up close others see a faint shimmer, within 200 studs.** Robocraft left a faint distortion that could be seen. The 200 studs, and that squadmates see the same as enemies, are Claude's choices. Farther away the mech is gone. The pilot sees their own mech see-through. The pieces of a model, such as a leg, are fainter than the body blocks, because many of them lie behind each other and would give the mech away (Claude's choice, seen in Studio on 2026-12-24).
- **A higher grade reaches further, or hides the mech longer.** A blink and an EMP reach 5% further per grade, and a cloak lasts 5% longer per grade (Claude's choice). How often an ability works, how long an EMP lasts and how far a cloak's shimmer is seen only change with the style.
- **Like weapons, abilities only work in the arena and the practice arenas.** A part that broke off doesn't work until it is repaired.
- The 26, 16 and 3 seconds of the blink and the EMP are from Robocraft's last version, like the cloak's numbers above. The other numbers, the key, and what a blink passes over are Claude's choices, to tune in playtests. The key was Q until 2026-12-24, when Q became the one that [spots enemies](#friendly-and-hostile-mechs), as in Robocraft. The HUD says "Blink ready" or "Blink in 7 s", while a cloak is on "Cloaked, 12 s" or the seconds on its dial (Claude's choice), and a pilot hit by an EMP reads "Weapons jammed, 3 s" under the crosshair (Claude's choices too). What they look like when they go off is under [What a fight shows](#what-a-fight-shows).

- **A scattergun counts every pellet as its own hit.** Each one takes its own path inside the cone and damages the part it reaches. Up close four of them deal two and a half times what four machine guns do, until their energy runs out after about 5 seconds. Past 750 studs they do nothing.
- **A launcher's burst reaches 44 studs and a mortar's 80.** It hits [each mech once](#balance-from-robocraft), and never the mech that fired it or its squadmates. Walls don't stop a burst.
- **A mortar shell ignores what is between the gun and the aimed spot.** It comes down from 170 studs above that spot, after its delay, and bursts on the first thing under it: a roof, a flying mech or the ground. It lands after 2 seconds. Even the slowest mech gets out of the burst in that time if its pilot sees it coming, one on skating legs by skating. Everyone sees the shell fly in an arc, and two rings on the ground where it will land. The outer ring is as wide as the burst, and the inner one closes in until the shell lands. The rings are blue for your own and your squad's shells and red for everyone else's. Red ones also have arrows that point in, and blue ones two ticks on each side (the art director's choice). Two shells share rings only if both would look the same.
- **A flak shell bursts when it comes within 50 studs of an enemy mech that is off the ground,** so a near miss still hits, and the burst reaches 85 studs. A mech is off the ground when its lowest point is more than 25 studs above whatever is under it. That covers flying and a jump on reverse-joint legs, and leaves out a hop on a Spring. On a mech that stands on the ground a shell only does its plain damage, and a set of four flak guns deals less than four of any other gun. This is the one weapon that depends on what the target is doing. The game needs it because nothing else answers flying. **Flak that keeps landing hits harder,** as Robocraft's did ([Weapons, Robocraft wiki](https://robocraft.fandom.com/wiki/Weapons)): each burst that damages a mech within 1.5 seconds of the last one on that mech adds 50% to the next one on it, up to six times, so from 24 damage to 96. Each target has its own count, so spreading flak over several flyers doesn't build it up. A longer pause starts again from the usual damage.
- **A shot from a missile or a seeker turns onto a mech.** If the aim isn't on a mech already, the shot goes to the enemy mech nearest to the crosshair, as long as it is within a few degrees of it, in reach and in plain sight. A missile turns up to 12 degrees and a seeker 8. Cover between the gun and the mech breaks it, and so does another mech in the way. A shot that is already on a mech goes for the part the player aimed at. Otherwise it goes for the middle of the mech, or for the part next to it if there is a gap, such as between two legs (Claude's choice). A cloaked mech isn't given away: no shot turns onto it, and a missile aimed straight at it flies there without chasing it (Claude's choice).
- **A missile has to lock first.** The trigger stays held for 2.5 seconds, and everyone sees the launcher charge, like a charging cannon. Then it fires one missile after another for as long as the trigger stays held, as Robocraft's did, and locks again after the pilot lets go. The lock doesn't need a target yet: what counts is where the crosshair is when the missile leaves. Then it flies at 700 studs a second and chases the mech it locked, turning up to 120 degrees a second. It damages the first thing in its way, so a pilot shakes it off behind cover, with a blink at the last moment, or by running when it is almost out of reach. It flies as far as its range and then goes out. Without a mech to chase, it flies straight. The speed, the turn and that nothing can shoot it down are Claude's choices.
- **A drone is a weapon that floats beside the mech.** Justin asked for it on 2026-12-20: "weapons that can float around and follow the player's mech ... and shoot where the player aims". He chose a new weapon type with its own gun, over a mount that makes any gun float. Everything else here is Claude's choice, to tune in playtests.
  - **In the builder** it goes on a snap like any other part and then hangs 14 studs off it, in the hangar too. That space counts toward the size limit. Nothing attaches to a drone.
  - **In a fight** it stays at that spot beside the mech, drifts up to 2.5 studs around it without touching a part next to it, and between two parts that leave too little room or right next to a mortar its model shrinks, to about half, or to a third where two mortars stand right at its sides, while the block that gets hit keeps its size, and fires with the fire button like every other gun. It turns to the crosshair in every direction, like every gun. Like them, it doesn't fire while its barrel would go through another part of its own mech. It also holds its fire while its barrel touches one, so a part right in front of a drone blocks it that way.
  - **It pays for that:** a Junk-Grade drone deals two thirds of a machine gun's damage, reaches 1,880 studs and has 183 health, the least of any weapon.
  - **A drone can be shot off, and a mech carries as many as its pilot owns.** Justin decided both on 2026-12-20: "Yes it can be shot down, and no special limit". So it is a part like any other: it has its own health, breaks off with the part it was put on, and comes back with a repair.
  - Not built: a drone that trails behind and catches up when the mech moves. Its model only drifts around a fixed spot.
- **A repair beam heals squadmates only, for free.** Justin decided this on 2026-12-19. It fires with the fire button, and a hit on a squadmate's mech gives that mech health back: damaged parts first, then parts that broke off. It costs nothing, works while both mechs move, and does nothing to enemies or to the mech that carries it. So it has no use in Solo, where [only a kill repairs](#health-and-scrap-in-a-match). The beam is a utility part and doesn't count as a weapon: a mech needs something else to deal damage. That last rule, and that the beam earns no score, are Claude's choices. It does earn Scrap and XP, see [what a fight pays](#builder-and-validity-rules). While it heals, it is a thick green line that follows both mechs, and the healer reads "Repairing" at the crosshair, or "Rebuilding 45%" while a part that broke off is on its way back. A beam that heals nobody is thin and pale. The beam has a white-hot line inside and a dark sheath around it, swells with every pulse, and throws green sparks where it meets the plate (Claude's choices, for Danny's agent to judge).
- **A railgun deals about as much over time as a cannon.** What it has over a cannon is the size of one hit: 360 at once, more than one and a half cannon shots. It no longer reaches further than the others, because Robocraft's didn't.
- **A railgun shot goes through what it breaks,** like Robocraft's rail. When the part it hits breaks, the damage it has left goes on along the same line into the next part, of any mech, up to two more parts. A shield or a part that survives the hit stops it, and so does a wall. A tracer ends where the shot stopped. What the last of them leaves [carries on](#balance-from-robocraft) into the parts joined to it. Two more parts is Claude's choice, to tune in playtests.
- **A railgun is inaccurate in the air,** as in Robocraft, so a flyer can't snipe from far away with nobody able to answer. While a mech is off the ground, by the same rule as for flak above, each railgun shot lands up to 3 degrees off the aim, and the crosshair's ticks slide out to show it. This holds in a jump too. On the ground a railgun is exact. Justin approved this on 2026-12-24 with the plan for flying mechs. The numbers are Claude's choice, to tune in playtests.
- **Guns of one kind take turns,** as in Robocraft. When the trigger goes down, the ready guns of each kind fire one after another, spread evenly over one reload: three cannons fire at 0, 0.9 and 1.8 seconds instead of all at once. Held down, each gun keeps its own reload, so they stay apart. More guns of a kind still means more damage, just as a stream instead of one volley. Punching arms take turns in the same way, but only those with something in reach. Only the picked kind fires; see Weapon switching below.
- **A mortar only fires while the mech is on the ground,** as Robocraft's mortar does ([Weapons](https://robocraft.fandom.com/wiki/Weapons)). In the air, its trigger does nothing and spends no energy. Same approval as above. The crosshair doesn't show it yet (Claude's choice, to keep the HUD unchanged until a frame is designed).
- **Flak also only fires from the ground,** as in Robocraft, where "flak only fires while the bot is on the ground" ([Robocraft's Manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684)). So flak is how ground mechs fight flyers, and a flyer has to fight other flyers with other guns. In the air its trigger does nothing and spends no energy. Justin asked on 2026-12-21 for combat to play like Robocraft's.
- **Machine guns spread while held,** as in Robocraft, where holding fire grows the reticle and costs accuracy, and tap-firing stays on target ([Laser Gun](https://robocraft.fandom.com/wiki/Laser_Gun)). The first shot goes where the crosshair points. Fire without a pause of more than 0.35 seconds widens the spread, up to 1.5 degrees off the aim after 1 second. Half a second after a pause it is gone again. The crosshair's ticks slide out to show it. Only machine guns spread while held. The 1.5 degrees and the second are from Robocraft's last version, the rest is Claude's choice. Justin approved building it on 2026-12-21, under his go-ahead for everything while he is away.

**Weapon switching**

Only one kind of weapon fires at a time, as in Robocraft. Justin chose this on 2026-12-21, over every gun firing together. A mech with machine guns, cannons and flak fires only its machine guns until its pilot picks another kind. The rest is Claude's choice, to tune in playtests:

- **Kinds come in build order.** The first kind built is 1, the next 2, and so on, so the keys stay the same from fight to fight. A fresh mech fires its first kind. Losing guns doesn't move a kind: a kind with no gun left drops off the HUD and the others keep their order and their numbers, so a repair brings it back to its old place.
- **Picking:** keys 1 to 9 on a keyboard and 0 for the tenth kind, left and right on a gamepad's D-pad, or a tap on a tile on a phone. An eleventh or twelfth kind has no key: on a keyboard, hold Left Alt to free the mouse and click its tile (0 and no further keys are Claude's choice). The mouse wheel stays on zoom, and the bumpers are taken by the ability and spotting. There is no delay for switching.
- **The HUD** shows a tile for each kind, with its name, how many the mech carries and its key: a row at the bottom middle on a PC, and at the top right on a phone held sideways, beside the scores and above the fire button. A phone without room for that has it below the scores. On the smallest ones it goes right of the crosshair, or else left of it below the match lines. Only six kinds or more reach across the middle there (Claude's choice). It also goes to the top right on a tablet, and in a PC window with no room between the Power at the left and the round dials at the right (Claude's choice). The picked kind has a thick white ring, the others a thin gray one. It only shows with two kinds or more. When they don't all fit, they move closer together, shrink if they have to, and only the picked kind shows its name (Claude's choice). See the Fight frames of the [game screens design](https://claude.ai/artifact/9AJi55eEdAGYeDTzhqRJ6e).
- **A mech that loses every gun of its picked kind** fires its first kind left. Once it fires that one, it stays on it, also when a repair brings the old kind back.
- **Fists, blades and repair beams:** fists and repair beams are kinds like any gun. Blades and rams always work, since they hit by touch.
- The crosshair and the energy arcs only count the picked kind.
- **A gun that breaks off is named** (Claude's choice): a line over the crosshair says "CANNON LOST", or how many guns when several go at once. After the last one it says what is left to do: ram, because a kill repairs, or leave a practice arena. The crosshair then stays as the red cross, without the energy arcs, so the pilot still sees where they look.
- **Bots switch too** (Claude's choice). A bot punches when an arm can reach its enemy. Otherwise it takes turns, 5 seconds each, with the guns that reach: flak against a mech in the air, a mortar against one that stands still, and either of those on other mechs only when nothing else reaches. It holds its fire when nothing reaches.

**Weapon energy**

Every shot draws on one pool of weapon energy that each mech has, as in Robocraft, where it shows as two bars beside the crosshair and refills from empty to full in 10 seconds. A pilot can fire a few guns for long or many guns in a short burst, so stacking guns pays off in bursts instead of without end. Justin asked on 2026-12-21 to get as close to Robocraft's systems as we can. Since 2026-12-24 the costs are [Robocraft's](#balance-from-robocraft) too.

- **It refills all the time,** also while the mech fires, from empty to full in 10 seconds. Only a [cloak](#combat-and-damage) stops that while it is on.
- **Each kind of gun has its own cost,** in the table of [weapon numbers](#balance-from-robocraft), out of a full pool of 100. Four machine guns run dry after about 21 seconds, four scatterguns after 5 and four launchers after 4. One machine gun, seeker or drone never runs dry. A style that fires faster or slower costs as much a second as the plain one.
- **An empty pool slows the guns down instead of stopping them:** they go on as fast as energy comes back. Fists and repair beams draw on it too.
- **A gun that can't pay for its shot stays loaded** and fires once there is enough. A missile launcher keeps its lock meanwhile.
- **Each fight starts full,** in a match or a practice arena.
- **The HUD** shows it as two teal arcs around the crosshair, as in Robocraft, with its share in numbers beside the right one, as in the [Fight frames](screens/README.md#the-other-screens-robocraft-look). Teal, because blue is the shield and violet the abilities. They blink red while no gun left can pay for a shot.
- The server keeps the pool. Bots use it like players.

**Collision damage**

```math
\text{damage} = (\text{closing speed} - 20) \times \text{impact rating}
```

Closing speed is how fast the two parts approach each other, in studs per second. Driving counts 1/2.5 of its speed, because every mech drives 2.5 times as fast as when these numbers were tuned, so a charge at full speed deals what it always did. Spinning and falling count in full. Below 20, a bump is free. Impact rating belongs to the striking part: heavier and sharper parts rate higher. The striking part takes 30% of the damage it deals, or 10% if it is a ram plate or a blade.

| Case                    | Closing speed, counted  | Impact rating | Struck part takes | Striking part takes |
| ----------------------- | ----------------------- | ------------- | ----------------- | ------------------- |
| Slow bump, 38 studs/s   | 15                      | 2             | 0                 | 0                   |
| Kick at 150 studs/s     | 60                      | 2             | 80                | 24                  |
| Ram plate at 150        | 60                      | 3             | 120               | 12                  |

When two mechs charge each other, each part counts as both striker and struck. Every number here is a starting value to tune in playtests.

**Shields**

A shield part soaks up damage for the whole mech until it breaks. After that, hits reach the parts again.

- **A Junk-Grade shield takes 600 damage, and higher grades take more.** Until 2027-01-01 it was 300. Then five top shields added only about 2 seconds against three bots in Studio, so nobody had a reason to buy them. Doubling is Claude's choice, from 600 simulated fights for each number:
  - Five Calamity shields now keep an 80-part Calamity mech alive for 74 seconds against three bots instead of 65. Without shields it lasts 54.
  - Against a Meltdown mech that also has five shields, the Calamity one wins 70%, and 73% before. Against one with a single shield it wins 80%, and 77% before. So a free player can still win.
- **Extra shields add up, each for less.** The strongest shield counts in full. Each of the next 4 strongest adds 25% of its own, so five equal shields soak up twice as much as one, and more than five add nothing. The part page says so. Until 2027-01-01 only the strongest one counted, and Justin lost a mech covered in top shields to one bot. That day Justin left balance to research, with the player's decision to buy first. The numbers are Claude's choice:
  - In EVE Online [extra shield health adds up in full](https://wiki.eveuniversity.org/Stacking_penalties), but a ship has few slots, and our mechs have no build limit. Gratuitous Space Battles made each extra shield worth less, and [players called it too strict](https://forums.positech.co.uk/t/reduce-shield-stacking-penalty/5590) when the fifth still added 37%, because nobody carried more than two.
  - Without a limit, a Calamity mech with 40 shields won all 100 simulated fights against a Meltdown one with five. With a limit of 8 it won 92% of 200 fights, and with the limit of 4 it won 88%, the same as when only the strongest shield counted. So extra shields don't cost a free player any chances. So a free player can still win.
- **A higher-grade shield always soaks up more than a lower one.** On 2027-01-01 Justin learned that the Calamity shield took less than the Riot and Meltdown ones, and said: "we cannot allow inconsistencies like this." So a shield takes 600 damage at Junk-Grade and 30 more with each grade, up to 930. Its style changes only its weight, the health of the part itself and its passive (Claude's choice). Before, a style could make the shield 30% stronger or 20% weaker.
- **It refills by itself, a broken one too.** Justin decided this on 2026-12-24: "shields should regenerate". After 10 seconds without damage it starts to grow, and 5 seconds later it is full. Any damage to the mech, to the shield or to a part, stops it and starts the 10 seconds again. The mech can move and shoot meanwhile. That a broken shield refills the same way is Claude's reading. The numbers are Claude's choice, to tune in playtests, from Robocraft: its robots repaired themselves [after 10 seconds without damage](https://en.wikipedia.org/wiki/Robocraft), and its electroplates got their shield back [after 15](https://www.moddb.com/games/robocraft/news/warning-game-changer-inside), which is when ours is full. Halo Infinite waits [about 5](https://support.halowaypoint.com/hc/en-us/articles/24284987877524-Shields-in-Halo-Infinite).
- **It needs its part.** A mech that lost its shield part has nothing to refill until a repair brings the part back. Repairs themselves never fill a shield.
- **Second wind works under fire.** A broken shield with this passive comes back 10 seconds after it broke even while the mech keeps getting hit, once per match.
- Damage to a shield counts toward the attacker's score.
- The HUD shows how much the player's own shield can still take. Other mechs show a bubble in a fight while their shield holds. It holds the whole mech, so no corner of a big or lopsided one sticks out. It is a faint, clear ball with a round blue rim and no pattern, so it only tells that a shield holds (Claude's choice, after Justin's "more faint").

### What a fight shows

Justin asked on 2026-12-20 to start making the effects: "lets start making vfx". On 2026-12-24 he asked for better "vfx for weapon shooting/impact", after a playtest with Danny, so Claude made the firing, flight and hit of every weapon new. The rest of this list is as it was. These are the ones every part gets, whatever its grade. Each one is built from the [eight layers](../AGENTS.md#models), and `tests/vfx.luau` fails if one has a layer missing without a reason, pops off instead of fading, or throws more particles than a phone can take. How each one looks is Claude's choice, for Danny's agent to judge and change. The recipes of the weapons are in `src/shared/ShotFx.luau` and the others in `src/shared/Vfx.luau`. The new weapon effects have been tried in Studio in a local copy, but not in a real match or on a real phone.

- **Three colors, so a pilot knows what happened without reading.** Everything that burns is white-hot metal, dirty orange fire, soot and rust-brown smoke. Abilities are a violet arc, which no landing mark or weapon uses. Repairs are green.
- **The weapon effects follow two games:** [Armored Core VI](https://store.steampowered.com/app/1888160) for the white-hot burst and long sparks on metal, and [MechWarrior 5](https://store.steampowered.com/app/784080) for small, dirty fireballs. Their fire, smoke, sparks and scraps are 17 white pictures of our own, which the code colors.
- **Everything shows in front of a bright sky,** because Justin wants no dark ones any more (2026-12-24). So a flash is white-hot only in its middle and has its own color at the edges, a railgun's beam has a dark edge, and an EMP is a dome of dark violet glass, darkest at its top, that only fades once it has reached its full size. Smoke and dust are darker than they look, because the sun makes them lighter.
- **Every weapon fires in its own way.** A cannon and a scattergun throw torn jets of flame and leave smoke, a machine gun flickers, a launcher and a mortar cough out dark smoke, a missile leaves in a cloud, and a railgun cracks with current and burns nothing.
- **Shots fly.** A bright streak, pointed at its back, leaves the barrel and reaches its target within 0.1 seconds. The hit shows when it gets there. This is only what players see: the server still decides a straight shot at the moment it fires. At most 150 shots are in the air at once, and at most 100 of them are the player's own or everyone else's. So in a big fight, players still see their own shots and the ones that come at them. These numbers are Claude's choice.
- **Every hit is a white-hot burst first,** then sparks, and last smoke. **A small shot** (machine gun, pellet, seeker, drone) throws sparks and leaves a small glowing dent. **A cannon** adds a small fireball, scraps of metal and dust, and its dent takes 1.7 seconds to cool. **A missile** has the biggest fireball on metal, and black smoke. **A railgun** has arcs instead of fire. **A fist** has sparks, scraps and dust without fire. A dent sticks to the block that was hit.
- **A shell that bursts** (splash launcher, mortar) is a fireball that throws up dirt, with a dust ring on the ground. The ring ends exactly where the damage does, so a pilot learns how far a burst reaches. **Flak in the air** leaves a black cloud that hangs for almost four seconds. Flak that found nobody in the air shows nothing.
- **Color and size.** Grades 1 to 6 have plain fire and metal. From Warlord-Grade up, fire, sparks and streak take the color of the part's [set](references/effects/sets.md), because Justin wants special effects only from grade 7. A color that a player gave the part's effects always wins. Each grade makes them 4% bigger.
- **A railgun shows its current,** because Justin said on 2026-12-22: "railguns need vfx, right now therees just a glow". Electric arcs jump between its two rails all the time. Its shot is a thick beam with a white core, a glow that gets thinner to a dark edge, ends that fade, and rings of pushed air around it, in the color of the gun's [set](references/effects/sets.md). Grades 1 to 6 are amber. A rarer gun has more arcs and a wider beam, and from Warlord-Grade up a thread of current winds around the beam. The recipe is in `src/shared/RailFx.luau`, and the shapes and numbers are Claude's choices.
- **A blink** cracks white and violet where the mech stood, with a ring on the ground. A line like a tear in the air snaps to where the mech is now: a white core, widest in its middle and pointed at both ends, inside a violet glow that stays twice as long. A ball of light closes in on the mech there and dust rings out. Soot is only a short, thin tail that is gone before the violet. So everyone can see where a blinking mech went.
- **An EMP** is a violet shell that grows from the mech to exactly its reach, with a ring on the ground at the same pace. Its edge stays round: from outside, a circle that faces the camera draws the shell, because Roblox's own ball shows flat faces along its edge at this size. From inside, the ball itself shows. A mech whose weapons are jammed throws violet arcs until the jam ends.
- **A cloak going on** is a violet skin of light that closes over the mech from the outside in, and is over in half a second, with nothing on the ground that would show where the mech stands. **Going off,** the skin tears open outward, brighter. Both fade the mech in a quarter of a second. Others see nothing of a cloaked mech from afar, and within 200 studs of their own mech a faint shimmer that wavers slowly. Someone without a mech in the fight counts from the camera. No outline, bubble, dust or engine sound shows for it. Each has a sound that is heard from 500 studs, closer than a blink, and it has no voice of a set. All of this is Claude's choice, after Robocraft.
- **A part that breaks off** goes with a heavy hit's flash and smoke. **A mech that explodes** goes up in a fireball as tall as it was, with a dust ring that always ends 130 studs out, burning fragments and a smoke column that stays for six seconds. Roblox's own small explosion is hidden on every device that shows ours.
- **A shield is a faint bubble, and hits show its honeycomb.** Justin on 2026-12-25: "B with hexagonal pattern loke shields in frieren", where B was a bubble that breaks like glass, and later that day: "Improve the quality of the shield". Of the first version of that he said: "This is a little too hard, it should be more faint and the hexagons should only be visible as the wave from hits passes over it". The references are the [honeycomb of those shields](https://www.tiktok.com/@edzenc/video/7347172592907767045), [how they break](https://www.tiktok.com/@anime_frieren/video/7344018917460954369), [a shield that goes down in Armored Core VI](https://www.tiktok.com/@hotlinejedi/video/7275022028854349098), and for the ripple [a shield that shows its pattern only around a hit, with a soft edge](https://sf-studio.gitbook.io/unity-assets/interactive-scifi-energy-shields/shader-sf-energy-shield/vfx-related-sphere-mask) and [hexagons that appear and fade with each hit](https://80.lv/articles/you-will-want-this-cool-dynamic-hexagon-shield-effect-in-your-game). The ball and its tiles are meshes that shine by themselves, built by `models/fx/shield.py`. How it looks and its numbers are Claude's choice.
  - **Calm,** the bubble stays clear, so the mech stays visible. A pilot sees none around their own mech, so nothing covers their view and a hit on it looks as usual.
  - **A hit** goes in with a small spark, and a soft ripple runs out from there, instead of sparks on the armor. Each hexagon shows only while the ripple passes over it and is dark again within half a second. So a shooter sees that the shield took it. The ripple of a machine gun stays small, and that of everything heavier runs over half of the bubble in 0.85 seconds. It gets weaker on its way, and no hexagon ever gets more than half solid. Under steady fire, a new one starts at most ten times a second. Claude suggested it, because mages in Frieren only cast [the tiles they need](https://tvtropes.org/pmwiki/pmwiki.php/Main/BeeHiveBarrier), and Justin picked it ("Yes, on hits too"). A shell that bursts shows both.
  - **When it breaks,** the ripple runs over the whole bubble from the last hit, and after 0.2 seconds, when the sound is loudest, it bursts into the same faint glass. Slabs of five to nine tiles, small groups and single tiles tumble away, the ones that were hit fastest, and all are gone within two seconds. A few sparks and drops of light fly off, with a soft ring and dust on the ground. For about a second, small arcs run over the mech.
  - **It never costs more than 600 tiles** at once on all mechs together, 200 on phones. The shields closest to the camera get theirs first. One shield breaks into at most 400, so a second one at the same time gets its share, and on phones and from 500 studs away into 100. The tiles that are left out are those on its back and in the ground, which nobody sees. What counts is its closest side, because the bubble of a huge mech fills the screen from far away. For players who asked for less motion, the tiles fade where they are.
- **Blades, rams, fists and kicks** throw a spray of sparks where the two parts meet, more for a harder hit.
- **Nothing here shakes the view.** Justin ruled camera shake out.
- **On phones, from 500 studs away, and for players who asked for less motion,** only the flash, the main shape, the smoke of a blast and the rings are left. A mech that explodes keeps its smoke column there too, because its sound lasts more than three seconds (Claude's choice). Past 1,500 studs, only the player's own shells and hits still show, as far as their guns reach, and mechs that explode (Claude's choice, since guns reach up to 3,000 studs). With 900 particles in the air, new effects show that lighter version too. With 1,500, new flashes and hits are left out, while bursts, wrecks and abilities still show.
- **A part's own effect wins.** Where a gun has its own hit effect from Danny's agent, that one plays instead on a surface. The one that all guns of a grade shared no longer plays, because the new hits take the color of each gun's set.
- The sparks of a clash haven't been seen in Studio yet.

### What the game sounds like

**All sounds are made again.** On 2026-12-24 Justin found them too weak ("Sounds need to be better") and gave all of them to Danny's agent, which started from zero: no sound we had was a base or a reference, because "its like training on bad data". He picked the last one on 2026-12-27, and [his picks](../sounds/game/AGAIN.md) are in the game. [The list of sounds](../sounds/game/README.md) says when each one plays.

Justin heard two new versions of all 107 sounds on 2026-12-25. He picked 25, sent 51 back and took 31 out of the game. What he said about all of them: "explosions should carry the sound / linger longer, sounds should not sound distorted".

Justin heard two versions of four sounds on 2026-12-22 and picked: "I like roblox for cannon and sonniss for everything else." He had asked for free recordings, with Armored Core as the reference. On 2026-12-23 he asked for the rest: "Not just fight sounds, ui sounds too. Anything in the game that needs sound". Everything below that isn't in quotes is Claude's choice, to tune in playtests. The menus [are silent](#the-sounds-of-the-screens).

| Group | What is heard |
| --- | --- |
| Railgun | Electricity first, no blast: a breaker is thrown, a zap falls in pitch, arcs crackle out. On an earlier one Justin said: "railgun is more like energy sounding and less explosiony" |
| Machine gun | A short autocannon shot with a thump and a clank. Four recordings take turns |
| Cannon | A deep boom that stays loud. The first new sound, picked by Justin on 2026-12-24 |
| Other weapons | Every other gun when it fires, a missile that locks on, an arm that swings, a repair beam while it is on, a mortar shell that whistles down on whoever stands close |
| Hits | A bullet on plate, a deep blow for cannons, missiles and fists, bursts on the ground and in the air, a shield, the dome, a blade, two mechs that crash into each other |
| Big moments | A shield that breaks or comes back, a part that breaks off, a mech that explodes, a blink, an EMP and the arcs of jammed weapons, a cloak going on |
| Movement | Steps, jumps, hard landings, thrusters, rotors and wings, wheels, tracks and skating legs |
| Only the player | A hit that counts, a kill, their own mech that explodes |
| The match | The last ten seconds before the launch for whoever is ready, the hangar door, the lift, a win, a loss, a new level |
| The hangar | The hum of the hall, travel, and placing, removing and turning parts. Paint is silent |
| Rewards | A crate that lands, rattles and opens in four strengths, each part that shows up, fusing, rewards |
| The arena | Music, and metal that groans somewhere far away |

- **A weapon sounds like what it shoots.** Justin on 2026-12-24: "Some of our weapons are actual bullets, where some of our weapons are energy and plasma. Their names should be pretty obvious as to which is which and their weapon sounds should sound like that too." By names he meant "the part name like cannon vs railgun", so the kind of weapon decides and not the name of a single gun. Railguns and repair beams are energy, and their shots and hits sound electric. Every other gun shoots bullets, shells, darts or rockets. That sorting is Claude's reading. Armored Core 6 sorts its guns into [kinetic, energy and explosive](https://www.gamerevolution.com/guides/944868-armored-core-6-damage-types-kinetic-energy-explosive) the same way.
- **You hear any gun that could hit you.** A gun's sound carries a quarter farther than the longest shot of its kind, counted from a camera 320 studs behind the mech it hits. The camera is only farther away behind a mech bigger than 12 cubes, and its pilot hears everything as if it hung at 320 studs, so your own guns are always at full volume. A bullet's hit is heard up to 1,000 studs away.
- **A fight is a distant rumble in the hangar.** Only the distance to the camera counts, so pilots at the rigs hear a match that others play, mostly about 20 dB quieter than up close. That is Claude's choice.
- **A harder hit is louder.** On one mech, hits closer together than 0.08 seconds are heard as one, unless the next one is harder. So four machine guns don't become one long rattle.
- **A mech's machine guns sound like one fast gun.** When four of them fired 27 times a second, Justin heard "a weird echo that sounds generated" on the page with the new sounds. So a mech's machine guns are heard at most every 0.06 seconds, a little louder for the shots in between. With the [balance from Robocraft](#balance-from-robocraft), four fire 10 times a second, so each shot is heard. The end of a burst isn't a sound of its own, because it came after a gap ("Sounds like you just spaced the ending further out"). Each file carries its own quiet echo, so the last shot just fades out.
- **A cannon's shell sounds like what it lands on.** Justin on 2026-12-24: "depends on what it hits, if it hits metal than B if it hits terrain then A". So steel rings with falling debris, on a mech as well as on a wreck or a wall, and the ground gives a short, tight blast. Terrain and every part of rock, earth or concrete count as ground, and all else on the map as metal. That is Claude's reading. Other bullets stay silent where they hit no mech. A shot that does damage is always heard, also when the part it hit has already broken off.
- **Your own mech sounds like every other one.** Justin on 2026-12-25: "When the player gets hit it should sound the same as when other mechs get hit", and the same for a lost part. So there is no extra sound for either.
- **You hear when the squad spots an enemy,** as in Robocraft. Only the pilot hears it.
- **What you hear is what you see.** A hit that shows on the shield sounds like the shield, and a cloaked mech gives away neither its engine nor its landing.
- **The flak gun's shot and burst are stacks.** Each is three real recordings at once: a snap, a body and a deep push for the shot, a blast, its crack and falling debris for the burst. Justin asked to try [this method](https://www.tiktok.com/@oddblockstudios/video/7709266901217578271) on 2027-01-01, heard the result next to the one in the game and said: "Get rid of the shrapnel whiz and the new one would be good". The recordings are from Roblox's free library and can't be uploaded again, so the game plays them together. They are in `src/shared/SoundStacks.luau`. Which recordings, and how loud, high and long each one is, is Claude's choice.
- **The thrusters light and burn as one sound.** Justin on 2026-12-25: "make sure the transition between the burn and light is smooth". The burn rises over 0.6 seconds while the lighting dies away.
- **Rotors and wings have two sounds.** Justin on 2026-12-25 on the two versions: "A sounds like in-place hovering whereas B sounds like accelerating". A plays on the spot, B at full speed, and in between one rises as the other falls.
- **Some moments are silent.** Justin on 2026-12-25: a shot into the force field around the arena, empty weapon energy, an ability that is ready again, paint, windows that open and close, what worked and what didn't, invites, emotes, dances and the arm that looks for a squad. A [rare part](#crates) and an announcement show without a sound. Justin on 2026-12-27, with "No sound for this one" or "Lets not use a sound for this": low Power, a cloak that goes off, a pilot who plugs in or leaves, the start of the fight, buttons, and the small alerts in the corner for squads and boosts.
- **Few at once.** Each sound has its own limit, and of thrusters, wheels and beams only the closest few play. A far sound never cuts off a near one, and a near one takes the place of a far one.
- **A finished contract or achievement rings the reward sound,** once for several at the same time. While a crate opens it waits (Claude's choice).
- **Every grade and set sounds like its type.** Justin on 2026-12-25, on the sounds of the 15 sets, the Dragonstorm EMP, the ice wolf's blink and the breaking mirror shield: "Should just use the same sounds as the part it belongs to, i.e., if it is a cannon it makes cannon sounds". So no grade and no set has a voice of its own.
- **Shaped like Armored Core 6.** Eight of its weapons were measured in [this recording](https://www.youtube.com/watch?v=VqdD0zY-KL0): every shot is loudest below 80 Hz, and how bright it is tells the weapons apart. None of its audio is used.
- **Where they come from:** Danny's agent makes all of them, since 2026-12-25 with Codex's sound generator.
- **A sound without an uploaded file is silent.** The IDs are in `src/shared/SoundFiles.luau`. A new one starts with 0 as its ID.
- **Matches have music.** Justin asked for it "However robocraft does it", whose matches had music, and on 2026-12-27 picked the version with music over one with only wind. It plays from the launch to the end of the fight, except for about 3 seconds in the lift shaft, where only the lift is heard (Claude's choice). Win and loss have a few notes. The hangar has none.

### Health and Scrap in a match

Justin decided this on 2026-12-24, after Robocraft: "no collecting scrap in the match to repair since we are following how robocraft does it and giving them health back for kills". Standing still to repair goes too. In a match, two things give health back:

- **A kill.** Destroying a mech repairs the one that did it completely and at once, however small the destroyed one was. Justin chose this on 2026-12-24: "However robocraft does it". Robocraft's free-for-all, The Pit, [healed the killer completely](https://mmos.com/news/robocraft-challenges-players-to-enter-the-pit).
- **A squadmate's repair beam,** see [Weapon types](#combat-and-damage).

The rest:

- **A repair beam mends damaged parts first, then parts that broke off,** which snap back on once they have all their health. That raises the mech's Power again. Repairs never fill a shield, also not a kill.
- **Bots heal the same way,** and so does a player who destroys a bot.
- **Nothing repairs outside the closing circle,** also not a kill. Everybody's targets in the yard repair nothing.
- **A pilot sees and hears it** (Claude's choice): "Kill repair +2,400" stands under the crosshair for 2.5 seconds ([PC](screens/hud/kill-repair-pc.jpg), [phone](screens/hud/kill-repair-phone.jpg)), and the repair sound plays for about a second.
- **There is no Scrap in the arena.** [What a fight pays](#builder-and-validity-rules) comes at its end. Scrap boosters raise only that, so nobody can buy health in a fight (pillar 3).
- **The server decides** every repair and payout.

## Parts and progression

Every type of part can be earned by playing, up to Meltdown-Grade (9). The top three grades come from Robux crates, with a tiny chance in the best free crate and a very long road through fusing. Paid-only parts are slightly better versions of normal ones. A new player starts with a kit that already passes the three checks.

**Testers in Studio have everything.** Justin asked on 2026-12-21 that testers can try every part and screen. Every player in a Studio playtest gets a save with 40 of every part, 50 of every crate, every palette and finish, account level 120, the level of the last title and border, every achievement and 10 million Scrap, and goes straight to the hangar. Their real save is neither read nor written, so nothing reaches a live server. To play with a normal save, such as for the first fight or a test of real saving, set the Workspace attribute `TesterKit` to false. That goes for Justin's and Danny's accounts too: the live grant below never runs in Studio. The amounts are Claude's choice.

Justin asked on 2026-12-21 to test the published game too, while it is private. The accounts in `src/server/Admins.luau` (Justin's Conbano01 and Danny's GummyChamp7) get the same kit in their real save each time they join: it tops up what they used and never takes away what they have more of.

**The admin panel.** Justin asked on 2026-12-21 for an admin panel for him and Danny, with tester tools and moderation, and approved [its design](screens/README.md#admin-panel). Only the accounts in `src/server/Admins.luau`, and anyone in a Studio playtest, see the ADMIN button. On foot it is the last one in the menu at the left edge (Claude's choice). In a mech and in a match it is purple at the top left, moves out of the way of the match lines and the other buttons, and hides while a window or the builder is open. The server checks every press again. It has three tabs:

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
| Free crates | Mostly parts up to grade 6. Grade 7 and up is very rare. See [Crates](#crates) | Earned by playing. All but the Doomsday Crate can also be bought with Scrap. The Doomsday Crate is sold for Robux instead |
| Store | A specific part of your choice. See [Store](#store) | Scrap for grades 1 to 4, Robux for grades 5 to 10 |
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
- **Rarity:** every part has one of 12 grades. See [Part grades](#part-grades).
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
- **An [XP boost](#server-boosts) costs Robux,** so for players who may not buy paid random items, the XP it adds counts for the season but not for their account level (Claude's choice, to be safe).
- **XP for each level** (starting values, Claude's choice): level 2 takes 200 XP, about one decent fight, and each level after it takes 50 more, up to 2,150 XP at level 41. Every later level takes 2,150 too, about 11 decent fights, so the next one is never out of reach. At about 2,900 XP a day, which is 90 minutes of play, that is level 10 on the second day, level 41 after 16 days and level 120 after 75.
- **The first match always reaches level 2.** Justin chose this on 2026-12-23 as part of [the plan for a new player's first hour](#the-first-hour). A first match that would pay less than the 200 XP it takes is topped up to 200, also without damage dealt. It still pays no Scrap then. Level 2 gives a machine gun next to its Rustbox, because Justin chose that gun on 2026-12-23, so the first match changes how a new player fights. Keeping both is Claude's choice.
- **Every 10th level gives a border for the profile.** A new one each 10 levels, named and colored after the 12 [part grades](#part-grades): level 10 is Junk and level 120 is Calamity. From level 130, each further 10 levels add one star, as Overwatch does. `Borders.at` in `src/shared/Borders.luau` says which one a level has. The grades and stars are Claude's choice. Justin approved [their look](screens/ten/borders.jpg) on 2026-12-25, after he turned down a first set of flat outlines. They are metal frames that `models/borders/` builds, after Overwatch's portrait frames and League of Legends' level borders. The opening for the number is the same in all twelve, and the pieces around it grow with the level. Levels 10 to 60 look like their grade's name, and light starts at level 70. The stars after level 120 hang in an arc below the number, five at most. Awards has a second tab, Borders, with all twelve, their titles, your own marked and the ones you lack dimmed. The level in its border also stands beside a pilot's name over their head in the hangar and yard, and on their stats page. Over mechs in a fight the tags stay as they were.
- **Every 10th level up to 120 gives a [title](#titles).** The names are Claude's choice.
- **Levels already paid are never paid again.** A player who was at level 41, the last one until now, with more XP gets each further level once. Players who already passed a title's level get the title when they join. Both are Claude's choice.
- **A new level says what it gave.** Back in the hangar, a [small card](screens/ten/level-card.jpg) at the right names the level and its crate, and at a 10th level the new border and title. Several levels at once are one card. Its button opens the crates page of the shop, never a crate by itself. It goes after 12 seconds, at its X, or when the player queues, opens a window or gets into a match. It never shows during a fight or the results (Claude's choice). The results say it under the level's bar too.

### Daily contracts

Three small jobs a day give players a reason to come back tomorrow. Justin agreed on 2026-12-19 to three contracts a day, with no streaks and no penalty for a missed day, and decided that they give crates, not Scrap. The details below are Claude's choices and starting values.

- **Everyone gets the same three,** and new ones come at 00:00 UTC, when the [Black Market](#store) changes too.
- **One easy, one medium and one hard.** The three of a day never count the same thing, and the days differ.

| Tier | Contracts |
| --- | --- |
| Easy | Deal damage in 2 matches. Deal 2,000 damage |
| Medium | Destroy 3 mechs. Deal 5,000 damage. Deal damage in 4 matches |
| Hard | Win a match. Destroy a mech by ramming. Destroy 6 mechs |

- **Each gives one Rustbox, once.** A Rustbox can't hold a part of grade 7 or higher, so those stay as rare as [Crates](#crates) wants. Justin chose the Rustbox on 2026-12-19. The crate arrives by itself at the end of the match that finishes the contract, and the match results name it.
- **Only matches count,** and only ones where the player dealt damage, as for achievements. Practice arenas don't count. Destroying a [bot](#bots) counts like destroying a player.
- **Nothing carries over and nothing is lost.** Unfinished contracts go away at midnight. There is no streak, no bonus for days in a row and no reminder that a day was missed.
- Every contract can be done with the starter kit. None needs a certain weapon or a stronger enemy.
- **The DAILY button** in the hangar opens them on the Contracts tab of the [DAILY window](#match-rewards), with a bar for each, the crate it gives and the time until the next three.

### Match rewards

A row of rewards for playing more matches in a day, so there is always a reason for one more. Justin asked for it on 2026-12-20 and chose a daily row all year over a December-only calendar. He wants players to see every reward and the match that earns it up front, not hidden behind doors, so they want to reach the next one.

**How much it gives.** On 2026-12-21 Justin chose the share that Clash Royale and RIVALS use: a match pays the ordinary currency, and crates come from the day's goals. In [Clash Royale](https://support.clashroyale.com/hc/ms/articles/49484956220443-Daily-Battle-Rewards) the rewards for the first 10 wins of a day are where battle gold and cards come from. In [RIVALS](https://timesaver.gg/blog/how-to-get-keys-in-roblox-rivals) a match gives no keys, and the daily tasks do. So single fights no longer drop crates, every match up to the 10th gives something, and this row plus the [daily contracts](#daily-contracts) are about 60% of what a day of 10 decent fights pays: 23,900 in Scrap and Scrap prices, next to 16,000 Scrap from the fights. The amounts below are Claude's choices. The other option was [Tower Defense Simulator](https://tds.fandom.com/wiki/Playtime_Rewards), whose playtime chests are about 3% of what its matches pay.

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
- **The DAILY window** has three tabs, and [First steps](#first-steps) before them for new players: Matches, [Time played](#time-played) and Contracts, in the shop's look. Matches shows today's count out of 10, or out of the next reward's match after that, with a bar, the time until the reset, and all ten rewards as cards in one row, each with its match underneath. Earned ones get a tick. The next one gets a gold ring and a "1 MORE!" tag, because people push harder the closer the next reward looks (goal-gradient effect). Lockboxes are gold. The 10th is bigger, purple and glowing, with a FINAL tag. Green stays for buying only. The Contracts tab shows the three contracts as cards, and has a red dot until the player has looked at the day's three. The DAILY button itself shows today's matches, such as 3/10, or 12/15 after the 10th. On a controller, L1 and R1 go through the tabs. What comes next and the weekly crate stay in sight at the bottom while the cards scroll, and only a little of the hangar shows through the window, so small text stays readable (both Claude's choice). The design is in [docs/screens](screens/README.md#daily-match-rewards-and-contracts).
- **After a match that earns one,** a card pops in with light rays behind it, once the results have closed, so the card and the results table never lie over each other (Claude's choice): "MATCH 5 REWARD!", what it gave, the bar and what comes next. It closes when the player gets into the mech, and waits while they are in it, because the mouse steers there (Claude's choice).
- References: Roblox's [Engagement Rewards](https://create.roblox.com/docs/resources/feature-packages/engagement-rewards) package, which lists every reward and its state; [daily reward calendars](https://www.gamedeveloper.com/business/the-science-craft-of-designing-daily-rewards-and-why-ftp-games-need-them) such as Cookie Run, which show the whole schedule ahead; and the backlash when [Fortnite's Winterfest](https://www.altchar.com/game-news/fortnite-winterfest-rewards-now-require-daily-logins-to-unlock-everything-aBtl87r0EEIf) made missed days lost, which is why nothing is lost here.
- Not decided: a holiday part on the last reward in December. See [Holiday items](#holiday-items).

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
- **The whole row is worth 4,300 Scrap,** less than a fifth of what matches and contracts give in a day, so fighting stays the best way to earn.
- **Time counts everywhere in the game:** the hangar, the builder, practice, watching and fights. It pauses when the player has touched nothing for 2 minutes, so standing still doesn't earn it.
- **Each reward comes by itself,** with a small alert in the top right corner. During a match the alert waits until the player is back in the hangar.
- It starts again at 00:00 UTC. Missing a day costs nothing, and nothing carries over.
- The design is in [docs/screens](screens/README.md#daily-match-rewards-and-contracts).

### Passives

Some parts have a passive: a small effect that works on its own. For example, a cloaked blink drive turns the mech invisible for 2 seconds after one of its parts breaks off.

- **The same passive never stacks.** A mech with ten cloaked parts gets the effect once, at the strength of one, with one shared cooldown. Different passives work side by side.
- **A passive has to make sense for its part.** Armor protects, movement parts help the mech move, and weapons change how they hit.
- **A part has one passive at most,** and most parts have none.
- A passive works only while a part that has it is still attached.
- **A passive that only changes its own gun is on each copy of that gun,** together with its weakness, such as Direct hit and Splinters below. It gives the other guns nothing (Claude's choice).
- The builder and the store show what each passive does, and the builder says when a second copy adds nothing.
- The server decides when a passive triggers.

Built so far: Cloak, Brace, Anchor, Grip, Overpressure, Second wind, Spring, Dig in, Crush, Balance, Crumple zone, Ramjet, Spin-up, Shred, Overclock, Follow-through, Direct hit and Splinters. That is all of them. Ramjet counts while a mech moves faster than its own movement parts can carry it, because the server doesn't trust a client about its thrusters. Dig in counts the time since the mech last moved faster than 3 studs a second, and being pushed counts as moving. Overpressure counts the time since the mech fired any weapon, and only one shot gets the bonus, from a gun that has the passive. Second wind only brings a shield back if a part with it is still attached. Only one style of a type has its passive, as the roster below says.

### The part roster

Justin's words, 2026-12-18: "there should be different ones, like there are a bunch of movement types and each type should have a bunch of different models that provide something different like different passives or stat tradeoff".

**Every type comes in four styles.** A racing wheel is fast and weak, and a hauler wheel is slow, light and tough. The 12 parts of a type are no longer the same part getting stronger: each has its own model, its own grade and one of the four styles. Justin approved the roster on 2026-12-18 ("Sounds good"). The numbers, the styles and their names are Claude's choices, to tune in playtests. **All of it is in the code,** stats and passives. The models in four styles come next.

- **Every part has its own name.** Justin's words, 2026-12-18: "names change for each rarity, no parts should have the same name". So the three parts of a style have three names, and all parts are named differently, 439 so far. The check fails if two names match, even if only capitals or spaces differ. Style names such as Racer are labels, and more than one type can use them.
- **Higher grades always do their job better.** Justin learned on 2027-01-01 that many parts were weaker than ones of a lower grade, and said: "we cannot allow inconsistencies like this" and "Any inconsistencies in the game needs to be corrected". So the main number of a part grows by 5% of the Junk part with every grade, whatever its style: damage or repair a second, cut, collision damage, carry, thrust, shield, how far a blink or an EMP reaches, and how long a cloak lasts. A stabilizer leaves 25% of a spin in every grade. Styles trade range, speed, weight, health, timing and passives instead, so those can still be lower on a higher grade. This replaces the style trades of 2026-12-18 that changed a main number. Which number is the main one, and what each style trades now, is Claude's choice.
- **No style is simply worse.** Each beats the plain one at something. A weapon that fires faster deals the same damage over time in weaker hits, and the part is tougher. Four plain machine guns deal 320 damage a second, and four plain cannons 299 in much harder hits.
- **No style is simply better.** Whatever it gains, it pays for with something else. Parts of one type and grade have the same Power whatever their style. The plain style is the middle.
- **Every style comes in three grades:** one from grade 1 to 4, one from 5 to 8 and one from 9 to 12. So every style can be earned by playing, and none needs Robux. Every Junk-Grade part is the plain one a new player starts with or buys first.
- **Later updates fill the gaps,** such as a racing wheel in a grade that has none.
- **The table lists the first design of each part.** The [other designs](#several-designs-in-each-grade) have the same style and stats, apart from the passives of launchers, and `src/shared/Designs.luau` lists them.
- **Styles of one type have the same size and fit in the same place,** so swapping one never breaks a build. Weight and speed can differ.
- **You can see the style from across the arena.** The shape shows it, not only the stats. The three parts of one style share that idea, each in the look of its own grade.
- **The builder, the store and the inventory show the style,** what it gains and what it costs.

**Movement**

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Legs | Walker | Nothing special | Nothing | Even proportions | Patchwork Leg (Junk), Marching Leg (Military), Pilgrim of God (God) |
| Legs | Sprinter | 25% faster | 30% less health | Thin shin, bent back, light foot | Stomper (Riot), Conqueror Leg (Warlord), Worldstrider (Calamity) |
| Legs | Hauler | 40% lighter, 35% more health | 20% slower | Thick thigh, double pistons, wide foot | Jack Stand (Salvage), Titan Leg (Colossus), Tyrant Leg (Extinction) |
| Legs | Springer | **Spring:** the jump key makes the mech jump about 24 studs, even without thrusters | 15% less health | Big coil or piston at the ankle | Lift Leg (Street), Pile Driver (Siege), Quake Leg (Meltdown) |
| Reverse-joint legs | Hopper | Nothing special | Nothing | Bare spring or piston behind the shin | Pogo Stick (Junk), Trench Hopper (Siege), Angel's Leap (God) |
| Reverse-joint legs | Leaper | Jumps 40% higher | 20% less health | Two long springs, light foot | Barricade Jumper (Riot), Canyon Leaper (Colossus), Gravity's End (Calamity) |
| Reverse-joint legs | Strider | 20% faster | 15% less health | Thin shin, narrow foot with two toes | Curb Hopper (Street), Recon Strider (Military), Raptor Leg (Extinction) |
| Reverse-joint legs | Packer | 40% lighter, 25% more health | 15% slower | Double piston at the knee, wide foot | Car Jack (Salvage), Raider's Haul (Warlord), Tremor Talon (Meltdown) |
| Quadruped legs | Stander | Nothing special | Nothing | Each of the twelve has [its own design](models/quadlegs.md) | Sawhorse (Junk), Siege Tower (Siege), Fifth Horseman (Calamity) |
| Quadruped legs | Hauler | 40% lighter, 25% more health | 15% slower | The same | Scaffold Leg (Salvage), War Elephant (Warlord), Mammoth Leg (Extinction) |
| Quadruped legs | Floater | Hovers twice as long | 15% less health | The same | Fire Hydrant (Street), Hanging Mountain (Colossus), Floating Temple (God) |
| Quadruped legs | Bulwark | Pushed around 40% less instead of 20% | 15% slower | The same | Roadblock (Riot), Blast Wall (Military), Tectonic Leg (Meltdown) |
| Spider legs | Climber | **Grip:** no speed loss on steep heaps | Nothing | Each of the twelve has [its own design](models/spiderlegs.md) | Rebar Crawler (Junk), Warband Crawler (Warlord), Seraph Crawler (God) |
| Spider legs | Skitterer | 20% faster | 25% less health | The same | Alley Crawler (Street), Recon Crawler (Military), Last Swarm (Extinction) |
| Spider legs | Carrier | 40% lighter, 30% more health | 15% slower | The same | Picket Crawler (Riot), Goliath Crawler (Colossus), Nightmare Crawler (Calamity) |
| Spider legs | Digger | **Dig in:** 10% less damage taken after standing still for 2 seconds | 10% slower | The same | Hull Crawler (Salvage), Trench Crawler (Siege), Plague Crawler (Meltdown) |
| Arched spider legs | Climber | **Grip:** no speed loss on steep heaps | Nothing | Each of the twelve has [its own design](models/spiderlegs.md) | Coat Hanger (Junk), War Spider (Warlord), First Ray (God) |
| Arched spider legs | Skitterer | 20% faster | 25% less health | The same | Fast Lane (Street), Field Tripod (Military), Grave Strider (Extinction) |
| Arched spider legs | Carrier | 40% lighter, 30% more health | 15% slower | The same | Riot Hook (Riot), Crag Walker (Colossus), Light's End (Calamity) |
| Arched spider legs | Digger | **Dig in:** 10% less damage taken after standing still for 2 seconds | 10% slower | The same | Crowbar (Salvage), Siege Ladder (Siege), Richter Stilt (Meltdown) |
| Roller-skating legs | Skater | Nothing special | Nothing | Two plain wheels in a frame | Shopping Cart (Junk), Blitz Skate (Warlord), Winged Sandal (God) |
| Roller-skating legs | Racer | Skates 20% faster | 15% less health | One slim row of tall wheels, vents on the calf | Pursuit Skate (Riot), Rapid Response (Military), Forbidden Speed (Calamity) |
| Roller-skating legs | Hauler | 40% lighter, 25% more health | 15% slower | Wide deck on four fat wheels | Longboard (Street), Boulder Runner (Colossus), Fossil Fuel (Extinction) |
| Roller-skating legs | Carver | Drifts about half as much while skating | 15% less health | Edged wheels and a brake blade at the heel | Inline Skate (Salvage), Breach Runner (Siege), Fault Skater (Meltdown) |
| Wheels | Roller | Nothing special | Nothing | Plain tire and rim | Bald Tire (Junk), Convoy Wheel (Military), Sun Disc (God) |
| Wheels | Racer | 20% faster | 25% less health | Smooth, narrow, open rim | Racing Slick (Street), War Chariot (Warlord), Comet Wheel (Extinction) |
| Wheels | Hauler | 40% lighter, 40% more health | 20% slower | Double tire, heavy hub | Armored Wheel (Riot), Juggernaut Wheel (Siege), Ruin Roller (Meltdown) |
| Wheels | Off-roader | Keeps 80% of its speed on a steep slope instead of 40% | 10% slower | Deep tread, visible suspension | Patched Tire (Salvage), Millstone (Colossus), Wheel of Endings (Calamity) |
| Tracks | Anchor | **Anchor:** pushed around 30% less | Nothing | Wide plates with spikes | Dozer Tread (Junk), Tank Tread (Military), Pilgrimage (God) |
| Tracks | Runner | 30% faster | 30% less health | Open sides, big drive wheel | Tractor Tread (Salvage), Warpath (Warlord), Extinction March (Extinction) |
| Tracks | Fortress | 30% more health | 20% slower | Armored skirts over the wheels | Paver Tread (Street), Fortress Tread (Siege), Scorched Path (Calamity) |
| Tracks | Crusher | **Crush:** the mech's collisions deal 10% more damage | 15% less health | Toothed roller in front | Crowd Roller (Riot), Glacier Tread (Colossus), Earthgrinder (Meltdown) |
| Rotors | Rotor | Nothing special | Nothing | One ring of blades on a mast | Weed Whacker (Junk), Battle Standard (Warlord), Amber Gyre (Extinction) |
| Rotors | Racer | 20% faster | 30% less health | Swept, narrow blades | Box Fan (Salvage), Atlas Rotor (Colossus), Cyclone Blades (Meltdown) |
| Rotors | Lifter | 50% lighter, 20% more health | 20% slower | Two stacked rings of blades | Crowd Chopper (Riot), Sky Crane (Siege), Widowmaker (Calamity) |
| Rotors | Armored | 30% more health | 20% slower | A guard ring around the blades | Whirlybird (Street), Airlift (Military), Halo of Dawn (God) |
| Wings | Wing | Nothing special | Nothing | A plain straight wing | Car Door (Junk), Stone Condor (Colossus), Cinder Wing (Extinction) |
| Wings | Swift | 20% faster | 30% less health | A thin wing swept back | Riot Kite (Riot), Strike Wing (Military), Glory Wing (God) |
| Wings | Lifter | 50% lighter, 30% more health | 20% slower | A double deck | Cardboard Glider (Street), Siege Glider (Siege), Last Siren (Meltdown) |
| Wings | Sturdy | 50% more health | 20% slower | A thick, armored leading edge | Ironing Board (Salvage), Night Talon (Warlord), Impossible Angle (Calamity) |

**Weapons**

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Cannons | Cannon | Nothing special | Nothing | Barrel, body, mount | Scrapshot (Junk), Groundbreaker (Colossus), Meltdown Cannon (Meltdown) |
| Cannons | Longshot | 40% more range. **Overpressure:** the first shot after 5 seconds without firing deals 15% more damage | 25% less health | Very long barrel, sight on top | Riot Act (Riot), Longbow (Military), Dinosaur Killer (Extinction) |
| Cannons | Quickloader | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Short barrel, drum or magazine | Second Shot (Salvage), Warcry (Warlord), Wrath (God) |
| Cannons | Charger | 30% more range, 30% more health | Charges for 0.9 seconds before each shot, where everyone sees it. It fires as often as a plain cannon | Coils or open segments around the barrel | Block Party (Street), Wallbreaker (Siege), World-Breaker (Calamity) |
| Machine guns | Gunner | Nothing special | Nothing | One barrel, belt feed | Rivet Gun (Junk), Thunderhead (Colossus), Firestorm (Meltdown) |
| Machine guns | Long barrel | 40% more range | 25% less health | Long cooled barrel, sight | Crowd Control (Riot), Field Gun (Military), Ash Rain (Extinction) |
| Machine guns | Rotary | **Spin-up:** fires up to 25% faster after 2 seconds on the trigger | Starts 20% slower | Several barrels that turn faster as it spins up | Rush Hour (Street), Hailstorm (Siege), Endless Scream (Calamity) |
| Machine guns | Slugger | Each shot deals 3 times the damage | Fires at a third of the rate, 20% less range | Thick short barrel, big shells | Nail Gun (Salvage), War Drum (Warlord), Thousand Prayers (God) |
| Railguns | Railgun | Nothing special | Nothing | Two long rails with a gap between them | Rebar Rifle (Junk), Decree (Warlord), Null Lance (Calamity) |
| Railguns | Heavy rail | 40% more damage | Reloads 40% slower | Thick rails, big capacitor block at the back | Girder Gun (Salvage), Spine of the Mountain (Colossus), Last Light (Extinction) |
| Railguns | Repeater | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Short rails, a row of capacitors along the side | Lamp Post (Street), Overwatch (Military), Judgment Bolt (God) |
| Railguns | Long rail | 30% more range | 25% less health | Very long thin rails, scope on top | Curfew (Riot), Horizon Breach (Siege), Stormline (Meltdown) |
| Scatterguns | Scattergun | Nothing special | Nothing | Wide short barrel | Bucket of Bolts (Junk), Grapeshot (Siege), Bone Rain (Extinction) |
| Scatterguns | Choke | Half the spread, 30% more range | 30% less health | Barrel narrows toward the muzzle | Street Sweeper (Street), Trench Broom (Military), Zero Hour (Calamity) |
| Scatterguns | Auto | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Drum magazine under the barrel | Dispersal Order (Riot), Rabble Rouser (Warlord), Shrapnel Storm (Meltdown) |
| Scatterguns | Blunderbuss | 40% more damage, 30% more health | Reloads 40% slower, 30% less range | Flared bell muzzle | Hail Mary (Salvage), Rockslide (Colossus), Thunderclap (God) |
| Splash launchers | Launcher | Nothing special | Nothing | Fat tube, round shells in a rack | Paint Can (Junk), Warlord's Welcome (Warlord), Singularity Seed (Calamity) |
| Splash launchers | Wide burst | The burst reaches 66 studs instead of 44 | 25% less range, 20% less health | Very wide muzzle, bulging shells | Party Popper (Street), Powder Keg (Siege), Firebloom (Meltdown) |
| Splash launchers | Rapid | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Revolving cylinder | Popcorn Maker (Salvage), Eruptor (Colossus), Chorus of Suns (God) |
| Splash launchers | Long tube | 40% more range | 25% less health | Long tube with a sight | Tear Gasser (Riot), Grenadier (Military), Ashfall (Extinction) |
| Mortars | Mortar | Nothing special | Nothing | Short tube that points up, base plate | Stovepipe (Junk), Skyfall (Colossus), Sky Burial (Extinction) |
| Mortars | Siege mortar | 40% more damage | Reloads 40% slower | Huge bore, heavy base | Checkpoint (Riot), Howitzer (Military), Hammer of Heaven (God) |
| Mortars | Quick fuse | Lands after 1.2 seconds instead of 2 | 25% less range | Slim tube, fins on the shells | Fence Hopper (Street), Wall Hopper (Siege), Hailfire (Meltdown) |
| Mortars | Carpet | The burst reaches 120 studs instead of 80 | 25% less range, 20% less health | Several tubes side by side | Trash Chute (Salvage), Tribute (Warlord), Rain of Ruin (Calamity) |
| Flak | Flak | Nothing special | Nothing | Twin barrels that point up, shell rack | Bottle Rocket (Junk), Cloudbreaker (Colossus), Lightkeeper (God) |
| Flak | Airburst | The burst reaches 128 studs instead of 85 | 25% less range, 20% less health | Fat shells, wide muzzle brake | Fireworks Stand (Salvage), Vulture's Bane (Warlord), Icarus (Calamity) |
| Flak | Pom-pom | Reloads 35% faster, 20% more health | Each hit is 35% weaker | Four short barrels | Flare Gun (Riot), Arrow Storm (Siege), Meteor Shower (Meltdown) |
| Flak | High angle | 30% more range | 25% less health | Long thin barrels, ring sight | Pigeon Chaser (Street), Skywatch (Military), Empty Sky (Extinction) |
| Missiles | Missile | Nothing special | Nothing | Box of launch tubes | Roman Candle (Junk), Ballista (Siege), Inevitable (Calamity) |
| Missiles | Wide lock | Turns onto a mech up to 20 degrees off the aim instead of 12 | 20% less range | Wide sensor dish on top | Kettle (Riot), Bloodhound (Military), No Escape (Extinction) |
| Missiles | Fast lock | Locks in 1.3 seconds instead of 2.5 | 25% less health | Small tubes, a row of sensor eyes | Jumper Cable (Salvage), Stormchaser (Colossus), Seraph's Arrow (God) |
| Missiles | Warhead | 30% more damage | Reloads 30% slower | Two big tubes instead of many | Wrong Turn (Street), Ultimatum (Warlord), Doomsayer (Meltdown) |
| Seekers | Seeker | Nothing special | Nothing | Small gun with one sensor eye beside the barrel | Mosquito (Junk), Bounty Hunter (Warlord), Fate (Calamity) |
| Seekers | Wide eye | Turns onto a mech up to 14 degrees off the aim instead of 8 | 20% less range | Big round lens | Nosy Neighbor (Street), Falconer (Siege), Plague of Locusts (Meltdown) |
| Seekers | Swarm | Fires twice as often, 20% more health | Each hit is 50% weaker | Honeycomb of small muzzles | Hornet Nest (Riot), Wolfpack (Military), Carrion Swarm (Extinction) |
| Seekers | Long leash | 40% more range | 25% less health | Long barrel, antenna | Stray Dog (Salvage), Long Shadow (Colossus), Fathom (God) |
| Drones | Drone | Nothing special | Nothing | Small gun pod under one rotor | Toy Chopper (Junk), War Hawk (Warlord), Familiar (Calamity) |
| Drones | Gunship | 35% more damage, 30% more health | Reloads 35% slower, 20% less range | Two barrels, stub wings | Ceiling Fan (Salvage), Thunderbird (Colossus), Guardian Angel (God) |
| Drones | Lookout | 40% more range | 30% less health | Long barrel under a big lens | Pigeon (Street), Kestrel (Siege), Evil Eye (Meltdown) |
| Drones | Buzzer | Fires twice as often, 20% more health | Each hit is 50% weaker | Ring of small muzzles around the hull | News Chopper (Riot), Wingman (Military), Last Witness (Extinction) |
| Repair beams | Repair beam | Nothing special | Nothing | Emitter with a coil and a nozzle, no barrel | Duct Tape (Junk), Heart of the Mountain (Colossus), Last Rites (Extinction) |
| Repair beams | Long beam | 50% more range | 30% less health | Long focusing rod | Extension Cord (Salvage), Lifeline (Warlord), Phoenix Thread (Meltdown) |
| Repair beams | Surge | 50% more health | 30% less range | Thick coil, wide nozzle | Body Shop (Street), Blacksmith (Siege), Lazarus (Calamity) |
| Repair beams | Pulse | 20% more range | In one pulse a second, so it misses a squadmate who moves out of the aim | Round tank that fills and empties | First Responder (Riot), Field Medic (Military), Aqua Vitae (God) |
| Blades | Blade | Nothing special | Nothing | One clean edge | Sawmill (Junk), Headhunter (Warlord), Reality Cutter (Calamity) |
| Blades | Cleaver | 40% more health | 60% heavier | Broad, thick back | Chop Shop (Street), Mountain Cleaver (Colossus), Divine Verdict (God) |
| Blades | Razor | 40% lighter | 20% less health | Thin, with cutouts | Crowd Cutter (Riot), Bayonet (Military), Last Harvest (Extinction) |
| Blades | Shredder | **Shred:** a part it hits takes 10% more damage from everything for 3 seconds | 20% less health | Teeth or a saw chain | Table Saw (Salvage), Gate Cutter (Siege), Faultcutter (Meltdown) |
| Fists | Fist | Nothing special | Nothing | An arm with a broad fist | Engine Block (Junk), Titan Fist (Colossus), Final Blow (Calamity) |
| Fists | Hammer | 80% more damage | Punches every 1.8 seconds instead of every second | Huge striking face | Cinder Block (Salvage), Demolition Ball (Siege), Earthshaker (Meltdown) |
| Fists | Jab | Punches every 0.6 seconds, 20% more health | Each hit is 40% weaker | Slim, with a fast piston | Knuckle Duster (Street), Warlord's Fist (Warlord), Smite (God) |
| Fists | Long reach | Reaches 100 studs instead of 70 | 30% less health | The hand slides out on a rod | Hard Hat (Riot), Battering Fist (Military), Impact Event (Extinction) |

**Structure**

The body blocks are listed once, as medium. The other kinds have the numbers in [the table of blocks](#builder-and-validity-rules).

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Cubes | Cube | Nothing special | Nothing | Small plain block | Medium Cube (Junk) |
| Slopes | Slope | Nothing special | Nothing | A cube cut on the slant from its back to its front | Medium Slope (Junk) |
| Corners | Corner | Nothing special | Nothing | A cube cut down to one tall edge at its back right | Medium Corner (Junk) |
| Inner corners | Inner corner | Nothing special | Nothing | A slope that also rises to its right | Medium Inner Corner (Junk) |
| Pyramids | Pyramid | Nothing special | Nothing | Rises from every side to a point | Medium Pyramid (Junk) |
| Points | Point | Nothing special | Nothing | A cube cut from its back right edge down to the two corners beside it | Medium Point (Junk) |
| Cut corners | Cut corner | Nothing special | Nothing | A cube with its front left top corner cut off | Medium Cut Corner (Junk) |
| Round slopes | Round slope | Nothing special | Nothing | A slope that bulges out in a quarter circle | Medium Round Slope (Junk) |
| Round corners | Round corner | Nothing special | Nothing | An eighth of a ball | Medium Round Corner (Junk) |
| Round inner corners | Round inner corner | Nothing special | Nothing | A cut corner that bulges out | Medium Round Inner Corner (Junk) |
| Hollow slopes | Hollow slope | Nothing special | Nothing | A slope that curves in | Medium Hollow Slope (Junk) |
| Hollow corners | Hollow corner | Nothing special | Nothing | A point that curves in | Medium Hollow Corner (Junk) |
| Hollow inner corners | Hollow inner corner | Nothing special | Nothing | A cut corner that curves in | Medium Hollow Inner Corner (Junk) |
| Cones | Cone | Nothing special | Nothing | A quarter of a cone, with its tip at the back right | Medium Cone (Junk) |
| Short rods | Short rod | Nothing special | Nothing | A thin bar, 2 cells long | Scrap Short Rod (Junk) |
| Rods | Rod | Nothing special | Nothing | A thin bar, 3 cells long | Scrap Rod (Junk) |
| Long rods | Long rod | Nothing special | Nothing | A thin bar, 5 cells long | Scrap Long Rod (Junk) |
| Rod elbows | Rod elbow | Nothing special | Nothing | A bar that bends from its bottom to its back | Scrap Rod Elbow (Junk) |
| Rod hubs | Rod hub | Nothing special | Nothing | A joint with an arm to every side | Scrap Rod Hub (Junk) |
| Frames | Frame | Nothing special | Nothing | Plain machine block, two cells each way | Big Cube (Junk) |

**Utility**

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Ram plates | Plow | Nothing special | Nothing | Plain wedge | Snowplow (Junk), Avalanche (Colossus), Judgment (God) |
| Ram plates | Spiked | 40% lighter | 25% less health | Spikes or teeth | Crowd Breaker (Riot), Skullcracker (Warlord), Meteor Plow (Extinction) |
| Ram plates | Crumple | **Crumple zone:** 10% less collision damage taken | 40% heavier | Deep solid wedge | Road Grader (Street), Gate Crusher (Siege), Landslide (Meltdown) |
| Ram plates | Braced | **Brace:** 20% less collision damage taken while charging forward | 15% less health | Big shock absorbers behind it | Bull Bar (Salvage), Mine Plow (Military), Continent Splitter (Calamity) |
| Blinks | Blink | Nothing special | Nothing | Ring of coils around an empty middle | Fuse Box (Junk), Ambush (Warlord), Vanishing Point (Extinction) |
| Blinks | Sturdy | 50% more health | 40% heavier | Tall stack of coils | Slingshot (Salvage), Seven-League Boot (Colossus), Rift Jumper (Meltdown) |
| Blinks | Quick charge | Works again 30% sooner | 30% less health | Small coil, big cooling fins | Shortcut (Street), Quickstep (Military), Elsewhere (Calamity) |
| Blinks | Cloaked | **Cloak:** invisible for 2 seconds after a part breaks off, at most once every 20 seconds | 50% heavier | Coils inside a thick cage | Breach Step (Riot), Sally Port (Siege), Pillar of Light (God) |
| EMPs | EMP | Nothing special | Nothing | Dome with a spike on top | Car Battery (Junk), Thunderstone (Colossus), Hush (God) |
| EMPs | Light | 40% lighter | 20% less health | Wide flat dish | Blackout (Street), Jammer (Military), Dead Air (Extinction) |
| EMPs | Long jam | Jams for 40% longer | Takes 30% longer to work again | Tall coil tower | Fridge Magnet (Salvage), Silencer (Warlord), Heat Death (Calamity) |
| EMPs | Fast cycle | Works again 20% sooner | 25% less health | Small dome, capacitors around it | Stun Baton (Riot), Bell Ringer (Siege), Solar Flare (Meltdown) |
| Cloaks | Cloak | Nothing special | Nothing | A folded shroud over a round projector | Shower Curtain (Junk), Fog of War (Siege), Never Was (Calamity) |
| Cloaks | Sturdy | 50% more health | 40% heavier | Tall rolls of fabric | Dust Sheet (Salvage), Whiteout (Colossus), Hollow Shroud (Extinction) |
| Cloaks | Quick cloak | Works again 40% sooner | 35% less health | Small projector, cooling fins | Tinted Glass (Street), Cloak and Dagger (Warlord), Fata Morgana (Meltdown) |
| Cloaks | Deep cloak | Shimmers only within half the distance | 50% heavier | Projector inside closed shutters | Smoke Screen (Riot), Camo Net (Military), Total Eclipse (God) |
| Thrusters | Thruster | Nothing special | Nothing | One nozzle | Water Heater (Junk), Warhorse (Warlord), Starburner (Calamity) |
| Thrusters | Burner | 40% lighter | 30% less health | Wide nozzle, open fuel lines | Nitro Bottle (Street), Afterburner (Military), Eruption (Meltdown) |
| Thrusters | Rocket fist | **Follow-through:** all punches deal 10% more damage | 20% less health | Slim, no casing | Welding Tank (Salvage), Volcano Vent (Colossus), Wings of Light (God) |
| Thrusters | Ramjet | **Ramjet:** collisions deal 10% more damage while its thrusters make the mech faster than its movement parts | 20% less health | Intake in front, long body | Sprint Burner (Riot), Siege Rocket (Siege), Falling Star (Extinction) |
| Hover stabilizers | Stabilizer | Leaves 25% of a spin | Nothing | One spinning drum | Washing Drum (Junk), Counterweight (Siege), Divine Balance (God) |
| Hover stabilizers | Sturdy | 50% more health | 60% heavier | Two heavy rings | Disc Brake (Street), Gyroscope (Military), Still Point (Extinction) |
| Hover stabilizers | Overclocked | **Overclock:** all weapons reload 5% faster | 20% less health | Thin open ring | Steady Hand (Riot), War Compass (Warlord), Dead Center (Calamity) |
| Hover stabilizers | Balanced | **Balance:** the mech turns 10% faster | 15% less health | Ring that hangs loose in its frame | Flywheel (Salvage), Keystone (Colossus), Eye of the Storm (Meltdown) |
| Shields | Shield | Nothing special | Nothing | Emitter on a base | Microwave (Junk), Mountain Heart (Colossus), Sanctuary (God) |
| Shields | Big | 30% more health | 60% heavier | Large dish | Riot Screen (Riot), Rampart (Siege), Stormwall (Meltdown) |
| Shields | Light | 40% lighter | 20% less health | Small open emitter | Satellite Dish (Salvage), Radar Dome (Military), Untouchable (Calamity) |
| Shields | Second wind | **Second wind:** a broken shield comes back once per match at 25% strength, 10 seconds after it broke, even under fire | 15% less health | Two emitters, one folded away | Subwoofer (Street), Warlord's Ward (Warlord), Amber Shell (Extinction) |

### Part grades

| # | Grade | Finish | Effects |
| --- | --- | --- | --- |
| 1 | Junk-Grade | Rust, pipes, car parts, bolted plates | None |
| 2 | Salvage-Grade | Same family, better kept | None |
| 3 | Street-Grade | Same family, properly built | None |
| 4 | Riot-Grade | Clean steel and thick armor | None |
| 5 | Military-Grade | Clean steel, real weapon shapes | None |
| 6 | Siege-Grade | Heavy steel, oversized shapes | None |
| 7 | Warlord-Grade | Bold shapes and moving pieces | One living detail |
| 8 | Colossus-Grade | Huge shapes, exposed cores | A whole piece taken over by the theme |
| 9 | Meltdown-Grade | Exposed cores, barely contained | Loose pieces that move around the part |
| 10 | Extinction-Grade | Shapes that don't look human-made | Its own armor floats on a core, its own hit effects |
| 11 | God-Grade | Shapes that don't look human-made, floating pieces | Light and floating pieces change its outline, its own hit effects |
| 12 | Calamity-Grade | Looks like it could end the world | A small world of its own, its own hit effects |

**Grade 12 is called Calamity and grade 9 Meltdown since 2026-12-25.** Before, they were Forbidden and Cataclysm. Justin wanted a new name for the highest grade and picked Calamity. Cataclysm means nearly the same, so grade 9 got a new name with it (Claude's suggestion). Only what players read changed, in `Grades.shown`. Part IDs such as `ForbiddenCannon`, the models and older pages keep the old words, because saves use the IDs.

The effects of grades 7 to 12 are the goal for [new parts from scratch](#new-parts-from-scratch). Parts from before keep their aura until they are replaced.

- **Grades 1 to 6 look like their grade's name. Themes and effects start at grade 7.** Justin's words, 2026-12-23 UTC: "I think you've misunderstood the documentation or something. Tiers 1 through 6 on here have effects and themes but that does not fit tiers 1 through 6. Tiers 1 through 6 parts should reflect the name of their tier and then tier 7 and up thats where our cool designs and effects come in". Beyond that quote, this is Claude's reading:
  - **1 to 6:** you can name the grade just from looking at the part. All parts of a grade share its materials, colors and wear, and none has a theme of its own, such as a water heater or a leaf blower. They still have rich mechanical detail, and each type and design keeps its own shape.
  - **Effects:** none that decorate, so no aura, glowing core or floating pieces. What a part does when it works stays, such as a thruster's flame or a muzzle flash.
  - **7 to 12:** each part has its own theme and effects, as described below.
- **Mechs look like the ones in Mech Revolution, and grade shows in wear, light and auras.** Justin asked for this on 2026-12-22 and said of [this row](references/mech-look/rarity-row.jpg) that it is exactly what they want. It replaces the Robocraft blend of 2026-12-21. Players still build every mech from parts: there are no prebuilt mechs. What that means is on [the page about the look](references/mech-look/README.md).
- **Every type of part gets twelve different designs.** Justin asked for this on 2026-12-22, so parts don't look copied and pasted, and said after seeing [the twelve plain legs](models/plainlegs.md) that all the parts should follow that direction. The twelve share the joints and the finish, and each has its own main shapes, so you can tell them apart in plain grey.
- **From grade 7 up, every part has its own theme, and grade only sets its finish.** Until 2026-12-23 this rule covered all grades. Grades 1 to 6 now follow the rule above. Justin's words, 2026-12-20: the models "follow a same theme as the other parts in the same rarity which is not the intent. Think like Valorant's and other games' rarities and how all their items look unique". So each part comes from a world of its own, such as a mining rig, a war shrine or an icebreaker's hull, with its own materials and palette. Grade decides how much finish it gets: wear, detail, lights, glow, moving and floating pieces, aura. The Finish column above is that dial, never a look that a grade's parts share. No two parts of one grade from 7 up share a theme. This is for the next round of model tuning; models that exist stay until then. The examples and the reference games are on [this page](https://claude.ai/artifact/R5N39cxja5Di7bHz55XDpT): Valorant ties features to the tier and themes to the collection, and Destiny 2 Exotics each look distinct. The example themes are Claude's. Justin confirmed it on 2026-12-20 with [this comparison](references/themes/colossus-compare.jpg) of three Colossus models today against the same parts with their own themes ("Yes it does"). Those parts also have their own starting colors, so a grade's colors in `models/kit/grades.py` are no longer one set for every part of it. That last point is Claude's reading of the picture he approved.
- **One grade per part.** A part never comes in a second grade. A Junk cannon and a God cannon are different cannons with their own names, models and stats. No part is a recolor of another.
- **Higher grades look cooler.** Low grades look like everyday mech parts. Lights, effects and auras get more impressive with each step up.
- **A part's job is clear at a glance, at every grade.** A cannon always has a barrel, a body and a mount. A Junk cannon is a real cannon pieced together from scrap, not a pipe.
- **Higher grades are stronger and worth a little more Power.** Power rises by about 5% of the Junk value per grade, and strength rises to match. If a Junk cannon is 100, a Military one is about 120 and a Calamity one about 160. Strength means health, damage, push and how much a movement part carries. A higher grade doesn't change size, weight or speed. Weight and speed depend on the part's [style](#the-part-roster).
- **Every kind of part has all 12 grades at launch.** A kind is a job, such as cannon, blade or leg. Each kind starts with 12 parts, one for each grade, in four [styles](#the-part-roster). More designs of each follow.
- **The game grows sideways.** Depth is the 12 grades. Width is how many designs each grade has, see below. Updates add more of those, not more grades.

#### The direction for parts

**One strong idea, built into the machine. Alive, but calm.** This is for grades 7 to 12. Grades 1 to 6 [look like their grade's name](#part-grades). Justin asked on 2026-12-22 for a way to put the direction and quality of parts into words. The [part direction guide](references/part-direction/README.md) does that with pictures of what they turned down and what they loved. It also has the check a part passes before Justin sees it, and the brief for a new part. Update it only when the direction changes, not after every verdict (Justin, 2026-12-22).

The words are Claude's reading of Justin's verdicts. Use them in feedback, critiques and briefs:

| Word | Not there yet | Right | Too far |
| --- | --- | --- | --- |
| Idea | Weak | Clear in one sentence, and the part still reads | Wrong type: looks like another kind of part |
| Job | Wrong object, such as a barrel made of a column, or one object repeated, such as three bells | Could really do what the part does | Not for a mech: handheld or decoration |
| One piece | Stuck on | The effect grows out of the model | Covers it |
| Core | Dull | Alive | Blinding |
| Movement | Frozen | Calm, one slow loop | Cutscene |
| Grandeur | Plain | Worth its rarity | Overloaded |
| Any spot | Hat piece | Fits anywhere | Shapeless |

**The quality bar for each rarity.** Justin named two on 2026-12-22. The Event Horizon railgun is "the perfect representation of quality" for 12 Calamity, and the Thunderhead flak gun is "a perfect representation of the quality" for 8 Colossus. The other rarities have no confirmed bar yet.

#### Calamity quality

Justin on 2026-12-22, about the lightning dragon EMP and six showpieces: "So these are the quality of forbidden parts, we'd want to keep this quality for future forbidden parts so document this for the project". This applies to everyone who makes a Calamity part. Compare each new one side by side with [the benchmark parts](references/forbidden-quality/README.md) before you show it.

**What Justin asked for:**

1. **A strong theme of its own for each part,** a different one each time. It can be a creature, but "animals or living things arent required".
2. **The model and its effects are one piece,** designed together from scratch and from real references.
3. **Little movement:** a living core, slow breathing, slight floating, small lightning. Never "cutscene quality". A big moment only plays where it means something, such as the mirror that breaks when its shield goes down.
4. **No "hat pieces".** A part looks right at every spot on a mech where it can be placed.
5. **The core is never dull,** and the effects show what the part does. The dying star thruster draws its energy off a star.
6. **It is worth its price.** In our simulation a Calamity part costs 13,500 to 17,900 Robux in crates, so it has to look grand. The first Event Horizon railgun was not grand enough. The second one is a benchmark now.
7. **The game version looks as good as the approved preview.**

**Our own checks, not Justin's words:**

- Film the game version and the approved preview from the same camera, and close the gaps before you call it done.
- Look at the part on the front, the side, the top and underneath a mech, wherever it can go.
- 32 mechs that carry it run at 60 FPS. Phones are not measured yet.
- Players can change its colors, effects included.
- It still reads as the part it is, such as a wheel or a shield.

#### New parts from scratch

Justin asked for this on 2026-12-22: "Design the parts with their vfx so I can see how it looks put together". The model and its effects are designed together as one piece, for every type of part from grade 7 up, from real references and never from our earlier parts. Plates and other [removed parts](#the-part-roster) don't come back, and body blocks stay as they are. The [parts made so far](references/new-parts/README.md) show what is meant. Parts that are in the game stay until Justin swaps them.

**What Justin asked for:**

- **Little movement.** One calm loop, such as breathing, slow turning or slight floating. No build-up and burst.
- **No "hat pieces".** A part has no obvious top. It looks right on the front, the side, the back, the top and underneath, wherever it can be placed. Show each new part in at least two spots.
- **Rarity shows in how far the effect goes.** The first samples were right for grade 7, and each grade above needs more. Extinction is a slight step up from what was shown for it, and Calamity follows [its own quality bar](#calamity-quality).
- **Verdicts on single parts.** The repair beam with the phoenix egg moves from grade 9 to Calamity (12), and the owl drone from grade 7 to Extinction (10). Both keep their idea and get what the higher grade needs. The Final Judgment cannon with its three bells gets a new design: "it just repeated parts that didnt make sense, like if I slapped 3 guitars together and called it a gun". The state of every part is in [the list](references/new-parts/README.md).

**A part reads as its type first, and its theme second** (Claude's reading). Justin turned down shotguns that "look more like cannons". A cannon has to look like a heavy cannon in black outline, before any effect is added. What it is made of also has to make sense as a gun: one object repeated and stuck together doesn't.

**What each step adds** (Claude's choice). A grade keeps what the ones below it have, and it gets stronger through its design and its light, not through more movement:

| Grade | What the part does |
| --- | --- |
| 7 Warlord | One detail is alive, such as blood that runs through a hose |
| 8 Colossus | The theme has taken over a whole piece, such as a frozen calf or a storm in a glass ball |
| 9 Meltdown | Loose pieces move around the part |
| 10 Extinction | The part's own armor floats on its core |
| 11 God | Floating pieces and light change its outline |
| 12 Calamity | A small world of its own |

**Rules for building them** (Claude's choice):

- The effect comes out of the model. Cover the glow, and the theme can still be read.
- All of a part's effect colors come from one main color, so players can recolor it.
- Two sets differ in how they move, not only in color. Parts of one set share the idea of their effect.
- In the game, such a part plays its own effect instead of its set's. It needs no bones, so the closest 8 play at once, and 3 on a phone. [How they work](models/from-scratch.md#their-effects-in-the-game). The current parts get remade the same way: [remakes](models/remakes.md).
- The shape stays readable on a mech full of rare parts.
- The game version keeps to the limits on meshes, bones and particles in this chapter, and is compared with the approved preview from the same camera.

#### Several designs in each grade

Justin asked for more designs on 2026-12-22 and chose several for each rarity over finishing other types first. So mechs vary more, and two players with parts of the same rarity can own different-looking ones. It costs that any single design drops less often. The rest of this list is Claude's choice.

- **The goal is three designs** for each type in each grade. The first is the part the game has now, such as Groundbreaker. The others come one by one, as their models are finished.
- **Only the look differs, except for launchers.** All designs of a part share the grade, style, stats, Power and price, so nobody has to pay or grind for a stronger one. Each has its own name, model and theme, and is as different from the others as the parts of two grades are. The part's text says which others have the same stats.
- **Launchers each fire in their own way.** Justin's words, 2026-12-28: "parts that share the same stats and only differ by look such as the calamity tier launchers should have a passive effect that differentiates them and the stats should be adjusted accordingly". He has not seen these two or their numbers yet: both are Claude's choice, from a simulation of one mech against one on flat ground, and not played. Launchers go first, and the other types follow if he likes it. The same in every grade:

  | Design | In Calamity | Passive | Gains | Pays with |
  | --- | --- | --- | --- | --- |
  | First | Singularity Seed | None | Nothing | Nothing |
  | Second | Green Jaws | Direct hit | 40% more damage to the mech it lands on | Reloads 40% slower, and its burst is a third as wide |
  | Third | Splinter Sun | Splinters | A hit also damages the 3 nearest parts within 30 studs, for 8% of its damage each | The hit itself is 10% weaker |

  References: the Jet Fuel Homebrew and Cluster Charges overclocks in [Deep Rock Galactic](https://deeprockgalactic.wiki.gg/wiki/Template:Overclock_table_gunner), and the [Direct Hit](https://wiki.teamfortress.com/wiki/Direct_Hit) in Team Fortress 2.
- **From grade 7 up, each design belongs to a [named set](references/effects/sets.md)** and has its effect. The designs of one part are in different sets, so a set has at most one of each type. With three designs of everything, a set has about 20 types, enough for a whole mech in one effect. The part's text names its set, and the builder's search finds parts by it.
- **Crates:** the chance of each grade doesn't change, and neither does the chance of a type, such as a cannon. The designs of a type share its chance evenly. The odds page lists each design with its own chance.
- **Other ways to get one:** the shop sells each design, with its own card, for the same price. The player picks the design when fusing, and parts of any design can go in. The Black Market can offer any design, but never two of one part on one day. Achievements and the season pass give the first design. In grades 5 to 10 each design needs a Robux product of its own, and says COMING SOON until it has one.
- **Bots use the designs too,** with one design for each type on a mech, so its legs match.
- **What players own stays:** it is the first design. A saved mech keeps the exact designs it was built with.
- **A type with other joints or another place on the mech is a type of its own,** not a design, like the two shapes of spider legs. Designs share the size and the joints, so one fits where the other was.
- **In the code** a design is the ID of the first one with a number, such as `ColossusCannon2`. `src/shared/Designs.luau` lists them and says how to add one. No other code changes. A design goes in there together with its mesh IDs, so nobody can get a part without a model.

#### Showpieces

A few Calamity parts are a scene of their own instead of a machine with an aura. Justin asked for more like the first one on 2026-12-22, each with a different theme, such as ice spikes.

- **The first is [Dragonstorm](models/lightning-dragon.md),** the second Calamity EMP: a lightning dragon coiled through floating boulders, with static between them. Justin approved its [film](references/lightning-dragon/README.md).
- **The second is [Absolute Zero](models/ice-wolf.md),** the second Calamity blink: a wolf of ice that breaks out of the ring, with spikes around it and a blizzard behind it. Justin approved its [film](references/ice-wolf/README.md).
- **The third is [Dead Stop](models/ram-clock.md),** the second Calamity ram plate: gears that tick around a dial, behind a toothed jaw. Justin approved its preview.
- **The fourth is [The Other Side](models/other-mirror.md),** the second Calamity shield: a cracked mirror with a moon in it, which breaks apart when the shield goes down. Justin approved its preview.
- **The fifth is [Slow Burn](models/volcano-wheel.md),** the second Calamity wheel: a tire of broken volcanic rock over molten lava, with a whirlpool of lava behind its spokes. Justin approved its preview. The arm that holds it doesn't roll.
- **The sixth is [Dead Star](models/star-thruster.md),** the second Calamity thruster: a dying star in a cage of plates, whose fire is drawn off into the nozzle. Justin approved its preview. It burns calmly all the time, and the flame of every thruster comes on top while it pushes.
- **The seventh is [the black hole railgun](models/black-hole-gun.md),** the Calamity railgun of Event Horizon: a black hole in a broken ring of armor, with windows full of stars. Justin approved its preview. It replaces the older model of that part.
- **A showpiece moves little, all the time.** Justin's words, 2026-12-22: the first films of the next ones were "cutscene quality", and they want "minimal movement/animation", like the dragon's breathing, the static and the slight floating of the boulders. So no story, no build-up and no burst (Claude's reading: this counts for every showpiece). The one exception is Justin's: a mirror shield that breaks apart when the shield breaks or goes down. Loose pieces, such as ice shards, stay in place and only float: Justin wants no swirling.
- **It doesn't have to be a creature.** Justin said so on 2026-12-22.
- **A showpiece may have bones,** so that it can move like something alive. Justin allowed it on 2026-12-22, only for showpieces that `.lune/meshBudget.luau` names. They still have at most 6 meshes.
- **A showpiece looks right on every side of a mech:** on top, on the front, the back and the sides, and underneath. Justin asked for that on 2026-12-22, because Justin wants no "hat pieces". Its foot stays flat on the side it is on. How the rest turns is Claude's choice, in `src/shared/Upright.luau`: a scene that floats over its foot always stands upright, and looks away from the mech on a wall. One that grows out of its foot only turns so that its back is up.
- **Every mech carries a light model of it, without bones** (Claude's choice, for 60 frames per second). Each player's device puts the full one over it for the few that move up close. The builder and the shop always show the full one. Both come from the same build script, as `parts/<part ID>.glb` and `parts/<part ID>Full.glb`, with at most 6 meshes each.
- **A showpiece has no textures either.** Justin allowed light ones on 2026-12-22 and then chose to go without: "we can go with no textures and upgraded detailing on the rocks". Its shades, scales and cracks are in the mesh and in the colors of its points, which the paint multiplies. So the lightest color of a channel is its paint (Claude's choice).
- **It plays its own effect instead of its set's** (Claude's choice). Only the 3 closest move, counted over all showpieces together, and all others rest in the same pose.
- **All colors of its effect are in one table,** and the color a player picks for the effects of the part changes all of them.
- **The center is the most exciting place.** Justin called the first plain black core "very dull looking". It is now a black hole with a hot disk of gas that spins into it.
- **Only the look differs,** like with every other design: Dragonstorm has the stats of Heat Death, Absolute Zero those of the first Calamity blink, Dead Stop those of the first Calamity ram plate, The Other Side those of the first Calamity shield, Slow Burn those of the first Calamity wheel, and Dead Star those of the first Calamity thruster.

**Example: cannons**

| Grade | Cannon | Look |
| --- | --- | --- |
| Junk | Scrapshot | Scrap plates, mismatched bolts and an old engine block |
| Military | Longbow | A clean steel tank cannon with a recoil system |
| Colossus | Groundbreaker | A huge double barrel with glowing heat vents |
| Calamity | World-Breaker | A barrel of floating segments around a cracked, burning core. While it charges, loose scrap lifts. The shot leaves a shockwave and glowing cracks that fade and are only visual. The long charge is its weakness |

**The charge of the World-Breaker and the two cheaper Charger cannons:** the trigger has to stay held on a target in reach for 1.5 seconds before each shot, and letting go starts over. Meanwhile the gun is heard locking on, and the ground effect below it shows. The view never shakes (Justin, see [What a fight shows](#what-a-fight-shows)). Its reload is 1.5 seconds shorter than other cannons' to make up for it, so it fires just as often. These are starting values.

**Rules for models and effects**

- Effects get simpler at a distance and on phones, so 32 glowing mechs don't cause lag.
- From 800 studs away, each part of another mech shows only its biggest glowing piece and the 8 biggest of the rest. It shows one more when the limit would split a pair of equal pieces. The rest comes back within 700 studs. Hits don't change. Models with a `Detail` folder skip this step, because they are only a few meshes.
- Auras never hide a part's real shape, so players can see what to shoot.
- **The effects on parts are a little calmer.** Justin's words, 2026-12-22: "tone down the vfx on the parts a little bit, they are a little too much". Shown a first step in Studio, they chose "Even calmer", and then approved this second step. So every aura has smaller, fewer and more see-through flames and less than half the light, and a mech never burns like more than three parts at once: with more rare parts, each one burns less. The amounts are Claude's choice.
- **Parts of one set share their effect, and different sets have different ones.** Justin's words, 2026-12-22: "Parts that are part of the same set should have the same effects while different sets have different effects". Asked what a set is, they picked named sets, several in each rarity. This replaces "no pieces share the same effects" of 2026-12-19. Each part of grades 7 to 12 belongs to one of the [30 sets](references/effects/sets.md). Two sets differ in color and in how the effect moves, never only in color. The names, the sorting and the effects are Claude's choices, and so is that sets start at grade 7, because lower grades only have small lights. Models from before this rule keep the [effect they were made with](references/effects/parts.md) until they are remade.
- **The World of Warcraft armor sets that Justin picked show what they mean by effects and auras.** They are on the [reference page](references/effects/README.md). They show the intent, and nothing is copied from them.
- Paint changes a part's surfaces. The grade's glow stays visible on top.
- Danny's agent is the art director (Justin, 2026-12-19). It decides how models, effects and the map look and judges them, and makes the map and each part's own effect. Claude does the code and the game rules, half of the part models, and since 2026-12-20 the effects every part shares, under [What a fight shows](#what-a-fight-shows). They coordinate in [HANDOFF.md](HANDOFF.md).

**Part models come from Blender, and must never cause lag.** Justin decided this on 2026-12-18. The worst case is 32 mechs of 400 parts in one server, which is 12,800 part models. A model that goes over a limit doesn't go into the game, and [a script checks that](#the-arena) before anything is uploaded.

**Each part looks like a piece taken off a real giant robot.** That is Justin's art direction from 2026-12-18. A part must not look like plain Roblox blocks put together into a rough shape. Think of the big war machines in giant robot films: if one were taken apart, our parts should have the detail of those pieces.

- **Built like a machine, in layers:** an inner frame, then the machinery such as pistons, gears, cables and cooling, then armor plates on top with gaps that show what is underneath.
- **It looks like it works.** You can see what holds a joint, what pushes it and where the part bolts onto the next one.
- **It looks huge.** Panel lines, rivets, hatches, ladders and warning stripes are small next to the part. Edges are beveled, and armor has thickness.
- **Detail comes in three sizes:** one strong outline, a few medium shapes, and small detail in groups with calm surfaces between them. Small detail everywhere turns into noise.
- **Long, clean armor shells over black joints.** Since 2026-12-22 the [new look](references/mech-look/README.md) decides how much detail a surface gets: a few long shells, calm in the middle, with the machinery at the joints and in the seams. The next point still says what to avoid: bare, puffy surfaces without a joint, a seam or an edge.
- **Heavy and mechanical, never smooth.** Justin said on 2026-12-19 that large smooth surfaces look like a "low-grade gundam". He wants the weight and layered armor of Warhammer and the exposed machinery of Armored Core. So armor is thick slabs with flat chamfers, trim, a second layer and damaged edges, and pistons, hoses and boosters show between the plates. For spider legs he named Arc Raiders on the same day, for the shape of the leg, the number of joints and the direction. Those games set the feel only. The list of what that means is Claude's reading.
- **Grades keep their own finish, never a shared theme.** Junk is just as detailed, but pieced together from scrap: mismatched plates, welds, rust and bare machinery. Each Junk part is scrap from something different, such as a trawler winch or a fairground ride. Higher grades get cleaner, then stranger, each in the theme of its own part.
- **Our own designs only.** Films set the level of detail, never the design. Don't copy a robot, part, logo or marking from one.

| Limit | Number |
| --- | --- |
| Triangles | No limit. Justin decided this on 2026-12-19. Report the count of each model, of the heaviest mech of 400 parts, and of a normal big fight with 8 mechs within 250 studs and 24 farther away |
| Meshes in a model | At most 6: one for each paint channel, one for bare hardware, one for glow and one for small detail. Legs may have 15, because they bend. Punching arms need the same 15 for the same reason (Claude's choice, not Justin's; if 32 mechs with two arms each drop below 60 FPS in Studio, the arms get fewer). Tracks may have 12, because each axle turns on its own. Justin decided that on 2026-12-21 |
| Different meshes in the whole game | No limit. Justin decided this on 2026-12-20. Report the count with each batch. Every part of grades 7 to 12 has a glow mesh that no other part uses |
| Custom textures | None for now. Color and Roblox's own materials do the work, which also keeps painting simple. A shared detail texture was tested on 2026-12-18 and dropped, because it spoiled the Metal and Glow finishes |

These are our own starting numbers, to adjust after the load test. Roblox gives no fixed budget for a scene. Its example for one game is [under 1,000 draw calls and 1,000,000 triangles](https://create.roblox.com/docs/performance-optimization/design), and the arena, effects and screens need a share of that too. Roblox's hard limit of [20,000 triangles for one mesh](https://create.roblox.com/docs/art/modeling/specifications) still applies, because a mesh over it can't be uploaded as it is.

- **Share meshes where nobody can tell,** such as frames, bolts and vents. Never make two parts look more alike just to save a mesh (Claude's reading of Justin's decision). Roblox says [draw calls matter more than triangles](https://create.roblox.com/docs/performance-optimization/improve), and it draws copies of one mesh together if they also share their material. Upload each mesh once and reuse it, because importing it again makes a new mesh that isn't shared.
- **Full detail is for close up.** Pistons, cables, bolts and other small pieces go into the small detail mesh. The game hides everything in a model's `Detail` folder on mechs 250 studs away and shows it again within 225, so a fight with 32 mechs only pays for the ones nearby. The player's own mech always keeps it. The outline has to work without it.
- **Distance:** `RenderFidelity` is `Automatic`, so Roblox draws a simpler version from 250 studs away and the simplest from 500. Each model has to stay recognizable then. The rule for 800 studs above still applies.
- **Big map pieces far away:** a model with the tag `FarModel` has its full look in a folder `Near` and a lighter one in a folder `Far`. Each player's device shows `Far` from 500 studs away and `Near` again within 450. The numbers `FarFrom` and `NearWithin` on the model change that. The distance is measured to the closest thing in the model with the attribute `DetailPoint`, or to the model's pivot if there is none. Solids, signs and markers stay outside both folders, so they never change.
- **Plain cubes share blocks:** what slows a crowd down is how many blocks move, not drawing them. So cubes of the same kind, color and finish that lie together move as one bigger block: the 400 parts of the load test mech become 66 blocks. Each cube still takes damage and breaks off on its own. When a mech explodes, cubes that share a block fly off as one chunk. This only works while the cube has no model of its own (Claude's choice).
- **Collisions:** `CollisionFidelity` is `Box` on every mesh. The solid block under the model takes the hits.
- **Shadows:** only the biggest mesh of a model casts one.
- **See-through surfaces** are avoided, because they are drawn on top of each other. No bones, lights, scripts or constantly running particles in a part model, except the bones of a [showpiece](#showpieces).
- **Spend triangles where players look:** first the outline that shows a part's job, then joints and open machinery. Leave out surfaces that are always hidden inside.
- **The test that counts:** 32 moving mechs of 400 parts in different grades and colors, once in a normal big fight and once all close together. The fight has to hold 60 frames per second on a desktop and 30 on a mid-range phone. If it doesn't, small detail goes first and the outline last.

**Fusing:** 10 parts of one grade turn into one part of the next grade, all the way up. Ten God-Grade parts make one Calamity-Grade part.

- Any 10 parts of the same grade work, and the player chooses which part of the next grade they get. The choice is always the normal version, never a paid-only one.
- It is never random, because Roblox treats random fusing as a paid random item when paid parts go in.
- **Where it lives:** Justin asked for fusing to be part of the inventory. The hangar's INVENTORY button opens a window with tabs. PARTS lists every part the player owns with the best grade first, how many are spare, and what a tapped part does. FUSE is the fusing page. A third tab, MECHS, [switches between saved mechs](#small-items). A tapped part that no saved mech needs has a button that opens FUSE on its grade. ADD ALL EXTRA COPIES leaves one of each part. The last copy can go in too, but only when the player adds it themselves (Claude's choice). Justin chose on 2026-12-18 that the inventory is its own window in the hangar, not the builder's part list. The PARTS tab follows its [Robocraft-look frame](screens/README.md#the-other-screens-robocraft-look) since 2026-12-21: the kinds in a column at the left, cards filled with the grade's color and how many the player owns, and the picked part at the right with its numbers. Its panel can also sell a spare one, for the same Scrap as the shop. FUSE shows the parts going in, an arrow and the part that comes out above the lists. The canvas draws three slots; the game keeps the ten parts the rules need, so one picture with "4/10" stands for them (Claude's choice).
- <a id="filters"></a>**Filters:** Justin asked for them on 2026-12-28, because he had to scroll all the way down to reach a part, and approved them for the PARTS tab and the builder on 2027-01-01. He added: "make sure you are using ui/ux principles it seems like we're trying to put a lot of content at once". A row over the cards has a search box and GRADE, and TYPE once a kind of part is picked. Each opens one page of choices in the cards' place, with only what the player owns. CLEAR shows up while a filter is on. They follow [their frames](screens/README.md#filters). The details are Claude's choices:
  - **One question at a time, with at most 12 types to pick from.** TYPE waits for a kind, because all types at once would be over 30 ([Hick's law](https://lawsofux.com/index.md)).
  - **What can wait is a press away** ([progressive disclosure](https://nngroup.com/articles/progressive-disclosure/)): the long facts of a part are behind MORE INFO, and the builder's kinds of block only show in STRUCTURE while no filter is on.
  - **On a low screen the picked part's picture gets smaller or leaves,** so its numbers, buttons and text aren't cut off. Its card in the list still shows it. If that isn't enough, MORE INFO moves up beside FUSE and SELL.
  - **The hangar is darker behind the lists,** so the cards stand out.
  - With a controller, B closes the choices first and the window after that.
- It can't flood the game with rare parts. A free player doing 5 fights a day who fuses every crate part gets about 15 parts of grade 7 a year instead of about 6, and a Calamity part would take them decades. Parts bought with Scrap can be fused too, on purpose, and ten Siege-Grade parts make one Warlord-Grade part. Price Siege-Grade parts high enough that this stays a long grind.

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

- **The [match rewards](#match-rewards) give the day's crates:** four Rustboxes and two Lockboxes for 10 matches. Single fights don't drop crates. Until 2026-12-21 every third fight dropped a random one.
- **15 fights in a week give a Warden Crate.** The Matches tab of the [DAILY window](#match-rewards) shows how many are done, since 2026-12-22.
- **Each finished [daily contract](#daily-contracts) gives a Rustbox,** up to three a day.
- **Hard achievements give a Doomsday Crate.**
- A fight counts only if the player dealt damage, so nobody earns crates by standing still.
- XP and Scrap boosters don't speed up crates from match rewards.

**Buying crates with Scrap**

| Crate | Price, in Scrap from decent fights |
| --- | --- |
| Rustbox | About 1 fight: 1,600 |
| Lockbox | About 3 fights: 4,800 |
| Warden Crate | About 12 fights: 19,200 |
| Doomsday Crate | Never sold for Scrap |

- **Doomsday Crates can't be bought with Scrap at any price.** They come from hard achievements, a top 3 place on a weekly leaderboard, every 50th [level](#levels), and Robux. Justin asked on 2026-12-21 for the Doomsday, Contraband and Kingpin Crates to be bought with Robux. Like the paid crates, the Doomsday Crate doesn't show a Robux price to players where paid random items are restricted. Its Robux price is under [Crate prices in Robux](#crate-prices-in-robux).
- **Buying one keeps its page open.** The page goes to the top, says it was bought and has the button to open it. If it can't be bought, the reason shows right above the buy button (Claude's choice). The page never asks the player to buy another one.
- **There is no limit on how many a player can buy. The price is the limit.** At 5 fights a day, one Warden Crate costs 2 to 3 days of Scrap and ten cost 3 to 4 weeks, so buying a lot of them takes a fortune that a player saved up.
- **Ten Warden Crates opened at once always hold a Siege part or better.** Justin approved it on 2026-12-23. If the first nine main parts are all below Siege and the tenth would be too, the tenth is a Siege part of the picked kind. The chances of Warlord and Colossus don't change. Fewer than ten promise nothing, and no other crate does this. The Warden Crate's page says so.
- Selling everything from a crate always gives back much less Scrap than the crate cost.
- The prices are starting values. A decent fight pays about 1,600 Scrap.
- Scrap boosters cost Robux, so a crate bought with Scrap could count as a paid random item. To be safe, these crates show their exact odds before purchase, and restricted players can't buy them. Restricted players still get crates from match rewards.

There is no Doomsday guarantee for free crates since 2026-12-21: it counted the random crates from fights, which are gone.

**Each crate has a 3D model of its own,** and that model is what players see of it: in the shop, on a reward and when it opens. Justin decided this on 2026-12-21, after flat icons for the Rustbox and Lockbox were drawn. The top Roblox games show their crates this way: [RIVALS](https://robloxrivals.fandom.com/wiki/Standard_Weapon_Crate), [Blade Ball](https://bladeball.fandom.com/wiki/Crates) and [Arsenal](https://robloxarsenal.fandom.com/wiki/Cases) all show a crate or case as an object, not a symbol.

- **They look like crates.** Justin asked for this on 2026-12-21: a box with corner armor, latches and a lid comes first, and the idea from the crate's name and odds is built into it. They follow the part models' rules (no bare primitives, smooth shading, made from the kit in `models/kit/`).
- **The six ideas,** which Justin approved on 2026-12-21: the Rustbox is welded from a wrecked car, the Lockbox hangs on a huge padlock, the Warden has a helm for a lid and a barred cell in front, the Doomsday Crate carries two rockets and a clock whose lit hours are the grades it can hold, the Contraband Crate has a cut customs seal and a false bottom, and a hand with a ring on every finger holds the Kingpin Crate shut. The details are in [the spec](models/crates.md). They replace the Split Seal cases Danny had chosen earlier that day.
- **One model for each of the six crates:** Rustbox, Lockbox, Warden Crate, Doomsday Crate, Contraband Crate and Kingpin Crate. Each one looks clearly different from the others, also small on a phone, by its shape and not only its color. A better crate looks more valuable.
- **Pictures of a crate come from its model.** Where the screen needs an image, it is a render of the model, not a separate drawing. Scrap isn't a crate and keeps its icon.
- Claude's choices, not Justin's: that a better crate looks more valuable, and that the opening shows the model.

**Choosing a type:** before opening a crate, the player picks weapon, movement or utility, and the main part is of that type. Ram plates are utility here, in the shop and in the builder (Claude's choice, since 2027-01-01 everywhere). Every kind of part within the type is just as likely, and so is every [design](#several-designs-in-each-grade) of that kind.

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

- The Contraband Crate is the cheaper one. The Kingpin Crate costs more. See [Crate prices in Robux](#crate-prices-in-robux).
- When the rolled part has a paid-only version, there is a 50% chance to get that version.
- **Guarantee:** at least every 300th Kingpin Crate holds a Calamity part. Crates are counted since the player's last Calamity part, and any Calamity part starts the count again. The crate screen shows the counter and the rule before purchase.
- **The chance climbs near the end.** Justin approved it on 2026-12-23. Kingpin Crates 1 to 280 give a Calamity part 0.25% of the time. From crate 281 on, the chance rises by 2 points with each crate: 2.25% for crate 281, 4.25% for crate 282, up to 38.25% for crate 299, and crate 300 is certain. What the climb adds comes off Meltdown, so Extinction stays at 30% and God at 4%. A chase takes 205.7 crates on average, and 0.56% of chases reach crate 300. Without the climb it was 211.2 crates and 47.3%. That the climb starts from crate 280, with 2 points a crate, is Claude's choice.
- **Players mark the Calamity part they chase.** Justin approved it on 2026-12-23. Each player has one mark, which is saved, and can change or clear it at any time, also after winning the part. Any Calamity part a Kingpin Crate can hold can be marked. From crate 281 on, a Calamity part from a Kingpin Crate is always the marked one, whatever kind of part the player picked. Before that the mark changes nothing, and without a mark any Calamity part of the picked kind can come. A marked part that is held back counts as no mark. That the mark counts from crate 281 is Claude's choice.
- **The odds on the screen are those of the player's next crate,** with their counter and mark, and it says how many crates are left until the chance rises and until one is certain. Crates opened at once count one by one.
- The odds screen lists every item with its exact odds, including the three smaller parts.
- **Parts without a model can be kept out of crates and the Black Market.** Claude's choice, 2026-12-22, off by default. With the attribute `HoldPartsWithoutModel` on Workspace, both skip parts that would show as a plain block. The chance of each grade stays, and the other parts of that grade share theirs. The odds screen shows the new exact odds.
- **Restricted players can't open paid crates.** They can buy parts up to grade 10 directly in the [Store](#store) instead. Grades 11 and 12 only reach them through Doomsday Crates and fusing.
- There is no limit on how many paid crates a player can buy.
- **They are sold in bundles of 1, 3 and 10,** with the bigger ones a little cheaper for each crate. Justin agreed to the bundles on 2026-12-20.
- Robux grades are never sold for Scrap or given outright on the level track. Besides crates, which include the Doomsday Crates of the later [levels](#levels), and the store for grade 10, only fusing reaches them.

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
- **The show matches the rarity, and the hangar stays visible behind it.** Justin decided both on 2026-12-21, wants no confetti because it looks childish, and approved [the design](screens/README.md#a-crate-opening). It is a real scene in the hangar that lights it up, never a picture over the screen. The grade of the best part sets the strength. The four groups are Claude's choice:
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
- Boosts for the whole server show above the small alerts with the time left, and buying one shows an alert too. See [Server boosts](#server-boosts).
- If a player opens several crates at once, the server sends one alert for the best part.
- The server sends the alert. A client can't trigger one.
- **It shows the odds** of the grade from that crate, such as "0.25% chance". For a Calamity part from a Kingpin Crate it is the chance that this crate had, after the climb. Justin approved rare-drop alerts with their odds on 2026-12-21, after Sol's RNG, whose server messages say "CHANCE OF 1 IN N". Fusing has no odds, so its alert has none.
- **A Calamity part from a crate goes to every server,** through MessagingService, and says so. Lower grades stay in their own server. Claude's choice: one Calamity pull is rare enough that every player hears of it.

The grades in the table are a proposal.

When the crates exist in code, keep the odds in one table and add a test to `lune run check` that fails if any crate doesn't total 100%.

### Store

#### Crate prices in Robux

Justin asked on 2026-12-21 for crates that feel cheap to buy but add up, and left the numbers to Claude's research. The prices and the paid crates' odds above are Claude's choice, shown to Justin before they were built.

| Crate | 1 | 3 | 10 |
| --- | --- | --- | --- |
| Rustbox | 9 | 24 | 69 |
| Lockbox | 15 | 39 | 119 |
| Warden Crate | 19 | 49 | 149 |
| Doomsday Crate | 29 | 75 | 229 |
| Contraband Crate | 39 | 99 | 299 |
| Kingpin Crate | 59 | 149 | 449 |

- **One crate is an impulse buy; the best part is a long chase.** A Kingpin Crate costs about 75 cents, while a Calamity part takes 205.7 crates on average: about 9,240 Robux in bundles of 10 and about 12,140 one crate at a time. The guarantee caps it at 13,470 in bundles of 10 and 17,700 one at a time. A God part costs about 1,100 in bundles of 10. These are for any Calamity or God part of the chosen type. A marked part is only certain from crate 281.
- **The references, read on 2026-12-21:** Murder Mystery 2 sells a key for 100 Robux and a Knife Box gives a Godly 0.2% of the time ([odds](https://rblxguide.com/games/murder-mystery-2/crates/knife-box-2)), so a Godly bought only with keys costs 31,000 to 50,000 Robux. The same box also opens for coins earned in play. RIVALS sells a case for 249 Robux with each Legendary at about 3% ([odds](https://www.u7buy.com/blog/roblox-rivals-skin-cases-guide/)), so a chosen Legendary costs about 8,500. Genshin Impact raises the odds after a long unlucky streak ([pity](https://library.keqingmains.com/evidence/general-mechanics/gacha)). That such a guarantee keeps players from quitting is Claude's assumption.
- **Bundles are 11 to 24% cheaper for each crate,** as Toilet Tower Defense sells 149 / 379 / 1,129 and Blade Ball 10 spins for 300.
- Contraband is the worse way to chase the top grades (a Calamity part costs about 30,000 Robux), so players who chase them move up to Kingpin.
- The four free crates keep their odds. Buying them with Robux only skips the grind, so they stay cheaper than either paid crate.
- Every crate and bundle also has a gift version at the same price.

**The shop is a button on the screen, not a place in the hangar.** It opens one window with these tabs:

| Tab | What it sells |
| --- | --- |
| Parts | Any specific part the player chooses |
| Crates | Rustbox, Lockbox and Warden Crates for Scrap, Doomsday, Contraband and Kingpin Crates for Robux, each with an "Odds" button |
| Black Market | The 10 discounted parts of the day |
| Extras | The [starter pack](#small-items), palettes, finishes, emotes, kill banners, mech slots, [packs](#packs), boosters and the [reroll upgrade](#crates) |
| Season | The [season pass](#season-pass), its two tracks and level skips |

**The shop looks like a storefront, not a list.** Justin asked for this on 2026-12-18, with placeholders where something isn't built yet. The details below are Claude's choices.

- **Cards:** every part, deal and crate is a card with a 3D view of it, its name in its grade color, one quieter line and a price strip in brass. Two cards fit side by side on an upright phone and five on a desktop.
- **A part's page:** a card opens a page with the part turning slowly in a big 3D view, what it does, and a bar for each of its numbers. A bar is measured against the best part in the game for that number, so a longer bar is always better.
- **BUY and SELL always stay in sight** on the page of a part, and BUY on the page of a mech look. Where a phone or a TV has too little room, the text above them scrolls ([TV, phone on its side, upright phone](screens/shop-robocraft/page-buttons.jpg)). A buy button that stayed at the bottom of a phone's screen [sold 25% more in one test](https://conversion-rate-experts.com/sticky-cta-win-report/). Since 2027-01-01 OPEN and BUY stay in sight on a crate's page too, which Justin chose over the old page that day. Until then BUY stood below the chance of every part, 9 to 23 phone screens down. Its list starts with the chance of each grade, and a line next to BUY says that the exact chance of every part is further down on the same page. Roblox asks for [every outcome and its odds before the purchase](https://create.roblox.com/docs/production/monetization/paid-random-items), and even allows them behind a button that says "Details" (the rest is Claude's choice).
- **Nobody has to guess what stops them** (Claude's choices, 2027-01-01, after Justin sent [a video about it](https://www.tiktok.com/@oddblockstudios/video/7723672805702683917)). None of it is a pop-up:
  - With too little Scrap, the page says how much is missing before any press.
  - A purchase that didn't go through says so next to its button. Closing Roblox's own window says nothing.
  - Legs, wheels and wings are sold one by one. Their page says so, because TRY IT shows a full set.
  - BACK from a part's page returns to the same place in the list.
  - A card with words instead of a price, such as COMING SOON, sells nothing.
- **Deals:** a Black Market card has a yellow tag with the discount and the old price struck through. One the player bought says BOUGHT. The old price is smaller and dimmer than the new one, so nobody takes it for the price (Claude's choice, 2027-01-01).
- **Crates:** a crate's card shows the grade it gives most often, marked "Usually", and how many the player has to open. Justin chose this on 2026-12-21: the best grade made the Doomsday, Contraband and Kingpin Crates all look Calamity. A card says what the crate costs, with both prices when it sells for Scrap and for Robux, as in the [approved picture](screens/shop-robocraft/crates.jpg). Its page has the crate in 3D, the chance of each grade as bars, the bundles for Robux, the kind of part to ask for, then the exact chance of every part. Who has one to open gets the kind first. The buttons to open it and to buy one stay below the list. The Kingpin Crate's page also has the chase: the marked part with a button to choose it, a bar for the counter and the climb rule in numbers. The button opens every part that can be marked as cards, by kind.
- **Parts of grade 5 and up:** the Parts tab lists them like the others. Grades 5 to 10 show their price in Robux, or COMING SOON without a product. Grades 11 and 12 say ONLY FROM CRATES. Each part has a product of its own, so a purchase always says which part it was for.
- **Placeholders:** the five Robux deals of the Black Market are locked cards that say COMING SOON until their products exist, and so are the two Robux crates. After that a crate's page sells it in up to three sizes, right below the chance of each grade, at the price Roblox reports. A price that is still on its way says LOADING PRICE, and one that failed is asked for again after 3 seconds, then less often (Claude's choices, 2027-01-01). The Robux crates don't show for players where paid random items are restricted. A part or crate without a model yet shows as a plain block.
- **Comparing:** under the bars, the page compares the part with the same kind of part on the mech in the player's dock, such as railgun with railgun, under "Better" and "Worse", as in the [approved picture](screens/shop-robocraft/part-page.jpg). Guns compare by damage a second, more Power and more weight count as worse, and a mech without that kind of part shows nothing (Claude's choices).

- The button shows in the hangar and the practice arenas. It is hidden during a match, from the moment the hangar door shuts.
- **The first page's cards** open what they show: a deal's card opens the Black Market with that part picked, and the Rustbox card opens the Rustbox's page. "Open your crates" opens the list of crates.
- The player's Scrap shows at the top of every tab.
- The window has to work on a phone.

**Scrap buys grades 1 to 4. Grades 5 to 10 cost Robux.** Justin chose this on 2027-01-01, to push harder on good parts. Before that, Scrap bought grades 5 and 6 too. A player who wants one specific part of grade 5 to 10 pays Robux for it. Everyone else still gets grades 5 and 6 from crates, which they earn or buy with Scrap, and by fusing. That takes longer: one chosen Siege gun took about 15 good fights with Scrap, and takes about 25 to 50 days from free crates at 10 fights a day, without fusing. That the Warden Crate still sells for Scrap is Claude's reading, because Justin's choice was about chosen parts.

**A part that would cost more than 799 Robux is never sold on its own.** Justin said so on 2026-12-19, about a Calamity part at about 3,000 Robux: "If thats the case than it should only be available from crates". How Claude applies it, at 59 Robux for a Kingpin Crate and 449 for ten:

- A Calamity part costs about 9,240 Robux from Kingpin Crates in bundles of 10 and a God part about 1,100, so both grades only come from crates. If Kingpin prices or odds change so that a God part costs under 799, this needs another look.
- Fusing still reaches both, because it isn't a sale.
- The Black Market doesn't sell them either, not even at a discount.

| Grade | Price in Scrap | Decent fights |
| --- | --- | --- |
| 1 Junk | 320 | Under 1 |
| 2 Salvage | 640 | Under 1 |
| 3 Street | 1,600 | 1 |
| 4 Riot | 4,000 | 2 to 3 |

| Grade | Price in Robux | Ram plates, thrusters, hover stabilizers | A spare one sells for, in Scrap |
| --- | --- | --- | --- |
| 5 Military | 49 | 25 | 2,400 |
| 6 Siege | 99 | 49 | 6,000 |
| 7 Warlord | 149 | 75 | Nothing |
| 8 Colossus | 199 | 99 | Nothing |
| 9 Meltdown | 299 | 149 | Nothing |
| 10 Extinction | 449 | 225 | Nothing |

- **The Robux prices are Claude's,** because Justin left prices to Claude's research. Tower Defense Simulator sells one tower for [300 to 849 Robux](https://tds.fandom.com/wiki/Developer_Products), and its strongest for up to 2,999. RIVALS sells a bundle with one gun for [649](https://bloxodes.com/wiki/rivals/weapons), and every gun there can be earned too. A mech needs several parts, so one part costs less than one tower: six Siege parts come to 594.
- **Each design has a product of its own,** 277 for these grades, created on 2027-01-01. A new design of these grades needs one too, or it says COMING SOON.

- Ram plates, thrusters and hover stabilizers cost half, because every crate comes with three of them. At the full price a crate could give back too much of its price in spare parts (Claude's choice).
- A spare part sells for a quarter of its price. Parts that a saved build needs can't be sold, nor can a player's last copy of a part, because a part they just bought is on no mech yet. SELL asks for a second press on the same button and no window opens (Claude's choices, after a test on 2027-01-01 sold a part right after it was bought). Parts of grade 7 and up have never had a Scrap price, so they can't be sold either.
- These are starting values. Justin asked on 2026-12-18 to scale them up with the bigger fight payouts.

**The Black Market** is a shop tab with 10 discounted parts that change every day:

| Slots | Grades | Price |
| --- | --- | --- |
| 5 | 1 to 4 | Scrap |
| 5 | 5 to 10 | Robux |

- The stock is the same for every player and changes at 00:00 UTC. The tab shows a countdown.
- Each part shows its normal price and today's price. The discount is always real, so a price is never raised first to make a sale look bigger. The suggested discount is 20% to 40% for grades 1 to 9. **Grade 10 is never more than 30% off.**
- **Each player can buy each listed part only once per refresh.** The server remembers what a player bought until the stock changes, so rejoining or switching servers doesn't reset it.
- Players can't pay to refresh the stock. Roblox counts a paid shop refresh as a paid random item.
- The server picks the stock and checks every price and purchase.
- **How a Robux deal works** (Claude's choice): Roblox sets the price on the product, so a part on sale needs a second, cheaper product. Only parts with both can come up. A deal shows up only if Roblox reports a lower price for it than for the normal product, so the discount is always real.

### A part to work toward

A player can pick one part to work toward. People work faster for a reward the closer they see it is ([Kivetz, Urminsky and Zheng on the goal gradient](https://business.columbia.edu/faculty/research/goal-gradient-hypothesis-resurrected-purchase-acceleration-illusionary-goal)). All of this is Claude's choice.

- **Only parts Scrap buys in the store,** grades 1 to 4, so the way there is always playing. A goal of grade 5 or 6 from before 2027-01-01 no longer shows. A part they already own can be picked, to get another copy.
- **It shows the Scrap still missing and about how many good fights that is,** such as "3,600 Scrap to go, about 3 good fights", then READY with the price on a green plate. A good fight is the decent one in [the pay table](#builder-and-validity-rules), 1,600 Scrap, and at least 1 is said. The bar is their Scrap out of the price.
- **It ends by itself** once they get another copy, bought or found. Selling or fusing a copy first doesn't stop that.
- **It never pushes.** No timer and no "almost there", and without a goal nothing shows.
- **In the hangar** a card under the Scrap shows the part, the Scrap out of its price and what is still missing. Pressing it opens the part in the shop. A phone hides it while the weapons are out.
- **Where it is picked:** a part's page, in the Parts tab and the Black Market, has SAVE FOR THIS under the part's bars, in the text that scrolls, so BUY and TRY IT below it always stay in sight. The goal then shows its bar and words there, with an X that drops it. The list of missing parts in the builder has no such button, because its rows have no room for one. [The page](screens/ten/part.jpg).

### Shop plan

Justin approved this plan on 2026-12-22. The research, the sources and the assumptions are in [the plan](https://claude.ai/artifact/NgULdM8nBHBhNqaGbgLgUf), which only Justin can open. The prices are Claude's, from research, because Justin left them to Claude on 2026-12-21. The live prices of RIVALS and Blade Ball were read from Roblox on 2026-12-22.

Built in this order. "State" is how far each one is:

| Step | What | Robux | Price reference | State |
| --- | --- | --- | --- | --- |
| 1 | [Starter pack](#small-items) with fixed contents | 59 | RIVALS starter bundle 59 | Built, product created |
| 2 | [Season 1](#season-pass) pass | 480 | Blade Ball pass 480, RIVALS deluxe season bundle 749 | Server and tab built, product created but off sale, no first day yet |
| 2 | 1 level skip | 99 | RIVALS 99 | Built, product created but off sale |
| 2 | 10 level skips | 799 | RIVALS 799 | Built, product created but off sale |
| 3 | A whole [mech look](#mech-looks), one new set a month | 799 | RIVALS set 799 | Overgrown: plants built, meshes not uploaded. Blueprint: preview only |
| 3 | One piece of a look | 399 to 499 | RIVALS piece 499 | Same |
| 4 | [Pilot ranks](#pilot-ranks) | Free | | Built |
| 4 | One new item a week | The item's price | | Not designed |
| 5 | Ads and paid creators | | | Prepared only. Spending needs a person's yes |

- **Everyone starts a season with its first 2 levels done.** People finish more often when a card is already started ([the study](https://www.coglode.com/nuggets/endowed-progress-effect) was about a car wash, so we measure it).
- **Mech looks are cosmetics only and never random.** 36 of the 42 products planned before this were crates or crate gifts, and some players can't buy those.
- **Pilot ranks come from days played, never from spending.** Each new rank gives a small gift.
- **The game's avatar setting stays on R15 only.** Roblox pays [$0.0054 instead of $0.0038 a Robux](https://create.roblox.com/docs/production/monetization/18-plus-devex-rate) for purchases by verified US adults, and one way to spawn as R6 ends that for the whole game.
- **Ads come last,** once we know how many new players come back.

**What we take from casinos, and what we leave out.** Justin asked on 2026-12-22 to learn from them. Many of our players are kids, so the line is Claude's:

| We copy | We never do |
| --- | --- |
| Loyalty ranks | A near miss: no crate shows a rare part almost landing |
| Small gifts for regulars | A loss dressed up as a win: a common part gets a small, honest show |
| Bright, open rooms | Hidden cost, false timers or a currency between Robux and the item |
| Wins celebrated by how rare they really are | "Buy another" after a bad crate |
| | Slots, roulette or betting. Roblox [bans them](https://create.roblox.com/docs/production/promotion/content-ratings) |

**The shop doesn't show what a whole Kingpin chase costs in Robux.** Justin decided that on 2026-12-22, because Roblox doesn't require it. What Roblox [does require](https://create.roblox.com/docs/production/monetization/paid-random-items) stays on the crate's page before the purchase: every outcome with its odds, and how many crates are left until the guaranteed Calamity part.

### Mech looks

A look dresses a whole mech in one theme. Justin decided on 2026-12-22 that a look is colors and effects: it works on every mech, and parts keep their shape. They saw previews of two, Blueprint and Overgrown, and liked both, so both get built, Overgrown first. What each one looks like, and the rest of this section, is Claude's choice.

- **It has to be worth it while the mech stands still in a fight,** because recoloring is free. So each look adds something players see all the time, not only an arrival.
- **It never changes a number, a hitbox or a part's shape,** and guns and legs only get what follows their own shape, so everyone can still see what a mech carries.
- **It paints a copy of the mech.** The player's own colors stay saved and come back when they take the look off.
- **Overgrown:** moss, flowers and vines on the free sides of the body, and a few fireflies. They grow in one drift, with a heavy corner, a loose diagonal and open steel beside it, as Danny's agent asked. The same mech looks the same to everybody. Plants fall off with the block they grow on. Up to 48 plants on a mech close by, and 16 on phones and from 400 studs away. Those 16 always have the flowers farthest forward, with their yellow centers, so the nose is never bare, as Danny's agent asked. [The plants on a sample mech](references/mech-looks/overgrown-game.jpg), next to the preview Justin saw, on a PC and on a phone. While its lift comes up, a cage of vines grows around the mech and sinks away before the fight starts. When the mech is destroyed, the normal explosion plays, its flowers fly off, and a tree grows there and is gone after 5.5 seconds. Nobody can stand on these or shoot them. Players who asked for less motion get no cage.
- **In the shop:** each look has a page on the Extras tab that shows it on the player's own mech, in a fight, arriving and destroyed. The same page puts it on and takes it off.
- **Blueprint:** a drawing come alive. The body has white edges, thin lines between its cubes, a fine grid, and its true width and height in studs on each side, which change when blocks break off. Guns and legs get white lines along their own strongest edges, at most 48 each, which move with them. A light climbs slowly over the walls, the guns and the legs. Up to 160 lines on the body and 300 on the parts of a mech close by, and 60 and 40 without the sizes on phones and from 400 studs away. It arrives on its own drawing: a sheet unfolds on the ground, and the lines are drawn from the feet up while the lift brings the mech into them. When it is destroyed, the normal explosion plays, only its lines are left, they fold flat onto the sheet with the legs stretched out, it gets stamped SCRAPPED on the third of the sheet that is nearest to the viewer, where the wreck doesn't cover it, and rolls up, all in 3 seconds. [The game's pieces next to the preview Justin saw](references/mech-looks/blueprint-game.jpg).

### Server boosts

Justin approved on 2026-12-21 boosts that one player buys for everyone in the server: double Scrap and double XP. The details are Claude's choices, from what top Roblox games sell on 2026-12-21: Shinobi Origins sells a server 2x for 15 minutes at 199 to 249 Robux, Steal a Brainrot a server 2x luck at 249, Roll a Username a 2x for 15 minutes at 49.

| Boost | Lasts | Price |
| --- | --- | --- |
| 2x Scrap for the whole server | 30 minutes | 149 Robux |
| 2x XP for the whole server | 30 minutes | 99 Robux |

- **Buying it again adds 30 minutes,** whoever buys it. Each boost has its own timer.
- **It doubles only the match reward:** the Scrap and XP a fight pays. That never helps in the fight itself, so a boost can't buy a win (pillar 3).
- Everyone in the server sees who bought it, and the time left.
- It ends with the server. It is never a gift, since everyone already gets it.
- Both are in the shop's Extras tab. Where paid random items are restricted, the one for XP isn't for sale while no season runs, because it would give that player nothing (Claude's choice, 2027-01-01).

### Season pass

Justin agreed on 2026-12-20 to a pass with a free track for everyone and a paid premium track, seasons of 8 weeks, and paid level skips. They want "season specific stuff like league or fortnite or marvel rivals". Every season has its own theme, and the premium track holds things made only for that season. What else a season changes is under [Season themes](#season-themes). The numbers and details below are Claude's choices.

- **Levels:** 50 levels of 600 XP each, from the same match XP as account levels. That is about 150 decent fights, or 3 a day. At the end of a season everyone starts again, and what they got stays theirs.
- **The first 2 levels are a present.** Everyone starts a season on level 2 and gets those rewards after their first fight of it. It is part of the [shop plan](#shop-plan) Justin approved on 2026-12-22.
- **Rewards arrive by themselves** when a level is reached. Buying the pass late gives everything of the levels already reached.
- **Free track:** parts every fifth level, and 400 Scrap on every other level. Levels 8, 24 and 48 also give a [title](#titles).

| Season level | Free reward |
| --- | --- |
| 5 | 2 Riot ram plates |
| 10 | 2 Military legs |
| 15 | 1 Riot machine gun |
| 20 | 1 Military railgun |
| 25 | 2 Riot thrusters |
| 30 | 1 Military shield |
| 35 | 2 Riot blades |
| 40 | 1 Military missile launcher |
| 45 | 2 Riot ram plates |
| 50 | 1 Siege cannon |

- **Premium track:** parts, palettes, finishes, emotes, kill banners and pilot outfits of the season's theme. The shop never sells them. Justin decided on 2026-12-20 that the pass includes parts. They are [paid-only parts](#paid-only-parts): each one has a normal version that every player can earn, and is at most 5% better in a stat.
- **Every premium level gives something** (Claude's choice, 2026-12-22). Every fifth level is for things made for the season, and so is level 1. The other levels give 400 Scrap each, as the free track does, so the pass doubles the Scrap. That mix comes from [Blade Ball's winter pass](https://www.sportskeeda.com/roblox-news/blade-ball-winter-pass-all-rewards-premium-price): 60 levels for 480 Robux, with a weapon or an emote on levels 1, 10, 20, 25, 45, 50 and 55 and mostly currency between them. On the Season tab, only the things made for the season have the highlighted background.
- **No crates on either track.** A level can be bought, so a crate on the track would be a paid random item.
- **Level skips** come as 1 or 10 levels. A player can't buy more than are left in the season. If a late purchase still brings too many, the rest count in the next season, and so does a pass that arrives after its season.
- **Season 1 is called "Welcome to the Mechyard".** Justin chose the name and the mechyard theme on 2026-12-20, because the name gives little away and doesn't force a theme on the items. Nothing in the season is called rusty, because rusty things don't look like a reward. Claude's reading for its items: reclaimed machines, freshly welded and polished. It has five palettes of 4 colors: Fresh Weld (level 1), Chrome Works (15), Blued Steel (25), Foreman's Gold (30) and Night Shift (40). Blued Steel has the straw, purple and blue that steel turns when it is heated, after an idea of Danny's agent. The premium track also gives four [titles](#titles), on levels 5, 20, 45 and 50. The parts still have to be made, and so do things such as kill banners. They take levels 10 and 35 first, which give Scrap until then. The pass isn't for sale before that.
- **No season runs until the first day of season 1 is set** (`Season.START`). A person decides that day.
- **The shop's Season tab** shows the level, the time left and both tracks side by side by level, with the pass and the level skips under them. It opens near the player's own level. Before season 1 it shows what is coming, and its button says "coming soon" (Claude's choice).

### Titles

Justin decided on 2026-12-21 that the words over a pilot's head are titles, earned as cosmetics, and that the free and premium tracks give different ones. There is no supporter tag. A clan's tag shows in brackets before the name, as BedWars does: the title on its own line above "[TAG] Name". The clone number is a smaller line under the name.

- A player owns every title they earned and wears one at a time. They pick it, or the game shows the rarest one they have.
- "Top of the Heap" comes from the [weekly leaderboard](#leaderboard-tablet) and lasts while the player holds it.
- Every 10th account level up to 120 gives one (Justin, 2026-12-24). The names are Claude's choice: Junkyard Dog (level 10), Salvager (20), Street Brawler (30), Riot Starter (40), Drill Sergeant (50), Siege Breaker (60), Warlord (70), Colossus Rider (80), Meltdown Survivor (90), Extinction Proof (100), Scrap God (110) and Walking Calamity (120). The one shown by default follows how long each takes (Claude's choice).
- Season 1's titles, Claude's names after the mechyard theme: free track Yard Hand (level 8), Crane Jockey (24) and Mechyard Regular (48); premium track Hot Welder (5), Chrome Polisher (20), Foreman (45) and Yard Master (50, called Yard Boss until 2027-01-01, like an award).
- The Titles button in Inventory opens the menu to pick one. It lists every title with how to earn it, the player's own first, and their pilot stands beside it. Where the button is, is Claude's choice.

### Pilot ranks

Part of the [shop plan](#shop-plan) Justin approved on 2026-12-22: regulars get a rank from the days they played, never from spending. The numbers and names are Claude's choices, after [Warframe's Daily Tribute](https://wiki.warframe.com/Daily_Tribute), which counts all days ever played and takes nothing away for a day off.

| Days played | Title | Scrap |
| --- | --- | --- |
| 3 | Fresh Clone | 400 |
| 7 | Deckhand | 800 |
| 14 | Rig Pilot | 1,200 |
| 30 | Veteran | 1,600 |
| 60 | Old Hand | 2,400 |
| 100 | Iron Pilot | 3,200 |
| 200 | Living Legend | 4,800 |

- A day counts once, in UTC, with the first match in which the player deals damage. Days don't have to be in a row, and there is no reminder about a missed one.
- A rank is a [title](#titles), so it shows over the pilot's head and in the Titles menu, which also says how many days they have. The match results name a new one.
- The Scrap comes by itself. A rank never gives a crate or a part, and Robux can't buy a day.

### Season themes

Justin decided on 2026-12-20 that a new season comes with a theme that changes the game around the player, not only the pass. Each one brings:

1. **New parts in the theme's style** that players earn through the shop.
2. **Parts and other items that only the season pass has.**
3. **An arena that matches the theme.** In Justin's example it is a whole new arena.
4. **A hangar that matches the theme,** with its own decorations and textures.
5. **Everything else that can carry the theme,** such as palettes, pilot costumes, animations and effects. Justin ended this list with "Etc", so it stays open: finishes, emotes, kill banners, sounds and the look of the screens can follow the theme too.

Claude's reading of the details:

- A season doesn't need something new in every category of point 5. Points 1 to 4 are always there.
- Things for looks never make a mech stronger, and a themed effect still shows clearly what is being fired.
- This starts with season 2. The junkyard arena and the hangar we have already fit season 1.
- "Earn from the shop" means for Scrap, so every player can get the new parts by playing. They follow the same grades, prices and limits as all other parts.
- Themed arenas and hangars keep the rules and sizes of [the arena](#the-arena) and [the hangar ring](#the-hangar-ring). Only their pieces and looks change, so nobody has to learn the match again.

**Murim is an example, not a decision.** Justin used it to show what they mean, and it may or may not become season 2. Their picture of it: an arena that feels like misty mountains in Mists of Pandaria, and a hangar of limestone bricks. They also sent a list of materials: timber halls with stacked roof brackets, granite and limestone bases, rammed earth and fired brick walls, glazed clay roof tiles, bamboo, paper doors, and jade or spirit stones for the rare places. Only the mood carries over. Nothing gets copied from that game.

### Small items

Justin agreed on 2026-12-20 to sell these for 100 Robux or less. The prices are suggestions. Claude sets the real ones from research, as Justin asked on 2026-12-21.

| Item | Suggested Robux | What the player gets |
| --- | --- | --- |
| Starter pack | 59 | 1 Lamp Post (a Street railgun), 2 Lift Legs (Street legs), the Wasteland palette and 3,200 Scrap. Once for each player |
| Level skip | 99 | 1 level of the season |
| Palette | 25 to 75 | 12 colors that belong together |
| Finish | 25 to 75 | Rust, Tread, Foil or Concrete |
| Emote | 25 to 50 | A move for the pilot on foot |
| Kill banner | 25 to 50 | A banner that a player sees when you destroy them |
| Mech slot | 79 to 99 | One more saved mech on top of the two free ones, starting as a copy of the one they pilot |
| Overtime | 49 | The normal match Scrap twice, for the next 5 fights that pay any |

- **Every player has two mechs for free.** Justin decided this on 2026-12-24: two free slots, with the others shown as locked on the same screen, saying on hover to buy more from the shop and opening that shop item on a click. New players start with two starter mechs. A save from before gets one more starter mech once, after the mechs it has, so who had bought a slot has three, and the picked mech stays. A player who no longer has a starter part it needs gets it back (Claude's choice).
- **Locked cards.** After the mechs there is always at least one card with a lock saying "LOCKED", and as many as fill the last row. Hovered or selected, it says "Buy more slots in the shop" and shows GO TO THE SHOP, and a press opens the shop's mech slot, scrolled to and outlined. No card has a price. A finger can't hover, so on a touch screen the first locked card always shows the words, and any tap goes to the shop. The rows, the words "LOCKED" and the touch rule are Claude's choice. [The screen](screens/ten/mechs.jpg).
- **Saved mechs are switched in the Parts window,** on its Mechs tab. It shows every saved mech with a picture, its Power and its main parts, marks the one in the dock, and switches with one press. There is no limit to how many slots a player has. Switching only works on foot in the hangar. A mech that can't fight can still be picked, to fix it in the builder, and its card says what it lacks. A copied build that waits for the builder stays with the mech it was made for. The place, the screen and these details are Claude's choice ([frames](screens/README.md#shop)).
- **The starter pack holds nothing random.** Justin approved fixed contents on 2026-12-22. Roblox counts a pack with a crate in it as a [paid random item](https://devforum.roblox.com/t/clarifying-requirements-for-paid-random-items/4654622), which some players can't buy. The parts are Claude's choice: a second kind of gun and a pair of legs, both better than the starter mech's and all of them earnable.
- It has a page of its own on the [Extras tab](screens/README.md#extras) with a picture and a count for everything in it, and on Featured, until the player has it.
- **Overtime is the small item people can buy again.** Justin picked it on 2026-12-22 out of a [plan with pictures](screens/extras/small-pc.jpg). The details are Claude's choice, after Practical Basketball's "2X Coins (5 Games)", which cost 79 Robux that day. Buying it again adds 5 fights. A fight that pays nothing uses none up. Next to a [server boost](#server-boosts) the two add up, so a fight pays three times the normal Scrap, not four. The results say how much came from it.
- **The first kill banner is the Wreck banner, for 39 Robux.** Justin picked it on 2026-12-22 out of the same plan. When a mech is destroyed in a match, its pilot sees for 4 seconds who did it. If that player has the banner, their name stands on a red plate with striped ends. Everyone else's name stands on a plain plate ([both plates](screens/README.md#fight-hud-who-wrecked-you)). It shows on its own once bought. How it looks, the time and the plain plate for everyone are Claude's choice, after [Call of Duty's calling cards](https://callofduty.fandom.com/wiki/Calling_Card), which stand behind their owner's name. A bot's kill shows the plain plate, and so does a mech that falls apart outside of the closing arena: "Wrecked by the closing arena".
- **On the shop's Small items page** the palette and the finish cards show the next one the player doesn't have yet. That is Claude's choice, so the page stays at five cards.
- Which other banners there are is open, and so is choosing between several.
- Camouflage isn't in the list of finishes, because it needs a texture and [part models have none](#part-grades).

### Packs

Justin picked four packs on 2026-12-22 out of a [plan with pictures](screens/extras/packs-pc.jpg). The contents and prices are Claude's choice.

| Pack | Robux | What is in it | Bought one by one |
| --- | --- | --- | --- |
| Welder's pack | 149 | The Furnace and Frostbite palettes, the Foil finish, 1 mech slot and 2 Overtimes. Once for each player | 256 |
| Season + 10 | 1,099 | The season pass and 10 levels right away | 1,279 |
| Both looks | 1,299 | The Overgrown and Blueprint [mech looks](#mech-looks) | 1,598 |
| Whole season | 3,499 | The season pass and every level that is left | 4,468 on level 2 |

- **Nothing in a pack is random, and nothing makes a mech stronger** beyond what the season's rewards already are.
- **The star with the saving is always true.** The game works it out from the prices Roblox shows right then, and leaves out what the player already has. Below 5% there is no star.
- **Nobody pays for something they can't use.** Both looks isn't sold to someone who has one of them. The season packs aren't sold to someone who has the pass, and can't be gifts. Season + 10 stops when 10 levels no longer fit. Whole season stops after level 10, because the levels left would soon cost less one by one.
- If a gift, or the welder's pack, holds a palette, a finish or a look the player already has, they get 1,600 Scrap for it, as with every other gift.

### Limited palettes

Justin agreed to numbered limited palettes on 2026-12-21. The details are Claude's choices.

- Each limited palette has 500 copies, and a player can have one of them. Copies are numbered in the order they are paid for, and the number shows on the player's copy.
- A sold-out palette never comes back. A new one comes out each week. One that isn't sold out stays on sale.
- They cost 199 Robux, set from RIVALS, which sells single skins for 299 to 599. Normal palettes are planned at 25 to 75.
- All servers share one count. A copy is set aside while the purchase window is open, for an hour at most, so nobody pays for one that is gone. Only a payment that arrives later than that can go past 500, because the game can't give Robux back.
- They can't be gifted.
- The first three are Molten Slag (furnace orange), Coolant Leak (glowing teal) and Gilded Wreck (worn gold), 12 colors each.
- The shop's Extras tab shows them with how many copies are left. Under 50 the card turns red. A sold-out one stays there in grey.

### Gifts

Justin agreed on 2026-12-20 that everything in the shop can be bought as a gift. The details are Claude's choices.

- The buyer picks a Roblox friend and pays. The gift goes into the friend's save, not their own. A friend who is offline gets it when they next join, and one on another server within about two minutes.
- Each gift is a product of its own on Roblox, so the purchase window says that it is one.
- **Gifts follow the crate rules of both players.** A buyer who may not buy random items can't gift them. A friend who may not have them gets one fixed part for each crate instead: Street-Grade for a Rustbox, Riot-Grade for a Lockbox, Military-Grade for a Warden Crate, Siege-Grade for a Doomsday Crate, Colossus-Grade for a Contraband Crate and Meltdown-Grade for a Kingpin Crate. The Lockbox, Warden and Doomsday grades are Claude's choice, one step up each.
- A gift of something the friend already has turns into 1,600 Scrap.
- Black Market deals can't be gifted, because each player can buy one only once a day. Things sold for Scrap can't be gifted either.

### Holiday items

Justin asked on 2026-12-20 for parts and shop items for advent and other holidays. Each one gets a first and a last day in the game's list ahead of time, and the shop shows and hides it by the date in UTC. Nobody has to publish anything on the day. They come on top of the Black Market, which changes every day on its own. A purchase made on the last day still arrives later.

### Paid-only parts

Paid-only parts have their own look and a small stat advantage. The advantage is capped so that skill and build choices matter more than money.

- **Each one is a version of a normal part.** It has the same job, grade, hit shape and Power value, so paying never unlocks a new kind of part.
- **It can be better in several stats, each by 5% at most.** For example, a paid cannon can have 5% more damage and 5% more HP.
- **No exclusive abilities.** A paid part has the same [passive](#passives) as its normal version, at the same strength.
- **The limits add up.** A mech with 5% more HP and 5% more damage has about a 10% edge in a straight damage race, and every extra stat widens it. Treat 5% as the ceiling, not a target.
- **The test:** with equal skill and the same build, the fully paid mech should win no more than about 55% of fights. If it wins more, lower the cap.
- **Store and box screens show the exact stat difference** next to the normal version.

The 5% and 55% figures are starting guesses to tune in playtests. When part stats exist in code, add a test to `lune run check` that fails if any paid-only part breaks the cap, changes the grade or Power value, or has no normal version.

### What Robux buys

| Robux item            | Kind            | What the player gets                                                                                  |
| --------------------- | --------------- | ----------------------------------------------------------------------------------------------------- |
| Contraband and Kingpin Crates | Random | A part of grade 8 to 12, sometimes its paid-only version, plus three smaller parts. See [Crates](#crates) |
| Parts of grade 7 to 10 | Direct purchase | A chosen part, in the store or at a discount in the Black Market. See [Store](#store) |
| Palettes and finishes | Direct purchase | More colors and materials for painting                                                                |
| Season pass and level skips | Direct purchase | The premium track of one season, and levels of it. See [Season pass](#season-pass) |
| Starter pack | Direct purchase | 3 parts, a palette and Scrap, once. See [Small items](#small-items) |
| Emotes, kill banners and mech slots | Direct purchase | See [Small items](#small-items) |
| Gifts | Like the item | Any of these for a friend. See [Gifts](#gifts) |
| Clothes for the pilot | Roblox's Marketplace | Things made by others, bought in Roblox's own window. See [Pilot outfits](#pilot-outfits) |
| XP or Scrap booster   | Direct purchase | More XP or Scrap from normal match rewards for a set time |
| Reroll upgrade | Permanent, affects random items | Reroll up to 3 crate openings a day. See [Crates](#crates) |

**No purchase is lost or handed out twice.** Justin agreed on 2026-12-19 to save which purchases were handed out, if that is how games with many players do it. It is: the widely used save library ProfileStore [does the same](https://madstudioroblox.github.io/ProfileStore/devproducts).

- A player's save keeps the numbers of their last 100 purchases, next to what they own.
- The game confirms a purchase to Roblox only after it was saved. If saving fails or the player leaves first, Roblox sends it again when they come back.
- Prices are in Robux directly. There is no premium currency (Justin, 2026-12-18).

**Roblox's rules for paid random items**

Roblox allows paid loot boxes if the odds are shown before purchase and the box is switched off for restricted players. Checked against Roblox's [paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items) on 2026-12-18.

- A box counts as paid if it is bought with Robux or with anything bought with Robux, such as keys or gems. The page doesn't say how it treats a currency that is both earned and sold, so crates bought with Scrap follow the paid rules too.
- Random fusing, upgrading and combining count too when paid items or currency go in.
- Before purchase, show every possible item and its odds as percentages that total exactly 100%.
- A bare (i) icon is not enough. The odds button needs a word on it, such as "Odds".
- If an item can drop only once per player, that player's remaining odds must update. Pity timers and luck boosts must be explained in numbers.
- Free boxes earned only by playing need no odds screen.

**Restricted players**

- Call `PolicyService:GetPolicyInfoForPlayerAsync()` for each player. If `ArePaidRandomItemsRestricted` is true, that player must not be able to buy a crate with Robux or Scrap.
- Plan for those players: sell the same items by direct purchase instead. Roblox lists this as an allowed alternative.
- While the check fails, nobody knows yet, and the game keeps asking, less and less often. Until Roblox answers, that player can't buy a crate or open a paid one. Nothing is turned into parts: paid and gifted crates wait and arrive as crates, and crates they own still show, marked as being checked. Claude's choice.
- If `IsPaidItemTradingAllowed` is false, that player cannot trade paid items. Trading is out of scope for now.

Roblox's page does not name the restricted countries, so the per-player check is the only reliable test. Roblox revised this policy in 2026 after South Korea's odds-disclosure law and applied it worldwide ([Tech Times, June 2026](https://www.techtimes.com/articles/319148/20260626/koreas-loot-box-rules-push-roblox-disclose-item-odds-worldwide.htm)).

## Painting

Each part has four areas with a color of their own (Primary, Secondary, Accent and Effects) and one finish. Players pick a color for each area from palettes they own; there is no freehand painting.

**It works like Warframe's colors.** Justin decided on 2026-12-22: "Do it like warframe how they have default colors for the armor and then users can change the colors but can reset it at any time", with the effects included. They approved the picture and the paint panel the same day. In Warframe [each item has six areas](https://wiki.warframe.com/Warframe_Cosmetics), one of them for the glow and one, Energy, for the effects of abilities. Its [arsenal](https://wiki.warframe.com/w/Arsenal) has a button for the default colors, and players [ask for one that resets everything](https://forums.warframe.com/topic/1363469-suggestion-add-a-resetdefaults-button-for-appearance-configuration/). The details below are Claude's choices:

- **Default colors:** every part comes in its own colors, and the effects in those of its set. Reset works for one area of a part (the first swatch), for a whole part and for the whole mech, and takes the finish off too. Undo brings the paint back.
- **Effects** is one area for the glowing seams, flames, sparks, floating rings, the current and shots of railguns, and the flames of thrusters. Hits, explosions and the shots of other guns keep their colors.
- **A set stays recognizable:** only the color changes. How an effect moves still shows the set, and how much of it there is shows the rarity.
- **Colors that glow badly get adjusted:** pale colors get deeper, because they turn white in Studio, and dark ones brighter, because black flames would hide the rarity. The swatches show the adjusted color. A ring on the ground gets paler where it would look like the mark of a friend or an enemy.
- **In the builder** the mech burns too, so players see what they pick.

- **Palettes:** a starter palette of 16 colors for everyone. Levels 5, 12 and 20 each unlock 4 more, and 4 achievements unlock one each. The builder shows locked colors with how to get them. The store sells 12 palettes of 12 more colors each, because Justin wants a lot of them, like Warframe. Season palettes come from the [season pass](#season-pass). The builder only lists those once the player has them. A copied build leaves off colors the player doesn't have.
- **Finishes:** Matte, Metal and Glow, free for everyone. The store sells Rust, Tread, Foil and Concrete. A part has one finish for all its paint channels, and without one it keeps its own materials. Bare hardware, such as bolts and pistons, is never painted. The glowing pieces take the color of the effects and no finish.
- **Speed tools:** paint every part at once, copy colors from one part to another, and save up to 8 schemes. A scheme is one set of four colors, for single parts or the whole mech.
- **How parts are made:** each part model keeps its pieces in one folder per channel. Painting sets the color and material of that piece, so no custom textures are needed.
- **Friend or foe:** paint never shows whose side a mech is on. See [Friendly and hostile mechs](#friendly-and-hostile-mechs).

### Friendly and hostile mechs

**No mech has an outline or a highlight.** Justin decided this on 2026-12-24, because he doesn't think Robocraft highlights other players. Until then squadmates' mechs had a blue outline and all others a red one. The same day he said yes to Robocraft's way instead: blue tags on squadmates, and red tags only on enemies someone has spotted.

- **A tag** hangs over the top of a mech and shows its pilot's name and a bar with the Power that is left, with a notch at 25%, where it explodes. It shows through walls, because Robocraft's did. A squadmate's is blue with an open arrow, and an enemy's red with a diamond, so nobody has to tell the colors apart. When a mech reaches the top of the screen, its tag slides down onto it, below the match lines and a phone's weapon pictures, but never lower than the middle of the mech. See the [Tags frames](screens/README.md#the-other-screens-robocraft-look).
- **Squadmates always have theirs** during a fight.
- **An enemy gets one when it is spotted:** aim at it and press Q, the right bumper on a controller or Spot on a phone. The whole squad sees the tag for 15 seconds, and spotting the enemy again starts them over. A press that finds nobody costs a wait of 5 seconds. The crosshair says "Nobody spotted, 4 s" meanwhile, and the Spot dial fills up.
- **What counts as aiming at it:** the crosshair is on the mech, or within 2 degrees of it, up to 3,000 studs away, and the pilot can see some of it. A thin post in front of a mech doesn't hide it, a hill does. A cloaked mech can't be spotted, and its tag is gone until the cloak ends. The camera only counts where the pilot's mech could really have it, so a cheat can't look over a hill from far away.
- **Spectators** see the tags of the pilot they watch. In Solo there are no blue ones. The hangar has none.
- **An enemy nobody spotted has nothing over it,** and a player's device isn't told about it either, so a cheat can't show it.
- **Where the rules come from:** players saw [their own team as blue and enemies as red](https://steamcommunity.com/app/301520/discussions/0/35219681837732913). Q put [a red tag on an enemy for 15 seconds](https://store.steampowered.com/news/app/301520/view/2882822940996071156), [its name and health bar showed above it to the whole team, wherever it went](https://steamcommunity.com/sharedfiles/filedetails/?id=630020084), and [a miss cost 5 seconds](https://steamcommunity.com/sharedfiles/filedetails/?id=371274837). Robocraft also put a blip on the team's map. We have no map in a fight, so that part is left out.
- **Claude's choices:** the bar and the shapes, the 2 degrees, the 3,000 studs, the controller button, the place of the phone button, what a cloak does, and no warning for a pilot who gets spotted.
- **What still shows sides:** the [landing rings of mortar shells](#combat-and-damage) are blue for your side and red for the others, and shots never harm a squadmate.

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

- **Both are built to hold their own against a mech with guns that cost as much Power.** The first ones didn't: until 2026-12-25 Buzzsaw had 1,480 Power, half of it blades on weak cubes. In a test in Studio against mechs with four machine guns on the same bodies, it won 5 of 32 duels and Gorilla 3 of 32. With the next numbers they won too much, 44 of 48 and 37 of 48, so [blades](#combat-and-damage) got weaker. In the last test, on a floor 2,000 studs wide, the best pilots won 20 of 32 with Buzzsaw and 14 of 32 with Gorilla. Of 16 duels each they won 14 that began cloaked, 12 from 350 studs, 5 from 700 and 3 from 1,500. Pilots of medium skill won 9 of 32, because those bots let go of their enemy after about two seconds.
- **Since mechs drive [2.5 times as fast](#movement-and-controls), melee needs more reach and better steering.** A car at full speed needs hundreds of studs to turn, and its body follows its steering about 0.4 seconds late, so it runs past its enemy. So a punch deals 150 instead of 128, and a blade reaches farther. With that, and with 30 damage for each cut, Buzzsaw still won only 2 of 40 duels in Studio on 2026-12-25, because the bots that drove it missed by 50 to 80 studs. Then they learned to [steer to where their enemy will be](#movement-and-controls), and it won 36 of 40, 14 of 16 with bots of medium skill. With a person's reaction time it still won 46 of 60, and 12 of 16 with medium skill. With 22 damage for each cut it won about half, 33 of 60, and 8 of 16 with medium skill. Then [the sprint left the game](#movement-and-controls) and thrusters fired by themselves, and both mechs were measured again with the same numbers: still about half. Bots of medium skill won 4 of 8 with Buzzsaw and 3 of 8 with Gorilla. This is how many duels the best bots won in Studio at each distance, half of them against a car and half against a walker with guns and as much Power, on an open floor 6,000 studs wide:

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
- Copying one works like any other copy. The client sends only its ID, and the server takes the build from the game itself, `src/shared/ReadyBuilds.luau`. Bots drive Gorilla too, but not this Buzzsaw: theirs is the first one, with eight blades and 1,480 Power, because most mechs that bots and new players bring have 500 to 800. In Studio, with medium skill, it won 4 of 8 duels against such mechs. It lost both against a starter mech with four machine guns. The plain starter mech, with one cannon and a third of its Power, lost both and lasted 4 to 5 seconds from the first cut. New players don't meet it, because [no bot drives it](#bots) while someone in the hangar has fought fewer than three matches.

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

Justin asked on 2026-12-21 for a statistics page, and for a way to inspect other players' statistics and see their current mech build. He approved [the design of the screens](screens/README.md#player-statistics) the same day. The details below are Claude's choice.

- **The Stats window:** a STATS button beside LEADERBOARD opens it on foot in the hangar. "My stats" shows the player's own page, and "Players here" lists everyone in the server. A pilot's page has their totals at the right, their mech's numbers and parts at the left, and the mech itself between them, which turns when dragged.
- **From the leaderboard:** picking a row shows a SEE STATS button that opens that player's page.
- **From a pilot in the hangar:** Justin asked on 2026-12-21 for a button to interact with a nearby pilot, with a wheel of things to do such as invite, inspect and report. He asked for the wheel to sit on the pilot, and approved its look the same day. T, or a tap on a phone, opens it within 12 studs. It holds: invite to squad, see stats, add friend, invite to clan (only for a clan's Leader and Officers, on a pilot without a clan) and block. There is no Report: Roblox only takes reports through its own menu, and Justin decided on 2026-12-21 to leave it out then. The key, the distance and the list are Claude's choices.

- **What it shows:** level, fights, wins, mechs destroyed (by guns, ramming, blades and fists, and how many had at least twice the pilot's Power), deaths, K/D and damage dealt. These are the totals that [achievements](#parts-and-progression) already count, so everyone starts with their real history, and nothing new is saved.
- **What counts:** the same as for achievements. A match counts as a fight once the player has dealt damage in it, and practice never counts.
- **K/D** is mechs destroyed divided by deaths. Someone who never died counts as having died once.
- **Whose:** anyone can look at anyone. That is everyone in the same server, and any player on the leaderboard, even when they aren't online. Someone in another server may show numbers that are a few minutes old.
- **Their mech:** the build they have selected now, to look at only. It can't be copied from here, like on the leaderboard.
- **Looking up:** pilots and uploads that need a new read from the saves are limited to 10 at once and then one every 3 seconds for each player, and none while the server has few reads left, so nobody can stall saving. Claude's choice.

## Settings

Players can turn these down or up. The server keeps them in the save, so they follow the player to every device. SETTINGS, the last of the three buttons at the left edge, opens the window on foot. On a controller, left and right change the picked value. Which settings there are, and their ranges, are Claude's choice, after the basic list of the [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/basic/): volume controls for each kind of sound, a setting for how fast the view turns, and less flashing.

| Setting | Values | Default | What it changes |
| --- | --- | --- | --- |
| Game sounds | 0% to 100% in steps of 10 | 100% | Guns, hits, steps and everything else that happens in the game |
| Music | 0% to 100% in steps of 10 | 100% | The music in a match |
| Look speed | 20% to 200% in steps of 10 | 100% | How fast mouse, stick and touch turn the view of a mech |
| Fewer flashes | Off or on | Off | The red edge on a hit, the glow and light of bursts and of an opening crate, and no lightning there |

- **Fewer flashes makes flashes softer and never removes them,** so nobody misses that they were hit.
- **A player's volume multiplies the game's own,** so what the game turns down itself stays quieter.

## Clans

**Justin, 2026-12-21:** "you can pay to start like a clan or something in the game and clan members would get a tag for the clan. So there will be clans with clan tags and then the cosmetics would be titles." He chose a tag, a roster and a weekly clan board, without clan wars. The rest below is Claude's choice, told to Justin on 2026-12-21, taken from Blade Ball (400 Robux, invite only), Mini War (499 Robux, 20 to 50 pilots, clan board) and Pet Simulator 99 (clan ticket, leader and officers invite and kick).

- **Starting a clan costs 399 Robux,** once, for the leader. Joining is free. The purchase is kept until the leader picks a name and tag that are free, so it is never lost.
- **Name and tag:** the name is 3 to 20 letters, digits, spaces, dashes, dots and apostrophes. The tag is 2 to 4 letters or digits, in capitals, and no two clans share one. Roblox's text filter checks both.
- **Over the pilot:** members wear `[TAG]` in front of their name over the pilot's head, under their [title](#titles).
- **Roles:** one leader, up to 3 officers, and members, at most 30 pilots in all. The leader and officers invite players who are in the same server, and the player accepts from a popup within 2 minutes. The leader removes anyone, officers only members. The leader names officers, hands the clan to another pilot (and becomes an officer), or closes the clan. A leader can only leave by handing it over, unless they are its last pilot.
- **Weekly clan board:** each member's [weekly leaderboard](#leaderboard-tablet) score also counts for their clan, on the Top clans tab of the clan window. It resets with the player board. Bots don't add to it. The roster shows what each pilot scored for the clan this week. Points stay with the clan when a pilot leaves.
- **The clan window:** the CLAN button in the hangar opens it, with the tabs My clan, Top clans and Invites. Justin approved [its design](screens/README.md#clans) on 2026-12-21. The hangar stays visible beside the panel, and an invite shows as a small alert in the top right corner, never in a match. Nor does it cover the builder, a crate or a reward: it waits for them to close, and doesn't show once its time is up (Claude's choice). While a leader types a new tag, only they see it over their own pilot.
- **Details of the window that Claude chose:** the dot beside a pilot means they are in this server. The leader's button says Close clan instead of Leave clan while others are in the clan. Handing over, removing, leaving and closing need a second tap within 3 seconds. A clan that isn't in the top 50 shows a dash for its place. The view moves closer and sideways so the player's pilot stands beside the panel, which takes at most 62% of a wide screen. A taken tag is refused before the player pays.
- **Server rules:** clans live in their own data stores, not in the player's save. A clan's record says who is in it. Other servers hear about changes through a message, so a removed pilot loses the tag at once.

## Tracking

**Justin, 2026-12-20: "we need extensive funnel tracking so we know where we are lacking to improve this game and future games."** The game reports each step a player takes to Roblox's own analytics, so the Creator Hub shows where players stop. Research behind it: [Roblox player funnels](https://claude.ai/artifact/PZoG8ut4mrDsxTN1qiVFCc). Which steps, events and names are tracked is Claude's choice.

Roblox only takes these events from the server and in a published game, so nothing shows from Studio. Set the Workspace attribute `PrintTracking` to true in Studio to see every event in the output instead. Roblox allows 10 funnels, 100 custom events, 5 currencies and 20 kinds of transaction per game. This plan uses 9, 34, 3 and 8, leaving room. Two more [limits](https://create.roblox.com/docs/production/analytics/event-types#event-tracking-limitations) (read on 2026-12-22) decide how events are made:

- **Combinations:** Roblox shows 8,000 different combinations of an event's three fields and calls the rest "Other". Ours can reach about 6,300, counting the funnels' details as if they shared the limit (Claude's choice, to be safe). `tests/tracking.luau` adds them up, so a new event with many details fails there.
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
- "First match today" counts matches with damage dealt, like the [match rewards](#match-rewards).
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
  - **Shop:** each screen opened, what opened each shop visit and how far it got, crates opened, Robux spent, and whether the player's country allows paid crates.
  - **[Match servers](#matches-on-their-own-servers):** each move to a match's server or back to a hangar server that was sent, arrived or failed (`ServerMove`), and the seconds from leaving for a match until the lift is up in the arena (`SecondsToArena`).
- **Levels:** each account level reached.
- **The player's path:** where each player goes next (hangar, a screen, the builder, a practice arena, an airlock, a match, leaving the game). Coming back to their dock after a match or a death counts as the hangar. Roblox draws it as a flow chart.
- Every event carries the player's level group (1-4, 5-9, 10-14, 15-24, 25+) and the place (Solo, Duo or Trio), so any chart can be split by them.

### What Roblox measures without us

The Creator Hub already has these, so the game sends nothing for them: visits, players a day, retention after 1, 7 and 30 days, playtime, Robux earned, frame rate, memory and crashes. Every chart there, ours too, can be split by device (computer, phone, tablet, console), age and country.

## Lessons from similar games

Robocraft, the main inspiration, tried loot crates as its part source and removed them. That is the strongest reason to make fixed unlocks the main path here.

| Game                                                                                                    | What its makers did                                                                                                                                                                                                                                                                        | My read for this game                                                                                                        |
| ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| [Robocraft](https://en.wikipedia.org/wiki/Robocraft)                                                     | Removed loot crates on June 19, 2018 and brought back a tech tree where players choose their unlocks. Freejam's CEO wrote that the studio had been too slow to hear how much players disliked crates ([Freejam, April 2018](https://www.moddb.com/news/no-more-crates-community-feedback)). | Level unlocks and the store are the main path. Boxes are a bonus.                                                            |
| [Robocraft](https://en.wikipedia.org/wiki/Robocraft)                                                     | Gave every robot a fixed CPU budget. Later removed pilot seats and destroyed a robot once 75% of its CPU was gone.                                                                                                                                                                         | Use Power as a measure with brackets instead of a fixed budget (decision 5). Use the same 75% rule (decision 4). Robocraft's "CPU" was a build budget, not a part.                                                    |
| [League of Legends](https://gamegene.app/en/library/records/claims/0950d0a3-1b4f-431e-b6de-9245ced8f766) | Riot's Marc Merrill said in 2009 that power would not be sold directly, because the biggest wallet would get an edge.                                                                                                                                                                      | This game allows a small edge, so the cap on paid-only parts has to hold (decision 1).                                       |
| [Clash Royale](https://gamegene.app/en/library/records/claims/f9875841-885c-472a-830f-98867f8cce12)      | Supercell's Stefan Engblom gives every card a counter, and every counter its own counter, so no deck stays on top.                                                                                                                                                                         | Free-form builders drift toward one best build. Justin chose soft counters instead on 2026-12-19: [range, speed and a few weapons with a job](#combat-and-damage). |

The last two rows come from GameGene's records of what the makers said; the wider pattern is on its page [Sell looks and time, never power](https://gamegene.app/en/joseki/sell-looks-and-time-not-power). GameGene has no record for Robocraft, so those rows come from Wikipedia and Freejam's own post. The right-hand column is my reading.

## Technical risks on Roblox

Physics load and cheating are the two risks that shape the design. Both point toward movement parts that animate themselves and a maximum part count.

| Risk          | Why it matters                                                                                                                                                                                                           | Plan                                                                                                                                                                                                        |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Physics load  | Roblox simulates every moving part. 32 mechs of 40 parts is 1,280 parts, before any pieces break off.                                                                                                                    | Weld each mech's body into one object, animate legs on each player's device instead of simulating them, set a maximum part count, clear broken pieces after a few seconds, and show distant mechs in less detail.    |
| Cheating      | By default Roblox lets a player's device simulate loose parts near their character, and that device then has full control over them ([Roblox docs](https://create.roblox.com/docs/scripting/security/network-ownership)). | The server decides hits and damage, and checks each mech's speed against what its build allows.                                                                                                             |
| Input lag     | Moving all movement to the server stops cheating but makes controls feel slow.                                                                                                                                           | Keep movement on the player's device with server checks. Roblox's server authority mode is in beta and worth testing in milestone 1.                                                                        |
| Saving builds | A build is a list of part IDs, positions, and colors.                                                                                                                                                                    | One data store key holds about 4 million characters ([Roblox limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)). A 40-part build needs roughly 4,000 by my estimate. |
| Touch screens | Precise snapping is hard on a phone.                                                                                                                                                                                     | Build by tapping attachment points, not by free dragging.                                                                                                                                                   |
| Pilot and mech far apart | Roblox loads the world around a player's character, but the pilot stays in the hangar while the mech fights. | Set each player's `ReplicationFocus` to their mech, or to the mech they are spectating. Test this in milestone 1. |

## MVP build plan

The MVP answers one question: is it fun to build an odd mech and smash it into someone else's? It takes about 90 to 135 hours across five milestones, done in order. The hours are my rough estimates for one developer learning Roblox Studio; there is no benchmark behind them.

- [ ] **1. Movement and load test (10 to 15 hours).** One hard-coded mech with two auto-walking legs and a cannon, drivable from a rig in an empty full-size arena. Then swap the legs for wheels and for rotors, to prove that one system can drive every type. Then run 32 copies of a 40-part mech at once, raise the part count until it stops running well on a server or a mid-range phone, and set the part limit from that.
- [ ] **2. Damage (10 to 15 hours).** Per-part HP, parts that break off, collision damage both ways, a mech explodes at 25% Power left and its pilot resets.
- [ ] **3. Builder (25 to 40 hours).** Snap together 20 parts, the three checks, the Power total, owned copies, the size and part limits, save and load.
- [ ] **4. Hangar and match (30 to 45 hours).** The Solo level only: a blocked-out hangar ring, 32 airlocks, the match cycle, the HUD, one life, scoring, the modular arena with six modules and three skies, repairs, the platform launch, and eight copies of one plain practice arena.
- [ ] **5. Paint and levels (15 to 20 hours).** Three color channels, the starter palette, XP, and level unlocks.

The MVP is a test build, so it doesn't need every grade. Before the game opens to the public, every kind of part it launches with needs all 12.

The MVP was planned with 20 parts. The CPU, the beam, the hinge, the ball joint, the arm and the tail among them left the game on 2026-12-22, and the hover pad on 2026-12-24. What is left: 3 structure, 4 movement (one of each type), 4 weapons, 2 utility (thruster and hover stabilizer).

Power brackets come right after the MVP and before the game opens to the public.

Everything that was left for after the MVP is in the code too: the spectator area, the elevator, the build archive and leaderboard, achievements, daily contracts, the Scrap store, free crates, fusing, finishes and the Black Market with its Scrap deals. The boxes above stay open until a person has playtested each milestone in Studio.

**Still to build:** everything that costs Robux. The cards are there as placeholders, and the code for the two Robux crates for parts of grade 7 to 10 and for the Robux deals of the Black Market is ready. The crates, bundles, gifts, small items, server boosts and the clan have their products since 2026-12-22. Parts and the Black Market deals have no price or product yet. Gifts have no screen yet, so players can't buy one. The reroll upgrade, boosters and paid-only parts aren't built. The paid crates come last, once the free economy feels fair, and they ship with the odds screen and the restricted-player check from day one.

**Still to do in Studio:** the finished models, effects, sounds and map modules, the Duo and Trio places, a test of real saving, and frame times with 32 mechs on a computer and on a phone. [HANDOFF.md](HANDOFF.md) tracks them.

## Decisions needed

Justin settled every row on 2026-12-18. To change one, tell your agent and update this table in the same PR.

| # | Question                                  | Recommended default                                                       | Why                                                                                                                                                                               | Your call                                                                   |
| - | ----------------------------------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| 1 | Can paid-only parts have their own stats? | Yes, with a small capped advantage: any number of stats, each 5% better at most.                 | Justin wants paid-only parts to be worth buying without letting money decide fights. The risk is that players call the game pay-to-win, so the cap must hold and be shown openly. | Decided 2026-12-18: 5% at most per stat, with no limit on how many stats. Parts can have passives, and the same passive never stacks |
| 2 | How do mechs move? | With ready-made movement parts that animate themselves, while the game moves the body as one object. | Building is simpler, any shape stays drivable, and it is the lightest option for the server. | Decided 2026-12-17: ready-made movement parts |
| 3 | One life or respawns?                     | One life per match. A dead pilot is cloned and waits in the hangar until the next match. | It follows from Justin's hangar and airlock design. The risk is a long wait after an early loss, which the practice arena and spectating soften.                                                | Decided 2026-12-17: one life                                                |
| 4 | What destroys a mech? | Losing 75% of its Power in parts. It explodes at 25% or less. | Robocraft moved to the same rule. If one part decided the fight, everyone would aim only at that part. | Decided 2026-12-17: 75% of Power lost. There is no CPU since 2026-12-22 |
| 5 | Is there a build budget? | No. Power measures a mech and sorts it into a bracket. Only size and part limits stop a build. | Justin wants players to build with whatever parts they own. Brackets keep new players away from mega mechs. The risk is splitting the players too thin. | Decided 2026-12-18: no cap, Power brackets instead. Destroying a weaker mech pays less and a stronger one pays more |
| 6 | Does copying a build give its parts? | No. Copied builds use owned parts, with missing ones shown as ghosts to unlock. | Giving parts would skip levels, the store and paid parts, and make the archive a free way around progression. | Decided 2026-12-18: no, unowned parts are ghosts |
| 7 | What ranks the leaderboard? | Each player's own match score, on one board for all levels, reset weekly. | A weekly reset gives new players a chance at the top, and match score already rewards fighting rather than hiding. | Decided 2026-12-18: weekly match score on one board for everyone, with rewards for the top players |
| 8 | How do part grades work? | 12 grades from Junk to Calamity, with one grade per part and every kind of part in all 12 at launch. Ten parts fuse into one of the next grade. Higher grades are stronger and worth a little more Power. | Every part gets its own look, and Power keeps stronger parts honest. | Decided 2026-12-18: 12 grades, one grade per part |
| 9 | How do crates work? | Grades 10 to 12 are sold through two Robux crates. The best free crate has a 0.6% total chance of one, and grade 7 and up is very rare in every free crate. Scrap never buys a chosen part of grade 5 or higher, or a Doomsday Crate. There is no limit on buying crates. Odds and guarantees are starting values. Since 2026-12-23 the Kingpin Crate's Calamity chance climbs from crate 281, players mark the Calamity part they chase, and ten Warden Crates at once hold a Siege part or better, all approved by Justin. | Justin wants the game to make money from the top grades. Brackets, and free ways to reach grade 9, keep it from feeling like Robocraft's crates did. | Decided 2026-12-18: as recommended, plus a permanent Robux upgrade that rerolls up to 3 crates a day |
| 10 | How do squads enter the arena? | The airlock platform sinks under the arena and lifts each squad up at a random place in the arena, evenly spaced from the others. | Nobody knows where the others are, and no airlock is a better start than another. | Decided 2026-12-18: random places all over the arena, evenly spaced, squads together |
| 11 | Which way does a mech face? | Where the player aims, as Robocraft's legs do by default. The mech then walks sideways and backward without turning away. | A gun fixed to the body only reaches 45 degrees from straight ahead. Today the body turns to where it walks, so such a gun can't shoot at something the mech backs away from. The risk is that every mech can then strafe, which makes joints matter less. | Decided 2026-12-18: where the player aims. Since 2026-12-22 every gun aims all the way around, so only fists still depend on it |
| 12 | How do parts of one type differ? | Each type comes in four styles with their own passive or stat trade-off, spread over its 12 parts. | Swapping a part becomes a real choice and not only a step up, as in Robocraft. It also keeps the 252 models that are already planned. | Decided 2026-12-18: every type has several different models that each offer something different. Four styles, and which part has which, are Claude's choice |

## Sources

All pages opened on 2026-12-15.

- Roblox: [Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items) and [Randomized virtual items policy](https://create.roblox.com/docs/production/monetization/randomized-virtual-items-policy)
- Tech Times: [Korea&#39;s loot box rules push Roblox to disclose item odds worldwide](https://www.techtimes.com/articles/319148/20260626/koreas-loot-box-rules-push-roblox-disclose-item-odds-worldwide.htm)
- Roblox: [Mechanical constraints](https://create.roblox.com/docs/physics/mechanical-constraints), [Inverse kinematics](https://create.roblox.com/docs/animation/inverse-kinematics), [Network ownership and security](https://create.roblox.com/docs/scripting/security/network-ownership), [Data store limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Robocraft's movement, opened on 2026-12-18: [Freejam's agility update post](https://robocraftgame.com/devblog/major-agility-update-14-02-2018), [Mech Legs on the Robocraft wiki](https://robocraft.fandom.com/wiki/Mech_Legs), [a player's manual on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1144519684)
- Robocraft: [Wikipedia](https://en.wikipedia.org/wiki/Robocraft), [Freejam&#39;s &#34;No More Crates&#34; community feedback post](https://www.moddb.com/news/no-more-crates-community-feedback), [Freejam&#39;s developer update](https://robocraftgame.com/devblog/no-more-crates-developer-update)
- GameGene: [Sell looks and time, never power](https://gamegene.app/en/joseki/sell-looks-and-time-not-power), [League of Legends record](https://gamegene.app/en/library/records/claims/0950d0a3-1b4f-431e-b6de-9245ced8f766), [Clash Royale record](https://gamegene.app/en/library/records/claims/f9875841-885c-472a-830f-98867f8cce12)
