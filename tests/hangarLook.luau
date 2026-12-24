--!nocheck
-- The modeled pieces on all 32 bays, as models/map/bay_look.luau places them by docs/maps/hangar-look.md: every bay shows its own
-- number, the four leaves of its door come down with the plain ones, what lies on its platform goes down with that, one arm on
-- each side waits for the mech, no two neighbors have the same walls, and none of it is solid.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local list = require("../models/map/bay_pieces")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local Plan = GiantBayKit.plan

local ids = {}
for name in list.pieces do
	ids[name] = Instance.new("MeshPart")
	ids[name].Size = Vector3.new(10, 10, 10)
end
for _, name in { "BayTrim", "BayFloor", "BayMarks", "BayScreens" } do
	ids[name] = Instance.new("SurfaceAppearance")
end
local make = luau.load(fs.readFile("models/map/bay_look.luau"), {
	debugName = "bay_look",
	environment = {
		game = {
			GetService = function() end,
		},
		Instance = Instance,
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
		script = { Parent = {} },
		require = function()
			return Plan
		end,
	},
})()

local yard = GiantBayKit.whole(function(place)
	-- What giant_outside.luau looks for.
	for _, name in { "Perimeter", "Distant foundry", "Elevator" } do
		local model = Instance.new("Model")
		model.Name = name
		model.Parent = place
	end
end)
local ring = yard.HangarRing
local dress = make(list, ids)
for slot = 1, 32 do
	dress(yard, slot)
end

local before
for slot = 1, 32 do
	local two = string.format("%02d", slot)
	local look = ring[`Look{two}`]
	local dock = ring.Docks[`Dock{two}`].MechSpot.CFrame
	local digits, arms, walls = {}, {}, nil
	for _, part in look:GetChildren() do
		assert(not part.CanCollide and not part.CanQuery, `{part.Name} in bay {two} is solid`)
		local digit = string.match(part.Name, "^Mark(%d)$")
		local at = dock:PointToObjectSpace(part.CFrame.Position)
		-- Those on the wall, from left to right for someone in the lane, who looks away from the arena: x runs to the left.
		if digit and at.Y > 200 then
			table.insert(digits, { digit = digit, x = -at.X })
		end
		if string.match(part.Name, "^BayWalls%u%l+%d*$") then
			walls = string.match(part.Name, "%u%l+%d*$")
			assert(math.abs(at.X) < 80, `the walls of bay {two} are somewhere else`)
		end
		if part:HasTag("ServiceArm") then
			local side = part:GetAttribute("Side")
			arms[if side == 1 then "Right" else "Left"] = true
			assert(at.X * side > 200, `the arm of bay {two} stands on the wrong side`)
			local ground = part:GetAttribute("Dock")
			local gap = ground.Position - Vector3.new(dock.X, ground.Y, dock.Z)
			assert(gap.Magnitude < 0.1 and math.abs(ground.Y) < 0.1, `the arm of bay {two} drives to the wrong place`)
			assert(ground.RightVector:Dot(dock.RightVector) > 0.999, `the arm of bay {two} drives the wrong way`)
		end
	end
	table.sort(digits, function(a, b)
		return a.x < b.x
	end)
	local shown = ""
	for _, item in digits do
		shown ..= item.digit
	end
	assert(shown == two .. two, `bay {two} shows {shown}`)
	assert(walls and walls ~= before, `bay {two} has the walls of the bay before it`)
	before = walls
	assert(arms.Left and arms.Right, `bay {two} has no two arms`)

	-- The plain part that stops pilots at the foot of the walls stays solid, behind the modeled plinth.
	local feet = 0
	for _, part in ring[`Shell{two}`]:GetChildren() do
		if part.Name == "WallFoot" then
			assert(
				part.Transparency == 1 and part.CanCollide,
				`bay {two} shows a plain foot of a wall, or lets pilots through`
			)
			feet += 1
		end
	end
	assert(feet > 0, `bay {two} has no foot at its walls`)

	-- The plates on the platform lie flush with the hangar's floor, or feet sink in or float.
	local platform = ring.Airlocks[`Airlock{two}`].Platform
	local plates = platform:GetChildren()
	assert(#plates == 2, `platform {two} has {#plates} modeled pieces`)
	for _, plate in plates do
		local gap = platform.CFrame:PointToObjectSpace(plate.CFrame.Position) - Vector3.new(0, platform.Size.Y / 2, 0)
		assert(math.abs(gap.X) < 0.1 and math.abs(gap.Z) < 0.1, `{plate.Name} lies beside platform {two}`)
		assert(gap.Y > 0 and gap.Y < 0.5, `{plate.Name} lies {gap.Y} above platform {two}`)
	end

	local leaves = 0
	for _, leaf in ring.Airlocks[`Airlock{two}`]:GetChildren() do
		if leaf:GetAttribute("Leaf") then
			local modeled = leaf:GetChildren()
			assert(#modeled == 1 and modeled[1]:IsA("MeshPart"), `a leaf of door {two} has {#modeled} modeled ones`)
			leaves += 1
		end
	end
	assert(leaves == 4, `door {two} has {leaves} leaves`)
end

print("ok: all 32 bays show their number, their door, their platform, their arms and their walls")
