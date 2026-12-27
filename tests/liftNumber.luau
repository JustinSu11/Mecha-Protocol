-- A pilot reads the lift's number from behind the mech, in the first picture of every match. There it lay turned by a quarter turn
-- and half under the mech (2026-12-26). It stands upright, beside the mech and toward the camera, 1.3 times as large, and 06 and
-- 09 have a line under them. The plates are made in Studio, so here the script runs on stand-ins for the parts.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

type Fake = { [any]: any }

local function fake(name: string): Fake
	local thing: Fake = { Name = name, children = {} }
	function thing.FindFirstChild(self: Fake, wanted: string): Fake?
		for _, child in self.children do
			if child.Name == wanted then
				return child
			end
		end
		return nil
	end
	function thing.GetChildren(self: Fake): { Fake }
		return table.clone(self.children)
	end
	function thing.IsA(_: Fake): boolean
		return true
	end
	return setmetatable({}, {
		__index = thing,
		__newindex = function(self: Fake, key: any, value: any)
			thing[key] = value
			if key == "Parent" then
				table.insert(value.children, self)
			end
		end,
	}) :: any
end

local yard, points, arena = fake("Yard"), fake("SpawnPoints"), fake("Arena")
points.Parent, arena.Parent = yard, yard
local PLATE = 360
for index = 1, 10 do
	local lift = fake(string.format("Lift%02d", index))
	lift.Parent = points
	for _, name in { "Platform", "Hatch" } do
		local plate = fake(name)
		plate.Size = { X = PLATE, Y = 4, Z = PLATE }
		plate.CFrame = { UpVector = { Y = 1 } }
		plate.Parent = lift
	end
end

local nothing: any
nothing = setmetatable({}, {
	__index = function()
		return nothing
	end,
	__call = function()
		return nothing
	end,
	__mul = function()
		return nothing
	end,
})
local at = function(x: number, y: number): Fake
	return { x = x, y = y }
end
local plates = luau.load(fs.readFile("models/map/lift_plates.luau"), {
	debugName = "lift_plates",
	environment = {
		game = {
			GetService = function()
				return {
					GetTagged = function()
						return {}
					end,
				}
			end,
		},
		Instance = { new = fake },
		Color3 = { fromRGB = nothing },
		Vector3 = { new = nothing },
		Vector2 = { new = at },
		UDim2 = { fromScale = at },
		Enum = setmetatable({ Material = { Metal = "Metal", Concrete = "Concrete" } }, {
			__index = function()
				return nothing
			end,
		}),
		CFrame = nothing,
	},
})()
plates(yard, 1)

-- Metal mirrored the sun as a pure white spot beside the mech (2026-12-26).
for index, lift in points:GetChildren() do
	for _, name in { "Platform", "Hatch" } do
		assert(assert(lift:FindFirstChild(name)).Material ~= "Metal", "A plate doesn't mirror the sun")
	end
	local sign = assert(assert(lift:FindFirstChild("Platform")):FindFirstChild("LiftNumber"))
	local number = assert(sign:FindFirstChild("TextLabel"))
	-- On the top of a part, the canvas's right is the part's -Z and its bottom is the part's +X (seen in the pictures from Roblox).
	-- Where a spot of the canvas lies on the plate:
	local function onPlate(spot: Fake): (number, number)
		return (spot.y - 0.5) * PLATE, -(spot.x - 0.5) * PLATE
	end
	-- The top of the letters points to the canvas's top, turned clockwise by Rotation. It has to point ahead, to the plate's -Z.
	local turned = math.rad(number.Rotation)
	local upX, upY = math.sin(turned), -math.cos(turned)
	assert(upX > 0.99 and math.abs(upY) < 0.01, "The number stands upright for a pilot who looks ahead")
	local x, z = onPlate(number.Position)
	assert(z > 0 or x > 90, "It isn't ahead of the mech, where the mech hides it")
	assert(x > 90, "It stands beside the mech, not under it")
	assert(math.abs(number.Size.x - 0.3 * 1.3) < 0.001, "1.3 times as large as before")
	local line = sign:FindFirstChild("Line")
	assert((line ~= nil) == (index == 6 or index == 9), `Only 06 and 09 have a line: {index}`)
	if line then
		local lineX, lineZ = onPlate(line.Position)
		assert(math.abs(lineX - x) < 1 and lineZ > z, "The line lies under the number")
		assert(lineZ < 34, "And the camera behind the mech still sees it")
	end
end
