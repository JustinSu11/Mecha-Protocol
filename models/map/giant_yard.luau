--!nocheck
-- Builds the yard in the middle of the hangar, where everyone waits together until the match starts: its floor, the stage with the
-- big screens, the road for the train, the practice targets, and the dark basement that mechs sink into at the start. All of it is
-- plain parts at final size. The modeled pieces go in front of them later. docs/maps/giant-bay.md has the reasons, and
-- giant_plan.luau the distances.
--
-- Run it in Studio after the bays: `require(giant_yard)(workspace.SoloYard)`. giant_ring.luau does that. The practice arenas and
-- their stops in the Travel menu go to ServerStorage.HangarLeftovers, because the yard takes their place. Running it again
-- replaces only what it made.
--
-- What the code reads:
-- - HangarRing.StageRadius: how far the stage reaches, so no mech sinks into the ground on it.
-- - HangarRing.YardRadius and HangarRing.YardHeight: weapons work this far from the middle and this high, and hurt no player.
-- - SoloYard.HangarMiddle: the middle of the yard, on its floor.
-- - HangarRing.YardTargets: an unseen box for each target mech. The mech stands on the floor below its middle and looks the same
--   way, and the box is the room it may take up.
-- - HangarRing.TravelStops.Stage: where pilots on foot arrive on the stage.
-- For the scripts that place the modeled pieces, each part carries the attributes BayPiece, its kind, and Room, which is "Yard" or
-- "Basement". The basement needs no modeled pieces.

local ServerStorage = game:GetService("ServerStorage")

local V = Vector3.new

local Plan = require(script.Parent.giant_plan)
local HALF_TURN = math.rad(Plan.STEP / 2)
-- The floor starts under the stage.
local UNDER = Plan.STAGE - 30
local THICK = 4
-- The top of the basement's ceiling, right under the floor, and how many walls it has.
local CEILING, WALLS = -5, 12
-- The longest part that Roblox allows.
local LONGEST = 2048

-- The stage: half of one of its eight sides, the box that carries the screens, and one screen.
local DECK, SIDE = Plan.STAGE_HIGH, Plan.STAGE * math.tan(math.pi / 8)
local HEAD, HEAD_LOW, HEAD_HIGH = 270, 233, 551
local SCREEN, SCREEN_HIGH = 520, 292

local PLAZA, ROAD, FIELD = Color3.fromHex("#A9AEB0"), Color3.fromHex("#6F777D"), Color3.fromHex("#D8CDB8")
local CONCRETE, STEEL, DARK, GLASS =
	Color3.fromHex("#8A857B"), Color3.fromHex("#6A6865"), Color3.fromHex("#3A3C3E"), Color3.fromHex("#101214")
-- The basement, so dark that nobody sees its walls.
local BLACK = Color3.fromHex("#08090A")
local ORANGE, WHITE = Color3.fromHex("#E8761E"), Color3.fromHex("#E9E4D6")

return function(yard)
	local ring = yard.HangarRing
	local middle = Plan.middle(yard)

	for _, name in { "Yard", "YardTargets" } do
		local old = ring:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
	leftovers.Name = "HangarLeftovers"
	leftovers.Parent = ServerStorage
	for _, folder in { ring.PracticeArenas, ring.TravelStops } do
		for _, item in folder:GetChildren() do
			if folder.Name == "PracticeArenas" or string.match(item.Name, "^Practice arena") then
				item.Name = `Old {item.Name}`
				item.Parent = leftovers
			end
		end
	end

	local made = Instance.new("Model")
	made.Name = "Yard"
	-- Every device keeps it, like the plain halls: the yard is wider than what loads around a player (3,328 studs).
	made.ModelStreamingMode = Enum.ModelStreamingMode.Persistent

	local function mark(part, name, color, material)
		part.Name = name
		part.Anchored = true
		part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		part.Color, part.Material = color, material or Enum.Material.Metal
		part:SetAttribute("BayPiece", name)
		part:SetAttribute("Room", "Yard")
		part.Parent = made
		return part
	end
	-- A block from one corner to the other, in the axes of `frame`.
	local function block(name, frame, x0, y0, z0, x1, y1, z1, color, material)
		local part = mark(Instance.new("Part"), name, color, material)
		part.Size = V(x1 - x0, y1 - y0, z1 - z0)
		part.CFrame = frame * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
		return part
	end
	-- A plate that gets wider from `z0` to `z1`: `x0` and `x1` are half of its width there. The pieces only touch, because two
	-- that overlap at one height would flicker.
	local function plate(name, frame, x0, x1, z0, z1, y0, y1, color, material)
		block(name, frame, -x0, y0, z0, x0, y1, z1, color, material)
		for _, s in { -1, 1 } do
			local part = mark(Instance.new("WedgePart"), name, color, material)
			part.Size = V(y1 - y0, x1 - x0, z1 - z0)
			-- The high end of a wedge is at its back, and its up goes to the side.
			part.CFrame = frame
				* CFrame.fromMatrix(
					V(s * (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
					V(0, -s, 0),
					V(s, 0, 0),
					V(0, 0, 1)
				)
		end
	end

	-- The floor, in rings from the stage to the gates, where it meets the floors of the bays.
	local rings = {
		{ "YardFloor", UNDER, Plan.ROAD, PLAZA },
		{ "YardRoad", Plan.ROAD, Plan.ROAD_END, ROAD },
		{ "YardFloor", Plan.ROAD_END, Plan.ARENA, FIELD },
	}
	for slot = 1, Plan.BAYS do
		local bay = Plan.axes(yard, slot)
		for _, one in rings do
			local name, z0, z1, color = table.unpack(one)
			local x0, x1 = z0 * math.tan(HALF_TURN), z1 * math.tan(HALF_TURN)
			plate(name, bay, x0, x1, z0, z1, -THICK, 0, color, Enum.Material.Concrete)
		end
	end

	-- The basement. At the start of a match, mechs sink through the floor, and a pilot down there would see the empty sky under the
	-- yard. All of it is solid, because the camera only stops at solid parts. The ceiling lies right under the floor, in six rows
	-- that follow the walls, so its corners stay under the floor of the hall. The walls and the floor may reach farther.
	local wide, deep = Plan.BASEMENT, Plan.BASEMENT_DEEP
	local function dark(name, frame, x0, y0, z0, x1, y1, z1)
		local part = block(name, frame, x0, y0, z0, x1, y1, z1, BLACK, Enum.Material.SmoothPlastic)
		part:SetAttribute("Room", "Basement")
		part.CastShadow, part.CanTouch = false, false
	end
	local side, reach = wide * math.tan(math.pi / WALLS), wide + THICK
	for index = 1, WALLS do
		local frame = middle * CFrame.Angles(0, index * 2 * math.pi / WALLS, 0)
		dark("BasementWall", frame, -side - THICK, -deep, wide, side + THICK, CEILING - THICK, reach)
	end
	for x = -2, 1 do
		for z = -2, 1 do
			local x0, z0 = x * reach / 2, z * reach / 2
			dark("BasementFloor", middle, x0, -deep - THICK, z0, x0 + reach / 2, -deep, z0 + reach / 2)
		end
	end
	for row = 0, 2 do
		-- How far the walls let this row reach to the side, at its edge closer to the middle.
		local z0, z1 = row * reach / 3, (row + 1) * reach / 3
		local half = wide
		for _, turn in { math.pi / 6, math.pi / 3 } do
			half = math.min(half, (wide - z0 * math.sin(turn)) / math.cos(turn))
		end
		half += THICK
		local pieces = math.ceil(2 * half / LONGEST)
		local long = 2 * half / pieces
		for _, turn in { 0, math.pi } do
			local frame = middle * CFrame.Angles(0, turn, 0)
			for piece = 0, pieces - 1 do
				local x0 = piece * long - half
				dark("BasementCeiling", frame, x0, CEILING - THICK, z0, x0 + long, CEILING, z1)
			end
		end
	end

	-- The stage.
	local function eightSided(name, y0, y1, color)
		block(name, middle, -Plan.STAGE, y0, -SIDE, Plan.STAGE, y1, SIDE, color)
		for _, turn in { 0, math.pi } do
			local frame = middle * CFrame.Angles(0, turn, 0)
			plate(name, frame, SIDE, Plan.STAGE, -Plan.STAGE, -SIDE, y0, y1, color)
		end
	end
	eightSided("StageDeck", 0, DECK, STEEL)
	-- Nobody sees these. They keep pilots on the deck and mechs off it, or a mech that flies could end up between the screens
	-- and the edge.
	eightSided("StageGuard", HEAD_HIGH, HEAD_HIGH + THICK, STEEL)
	for index = 0, 7 do
		local frame = middle * CFrame.Angles(0, index * math.pi / 4, 0)
		block("StageGuard", frame, -SIDE, DECK, Plan.STAGE - 6, SIDE, HEAD_HIGH, Plan.STAGE, STEEL)
		-- The rail that everyone sees.
		for _, y in { 5, 11 } do
			block("StageRail", frame, -SIDE, DECK + y, Plan.STAGE - 4, SIDE, DECK + y + 1.5, Plan.STAGE - 2, ORANGE)
		end
	end
	for _, part in made:GetChildren() do
		if part.Name == "StageGuard" then
			part.Transparency, part.CastShadow = 1, false
		end
	end
	block("StageHead", middle, -HEAD, HEAD_LOW, -HEAD, HEAD, HEAD_HIGH, HEAD, DARK)
	for index = 0, 3 do
		local corner = middle * CFrame.Angles(0, (index + 0.5) * math.pi / 2, 0)
		block("StageColumn", corner, -18, DECK, 167, 18, HEAD_LOW, 203, STEEL)
		local y = (HEAD_LOW + HEAD_HIGH) / 2
		local out = middle * CFrame.Angles(0, index * math.pi / 2, 0) * CFrame.new(0, y, HEAD + 1)
		local screen =
			block("StageScreen", out, -SCREEN / 2, -SCREEN_HIGH / 2, -1, SCREEN / 2, SCREEN_HIGH / 2, 1, GLASS)
		screen.Material = Enum.Material.SmoothPlastic
		-- Its front looks out over the yard.
		screen.CFrame = out * CFrame.Angles(0, math.pi, 0)
		screen:SetAttribute("Index", index + 1)
	end
	local stop = ring.TravelStops:FindFirstChild("Stage") or Instance.new("Part")
	stop.Name = "Stage"
	stop.Anchored = true
	stop.Size = V(120, 0.1, 24)
	stop.Color, stop.Material = STEEL, Enum.Material.Metal
	-- Pilots arrive looking out over the yard.
	stop.CFrame = middle * CFrame.new(0, DECK + 0.05, 290) * CFrame.Angles(0, math.pi, 0)
	stop.Parent = ring.TravelStops

	-- The targets: eight groups between the road and the gates, each on the line between two bays, so none stands on the way from a
	-- dock to its waiting place.
	local spots = Instance.new("Folder")
	spots.Name = "YardTargets"
	for index = 1, 8 do
		local frame = Plan.axes(yard, 4 * index - 1, 0.5) * CFrame.new(0, 0, Plan.TARGETS)
		-- A round target on two posts. Each circle stands in front of the last one.
		for _, s in { -1, 1 } do
			block("TargetPost", frame, s * 50 - 6, 0, -10, s * 50 + 6, 230, 0, DARK)
		end
		for circle, wide in { 150, 100, 50 } do
			local disc = mark(Instance.new("Part"), "TargetCircle", if circle == 2 then ORANGE else WHITE)
			disc.Shape = Enum.PartType.Cylinder
			disc.Size = V(4, wide, wide)
			disc.CFrame = frame * CFrame.new(0, 140, 4 * circle - 2) * CFrame.Angles(0, math.pi / 2, 0)
		end
		-- Two pieces to hide behind.
		local by = frame * CFrame.new(190, 0, 70) * CFrame.Angles(0, 0.2, 0)
		block("YardCover", by, -65, 0, -30, 65, 200, 30, CONCRETE)
		by = frame * CFrame.new(-330, 0, 100) * CFrame.Angles(0, -0.3, 0)
		block("YardCover", by, -20, 0, -80, 20, 140, 80, CONCRETE)
		local spot = Instance.new("Part")
		spot.Name = `Target{index}`
		spot.Anchored = true
		spot.Transparency, spot.CanCollide, spot.CanTouch, spot.CanQuery = 1, false, false, false
		spot.CastShadow = false
		spot.Size = V(120, 120, 120)
		-- It looks at the gates.
		spot.CFrame = frame * CFrame.new(-180, 60, 30) * CFrame.Angles(0, math.pi, 0)
		spot.Parent = spots
	end
	spots.Parent = ring
	made.Parent = ring

	ring:SetAttribute("YardRadius", Plan.ARENA)
	ring:SetAttribute("YardHeight", Plan.YARD_HEIGHT)
	ring:SetAttribute("StageRadius", Plan.STAGE)
	yard:SetAttribute("HangarMiddle", middle.Position)
	return `Yard: {#made:GetChildren()} parts`
end
