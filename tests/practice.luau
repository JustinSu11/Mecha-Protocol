-- Cuts paths off at the edge of a practice arena with the real server code. The arena is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Bounds = require("../src/server/Bounds")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local Practice = luau.load(fs.readFile("src/server/Practice.luau"), {
	environment = {
		game = {
			GetService = function()
				return {}
			end,
		},
		script = { Parent = { Bounds = Bounds, MechHealth = {} } },
		require = function(module)
			return module
		end,
		typeof = type,
		task = { spawn = function() end },
	},
})()

local function holder(name: string, child: any): any
	return {
		Name = name,
		-- No yard on this map.
		GetAttribute = function() end,
		FindFirstChild = function(_, wanted: string)
			return if child.Name == wanted then child else nil
		end,
		GetChildren = function()
			return { child }
		end,
	}
end

-- Where Solo's second practice arena is: far from the middle of the map, and turned.
local frame = CFrame.new(4740.1396484375, 105, 942.8643798828125) * CFrame.Angles(0, 1.3744541226316778, 0)
local size = Vector3.new(860, 210, 730)
local zone = { Name = "Zone", CFrame = frame, Position = frame.Position, Size = size }
function zone.IsA()
	return true
end
local folder = holder("PracticeArenas", holder("Practice02", zone))
Practice.start(holder("SoloYard", holder("HangarRing", folder)), function()
	return nil
end)
local mech = {}
function mech.GetAttribute()
	return "Practice02"
end

-- Without a yard, a player is put into the nearest practice arena.
local place, name = Practice.nearest(Vector3.zero)
assert(name == "Practice02" and place.CFrame == frame and place.Size == size)

-- How far a point is from the middle along an axis of the arena, without Roblox's rounding.
local function along(point, axis): number
	local x, y, z = point.X - frame.Position.X, point.Y - frame.Position.Y, point.Z - frame.Position.Z
	local length = math.sqrt(axis.X ^ 2 + axis.Y ^ 2 + axis.Z ^ 2)
	return (x * axis.X + y * axis.Y + z * axis.Z) / length
end

local ahead = -frame.LookVector
for _, studs in { 0.5, 1, 1.5, 40 } do
	local from = frame * Vector3.new(0, 0, 365 - studs)
	local room = 365 - along(from, ahead)
	for _, far in { 150, 188, 218, 3500 } do
		local path = Practice.limit(mech, from, ahead * far)
		assert(path and math.abs(path.Magnitude - math.min(room, far)) < 1e-4, `{room} studs of room gave {path}`)
	end
end

-- A slanted shot ends on the wall, and one from outside doesn't start.
local from = frame * Vector3.new(100, -20, 50)
local shot = Practice.limit(mech, from, (frame.RightVector + ahead * 0.3).Unit * 2500)
assert(shot and math.abs(along(from, frame.RightVector) + shot:Dot(frame.RightVector) - 430) < 1e-3)
assert(not Practice.limit(mech, frame * Vector3.new(0, 0, 366), ahead * 100))
print("ok: a turned practice arena far from the middle of the map ends exactly at its walls")
