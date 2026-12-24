--!nocheck
-- Builds the shell of a bay of docs/maps/giant-bay.md: its floor, walls, roof, airlock and lift shaft, at their final size.
-- dock.luau then puts the dock into it.
--
-- Run it in Studio: `require(giant_bay)(workspace.SoloYard, slot, options)`, with the number of the bay from 1 to 32. The old
-- bay goes to ServerStorage.HangarLeftovers. `options.shell` builds only the shell, for the bays beside a bay that gets
-- tried out, and `options.ends` closes the hall on that side of the bay: "Left", "Right" or both.
--
-- Every part is plain. The modeled pieces of the hangar go in front of it, and it stays as what mechs and pilots bump into.
-- For the scripts that place those pieces, each part carries these attributes:
-- - BayPiece: its kind, which is also its name
-- - Slot: the number of its bay
-- - Side: "Front" (towards the arena), "Back", "Left", "Right", "Top" or "Floor". Left and right are those of a mech in its
--   dock, which looks at the airlock: right is +x.
-- - Room: "Bay", "Airlock", or "Arena" for the wall between two airlocks
-- What hangs over a mech also gets the tag "Overhead", and so do the leaves of the door. src/client/Overhead.luau takes that away
-- for the pilot of a mech so tall that its camera doesn't fit under the roof.
-- Running it again replaces only what it made.

local ServerStorage = game:GetService("ServerStorage")

local V = Vector3.new

local Plan = require(script.Parent.giant_plan)
-- Half the angle between two bays of a hall.
local HALF_TURN = math.rad(Plan.STEP / 2)
local ARENA, DOOR, DOCK, WALL = Plan.ARENA, Plan.DOOR, Plan.DOCK, Plan.WALL
-- The way of a mech from the dock to the lift: how wide and how high.
local WIDE, HIGH = 360, 350
-- The plate of the roof, and the lowest edge of the beams under it.
local ROOF, BEAMS = 440, 394
local THICK = 16
-- The platform that sinks into the ground with the mechs on it, and how far.
local PLATFORM, SHAFT = 360, 352
-- The door hangs over its doorway in this many leaves, one behind the other, because there is no room for it in one piece.
local LEAVES = 4
-- How far each leaf overlaps the next one, so no light shines through. DockPlan.OVERLAP is the same.
local OVERLAP = 1
-- The way into a practice arena runs this far beside the line between two bays, towards the next bay, because the lift of the
-- first one stands closer to it. giant_practice.luau has the same number.
local ASIDE = 20

-- The modeled walls stand this far in front of the plain ones, with a plinth this high.
local PLINTH, PLINTH_HIGH = 30, 56

local CONCRETE, STEEL, DARK, LIGHT =
	Color3.fromHex("#8A857B"), Color3.fromHex("#6A6865"), Color3.fromHex("#3A3C3E"), Color3.fromHex("#FFF1DC")

local function half(z)
	return z * math.tan(HALF_TURN)
end

return function(yard, slot, options)
	options = options or {}
	local ring = yard.HangarRing
	local two = string.format("%02d", slot)
	local dock, lock = ring.Docks[`Dock{two}`], ring.Airlocks[`Airlock{two}`]
	-- The bay's own axes: x along the hall, y up, z away from the arena, and 0 at the middle of the arena.
	local bay = CFrame.new(yard:GetPivot().Position) * CFrame.Angles(0, math.rad(Plan.turn(slot)), 0)

	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
	leftovers.Name = "HangarLeftovers"
	leftovers.Parent = ServerStorage
	local function aside(item)
		if item then
			item.Name = `Old {item.Name}`
			item.Parent = leftovers
		end
	end

	local shell = ring:FindFirstChild(`Shell{two}`)
	if shell then
		shell:Destroy()
	else
		aside(ring.Concourse:FindFirstChild(`Bay{two}`))
	end
	shell = Instance.new("Model")
	shell.Name = `Shell{two}`
	shell:SetAttribute("Slot", slot)
	-- Every device keeps the plain hall. The ring is wider than what devices load around a player (3,328 studs), so without this
	-- the arena has no wall on its far side. The modeled pieces in front of it still load only nearby.
	shell.ModelStreamingMode = Enum.ModelStreamingMode.Persistent

	local function mark(part, name, side, room)
		part.Name = name
		part.Anchored = true
		part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		part:SetAttribute("BayPiece", name)
		part:SetAttribute("Slot", slot)
		part:SetAttribute("Side", side)
		part:SetAttribute("Room", room or "Bay")
		if side == "Top" or name == "Lintel" then
			part:AddTag("Overhead")
		end
		-- The sun of the hangar (src/client/HangarLight.luau) shines on mechs and docks through the roof and the walls.
		part.CastShadow = name == "Pier" or name == "PierFoot"
		return part
	end
	-- A block from one corner to the other, in the bay's axes or in those of `frame`.
	local function block(name, side, room, x0, y0, z0, x1, y1, z1, color, frame)
		local part = mark(Instance.new("Part"), name, side, room)
		part.Size = V(x1 - x0, y1 - y0, z1 - z0)
		part.CFrame = (frame or bay) * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
		part.Color = color
		part.Material = Enum.Material.Metal
		part.Parent = shell
		return part
	end
	-- A plate between two distances from the arena, as wide as the bay is there: a block and a wedge on each side.
	local function plate(name, side, room, z0, z1, y0, y1, color)
		local x0, x1 = half(z0), half(z1)
		block(name, side, room, -x0, y0, z0, x0, y1, z1, color)
		for _, s in { -1, 1 } do
			local part = mark(Instance.new("WedgePart"), name, side, room)
			part.Size = V(y1 - y0, x1 - x0, z1 - z0)
			-- The high end of a wedge is at its back, and its up goes along the hall.
			part.CFrame = bay
				* CFrame.fromMatrix(
					V(s * (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
					V(0, -s, 0),
					V(s, 0, 0),
					V(0, 0, 1)
				)
			part.Color = color
			part.Material = Enum.Material.Metal
			part.Parent = shell
		end
	end

	-- The hall.
	-- The floor starts where the platform of the airlock ends, in the middle of the doorway.
	plate("Floor", "Floor", "Bay", ARENA + 4 + PLATFORM, WALL + THICK, -4, 0, STEEL)
	plate("Roof", "Top", "Bay", DOOR - THICK, WALL + THICK, ROOF, ROOF + 12, DARK)
	local x = half(WALL)
	-- Beside a way into a practice arena, the wall ends where giant_practice.luau puts the doorway.
	local function open(side)
		return options.practice == side
	end
	local function beside(aside)
		return x - (WIDE / 2 + 4 + aside) / math.cos(HALF_TURN)
	end
	-- Keeps pilots on foot out of the plinth of a modeled wall. Mechs go through it (src/server/Docks.luau).
	local function plinth(side, x0, z0, x1, z1, frame)
		block("WallFoot", side, "Bay", x0, 0, z0, x1, PLINTH_HIGH, z1, STEEL, frame)
	end
	local left, right = if open("Left") then -beside(ASIDE) else -x, if open("Right") then beside(-ASIDE) else x
	block("Wall", "Back", "Bay", left, 0, WALL, right, ROOF, WALL + THICK, CONCRETE)
	plinth("Back", left, WALL - PLINTH, right, WALL)
	x = half(DOOR)
	plinth("Front", -x, DOOR, -WIDE / 2, DOOR + PLINTH)
	plinth("Front", WIDE / 2, DOOR, x, DOOR + PLINTH)
	block("Wall", "Front", "Bay", -x, 0, DOOR - THICK, -WIDE / 2, ROOF, DOOR, CONCRETE)
	block("Wall", "Front", "Bay", WIDE / 2, 0, DOOR - THICK, x, ROOF, DOOR, CONCRETE)
	-- It starts right in front of the top leaf of the door.
	block("Lintel", "Front", "Bay", -WIDE / 2, HIGH, DOOR - 1.9, WIDE / 2, ROOF, DOOR + 4, CONCRETE)
	for z = DOOR + 60, WALL - 40, 120 do
		block("RoofBeam", "Top", "Bay", -half(z), BEAMS, z - 7, half(z), ROOF, z + 7, DARK)
	end
	-- Between this bay and the next one: two deep piers with their feet, clear of the lane in front of the docks.
	local function piers(s, side)
		local frame = bay * CFrame.Angles(0, s * HALF_TURN, 0)
		for _, pier in { { WALL - 135, WALL + 22 }, { WALL - 365, WALL - 295 } } do
			block("Pier", side, "Bay", -15, 0, pier[1], 15, ROOF, pier[2], CONCRETE, frame)
			block(
				"PierFoot",
				side,
				"Bay",
				-29,
				0,
				pier[1] - 20,
				29,
				56,
				math.min(pier[2] + 20, WALL + 22),
				STEEL,
				frame
			)
		end
	end
	if not open("Right") then
		piers(1, "Right")
	end
	for side, s in { Left = -1, Right = 1 } do
		if options.ends and table.find(options.ends, side) then
			if s == -1 and not open(side) then
				piers(s, side)
			end
			local frame = bay * CFrame.Angles(0, s * HALF_TURN, 0)
			block("EndWall", side, "Bay", -4, 0, DOOR - THICK, 4, ROOF, WALL + 40, CONCRETE, frame)
			plinth(side, math.min(-s * 4, -s * (4 + PLINTH)), DOOR, math.max(-s * 4, -s * (4 + PLINTH)), WALL, frame)
		end
	end
	-- Roblox lights reach 120 studs, so they hang on the beams only to show the roof, and the lamps of the dock light the mech.
	for z = DOOR + 180, WALL - 40, 240 do
		for along = -1, 1 do
			local lamp = block(
				"HallLamp",
				"Top",
				"Bay",
				along * 250 - 60,
				BEAMS - 5,
				z - 6,
				along * 250 + 60,
				BEAMS,
				z + 6,
				LIGHT
			)
			lamp.Material = Enum.Material.Neon
			lamp.CastShadow = false
		end
	end

	-- The airlock: a room as wide as its platform, open towards the arena behind its force field.
	for side, s in { Left = -1, Right = 1 } do
		local inner, outer = s * WIDE / 2, s * (WIDE / 2 + THICK)
		local x0, x1 = math.min(inner, outer), math.max(inner, outer)
		block("Wall", side, "Airlock", x0, 0, ARENA, x1, ROOF, DOOR - THICK, CONCRETE)
		-- The wall that the arena sees between two airlocks.
		local far = s * half(ARENA)
		x0, x1 = math.min(outer, far), math.max(outer, far)
		block("Wall", side, "Arena", x0, 0, ARENA, x1, ROOF, ARENA + THICK, CONCRETE)
		x0, x1 = math.min(inner, outer), math.max(inner, outer)
		block("ShaftWall", side, "Airlock", x0, -SHAFT - 20, ARENA, x1, 0, DOOR, DARK)
	end
	local low = -SHAFT - 20
	-- Over the opening towards the arena.
	block("Wall", "Front", "Arena", -WIDE / 2, HIGH, ARENA, WIDE / 2, ROOF, ARENA + THICK, CONCRETE)
	block("Roof", "Top", "Airlock", -WIDE / 2, HIGH + 44, ARENA, WIDE / 2, HIGH + 56, DOOR - THICK, DARK)
	-- Closes what lies between the airlocks from above. The fence and the power works stand on it (giant_outside.luau).
	plate("Cap", "Top", "Arena", ARENA, DOOR - THICK, ROOF, ROOF + 12, DARK)
	block("ShaftWall", "Front", "Airlock", -WIDE / 2, low, ARENA - THICK, WIDE / 2, 0, ARENA, DARK)
	block("ShaftWall", "Back", "Airlock", -WIDE / 2, low, DOOR - 9, WIDE / 2, -4, DOOR, DARK)
	block("ShaftFloor", "Floor", "Airlock", -WIDE / 2, low - 4, ARENA, WIDE / 2, low, DOOR, DARK)
	shell.Parent = ring

	-- What the code looks for keeps its name, and everything else of the old airlock goes.
	local middle = ARENA + 4 + PLATFORM / 2
	local kept = { Platform = true, HangarDoor = true, Forcefield = true, ReadyCenter = true, Exit = true }
	if not lock:GetAttribute("Giant") then
		local old = Instance.new("Folder")
		old.Name = `Old {lock.Name}`
		old.Parent = leftovers
		for _, item in lock:GetChildren() do
			if not kept[item.Name] then
				item.Parent = old
			end
		end
		lock:SetAttribute("Giant", true)
	end
	-- Where the game last saw them (src/server/ArenaLaunch.luau).
	lock.Platform:SetAttribute("Home", nil)
	lock.HangarDoor:SetAttribute("Home", nil)
	-- What rode on the old platform.
	lock.Platform:ClearAllChildren()
	lock.Platform.Size = V(PLATFORM, 6, PLATFORM)
	lock.Platform.CFrame = bay * CFrame.new(0, -3, middle)
	lock.ReadyCenter.CFrame = bay * CFrame.new(0, 60, middle)
	lock.Forcefield.Size = V(WIDE, HIGH, 1)
	lock.Forcefield.CFrame = bay * CFrame.new(0, HIGH / 2, ARENA)
	-- The leaves hang one behind the other. The first one ends highest, and HangarDoor is the last, which reaches the floor. The
	-- first one is closest to the hangar, right behind the lintel, or a dark slot shows over the closed door.
	local leaf = HIGH / LEAVES
	for _, item in lock:GetChildren() do
		if item.Name == "DoorLeaf" then
			item:Destroy()
		end
	end
	local door = lock.HangarDoor
	door:ClearAllChildren()
	door.Size = V(WIDE, leaf + OVERLAP, 3)
	door.Color, door.Material = STEEL, Enum.Material.Metal
	door:AddTag("Overhead")
	for index = 1, LEAVES do
		local part = if index == LEAVES then door else door:Clone()
		part.Name = if index == LEAVES then "HangarDoor" else "DoorLeaf"
		part.CFrame = bay * CFrame.new(0, HIGH + (leaf + OVERLAP) / 2, DOOR - THICK + 3.5 * (LEAVES + 1 - index) - 1.5)
		part:SetAttribute("Leaf", index)
		part.Parent = lock
	end
	if (yard:GetAttribute("LiftDepth") or 0) < SHAFT then
		yard:SetAttribute("LiftDepth", SHAFT)
	end

	if options.shell then
		aside(dock)
	else
		for _, name in { "MechSpot", "MechOrigin" } do
			local spot = dock:FindFirstChild(name)
			if spot then
				spot.CFrame = bay * CFrame.new(0, 0.2, DOCK)
			end
		end
	end
	return `Bay {two}: {#shell:GetChildren()} parts`
end
