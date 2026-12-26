-- The shadows painted into the arena's ground (models/map/arena_export.py) fit the sun of every sky: all suns stand 38 to 52
-- degrees high, within 15 degrees of one compass direction, and on the side that the shadows are painted for.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local environment = setmetatable({ Color3 = roblox.Color3, Vector3 = roblox.Vector3 }, { __index = getfenv() })
local Skies = luau.load(fs.readFile("src/shared/Skies.luau"), { environment = environment })()

-- Roblox's sun: the direction to it in the game's X, Y and Z.
local function sun(clock: number, latitude: number): (number, number, number)
	local hour, tilt = 2 * math.pi * clock / 24, math.rad(23.5 - latitude)
	return math.sin(hour) * math.cos(tilt), -math.cos(hour) * math.cos(tilt), -math.sin(tilt)
end

-- The painted sun is east, north and up on the map, and Roblox's Z runs south.
local east, north, up = fs.readFile("models/map/arena_export.py"):match("\nSUN = %(([%d.-]+), ([%d.-]+), ([%d.-]+)%)")
assert(east and north and up, "arena_export.py names no SUN")
local paintedEast, paintedNorth = assert(tonumber(east)), assert(tonumber(north))
local painted = math.deg(math.atan2(-paintedNorth, paintedEast))
local paintedHeight = math.deg(math.asin(assert(tonumber(up))))
assert(paintedHeight >= 38 and paintedHeight <= 52, `The painted sun stands {paintedHeight} degrees high`)

for _, name in Skies.names() do
	local x, y, z = sun(Skies.list[name].clock, Skies.LATITUDE)
	local height = math.deg(math.asin(y))
	assert(height >= 38 and height <= 52, `{name}: the sun stands {height} degrees high, not 38 to 52`)
	local off = math.abs((math.deg(math.atan2(z, x)) - painted + 180) % 360 - 180)
	assert(off <= 15, `{name}: the sun is {off} degrees beside the one the shadows are painted for`)
end

local rotation = fs.readFile("src/server/ArenaRotation.luau")
assert(rotation:find("GeographicLatitude = Skies.LATITUDE", 1, true), "The sky doesn't set the sun's latitude")
print("ok: every sky's sun fits the painted shadows")
