# Grey-box remake of the Solo arena

Justin asked on 2026-12-19 to look up how Roblox studios make maps, and then to remake our map as grey boxes "just to compare". This is that comparison. **Nothing here changes the game or the map.** Justin has since approved the pinwheel from it: see [pinwheel-layout.md](pinwheel-layout.md).

Everything on this page is Claude's choice unless it names Justin or the [design doc](../DESIGN.md).

## How studios build maps

1. **Grey boxes before art.** Roblox's own team blocks out a space with plain parts first "to test scale, room arrangement, and pathways", and calls it the most dynamic stage ([Beyond the Dark](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture)). Mad Studio wants a top-down sketch and a plain 3D sketch with exact measurements approved before production starts ([guidebook](https://devforum.roblox.com/t/mad-studio-map-layout-design-guidebook/1246963)).
2. **A small kit on a grid.** Beyond the Dark used a 16-stud grid, and one wall panel appears over 1,000 times. Few pieces that fit together beat many one-offs. Our design doc already says this.
3. **Height controls who sees whom.** On a flat map everyone can shoot everyone. Rises give a view, drops force quick decisions ([Roblox's grey-box tutorial](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/greybox-your-environment)).
4. **Fighting spaces have about three ways in,** and never a dead end. Long-range players get their own spots, and close-range players get routes and corners to close in ([guidebook](https://devforum.roblox.com/t/mad-studio-map-layout-design-guidebook/1246963), [Game Developer](https://www.gamedeveloper.com/design/deathmatch-map-design-the-architecture-of-flow)).
5. **A pilot can always tell where they are.** Roblox's tutorial asks "Can users orient themselves anywhere?" at every playtest. A skyline with different shapes does that.
6. **Measure the time to the next fight:** long enough for a breather, short enough that nobody goes hunting ([Game Developer](https://www.gamedeveloper.com/design/deathmatch-map-design-the-architecture-of-flow)).
7. **Assemble in Studio, model in Blender, keep collision simple.** Twin Atlas replaced detailed collision with hulls and uses streaming to stay inside memory ([Roblox interviews](https://about.roblox.com/newsroom/2026/07/roblox-studio-fidelity-creator-interviews-twin-atlas-fluorlite-maximillian-ecos)). Our rule that the plain parts stay as the solid shapes under the models is the same idea.

One number to keep in mind: Mad Studio suggests about 200 by 200 studs for 16 players on foot. Scaled by body size, our 6,400 studs for 32 mechs of 100 studs is close to that. Scaled by speed it is not: see travel time below.

## What the remake changes

![Today's grid and the remake from above](greybox-top.png)

- **Slots in a pinwheel instead of one straight grid.** On a straight grid, the 140-stud paths between slots line up into lanes that cross the whole arena. Danny's agent measured clear shots of 5,160 studs along two of them in the real yard (D56 in the handoff), which is further than the railgun reaches. In a pinwheel of 800-stud slots and 400-stud plazas, a path runs along one slot and one plaza and then meets the middle of the next slot.
- **Plazas between the slots never change.** Each has one tall wreck on one side and level ground for a lift on the other.
- **Every module blocks the view through its own middle,** except Open flats, which is meant to be open.
- **Four tall landmarks near the wall,** each with a different outline, so the skyline tells a pilot where they are in any roll.
- It fits 28 slots and 31 plazas instead of 32 slots. The slot markers are in the place file under `ModuleSlots`, the way `ArenaRotation` reads them, so this layout would need no new code.

The kit has 12 grey-box modules that follow the [module rules](../design/arena.md#the-arena): eight from the design doc's list (Crusher left out), plus a fallen giant, a smelter ruin, a train wreck and a bucket-wheel digger.

![Each module from the side and from above](greybox-kit.png)

## The four checks

`lune run greybox 5` built five random rolls of each layout and measured them on a height map with 10-stud cells. These are estimates to compare two layouts with. Nobody has walked a mech through either.

**Kit, one module at a time**

| Check | Result |
| --- | --- |
| Outline | Pass by the numbers: the two most alike differ by 31 studs on average from the side. By eye it is weaker: from the cockpit most cover is a flat-topped wall about as tall as a mech, and only the chimney, the wheel, the crane and the heap stand out |
| Size | Pass. Cover is either 120 studs or more, which hides a mech, or 60 or less, which a mech shoots over. Ramps are 45 degrees or less. Overhead pieces start at 160 studs or higher |
| Lift ground | Pass. Every module has 200 studs square of level ground with nothing over it |
| Ways out | Pass. From its lift ground a mech reaches 3 or 4 of the 4 sides of every module |

**Whole arena, range over five rolls**

| Check | Same kit on today's grid | Remake |
| --- | --- | --- |
| Longest clear shot at 69 studs up, 20 studs wide | 6,380 studs in every roll | 4,750 to 5,340 |
| Two mechs 2,000 to 3,500 studs apart see each other | 7 to 10% | 4 to 5% |
| Two mechs 1,200 to 2,000 studs apart see each other | 23 to 27% | 18 to 23% |
| Ground more than 300 studs (5 seconds) from cover that hides a mech | 21 to 34% | 26 to 28% |
| Ground a mech can't get to | 0% | 0% |
| Lift ground to the next slot's, at 60 studs a second | 6 to 28 seconds, median 17 to 18 | 6 to 34 seconds, median 16 to 19 |
| Furthest trip across the arena | 92 to 99 seconds | 96 to 107 seconds |

![The skyline from cockpit height](greybox-cockpit.png)

## What it shows

- **The pinwheel helps with long shots, and doesn't solve them.** The lane across the whole arena is gone, and far sightings drop by about half. A clear shot of about 5,000 studs still exists in every roll, on a diagonal through low modules and under the crane. That is as long as in the real yard today.
- **Spacing fails in both.** About a quarter of the ground is more than five seconds from anything to hide behind. Most of it is the road along the wall and the low modules. The banks of Dunes and Crater hide a mech but don't count here.
- **Travel time is the same in both, because the arena is the same size.** Neighbors are 6 to 34 seconds apart, which is a good pace. Crossing the arena takes about 100 seconds of a 6-minute match. With 32 squads that never matters. With the last three it might turn into hunting.
- **This compares layouts, not our real modules.** The left column is this grey-box kit on a straight grid, not the yard in Studio. For a like-for-like number, dump a height map of the real yard with the script below and run `lune run greybox heights <file>`.

## Try it

- `lune run greybox` writes `build/greybox-remake.rbxl`. Open it in Studio on its own: the arena is the model `Workspace.GreyboxRemake`. The light blocks on the plazas are the size of a mech. Nobody has opened this file in Studio yet.
- `.lune/greyboxKit.luau` holds every box. Change one and run it again.

**Height map of the real yard,** for the command bar in a private copy. It returns JSON to save as a file:

```lua
local radius, cell, rows = 3200, 10, {}
local middle = workspace.SoloYard:GetPivot().Position -- the middle of the arena floor
local params = RaycastParams.new()
params.FilterDescendantsInstances = { workspace.SoloYard.Arena, workspace.Terrain }
params.FilterType = Enum.RaycastFilterType.Include
for iz = 0, 639 do
	local row = table.create(640, 0)
	for ix = 0, 639 do
		local from = middle + Vector3.new((ix + 0.5) * cell - radius, 2000, (iz + 0.5) * cell - radius)
		local hit = workspace:Raycast(from, Vector3.new(0, -4000, 0), params)
		row[ix + 1] = if hit then math.max(math.round(hit.Position.Y - middle.Y), 0) else 0
	end
	rows[iz + 1] = row
end
return game:GetService("HttpService"):JSONEncode({ cell = cell, heights = rows })
```
