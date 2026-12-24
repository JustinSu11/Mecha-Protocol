--!nocheck
-- The modeled pieces on all 32 bays, as models/map/bay_look.luau places them by docs/maps/hangar-look.md: every bay shows its own
-- number, the four leaves of its door come down with the plain ones, one arm on each side waits for the mech unless a way into a
-- practice arena runs there, the ends of each hall are closed, the practice arenas are dressed, and none of it is solid.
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
	dress(yard, slot, Plan.practiceOf(slot), Plan.endOf(slot))
end

for slot = 1, 32 do
	local two = string.format("%02d", slot)
	local look = ring[`Look{two}`]
	local dock = ring.Docks[`Dock{two}`].MechSpot.CFrame
	local way, ending = Plan.practiceOf(slot), Plan.endOf(slot)
	local digits, arms, walls = {}, {}, {}
	for _, part in look:GetChildren() do
		assert(not part.CanCollide and not part.CanQuery, `{part.Name} in bay {two} is solid`)
		local digit = string.match(part.Name, "^Mark(%d)$")
		local at = dock:PointToObjectSpace(part.CFrame.Position)
		-- Those on the wall, from left to right for someone in the lane, who looks away from the arena: x runs to the left.
		if digit and at.Y > 200 then
			table.insert(digits, { digit = digit, x = -at.X })
		end
		local version = string.match(part.Name, "^BayWalls(%u%l+)%d*$")
		if version and version ~= "Way" and version ~= "Range" then
			walls[version] = true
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
	assert(shown == if way then two else two .. two, `bay {two} shows {shown}`)
	assert(walls[way or if ending == "Left" then "First" else "Last"], `bay {two} has the walls of another bay`)
	for _, side in { "Left", "Right" } do
		assert((arms[side] == true) == (way ~= side), `bay {two} has the wrong arms`)
	end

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

-- The doorway of a practice arena stands between its two bays, a little towards the second one.
for _, slot in Plan.PRACTICE do
	local way = ring[string.format("Look%02d", slot)].BayWallsWay
	local at = (CFrame.Angles(0, math.rad(Plan.turn(slot, 0.5)), 0)):PointToObjectSpace(way.CFrame.Position)
	assert(
		math.abs(at.X - 20) < 1 and at.Z > Plan.DOCK,
		`the doorway after bay {slot} stands {at.X} studs beside its line`
	)
end

-- The modeled practice arena stands inside the plain one: its walls reach from one plain wall to the other, and its floor is the
-- one that shows.
for index, slot in Plan.PRACTICE do
	local arena = ring.PracticeArenas[string.format("Practice%02d", index)]
	local floor = ring[string.format("Look%02d", slot)].BayFloorRangeFloor
	local gap = arena.Zone.CFrame:PointToObjectSpace(floor.CFrame.Position)
	assert(math.abs(gap.X) < 1 and math.abs(gap.Z) < 1, `the floor of practice arena {index} lies {gap} beside it`)
	assert(arena.Slab.Transparency == 1 and arena.Slab.CanCollide, `practice arena {index} shows its plain floor`)
end
print("ok: all 32 bays show their number, their door, their arms, their walls and their doorways")
