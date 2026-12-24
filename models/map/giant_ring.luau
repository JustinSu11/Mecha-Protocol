--!nocheck
-- Builds the whole hangar ring of docs/maps/giant-bay.md: all 32 bays with their docks in the halls of giant_plan.luau, the
-- eight practice arenas, the wall that closes the ring between two halls, and the plain ground behind it.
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
-- The arena thread names the final color once its ground is judged in Studio.
local GROUND = Color3.fromHex("#7C7468")

-- The gap between two halls: how wide it is in degrees, how many flat pieces about as wide as a bay close it, half of one in
-- radians, and how far out their middles are, so that their corners meet those of the halls.
local GAP = 360 * Plan.HALL / Plan.BAYS - Plan.HALL * Plan.STEP
local PIECES = math.ceil(GAP / Plan.STEP - 0.01)
local HALF = math.rad(GAP / PIECES / 2)
local NEAR = Plan.ARENA * math.cos(HALF) / math.cos(math.rad(Plan.STEP / 2))

-- Calls `each` with the direction of every piece, in radians, and its number in its gap.
local function betweenHalls(each)
	for hall = 1, if PIECES > 0 then Plan.BAYS / Plan.HALL else 0 do
		for index = 1, PIECES do
			each(math.rad(Plan.turn(hall * Plan.HALL, 0.5) + (index - 0.5) * GAP / PIECES), index)
		end
	end
end

-- The wall from the end of one hall to the start of the next one.
local function closeRing(yard, ring)
	local old = ring:FindFirstChild("RingWall")
	if old then
		old:Destroy()
	end
	local wall = Instance.new("Model")
	wall.Name = "RingWall"
	-- Every device keeps it, like the halls.
	wall.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local middle = CFrame.new(yard:GetPivot().Position)
	betweenHalls(function(turn)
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
		local x0, x1 = NEAR * math.tan(HALF), BACK * math.tan(HALF)
		add("Part", "Wall", "Front", V(2 * x0, ROOF, THICK), CFrame.new(0, ROOF / 2, NEAR + THICK / 2), CONCRETE)
		local y, z, long = ROOF + 6, (NEAR + BACK) / 2, BACK - NEAR
		add("Part", "Cap", "Top", V(2 * x0, 12, long), CFrame.new(0, y, z), DARK)
		for _, s in { -1, 1 } do
			-- The high end of a wedge is at its back, and its up goes along the wall.
			local frame = CFrame.fromMatrix(V(s * (x0 + x1) / 2, y, z), V(0, -s, 0), V(s, 0, 0), V(0, 0, 1))
			add("WedgePart", "Cap", "Top", V(12, x1 - x0, long), frame, DARK)
		end
	end)
	wall.Parent = ring
	return `Ring wall: {#wall:GetChildren()} parts`
end

-- Flat ground from the ring to behind the foundry, seen from high up in the arena and past a mech so tall that its pilot
-- loses the roof. The terrain of the arena ends at the ring. Nobody gets out here.
local function groundBehind(yard, ring)
	local old = ring:FindFirstChild("OuterGround")
	if old then
		old:Destroy()
	end
	local ground = Instance.new("Model")
	ground.Name = "OuterGround"
	-- Every device keeps it, or the foundry floats for a player on the far side of the arena.
	ground.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local middle = CFrame.new(yard:GetPivot().Position)
	-- From one distance to another, `half` radians to each side. Two neighbors overlap, so they lie at different heights.
	local function plate(turn, half, from, to, top)
		local part = Instance.new("Part")
		part.Name = "Ground"
		part.Anchored = true
		part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		part.Size = V(2 * to * math.tan(half), 4, to - from)
		part.CFrame = middle * CFrame.Angles(0, turn, 0) * CFrame.new(0, top - 2, (from + to) / 2)
		part.Color, part.Material = GROUND, Enum.Material.Ground
		part.CastShadow, part.CanTouch = false, false
		part.Parent = ground
	end
	-- Under the halls and practice arenas, from behind the shafts of the lifts on. No plate is longer than Roblox allows.
	local AROUND, START, DEEP = 40, Plan.DOOR + 65, 1487
	for row = 0, 2 do
		for index = 1, AROUND do
			local from = START + row * DEEP
			plate(
				math.rad(360 / AROUND * index),
				math.pi / AROUND,
				from,
				from + DEEP,
				if index % 2 == 0 then -6 else -9
			)
		end
	end
	-- Between two halls it starts right behind the wall.
	betweenHalls(function(turn, index)
		plate(turn, HALF, NEAR + THICK, START + 20, if index % 2 == 0 then -7 else -10)
	end)
	ground.Parent = ring
	return `Outer ground: {#ground:GetChildren()} parts`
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
	table.insert(said, groundBehind(yard, ring))
	return table.concat(said, "\n")
end
