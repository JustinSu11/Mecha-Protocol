--!nocheck
-- The modeled pieces on all 32 bays, as models/map/bay_look.luau places them by docs/maps/hangar-look.md: every bay shows its own
-- number, the four leaves of its door come down with the plain ones, one arm on each side waits for the mech unless a way into a
-- practice arena runs there, and none of it is solid.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local list = require("../models/map/bay_pieces")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

-- The bays with a way into a practice arena on their right. The next bay has it on its left.
local PRACTICE = { 3, 8, 11, 15, 20, 25, 28, 31 }
-- From the middle of the match arena to the middle of a dock.
local DOCK = 4170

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
local sides = {}
for _, slot in PRACTICE do
	sides[slot], sides[slot % 32 + 1] = "Right", "Left"
end
local dress = make(list, ids)
for slot = 1, 32 do
	dress(yard, slot, sides[slot])
end

for slot = 1, 32 do
	local two = string.format("%02d", slot)
	local look = ring[`Look{two}`]
	local dock = ring.Docks[`Dock{two}`].MechSpot.CFrame
	local digits, arms = {}, {}
	for _, part in look:GetChildren() do
		assert(not part.CanCollide and not part.CanQuery, `{part.Name} in bay {two} is solid`)
		local digit = string.match(part.Name, "^Mark(%d)$")
		local at = dock:PointToObjectSpace(part.CFrame.Position)
		-- Those on the wall, from left to right for someone in the lane, who looks away from the arena: x runs to the left.
		if digit and at.Y > 200 then
			table.insert(digits, { digit = digit, x = -at.X })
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
	assert(shown == if sides[slot] then two else two .. two, `bay {two} shows {shown}`)
	for _, side in { "Left", "Right" } do
		assert((arms[side] == true) == (sides[slot] ~= side), `bay {two} has the wrong arms`)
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

-- The doorway of a practice arena stands between its two bays, a little towards the second one.
for _, slot in PRACTICE do
	local way = ring[string.format("Look%02d", slot)].BayWallsWay
	local at = (CFrame.Angles(0, math.rad((slot - 0.5) * 11.25), 0)):PointToObjectSpace(way.CFrame.Position)
	assert(math.abs(at.X - 20) < 1 and at.Z > DOCK, `the doorway after bay {slot} stands {at.X} studs beside its line`)
end
print("ok: all 32 bays show their number, their door, their arms and their doorways")
