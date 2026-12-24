# Studio test of the bug hunt's fixes

Branch `tmp/bug-hunt` = dev + about 50 open draft fixes (PRs 1196 to 1244, plus 1185, 1188, 1164). None ran in Studio yet.
Goal: find out which of them work for a player, with huge, lopsided mechs, and which break something.

## Rules
- Local copy only. Never open, save or publish the shared place. No uploads. No purchases with real Robux.
- One Studio window of your own at most, own worktree, own temp folder. Leave other sessions' windows, files and servers alone;
  stop only programs you started. Close your window at the end (save_place for the local file, then close_place).
- Use the Roblox Studio MCP tools (execute_luau, screen_capture, start/stop play, virtual input). Don't take over the mouse or
  keyboard, and don't record the screen. Studio's own screen_capture of your window is fine.
- Don't change game code. If something is broken, write down what you saw and the likely line. I fix it.

## Set up
1. `git fetch origin tmp/bug-hunt`, `git worktree add --detach <temp folder> origin/tmp/bug-hunt`.
2. `rojo build -o code.rbxl` there. Newest local map: look for the copy that the sessions testing `tmp/next-round` used last (local
   .rbxl files in their temp folders, today's date). Copy it, never edit it. `lune run tmp-bug-hunt/place.luau <map copy> code.rbxl test.rbxl`.
3. Open test.rbxl in your own Studio window (open_place). Put `tmp-bug-hunt/WildBuilds.luau` in as a ModuleScript for the tests.
   To pilot one: in the Play server, set the player's save build (`PlayerData.get(player).builds[...]`), then `Docks.dock(player)`.
4. The first line of your report: which commit and which map copy.

## Tests, most important first. For each: PASS, FAIL (what you saw, with numbers) or NOT RUN (why)
A. **Nothing honest gets pulled back** (1197, 1198, 1207). With builds 1 to 8, the starter mech, a hover mech, a wheeled one and one with
   thrusters: drive at full speed with boost over the hills for 60 s each, jump off a ledge, blink, get rammed. Log each time the server moves the mech back
   (MoveGuard). It must be 0. Then break off all wheels of a boosting mech in one hit: it isn't yanked back.
B. **A whole match against bots** (1201, 1202, 1208, 1209, 1210, 1212): ready up, ride the lift, fight, die or win, get paid, back in the dock, next
   break starts. Bots move, turn and fire more than one kind of gun, and never stand still more than about 5 s on open ground. No red errors in the output. Do it twice.
C. **Shots hit the block under the crosshair** (1196): a bot mech walks sideways 200 to 400 studs away; aim close to the edge of a single cube
   (compute the screen point of a spot 0.5 studs inside the edge), fire 20 single shots. Count how many damage that exact block. Before: 3 of 10.
D. **Many mechs grinding** (1199): two huge builds pushed together for 20 s. Server frame time (Heartbeat) before and during; no freeze over 100 ms.
E. **Lowest ground** (1207): sample the terrain and floor heights of SoloYard on a 50-stud grid with raycasts. Report the lowest height, and the
   height of the dome's base that DomeShape uses.
F. **New MECHS tab** (1238): hangar > PARTS > MECHS, on PC and in the emulator as a phone, sideways and upright. screen_capture of each. Give the save a
   second build (`table.insert(data.builds, ...)`), press PILOT THIS: the mech in the dock changes; edit and save it; switch back: the first is unchanged.
G. **Shields and far mechs** (1232, 1192): a mech with a shield that streams out and in again has one bubble.
H. **Weapon keys** (1200, 1203): a mech with 3 kinds; shoot off all guns of kind 1: the others keep their key and place. Press 2 then 3 fast: 3 is picked.
I. **Hover** (1241, 1205): with two test players (StudioTestService:ExecuteMultiplayerTestAsync), one sinks a hover mech to 2 studs; on the other's screen
   the pads don't go into the ground. A top-facing thruster lifts.
J. **Dock** (1244): build 1 and 2 turn all the way around in Dock01: the mech's height never jumps. On foot the elevator still carries you.
K. **First fight** (1213, 1214, 1215): a new save: the lesson runs to the end; shoot off your own only gun during it: it comes back.
L. **Wreck pieces**: does a ray from the camera or a shot hit loose wreck blocks (CanQuery false with CanCollide true)? Say what `workspace:Raycast` returns.
M. **Knocked over panel**: knock the mech over, screen_capture of the panel on PC and as a phone sideways.
N. Everything else that looks wrong to you as a player on the way. That is the point of this.

Send results as you get them, at least after A, B and C, and pictures in the branch `tmp/bug-hunt-pictures` (jpg, under 300 KB each).
