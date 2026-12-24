--!nocheck
-- Builds the whole hangar ring of docs/maps/giant-bay.md: all 32 bays with their docks in the halls of giant_plan.luau, the
-- eight practice arenas, and the wall that closes the ring between two halls.
--
-- Run it in Studio: `require(giant_ring)(workspace.SoloYard, tools)`. `tools` has the other scripts of this folder and what they
-- need: `bay` is giant_bay.luau, `practice` is giant_practice.luau, `dock` is dock.luau, and `meshes`, `ids` and `plan` are what
-- dock.luau wants. `dress`, if there is one, gets (yard, slot, practice, ending) once each bay stands, for the modeled pieces in
-- front of the plain ones: the side of the bay with a way into a practice arena and the side where its hall ends, each "Left",
-- "Right" or nil.
-- Running it again replaces only what it made.

local Plan = require(script.Parent.giant_plan)

local V = Vector3.new
-- The wall is as high and as thick as the one that giant_bay.luau puts between two airlocks, and its top reaches as far back.
local ROOF, THICK, BACK = 440, 16, Plan.DOOR - 16
local CONCRETE, DARK = Color3.fromHex("#8A857B"), Color3.fromHex("#3A3C3E")

-- The wall from the end of one hall to the start of the next one, in flat pieces about as wide as a bay.
local function closeRing(yard, ring)
	local old = ring:FindFirstChild("RingWall")
	if old then
		old:Destroy()
	end
	local wall = Instance.new("Model")
	wall.Name = "RingWall"
	local middle = CFrame.new(yard:GetPivot().Position)
	local gap = 360 * Plan.HALL / Plan.BAYS - Plan.HALL * Plan.STEP
	local count = math.ceil(gap / Plan.STEP - 0.01)
	local half = math.rad(gap / count / 2)
	-- Its corners meet those of the halls.
	local near = Plan.ARENA * math.cos(half) / math.cos(math.rad(Plan.STEP / 2))
	for hall = 1, if gap > 0.01 then Plan.BAYS / Plan.HALL else 0 do
		for index = 1, count do
			local turn = math.rad(Plan.turn(hall * Plan.HALL, 0.5) + (index - 0.5) * gap / count)
			local axes = middle * CFrame.Angles(0, turn, 0)
			local function add(class, name, side, size, frame, color)
				local part = Instance.new(class)
				part.Name = name
				part.Anchored = true
				part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
				part.Size, part.CFrame = size, axes * frame
				part.Color, part.Material = color, Enum.Material.Metal
				-- Like the walls of the bays.
				part.CastShadow = false
				part:SetAttribute("BayPiece", name)
				part:SetAttribute("Side", side)
				part:SetAttribute("Room", "Arena")
				part.Parent = wall
			end
			local x0, x1 = near * math.tan(half), BACK * math.tan(half)
			add("Part", "Wall", "Front", V(2 * x0, ROOF, THICK), CFrame.new(0, ROOF / 2, near + THICK / 2), CONCRETE)
			local y, z, long = ROOF + 6, (near + BACK) / 2, BACK - near
			add("Part", "Cap", "Top", V(2 * x0, 12, long), CFrame.new(0, y, z), DARK)
			for _, s in { -1, 1 } do
				-- The high end of a wedge is at its back, and its up goes along the wall.
				local frame = CFrame.fromMatrix(V(s * (x0 + x1) / 2, y, z), V(0, -s, 0), V(s, 0, 0), V(0, 0, 1))
				add("WedgePart", "Cap", "Top", V(12, x1 - x0, long), frame, DARK)
			end
		end
	end
	wall.Parent = ring
	return `Ring wall: {#wall:GetChildren()} parts`
end

return function(yard, tools)
	local ring = yard.HangarRing
	-- What the code measures the arena by, such as its dome (src/server/Dome.luau).
	yard:SetAttribute("ArenaApothem", Plan.ARENA - 2)
	local said = {}
	for slot = 1, Plan.BAYS do
		local dock = ring.Docks[string.format("Dock%02d", slot)]
		local practice, ending = Plan.practiceOf(slot), Plan.endOf(slot)
		table.insert(said, tools.bay(yard, slot, { practice = practice, ends = { ending } }))
		table.insert(said, tools.dock(dock, tools.meshes, tools.ids, tools.plan, { practice = practice }))
		if tools.dress then
			tools.dress(yard, slot, practice, ending)
		end
	end
	for index, slot in Plan.PRACTICE do
		table.insert(said, tools.practice(yard, slot, string.format("Practice%02d", index)))
	end
	table.insert(said, closeRing(yard, ring))
	return table.concat(said, "\n")
end
