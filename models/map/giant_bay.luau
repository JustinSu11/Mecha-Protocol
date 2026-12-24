--!nocheck
-- Builds the shell of a bay of docs/maps/giant-bay.md at its final size: its floor, walls and roof, the open gate to the yard, and
-- the launch pad out there with its shaft. dock.luau then puts the dock into it, and giant_yard.luau builds the yard around the pads.
--
-- Run it in Studio: `require(giant_bay)(workspace.SoloYard, slot, options)`, with the number of the bay from 1 to 32. The old
-- bay goes to ServerStorage.HangarLeftovers. `options.shell` builds only the shell, for the bays beside a bay that gets
-- tried out, and `options.ends` closes the hall on that side of the bay, for a bay without neighbors: "Left", "Right" or both.
--
-- Every part is plain. The modeled pieces of the hangar go in front of it, and it stays as what mechs and pilots bump into.
-- For the scripts that place those pieces, each part carries these attributes:
-- - BayPiece: its kind, which is also its name
-- - Slot: the number of its bay
-- - Side: "Front" (towards the yard), "Back", "Left", "Right", "Top" or "Floor". Left and right are those of a mech in its
--   dock, which looks at its gate: right is +x.
-- - Room: "Bay", "Airlock" for the gate, "Arena" for the wall that the yard sees between two gates, or "Pad" for the shaft
-- - Leaf: for each of the four leaves of the door, 1 for the one closest to the hall. The door always stays open, and nothing in
--   the code looks for it.
-- What hangs over a mech also gets the tag "Overhead", and so do the leaves of the door and the wall over the gate.
-- src/client/Overhead.luau takes that away for the pilot of a mech so tall that its camera doesn't fit under the roof.
--
-- The model `AirlockNN` is the launch pad: its platform, which sinks into the ground with the mechs on it, and `ReadyCenter`. It
-- has no `HangarDoor`, and that is how the code tells a pad in the yard from an airlock.
-- Running it again replaces only what it made.

local ServerStorage = game:GetService("ServerStorage")

local V = Vector3.new

local Plan = require(script.Parent.giant_plan)
-- Half the angle between two bays.
local HALF_TURN = math.rad(Plan.STEP / 2)
local ARENA, DOOR, DOCK, WALL = Plan.ARENA, Plan.DOOR, Plan.DOCK, Plan.WALL
-- The gate from the hall to the yard: how wide and how high.
local WIDE, HIGH = 360, 350
-- The plate of the roof, and the lowest edge of the beams under it.
local ROOF, BEAMS = 440, 394
local THICK = 16
-- The platform of the pad, and how far it sinks into the ground.
local PLATFORM, SHAFT = Plan.PAD_WIDE, 352
-- The door hangs over its gate in this many leaves, one behind the other, because there is no room for it in one piece.
local LEAVES = 4
-- How far each leaf overlaps the next one, so no light shines through. DockPlan.OVERLAP is the same.
local OVERLAP = 1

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
	local bay = Plan.axes(yard, slot)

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
	-- the yard has no wall on its far side. The modeled pieces in front of it still load only nearby.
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
	-- A plate between two distances from the middle, as wide as the bay is there: a block and a wedge on each side.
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

	-- The hall. Its floor goes through the gate and meets the one of the yard.
	plate("Floor", "Floor", "Bay", ARENA, WALL + THICK, -4, 0, STEEL)
	plate("Roof", "Top", "Bay", DOOR - THICK, WALL + THICK, ROOF, ROOF + 12, DARK)
	local x = half(WALL)
	-- Keeps pilots on foot out of the plinth of a modeled wall. Mechs go through it (src/server/Docks.luau).
	local function plinth(side, x0, z0, x1, z1, frame)
		block("WallFoot", side, "Bay", x0, 0, z0, x1, PLINTH_HIGH, z1, STEEL, frame)
	end
	block("Wall", "Back", "Bay", -x, 0, WALL, x, ROOF, WALL + THICK, CONCRETE)
	plinth("Back", -x, WALL - PLINTH, x, WALL)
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
	piers(1, "Right")
	for side, s in { Left = -1, Right = 1 } do
		if options.ends and table.find(options.ends, side) then
			if s == -1 then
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

	-- The gate: a way through the building between the hall and the yard, open at both ends.
	for side, s in { Left = -1, Right = 1 } do
		local inner, outer = s * WIDE / 2, s * (WIDE / 2 + THICK)
		local x0, x1 = math.min(inner, outer), math.max(inner, outer)
		block("Wall", side, "Airlock", x0, 0, ARENA, x1, ROOF, DOOR - THICK, CONCRETE)
		-- The wall that the yard sees between two gates.
		local far = s * half(ARENA)
		x0, x1 = math.min(outer, far), math.max(outer, far)
		block("Wall", side, "Arena", x0, 0, ARENA, x1, ROOF, ARENA + THICK, CONCRETE)
	end
	-- Over the opening towards the yard. A tall mech's camera has to follow it out through here.
	local over = block("Wall", "Front", "Arena", -WIDE / 2, HIGH, ARENA, WIDE / 2, ROOF, ARENA + THICK, CONCRETE)
	over:AddTag("Overhead")
	block("Roof", "Top", "Airlock", -WIDE / 2, HIGH + 44, ARENA, WIDE / 2, HIGH + 56, DOOR - THICK, DARK)
	-- Closes what lies between the gates from above. The fence and the power works stand on it (giant_outside.luau).
	plate("Cap", "Top", "Arena", ARENA, DOOR - THICK, ROOF, ROOF + 12, DARK)
	-- The leaves of the open door hang one behind the other over the gate, where the modeled ones go. The first is the closest to
	-- the hall, right behind the lintel, and would end highest if the door closed.
	local leaf = HIGH / LEAVES + OVERLAP
	for index = 1, LEAVES do
		local z = DOOR - THICK + 3.5 * (LEAVES + 1 - index) - 3
		local part = block("DoorLeaf", "Front", "Airlock", -WIDE / 2, HIGH, z, WIDE / 2, HIGH + leaf, z + 3, STEEL)
		part:SetAttribute("Leaf", index)
		part:AddTag("Overhead")
	end

	-- The shaft of the launch pad. The top of its walls is a rim around the pad, in the hole that giant_yard.luau leaves in the floor.
	local pad, low = PLATFORM / 2, -SHAFT - 20
	for side, s in { Left = -1, Right = 1 } do
		local x0, x1 = math.min(s * pad, s * (pad + THICK)), math.max(s * pad, s * (pad + THICK))
		block("ShaftWall", side, "Pad", x0, low, Plan.PAD - pad - THICK, x1, 0, Plan.PAD + pad + THICK, DARK)
	end
	for side, s in { Front = -1, Back = 1 } do
		local z0, z1 = math.min(s * pad, s * (pad + THICK)), math.max(s * pad, s * (pad + THICK))
		block("ShaftWall", side, "Pad", -pad, low, Plan.PAD + z0, pad, 0, Plan.PAD + z1, DARK)
	end
	block("ShaftFloor", "Floor", "Pad", -pad, low - 4, Plan.PAD - pad, pad, low, Plan.PAD + pad, DARK)
	shell.Parent = ring

	-- The pad keeps what the code needs of the old airlock, and the rest goes.
	for _, item in lock:GetChildren() do
		if item.Name ~= "Platform" and item.Name ~= "ReadyCenter" then
			local old = leftovers:FindFirstChild(`Old {lock.Name}`) or Instance.new("Folder")
			old.Name = `Old {lock.Name}`
			old.Parent = leftovers
			item.Parent = old
		end
	end
	-- Where the game last saw it (src/server/ArenaLaunch.luau).
	lock.Platform:SetAttribute("Home", nil)
	-- What rode on the old platform.
	lock.Platform:ClearAllChildren()
	lock.Platform.Size = V(PLATFORM, 6, PLATFORM)
	-- It looks at the middle of the yard.
	lock.Platform.CFrame = bay * CFrame.new(0, -3, Plan.PAD)
	lock.ReadyCenter.CFrame = bay * CFrame.new(0, 60, Plan.PAD)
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
