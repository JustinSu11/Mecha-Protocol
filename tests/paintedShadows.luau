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

-- Every rock's shadow is as long as the sun makes it. They ended at 420 studs, and the ones of 900 studs had the shadow of a small one.
local export = fs.readFile("models/map/arena_export.py")
local highest, longest = export:match("\nHIGHEST = (%d+)"), export:match("\nSHADOW = (%d+)")
assert(highest and longest, "arena_export.py names no HIGHEST or SHADOW")
local needed = assert(tonumber(highest)) / math.tan(math.rad(paintedHeight))
assert(assert(tonumber(longest)) >= needed, `A rock of {highest} studs needs a shadow of {needed}, not {longest}`)

for _, name in Skies.names() do
	local x, y, z = sun(Skies.list[name].clock, Skies.LATITUDE)
	local height = math.deg(math.asin(y))
	assert(height >= 38 and height <= 52, `{name}: the sun stands {height} degrees high, not 38 to 52`)
	local off = math.abs((math.deg(math.atan2(z, x)) - painted + 180) % 360 - 180)
	assert(off <= 15, `{name}: the sun is {off} degrees beside the one the shadows are painted for`)
end

local rotation = fs.readFile("src/server/ArenaRotation.luau")
assert(rotation:find("GeographicLatitude = Skies.LATITUDE", 1, true), "The sky doesn't set the sun's latitude")
-- Near the camera Roblox's own shadow falls on the painted one, so both together were nearly black (a critic on 2026-12-26).
-- With paint only 18% and 30% darker than the loose sand, two critics saw no shadow at all past 400 studs, and asked for at most 0.65
-- of the sand's brightness beside a big object. So the painted shade is about 20% darker and its core about 36%.
local ground = fs.readFile("models/map/arena_ground.luau")
for name, darker in { SHADE = 0.2, DARKEST = 0.36 } do
	local red, green, blue =
		ground:match(`KINDS%[{name}%][^\n]*\n[^\n]-sand%.R %* ([%d.]+), sand%.G %* ([%d.]+), sand%.B %* ([%d.]+)`)
	assert(red and green and blue, `arena_ground.luau has no color for {name}`)
	-- How bright it is, as eyes weigh the three colors, on the first arena's sand.
	local sand = { 134 * 0.2126, 108 * 0.7152, 75 * 0.0722 }
	local r, g, b = assert(tonumber(red)), assert(tonumber(green)), assert(tonumber(blue))
	local got = 1 - (sand[1] * r + sand[2] * g + sand[3] * b) / (sand[1] + sand[2] + sand[3])
	assert(math.abs(got - darker) <= 0.02, `{name} is {math.round(got * 100)}% darker than the sand`)
end

print("ok: every sky's sun fits the painted shadows")
