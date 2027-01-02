# Matches

## Match modes

Every match is one open arena. There are two modes:

- **Solo:** everyone fights everyone.
- **Teams:** everyone is on one of two big teams. Justin put it in place of Duo and Trio on 2027-01-02, so friends fight side by side, and kept Solo.

| Level | Squad size | Most sides per match | Fewest mechs to start | Players per server |
| --- | --- | --- | --- | --- |
| Solo  | 1          | 32                   | 4                     | 32                 |
| Teams | 3          | 2                    | 4                     | 32                 |

The target is about 32 players per server. A match doesn't need a full server, but it needs the minimum number of mechs, bots included. The minimum is low for launch, so a quiet server still gets matches. Justin agreed on 2026-12-19 to start Solo at 4 instead of 8. The same 4 for Teams is Claude's choice. Raise them when servers fill up. They are settings in `GameConfig`, so changing them doesn't touch match code. [Bots](first-session.md#bots) count toward the minimum, so a player who is alone gets a match too.

**Picking a mode:** SOLO and TEAMS stand above FIGHT ([picture](../screens/README.md#solo-or-teams)). Both modes use the same hangar and the same place on Roblox. All of this is Claude's choice:

- The mode can't change while the player is queued. It comes along from server to server, and a new visit starts without a pick.
- Without a pick it is Teams for a player with a squad, and Solo for everyone else.
- The first fight's last step doesn't show the two buttons, so a new player has only FIGHT to press. Their first match is Solo.
- The builder's FIGHT uses the mode that was picked in the hangar.
- Where matches run on the hangar server, one runs at a time. The mode of whoever waited longest goes next, and the other players stay queued and are told so.

**The two teams** (Claude's choices):

- A squad is never split. Roblox friends get the same team too, while there are at most 8 of them.
- The biggest groups go first, each to the team with fewer pilots. Bots then make both teams equal.
- A player who comes late takes the place of a bot on the smaller team, or on their squad's team.

32 mechs at once is the biggest performance risk in the game, so milestone 1 tests it before anything else is built on it. If it doesn't run well on a mid-range phone, lower the maximum part count first and the player count second.

- **Winning:** the last side with a working mech wins: one player in Solo, a team in Teams. If the 6-minute limit runs out first, the side with the highest score wins, out of those that still have a working mech. If the best scores are equal, nobody wins. Damage dealt and mechs destroyed earn points.
- **One life:** a destroyed mech is out until the next match. Its pilot dies with it and wakes up as a new clone in the hangar. Teammates fight on. Justin was asked on 2027-01-02 whether Teams should have respawns and hasn't answered, so one life in Teams is Claude's choice.
- **Teammates:** no damage between them, from weapons or collisions.
- **Squads:** up to three players who chose each other. They queue together for Teams and are on the same team. Nobody is put into a squad with strangers, because a team already has everyone who fights on their side (Claude's choice). In Solo each of them queues alone. The HUD lists your squadmates between matches.
- **Inviting friends:** an INVITE button in the hangar opens Roblox's own list of friends to invite. A friend who accepts joins the same server and lands in the squad of whoever invited them, if it has room. Justin agreed to this on 2026-12-19, because playing with friends is what brings players back most. The rest is Claude's choice: a friend who joins through Roblox's friends list is treated the same, it only works between Roblox friends, and the button doesn't show for players Roblox doesn't let send invites. **When that squad is already full,** the two friends regroup: both move to a squad with room for them, a new one if need be, and whoever shared the old squad stays in it. Justin chose this on 2026-12-19. Claude's choices: it happens during the next break, never during a fight, and friends who came for the same player earlier move along while there is room.
- **Feedback:** FEEDBACK in the hangar's menu opens [Roblox's own form](https://devforum.roblox.com/t/playerfeedback-api-prompt-player-feedback-in-experiences/4034161). Justin asked for it on 2026-12-28, and that it opens only from that button, never by itself. Players write one message a day, and the answers are in the Creator Dashboard under Audience > Feedback. Roblox sets the form's words, gives it no rating, and turns away the game's owner and players who are too young. It doesn't open in Studio. The button's place, after LEADERBOARD, and its icon are Claude's choice.
- **Friends pay off:** each Roblox friend on the server adds 10% to a player's normal match Scrap, up to 30%. Justin approved this on 2026-12-22, after Grow a Garden 2. It counts for both friends, also as rivals in Solo. It never adds to XP, and next to boosts it adds up and never multiplies. The INVITE button shows the bonus, in grey while no friend is here (Claude's choice), and the match results name what it paid.
- **Teaming up in the hangar:** Justin asked on 2026-12-21 that players can walk up to a pilot who looks for a group and team up with them, and invite any pilot they meet. The guest moves to the host's squad at once, or at the next break if a match is running. It works in the hangar whatever mode they picked (Claude's choice). The guest leaves their old squad.
- **Inviting a pilot nearby:** the invited pilot has 60 seconds to say yes or no. After a no, that host can't ask them again for 5 minutes. The two have to stand within 40 studs when the invite goes out. Claude chose these numbers. The host asks from the interact wheel, and the guest gets a small alert at the top right, like a clan invite. Like a clan invite, it waits while the guest is in the builder or a crate or reward is showing, and doesn't show once its time is up (Claude's choice).
- **Looking for a squad:** the Squad up [emote](pilots.md#emotes) puts a sign over the pilot, like a seller's in Warframe's bazaar. Justin asked for it on 2026-12-21 and approved [how it looks](../screens/README.md#the-emote-wheel-and-finding-a-squad). The pilot raises an arm under "Looking for squad" with the places in their squad, and their level and Power stand under their name. Anyone who walks up gets Team up on the wheel around them and joins at once, because the sign is the host's yes. The sign goes away when its pilot walks 3 studs, gets into the rig or has a full squad. Pilots see [their own sign](../screens/emotes/own-sign.jpg) under the match lines at the top of the screen, or beside them on a phone on its side, because their own hand and name would cover it over the head. The sign over someone else shows through walls and the rig up to 160 studs away, so it can be found (both Claude's choice).
- **Pay:** score and pay are personal, and everyone on the winning team gets the win bonus, even if their own mech was destroyed. **Pay comes the moment a mech is destroyed**, with everything else the match counts for, so nobody has to wait for the end. The win bonus follows at the end, for those who are still in the game. Justin approved this on 2026-12-22.
- **Teaming in solo:** only one player can win, and only damage you deal scores, so two players who refuse to fight each other fall behind if time runs out.
- **Arena:** a wide scrapyard outside the hangar with a new layout every match. Mechs rise into it at random places all over the arena, evenly spaced from each other. Measure first contact with actual mechs during playtests. See [The arena](arena.md#the-arena).

### Match cycle

| Phase  | Length | What happens |
| ------ | ------ | ------------ |
| Break  | No clock while nobody is queued, then 20 seconds at most | Everyone is free in the hangar and the yard. Pressing FIGHT queues a player for the next match |
| Launch | Up to 15 seconds | The fight starts as soon as the lifts are up, about 9 to 14 seconds in. Starts once the arena has found places for the lifts. While only those places are missing, the screen says "Preparing the arena" instead of a clock at 0:00 (Claude's choice). Everyone who goes gets a loading screen, and then everyone is lifted into the arena at a random place at the same moment |
| Fight  | Up to 6 minutes | Nobody can go back to the hangar until they are destroyed or the match ends. In the last two minutes [the arena closes in](#the-arena-closes-in). Once one side is left, it goes on for 2.5 seconds, so the winner sees the last mech explode. They have won by then, whatever happens to them (Claude's choice) |
| End    | 10 seconds at most | Survivors return to the hangar and get paid, the win is paid, and the next break starts |

The lengths are starting guesses to tune in playtests.

**The FIGHT button**

Justin decided on 2026-12-24: "what if we removed the ready up thing and just have a fight button that will queue players up for a match". Being out in the yard doesn't put anyone into a match. Everything below is Claude's choice.

- **It works all over the hangar:** on foot, in a mech and in the builder. The queue then stays wherever the player goes, also into a shop.
- **One press queues the whole squad** in Teams, and only the player in Solo. Pressing again takes only that player out. A squadmate who can't come stays out and doesn't stop the others. Someone who joins a queued squad is only queued once they press.
- **A player can't queue, and is told why,** while their save loads, while their selected mech wouldn't be allowed out of its dock, while it has more Power than the server's bracket takes, during their first fight, or while they fight in a match. Whoever's mech was destroyed can queue at once.
- **The clock:** the match starts 20 seconds after the first squad queued, at the latest, and 5 seconds after every player on the server has. More players queueing never makes it longer. If everyone leaves the queue, the clock stops.
- **Nobody is queued again without pressing.** The queue stays through a running fight, its results and the break. Whoever goes up with a match leaves it, and so does whoever leaves the game. A queued player whom a launch can't take along stays queued and is told why.
- **The results** close after 10 seconds, or at once when everyone who was in the match and is still on the server has queued again.
- **A match needs the minimum number of mechs** for its mode. [Bots](first-session.md#bots) make up the difference, so this only holds a match back while an admin has set their number.

How it shows, after the design's hangar frames. The places and keys are Claude's choice:

- **A white plate at the bottom middle,** with who comes along under it. Once queued it is a dark plate with the time to the match, who is in, and CANCEL. A reason against queueing shows under it.
- **In a mech** the weapons have the bottom, so a smaller plate sits at the top middle.
- **In the builder** ([picture](../screens/ten/builder-fight.jpg), [queued](../screens/ten/builder-queued.jpg)) FIGHT stands on the bar, left of TEST, where the clock was. A small phone held sideways has no room for it there, so it stands [below the bar](../screens/ten/builder-fight-small.jpg), over the mech's numbers (Claude's choice). It saves the mech first, because the saved one fights, and says why if it can't. Once queued it shows the time to the match and CANCEL. A controller reaches it as it reaches SAVE and EXIT.
- **Keys:** Enter, or a click of the right stick on a controller. That click queues and leaves again, and doesn't zoom the camera while the button shows.
- It is only there in a hangar with a yard. It stays away behind windows, during the first fight until its last step, and while the card of a destroyed mech is up.

**Who goes into the match**

Justin's words, 2026-12-24 at 11:30 UTC: "No animation then just take the players into a match". Everyone who is queued when the countdown ends goes, wherever they are. How that works is Claude's choice:

- **Into the mech.** 3 seconds before the countdown ends, a queued player's screen saves what they are building and closes the builder and the hangar's windows, the shop included. 2 seconds before the end they get into their mech, out of a spectator's seat too.
- **Nothing they build is lost.** Changes are saved as usual. A build that can't be saved as it is, such as one with loose parts or one that isn't ready, is not saved: they fight in the mech they saved last, and the changes wait in the builder for their next visit (until they leave the game).
- **Whoever isn't in a mech at the launch,** such as a pilot who is dead just then, stays queued for the next match and is told why.
- A mech that isn't queued stays where it is, and so do pilots on foot.
- **Queueing during a [test drive or a trial](hangar.md#test-drive-and-trying-a-part) is allowed.** It ends before they are seated, so that mech never goes into a match (Claude's choice).

**Entering the arena**

Justin's words, 2026-12-24 at 11:30 UTC: "instead of the floor opening up they just get a loading screen and then spawn into a lift bringing them up into the arena". Nothing opens or sinks in the hangar. The seconds are Claude's choice:

1. The loading screen covers the view of everyone who goes into the match, wherever they are in the hangar. It has 1 second for that.
2. Behind it, the server puts each mech on its lift, upright and with its feet on the platform. The screen stays for at least 3 more seconds and at most 8, until the arena is loaded on every player's device. It goes away for everyone at the same moment. The lids over the lifts are open by then, because the pilot of a mech as high as the shaft would look at them from right below.
3. The server picks a random place in the arena for each mech, and in Teams on the side of its team. Nobody is told where the others are.
4. All lifts rise at the same moment, and weapons turn on when they lock into place. Each mech has a lift of its own. The bots of the match are on theirs already.
5. The raised platforms stay where they are for the whole match. They show where squads came up, so players can play detective and track each other down.

**The loading screen** ([picture](../screens/ten/loading.jpg)) shows the arena's name, a picture of it once one is uploaded, a line of the show and a tip (see [Loading screens](#loading-screens)), the squad and the other pilots with their level and title, how many bots come, and the three steps of getting there. It fades out when the lifts start, and after 15 seconds at the latest.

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
- **In Solo every mech has a lift of its own.** In Teams too, and the two teams come up at opposite sides of the arena, in another direction each match (Claude's choice, after Robocraft, where each team starts at its own end).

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
- A size that differs by level, such as a wider airlock, is its own original.

**Names the code looks for in the Studio map**

- `SoloYard.SpawnPoints` holds one lift per squad. Each is a model with two anchored parts: `Platform`, placed where it sits when raised, and `Hatch`, the lid over its shaft. Its shaft is the model under it in `SoloYard.Arena.Shafts`. The server takes the lifts off the map when it starts, closes the holes they leave and puts each one somewhere else every match.
- `SoloYard.HangarRing.Airlocks` holds one model per squad with an anchored part named `Platform`. In a hangar with a yard that part is an unseen marker on the floor, straight ahead of a dock, and new players get led to it. In a map with airlocks it is their floor, and a second part named `HangarDoor` closes the airlock off from the hangar. Place that door where it sits when open. The code lowers it by its own height to close it.
- `ServerStorage.ScrapyardKit.BlastWall` is one wall for the lifts. Its pivot is the middle of its top edge, and it faces away from the lift. A map without it has no walls.
- `SoloYard.Arena.ModuleSlots` holds one anchored, invisible part in the middle of each slot that gets a new module every match. Their names set their order. Without this folder, only the 4 by 4 grid in the middle changes.
- Parts with the tag `LiftPad` anywhere under `SoloYard.Arena` mark level ground that stays free for a lift. They are invisible, 360 studs square and 1 high. The server checks those places and random ones.
- A model in `SoloYard.Arena.Landmarks` named `LiftFrame` and a number is a steel frame that the map lays around a marked place. Its pivot is the middle of the ground in it. Every lift that comes up takes the closest free one and wears it until the match is over, because most lifts come up beside a marked place and the frame lay across their platform (seen in Studio on 2026-12-25; moving the frame is Claude's choice).
- A lift's `Platform` is at least as wide and as long as an airlock's. Both face the way the squad should look.
- `SoloYard.HangarRing.Docks` holds one model per dock, with two anchored parts: `Rig`, where the pilot stands, and `MechSpot`, the floor under the mech. `BuilderControls.BuildHere` is where the pilot opens the builder. On arrival the camera stands behind the pilot, turned 20 degrees to that desk, so the buttons at the left edge don't cover its BUILD sign. If something stands in the way there, it takes the clearest of eight directions (Claude's choice, after the first try in Studio).
- **The new dock** wraps two walkways around the back and sides of the mech, with stairs, a lift and a bridge that closes in front of its face. Justin approved it on 2026-12-21, for Dock 01 first. [The dock page](../maps/dock-design.md) has the layout. The bridge is open unless someone is on the upper walkway, and opens when someone plugs into the mech (Claude's choice). In the bay for mechs of 33 cubes, a lift takes the place of all this, as described further down.
- **A mech never gets stuck in its dock.** Justin's got caught on the catwalk on 2026-12-24. A mech stands in the middle of its spot, however lopsided it is built, and goes through everything that belongs to a dock: walkways, railings, bridge, posts, stairs, lift and rig, and the number post of the bay. It goes through the hangar's elevator too, which stands beside Dock 01: a wide mech that turned there jumped up onto its roof (Claude's choice, 2026-12-24). Pilots on foot still stand on all of it. The shelves beside a dock, the hangar's walls and other mechs stay solid. Letting mechs through is Claude's choice: a mech turns around its CPU, so a lopsided one swings out of the middle, and in Studio the posts of the new dock hooked one that turned before it drove out. It counts for the old docks too.
- **A dock never hides an entrance.** Justin asked for this on 2026-12-21. A dock next to a practice arena stands at least 150 studs beside its doorway, and the doorway can be seen from 480 studs away on the walkway (the numbers are Claude's choice). `tests/entrances.luau` checks this against [the exported layout](../maps/hangar-layout.json), so export it again with `models/map/layout.luau` after moving anything on the ring.
- `SoloYard.HangarRing.PracticeArenas` holds one model per practice arena. Each has an invisible part named `Zone` that fills the space where weapons work. Shots stop at its edge.
- `SoloYard.HangarRing.SpectatorSeats` holds the `Seat`s for spectating.
- `SoloYard.HangarRing.TravelStops` holds one flat, anchored part per quick travel stop. Its name is what players see in the Travel menu.
- Each shaft is at least 160 studs deep, so a sunk mech is out of sight.

**Levels:** each level runs as its own Roblox server, and the elevator ride covers the teleport. Solo and Teams share one place, so there is only one level, and the elevator says "Out of order" (Claude's choice). It works again once a mode gets a place of its own.

**The elevator:** players walk in and one of them picks a level. The others get 10 seconds to step in or out, then the doors shut and everyone inside goes there. Players can only ride on foot, so their mech is docked.

#### Loading screens

Justin asked on 2026-12-25 for "content for loading screens", "both on load into the experience and loading in the experience". What stands on them is Claude's choice, and Justin hasn't judged the lines yet:

| When | Big words | Picture | Tips |
| --- | --- | --- | --- |
| [Joining the game](../screens/ten/loading-join.jpg) | Mecha Protocol | A pilot in front of their mech, in the yard | Hangar and basics |
| [Before a match](../screens/ten/loading.jpg) | The arena's name | [The arena](arena.md#the-maps) | Fight. Up to level 5 only the basics |
| [Back from a match](../screens/ten/loading-back.jpg) | Back to the hangar | The mech comes home through its gate, and the other pilots wait | Hangar |

- **Only things from the game.** Justin asked for that on 2026-12-25: "Make sure its using in-game assets". The mechs are built from today's parts and body blocks and pass the building rules, the pilots are the game's own, and everything has its true size.
- **Two voices.** A tip is plain and always true. Above it stands one line of the show, because this prison is [a game to the people watching](direction.md#story): "Cold enough to keep your clone fresh." [Helldivers 2](https://helldivers.wiki.gg/Training_Manual_Tips) mixes real tips with jokes of its world the same way. Every arena has three lines of its own. No line may answer what [the story](direction.md#story) leaves open.
- **A tip stays 8 seconds,** and then the next one comes. Nobody reads one twice before they have seen all that fit.
- **At most 90 letters for a tip and 75 for a line,** so both fit under the name on a phone. `tests/loadingWords.luau` holds every number in a tip against the rule it comes from, because two old tips stayed up after the rules had changed.
- **Joining never takes longer because of the screen.** It shows what is really going on: connected, loading the hangar, your mech is ready. It goes as soon as the game has loaded and the player's save and pilot are there, 15 seconds after loading at the latest. Until 2026-12-25 players saw Roblox's own screen there. [Roblox's guide](https://create.roblox.com/docs/players/loading-screens) says how to replace it.
- The words are in `src/shared/LoadingWords.luau`, and the ids of the pictures are `LoadingJoin` and `LoadingHome` in `src/client/UiImages.luau`. Justin had both uploaded on 2026-12-25. An arena without a picture is dark behind the words.

#### Matches on their own servers

Justin chose this on 2026-12-24 after reading [what match servers do to the loop](https://claude.ai/artifact/6Yv8YeCzSMhyf6v7Zk4rJY): every match gets its own server, filled with players from all hangar servers. **It switches itself on once Dry Dock's place is published,** because Justin decided on 2026-12-27 to put that map in, publish it and test it then: "No don't leave it out, we can put it in and I'll publish it then you can test it". The move still has to be measured there: good is 20 seconds or less in 9 of 10 tries, from the end of the countdown to moving in the arena, and over 40 seconds it isn't worth it. While The Mechyard is the only map, or if a server can't find out within 8 seconds which maps have a place, FIGHT works on the hangar server as described above (Claude's choice). The attribute `MatchServers` = false on Workspace keeps it off, and true has it on with one map too. It never runs in Studio, in a private server or on a map with airlocks. There, FIGHT works as described above. `tests/matchServer.luau` plays whole matches across several servers.

What that page promises:

- **FIGHT waits up to 20 seconds,** or gets into a match that started less than 45 seconds ago. Whoever comes late takes a bot's place.
- **The loading screen lasts as long as the move** ([on the way back](../screens/ten/loading-back.jpg)). It shows our own picture instead of Roblox's. Then the lift goes up as always.
- **Whoever is out** goes back to a hangar server, or presses FIGHT AGAIN at once. FIGHT AGAIN goes straight from one match into the next, with one loading screen.
- **Squads always travel together.**
- **If the move fails 5 times,** the match runs on the hangar server, the way FIGHT works without match servers. The same if a player is still there 45 seconds after the first try, however often it failed until then (Claude's choice).

The rest is Claude's choice:

*The shared queue*

- Each mode and bracket has its own queue. A squad is queued, matched and moved as one. If somebody joins or leaves a queued squad, it keeps the time it has waited.
- Squads go in the order they pressed FIGHT. A match starts at once when it is full, and otherwise up to 4 seconds before its oldest squad has waited 20 seconds, because the servers look only every 2 seconds. So nobody waits longer than 20. Bots fill the empty places.
- A match of the same mode that already started comes first. If several have room, the one with the most players gets the next squad.
- A match holds at most 32 mechs.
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

- They come up on a lift of their own, behind the same loading screen: of the lifts that stand in the arena, the free one that is farthest from every other mech. A bot leaves the match at that moment: the one that has dealt the least damage, in Teams one of the team they join. If there are no bots left, nobody leaves. The lid only opens while nobody stands on it. If someone does, the squad waits for another match, with the time it already waited.
- They get paid as everyone, and how long they survived counts from when they came up.
- A match that is over, or that is older than 90 seconds, takes nobody anymore. Whoever arrives then is queued again, with the time they already waited.

*After the match*

- HANGAR on the card of a destroyed mech, and BACK on the results, move the player's squad to a hangar server at once. Everyone who hasn't pressed anything goes when the results close. Roblox picks the hangar server, and prefers those with friends and many players. If the move fails, it is tried again every 30 seconds.
- In a squad nobody can press FIGHT AGAIN for Teams while a squadmate they came with still fights, because the squad travels together. HANGAR lets them wait in the hangar of the match's server until then.
- Teammates go their own ways, so FIGHT AGAIN takes no stranger along. Those who invited or followed each other stay together. If one of them comes late and is about to fight, the other waits for them.

### The arena closes in

Justin approved this on 2026-12-24: "In the last two minutes the safe ground shrinks, so the last squads meet". The model is [Fortnite's storm](https://www.hotspawn.com/fortnite/guide/fortnite-storm-mechanics): players first see where it will end, then it moves. The numbers and details here are Claude's choices, to tune in playtests.

- **When:** with 120 seconds left, and only if at least two squads are still alive and at least one player is among them. A match that ends earlier never sees it.
- **Where:** around the middle of the smallest circle that holds every mech still fighting, moved toward the arena's middle until the final circle fits inside the arena.
- **How it moves:** it starts 200 studs outside the farthest mech, but never smaller than 700 studs, so nobody is outside at first. It stands still for 15 seconds as a warning, then shrinks at an even speed until 15 seconds are left.
- **How small:** 700 studs from middle to edge. The edge never moves faster than 80% of the slowest fighter's walking speed, or 20 studs a second if that is more, so the circle stays larger when it has to.
- **Outside:** a mech loses 2% of its whole health a second, in a bite once a second. Its shield takes it first, then the parts farthest out, one after the other. Nobody gets a kill or damage score for it, and nothing repairs out there. What counts is the middle of the mech over the ground, so flying doesn't help. An admin's god mode still protects.
- **Bots** that are outside walk back in before they fight on.
- **The edge in the world:** a pale yellow see-through wall that players see and shoot through, with a yellow line with black stripes on the ground. The wall is 600 studs high and follows the hills in steps, like a fence on a hillside. In a large circle only the stretch of the line by the camera is drawn, about 5,800 studs of it, and by the camera it lies on every slope and cliff (Claude's choice). Up close the wall and its posts are almost clear, and so is all of it between the camera and your own mech. In the smallest circle, which is around the whole view, the wall is still thin, and the posts and the line on the ground show it. So it never colors the view (Claude's choice, after two tries in Studio). Those in the match and those who watch it see it. The hangar stands inside the arena, so nobody else does.
- **What a pilot reads** ([picture](../screens/ten/closing.jpg), [outside](../screens/ten/outside.jpg)): while the circle stands still, "The arena closes in 0:10" and how far the edge is, under the squads' scores. Outside, a red plate says to get back in and how far, with an arrow to the nearest safe ground, and that health drains and nothing repairs. The edges of the screen turn red, steady with fewer flashes on. On a small screen the plate moves aside or down, clear of the weapons, the lines and the crosshair. Where that isn't enough it leaves out the triangle (Claude's choice).
