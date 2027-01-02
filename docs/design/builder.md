# Builder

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
- The models stay stored, so a part can come back. Arms that hit did, as [punching arms](combat.md#combat-and-damage).

**The three checks**

1. **One piece:** every part is joined to the rest. No loose parts. A [drone](combat.md#combat-and-damage) floats beside the mech, but it still belongs to the side it was put on.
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

Medium keeps what a cube had before. The others stand to it as they do in Robocraft, where the four have 2100, 2800, 1500 and 4500 health in its [last version](combat.md#balance-from-robocraft), weigh 10, 70, 0.8 and 2.5, and only compact takes 3 CPU instead of 1. Rounding them is Claude's choice. CPU was Robocraft's build limit. Ours is the part limit, so a compact block counts as three of the 400 parts (Justin agreed on 2026-12-22 that it uses more of the build limit, and three is Robocraft's number).

**Each kind has its own surface**, so players see on any mech what it is made of. Justin approved the four on 2026-12-22, after asking for softer lines on light and compact. A medium block is plain steel with a thin line around each cell, and a compact one has circuit lines, as in Robocraft. A heavy one shows bolted plates and a light one crossed ribs, which is Claude's design. Unpainted, heavy is dark, light is pale and compact is blue-green. Paint changes the color and keeps the pattern, and a finish the player picks covers it (Claude's choice). `models/kit/surfaces.py` makes the pictures. Each pattern also comes moved by half a tile, for shapes with a mesh of one cell, so that a tile always covers a cell from edge to edge.

**The shapes.** The cube is one cell. **Shaped cubes** come with it, as Justin chose on 2026-12-21, like Robocraft's corners, inners and pyramids. As in Robocraft, every side holds other parts except the slanted ones ([Chassis](https://wikiwiki.jp/robocraftjp/Chassis)): a slope its bottom, back, left and right, a corner its bottom, back and right, an inner corner all but its top, and a pyramid only its bottom. The scroll wheel turns them like any part. Each still takes hits as a whole cell (Claude's choice).

**The big cube** is two cells each way, so it has the numbers of eight cubes. For a few hours on 2026-12-22 it had 36 looks with models of their own. Justin took them out, because "we decided to just go with the 4 kinds of building blocks". Players [paint](painting.md#painting) their blocks instead. A mech saved with a look opens with the plain big cube of the same kind.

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

**Size and part limits** exist only because Roblox can't run 32 mechs of unlimited size, and mechs have to fit through the airlocks. A mech may be 330 studs in each direction, see [Scale](pilots.md#scale). The part limit is 400. It was 40, became 100 when the grid came, and went to 400 with the 10-stud cells Justin chose on 2026-12-21, since one frame's space now holds eight cubes. Justin decided on 2026-12-22 to keep 400 and let plain cubes share blocks, see [Part grades](parts.md#part-grades), instead of lowering the limit. In Studio on his PC, with 32 walking mechs bunched together, 400 parts ran at 35 to 37 frames per second before that and at 60, the cap, after it, also with 40 light hits a second. The slowest 5% of frames went from 52 to 56 ms down to 20 ms. Heavy destruction isn't measured. Later that day, slopes, round shapes and body blocks got fewer moving pieces, too, and scripts stopped looking through every block in each frame. Mechs with 240 shapes each went from under 25 to 59.8 frames per second there, and mechs of 70 big blocks from 34 to 60, in all four kinds of block. A limit below 400 also needs `BuildRules.read` to keep reading old saves with more parts, or those saves count as broken. No real phone has been tested. If the higher brackets need bigger mechs than that, give them fewer players per match.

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

- It follows [its frames](../screens/README.md#the-other-screens-robocraft-look), in Robocraft's look.
- **Parts** are put away until PARTS or Q brings them out: a column with the kinds of parts, [the filters](parts.md#filters), and a card for each part the player owns, filled with its grade's color, with how many copies are left. The free blocks come first. A row above the cards picks their kind (medium, heavy, light or compact), as in [its frame](../screens/robocraft/builder-blocks.jpg), and a block in hand changes along. The picked part shows its picture, its numbers and what sets it apart. MORE INFO opens the rest (Claude's choice).
- **Quick slots** along the bottom hold the last nine parts picked.
- **The mech** on the right: a small panel says READY or NOT READY with its main numbers. Clicking it opens all of them: five checks (movement, weapon, size, parts and owned copies) and the mech's health, shield, weight, how much its movement parts carry, speed, turning and firepower. The weight turns red when it is more than they carry, because the mech is slower then (Claude's choice). Everything updates with each change, and a failed check says exactly what is missing.
- **The bar** along the top: build, parts, paint, mirror, undo, how much Power the mech uses out of its bracket's limit, the time left in the match, exit and save. Remove, rotate, redo, center and archive have smaller buttons next to it. The match's other lines stay hidden while building.
- On a phone, the parts and the mech's numbers open over the build and close again. The camera keeps the whole mech in the room the panels leave, so it stays in view. Every tool is a button. A finger turns the view all the way under the mech, and the floor is see-through from there (Claude's choice).
- Leaving with unsaved changes asks first: save and leave, leave without saving, or keep building. A mech that can't be saved yet says what it lacks instead of offering to save it (Claude's choice).
- Painting works as before, inside the same screen: pick a piece, a color and a finish, then click parts, or paint every part at once. On a computer Q closes the paints to paint through the crosshair, P brings them back, and Q brings the parts (Claude's choice).
