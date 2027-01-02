# The hangar

### The hangar ring

The lobby is one giant connected mech hangar: a ring of 32 docks around one yard, where everyone waits together until the match starts. Justin chose this on 2026-12-24: "I want them to be forced together so that the gathering area cant be empty". So the arena is no longer in the middle of the ring but stands outside of it. Mechs stay parked in the docks, and players can pilot them out into the yard. A [FIGHT button](match.md#match-cycle) queues them for a match. In the yard there are targets to shoot at, a stage for pilots and a road for the Getaway, the train that a mech pulls. Justin approved that layout on 2026-12-24, without the launch pads that Claude had proposed. The numbers, a picture and the references are in [the hangar](../maps/giant-bay.md). Players can:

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
- **No bots in the yard.** Justin decided this on 2026-12-24. Only players drive around there, and [bots](first-session.md#bots) join in the arena. The mech of a new player's first fight still stands there and shoots back at that player (Claude's reading).
- A yard target is a mech without a pilot, built from Junk-Grade parts. It never moves, never shoots and can't be pushed. Where one stands, the map says. Claude's choice: a small car, a walker and an armored car in turn.
- A destroyed target explodes like any mech and stands there whole again 8 seconds later. A hurt one is whole again after 20 seconds without a hit. It waits while a mech stands in its place. Both times are Claude's choice.
- A target pays nothing: no Scrap, XP, kills or anything else that counts, and destroying it repairs nothing. A hit on it still shows its mark and its number, so a player sees what a gun does (Claude's choice).
- Shots stop at the yard's edge. A mech that leaves is disarmed and back at full health.
- **Nobody flies out.** Justin asked twice on 2026-12-24 how flying mechs are kept in. The same see-through forcefield as over the arena closes the yard about 1,600 studs up. Mechs, blinks and shots stop at it, and the server puts a mech back that gets past it (Claude's answer to him, with Claude's numbers).
- **The big screens on the stage show the lobby's top performers.** Justin decided on 2026-12-24 that mechs show there between fights and live scores during one, and that not every mech gets up there: "top performers in the lobby based off of their stats". Three pilots take turns, ranked by [K/D](builds.md#player-statistics) (Claude's choice). The live scores are those of the fight on this server. Matches on their own servers don't send theirs yet. The rest is in [yard-look.md](../maps/yard-look.md).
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
