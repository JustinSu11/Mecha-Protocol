-- A mech that is too far away for Roblox's own shadows, which end about 500 studs from the camera, gets a soft dark patch on the ground
-- (a critic on 2026-12-26: mechs in the distance looked pasted on). It comes in between 380 and 480 studs, lies on the side away
-- from the sun, is as large as the mech and its shadow, and follows the ground.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3

local environment = setmetatable({ Vector3 = Vector3 }, { __index = getfenv() })
local FarShadow = luau.load(fs.readFile("src/shared/FarShadow.luau"), { environment = environment })()

local function near(got: number, want: number, off: number): boolean
	return math.abs(got - want) <= off
end

assert(FarShadow.strength(380, 0) == 0, "Closer than 380 studs a mech has Roblox's own shadow, and two are too dark")
assert(near(FarShadow.strength(430, 0), 0.5, 0.01), "It comes in slowly, not at once")
assert(FarShadow.strength(480, 0) == 1 and FarShadow.strength(9000, 0) == 1, "From 480 studs on it shows in full")
assert(FarShadow.strength(2000, 100) < 1, "The shadow of a flying mech is paler")
assert(FarShadow.strength(2000, 5000) == 0, "A mech high in the air has none")
-- What is left of the ground's light, as a screen shows it: beside a big object at most 0.65 to 0.7 of the open sand, and not black.
local left = (1 - FarShadow.DARK) ^ (1 / 2.2)
assert(left >= 0.3 and left <= 0.7, `The ground under a far mech keeps {left} of its brightness`)

-- A usual mech, 100 studs high, with the sun 45 degrees high: its shadow is as long as the mech is high.
local size, sun = Vector3.new(80, 100, 80), Vector3.new(1, math.sqrt(2), 1).Unit
local wide, long = FarShadow.size(size, sun)
assert(near(wide * FarShadow.CORE, 80, 1), `The dark part is {wide * FarShadow.CORE} studs wide for a mech of 80`)
assert(near(long * FarShadow.CORE, 180, 1), `and {long * FarShadow.CORE} long, for 80 studs of mech and 100 of shadow`)
local giantWide, giantLong = FarShadow.size(Vector3.new(330, 330, 330), Vector3.new(0.9, 0.3, 0.3).Unit)
assert(giantWide <= 2048 and giantLong <= 2048, "No part of Roblox can be longer than 2,048 studs")

-- On level ground it lies flat, a little over it.
local middle, up = Vector3.new(0, 10, 0), Vector3.new(0, 1, 0)
local function around(x: number, z: number, height: number): any
	return Vector3.new(x, height, z)
end
local at, way = FarShadow.lie(middle, up, around(90, 0, 10), around(-90, 0, 10), around(0, 40, 10), around(0, -40, 10))
assert(
	near(way.Y, 1, 1e-4) and at.Y > 12 and at.Y < 15,
	"On level ground it lies flat, over what Roblox draws of the ground"
)
-- On a slope it leans with the slope, whichever side the points are named from, and none of the ground sticks out.
for _, side in { 1, -1 } do
	local spots = { around(90, 0, 37), around(-90, 0, -17), around(0, 40 * side, 10), around(0, -40 * side, 16) }
	at, way = FarShadow.lie(middle, up, spots[1], spots[2], spots[3], spots[4])
	assert(way.Y > 0.9 and way.X < -0.2, `It leans with the slope: {way}`)
	for _, spot in spots do
		assert((spot - at):Dot(way) < 0, "The ground sticks out of the shadow")
	end
end
-- At the edge of a cliff it doesn't tip over, and where the ground isn't loaded yet it lies as the ground in its middle.
for _, last in { around(0, -40, -300), false } do
	at, way = FarShadow.lie(middle, up, around(90, 0, 10), around(-90, 0, 10), around(0, 40, 10), last or nil)
	assert(way == up, "It lies as the ground in its middle does")
end

print("ok: far mechs have a soft shadow on the ground, away from the sun")
