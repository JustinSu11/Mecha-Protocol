# Pilots and mechs

## Pilots and mechs

### Piloting

Pilots don't sit inside their mech. Each hangar dock has a piloting rig: the pilot steps in, is wired up, and controls the mech from there. The rig is where the story's danger comes from, because what kills the mech kills the pilot.

- **Plugging in:** the pilot uses the rig at their own dock. Its prompt uses E, and the builder's prompt next to it uses B, so both always show and neither hides the other (Claude's choice, after a playtest on 2026-12-20 couldn't open the builder). Other pilots don't see them, because only the owner can use them, and no prompt shows behind an open window or wheel (Claude's choice). The camera switches to the mech, and controls work as described in [Movement and controls](movement.md#movement-and-controls). While a pilot is plugged in, mechs go through them, their own and everyone else's, so no mech stands on or bumps a pilot in a rig (Claude's choice, after a wide, low mech jumped onto its own pilot's head on 2026-12-24).
- **In sync:** the pilot's body in the rig acts out what the mech does, such as stepping, aiming and punching. This is animation only and never affects the fight. Pilots step at the pace of their mech, raise their arms toward what they shoot at, and take turns with their fists. It works on R15 avatars. When they plug in, the rig wires them up with a small blue flash and they brace into it over 0.8 seconds. Each hit on their mech throws their upper body and head back, fast, and they recover within half a second. While thrusters push their mech ahead, they lean 15 degrees into it. The dock answers too: when they plug in, its clamp lights come on in pairs around the turntable, starting from the way out, and the rig's two cables pull in toward them; when the mech leaves, the rig's light pulses amber twice. Danny's agent picked those as art director (HANDOFF D96). The pilot's moves are Claude's choice, after the pilots who feel every blow in Pacific Rim, when Justin asked for pilot animations on 2026-12-21.
- **Unplugging:** outside a match, a pilot can unplug at any time. The mech goes back to its dock. During a match they can't unplug.
- **Dying:** when the mech explodes, the rig overloads and kills the pilot. Keep it quick and bloodless, with sparks and a flash, so the game suits Roblox's younger players.

### Emotes

**Pilots on foot react to what is around them.** Justin asked on 2026-12-22 to see the inverse kinematics method on this game. While a pilot stands, each foot rests on the ground under it. Their head turns to the closest pilot in front of them within 15 studs, or to anything tagged `LookTarget`. Their right hand goes to the control they use, if it is within 4 studs. Walking, sitting and emotes keep their own animations. The distances are Claude's choice, and Justin still has to see it.

Pilots on foot in the hangar can wave, point, cheer, laugh, dance in three ways, and look for a squad. Justin asked on 2026-12-21 for emotes on a wheel, and that each one shows a 3D figure doing it, like in RIVALS.

- **The wheel:** hold G, point and let go, or tap G and click. The numbers 1 to 8 pick right away. A controller uses the D-pad down, the left stick and A. Phones have an EMOTE button.
- **All eight are free.** The moves are the ones every Roblox avatar has, except the raised arm of Squad up. The names Groove and Shuffle, and which emotes there are, are Claude's choice.
- Any step ends an emote, and so does getting into the rig. In the mech, the builder or a window, the wheel doesn't open.
- **Change emotes:** the button at the bottom right of the wheel, or Y on a controller, opens the [approved screen](../screens/README.md#the-emote-wheel-and-finding-a-squad). Pick an emote, then its place, and the two swap. The order is saved with the player.

### Pilot outfits

**Pilots change clothes the way they do in Brookhaven.** Justin asked on 2026-12-24 whether the big role-play games sell outfits for Robux from inside the game, and on 2026-12-25 decided: "However brookhaven does it". So OUTFIT in the hangar's menu opens an editor for the pilot, after [Brookhaven's](https://brookhaven.fandom.com/wiki/Avatar_Editor) ([its makers' guide](https://www.brookhavenrp.com/guides/avatar), both read on 2026-12-25), in the look of our own screens. The [frames](../screens/README.md#pilot-outfits) went to him the same day, he asked to see it in Roblox first, and after the pictures from Studio he said to put it in.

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
- **What a pilot uses fits a pilot, not a mech.** Justin said on 2026-12-24 that the pilot rig and the build desk had the wrong scale: they were drawn for someone about 10 studs tall. For a 5-stud pilot, the rig is 8 studs high with about 7 between its arms, and the desk is 11 wide with its worktop at 3 (Claude's numbers). [station.luau](../../models/map/station.luau) gives the rig and desk of a dock that size.
- **Every dock has a lift to the head of the mech.** Justin asked for it on 2026-12-24, like the one in MechWarrior 5, in place of the catwalks that every dock has had. It is optional, for getting a close look at the upper parts and showing off the size. It comes with [the bay for mechs of 33 cubes](../maps/giant-bay.md), and until then the docks keep their walkways.
- **Getting around on foot:** pilots need trams or quick travel between docks, the spectator area, the practice arenas and the elevator. The wider ring makes a full lap on foot impractical. For now, a Travel menu takes players on foot to their own dock or any stop placed in the map. It also lists the friends and squadmates on the server and takes them to that person's dock, a few steps in front of the rig: friends first, at most the 6 nearest to the player's own dock (the order, the number and the spot are Claude's choice).
- **Friends dock together:** a player who joins while a friend is on the server gets the free dock nearest to that friend's, and without a friend the one nearest to a squadmate's. While Roblox hasn't answered about friendships yet, what it already said counts, so no dock waits for it. Bots' docks are only taken when no other is free, as before (Claude's choice).
- **It has to feel heavy.** Slow, weighty steps, dust and deep sound sell the size more than extra height does. Steps never shake the camera.
- **Numbers to redo:** mech speeds, weapon ranges and the collision damage numbers were written before the size was set. Milestone 1 retunes them at full scale.

Pacific Rim, Power Rangers, Mickey 17 and Gachiakuta are inspirations only. Never use their names, logos, designs or terms in the game.
