--!nocheck
-- Builds the way into a practice arena and the arena itself for mechs of up to 33 cubes, in plain parts at final size. The
-- modeled walls and the ground go in front of them later. docs/maps/giant-bay.md has the reasons for the numbers.
--
-- `require(giant_practice)(yard, slot, name)` puts the practice arena `name` behind the wall between bay `slot` and the next one
-- on its right. Build both bays first, giant_bay.luau with `practice = "Right"` for this one and "Left" for the next one, so
-- they leave the doorway open. The old arena goes to ServerStorage.HangarLeftovers.
local ServerStorage = game:GetService("ServerStorage")

local V = Vector3.new

local Plan = require(script.Parent.giant_plan)
-- Distances from the middle of the match arena: the hangar's outer wall, the end of the way in, and the far wall.
local WALL = Plan.WALL
local ROOM, END = WALL + 140, WALL + 1440
-- The doorway, as wide and as high as the one to the lift.
local WIDE, HIGH = 360, 350
-- How wide the arena is and how high its walls are. An unseen lid at TOP keeps jumping mechs in, high enough for the camera of the
-- biggest one. Shots end there too.
local ACROSS, TALL, TOP = 1500, 440, 900
local THICK = 16
-- How far the way in runs beside the line between the two bays, towards the next one: the lift in the dock of bay `slot` stands
-- closer to that line than anything in the next bay. giant_bay.luau has the same number.
local ASIDE = 20
-- Where pilots on foot arrive with the Travel menu: beside the way in, out of the lane.
local STOP = V(150, 0.05, WALL - 40)

local CONCRETE, STEEL, GROUND = Color3.fromHex("#8A857B"), Color3.fromHex("#6A6865"), Color3.fromHex("#7C7468")

return function(yard, slot, name)
	local ring = yard.HangarRing
	-- The arena's own axes: x towards the next bay, y up, z away from the match arena, 0 at its middle.
	local frame = CFrame.new(yard:GetPivot().Position)
		* CFrame.Angles(0, math.rad(Plan.turn(slot, 0.5)), 0)
		* CFrame.new(ASIDE, 0, 0)

	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
	leftovers.Name = "HangarLeftovers"
	leftovers.Parent = ServerStorage
	local old = ring.PracticeArenas[name]
	if old:GetAttribute("Giant") then
		old:Destroy()
	else
		old.Name = `Old {name}`
		old.Parent = leftovers
	end
	local arena = Instance.new("Model")
	arena.Name = name
	arena:SetAttribute("Giant", true)
	arena:SetAttribute("Slot", slot)

	-- A block from one corner to the other.
	local function block(kind, x0, y0, z0, x1, y1, z1, color)
		local part = Instance.new("Part")
		part.Name = kind
		part.Anchored = true
		part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		part.Size = V(x1 - x0, y1 - y0, z1 - z0)
		part.CFrame = frame * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
		part.Color = color
		part.Material = Enum.Material.Concrete
		part.Parent = arena
		return part
	end

	local half, side = WIDE / 2, ACROSS / 2
	-- The floor lies a little lower than the hangar's where the two meet, so they don't flicker.
	block("Entry floor", -half - THICK, -4.1, WALL - 4, half + THICK, -0.1, ROOM, STEEL)
	block("Slab", -side - THICK, -4.1, ROOM, side + THICK, -0.1, END + THICK, GROUND)
	for _, s in { -1, 1 } do
		local inner, outer = s * half, s * (half + THICK)
		block("Jamb", math.min(inner, outer), 0, WALL - 4, math.max(inner, outer), TALL, ROOM + THICK, CONCRETE)
		local far = s * (side + THICK)
		block("Front wall", math.min(outer, far), 0, ROOM, math.max(outer, far), TALL, ROOM + THICK, CONCRETE)
		inner, outer = s * side, far
		block("Side wall", math.min(inner, outer), 0, ROOM + THICK, math.max(inner, outer), TALL, END, CONCRETE)
	end
	block("Backstop", -side - THICK, 0, END, side + THICK, TALL, END + THICK, CONCRETE)
	block("Header", -half, HIGH, WALL - 4, half, TALL, ROOM + THICK, CONCRETE):AddTag("Overhead")

	-- Weapons work in here. The room has no roof, so it is as bright as outside, and unseen walls keep jumping mechs in.
	local middle = (ROOM + THICK + END) / 2
	local zone = block("Zone", -side, 0, ROOM + THICK, side, TOP, END, GROUND)
	zone.Transparency, zone.CanCollide, zone.CanTouch, zone.CanQuery, zone.CastShadow = 1, false, false, false, false
	local around = {
		{ -side - THICK, TALL, ROOM, side + THICK, TOP, ROOM + THICK },
		{ -side - THICK, TALL, END, side + THICK, TOP, END + THICK },
		{ -side - THICK, TALL, ROOM, -side, TOP, END },
		{ side, TALL, ROOM, side + THICK, TOP, END },
		{ -side - THICK, TOP, ROOM, side + THICK, TOP + THICK, END + THICK },
	}
	for _, box in around do
		local part = block("Containment", box[1], box[2], box[3], box[4], box[5], box[6], GROUND)
		part.Transparency, part.CastShadow = 1, false
	end
	-- Something to hide behind, clear of the nine spots where ClearSpot.luau puts a mech, for one of 330 studs too.
	for _, s in { -1, 1 } do
		block("Cover", s * 625 - 65, 0, middle - 30, s * 625 + 65, 200, middle + 30, CONCRETE)
		block("Cover", s * 187.5 - 20, 0, middle + s * 190 - 80, s * 187.5 + 20, 140, middle + s * 190 + 80, CONCRETE)
	end
	arena.Parent = ring.PracticeArenas

	local stop = ring.TravelStops:FindFirstChild(`Practice arena {tonumber(string.match(name, "%d+"))}`)
	if stop then
		stop.CFrame = frame * CFrame.new(STOP)
	end
	return `{name}: {#arena:GetChildren()} parts between bays {slot} and {slot + 1}`
end
