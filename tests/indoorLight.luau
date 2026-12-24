local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local environment = setmetatable({ Color3 = roblox.Color3 }, { __index = getfenv() })
local IndoorLight = luau.load(fs.readFile("src/shared/IndoorLight.luau"), { environment = environment })()
local Vector3 = roblox.Vector3

-- The skies and their order from bright to dark are the ones DESIGN.md lists under Skies.
local last
for _, sky in { "Clear", "Cloudy", "Rust sunset", "Floodlit night" } do
	local stops = IndoorLight.stops(sky)
	assert(stops ~= 0, `{sky} has no brightness for the hangar`)
	assert(not last or stops > last, `{sky} is darker than the sky before it, so the hangar needs more light`)
	last = stops
end
assert(IndoorLight.stops("Toxic pall") > IndoorLight.stops("Clear"), "Toxic pall is darker than a clear sky")
assert(IndoorLight.stops("ToxicPall") == IndoorLight.stops("Toxic pall"), "Spacing in the name doesn't matter")
assert(IndoorLight.stops("Murim mist") == 0, "A sky nobody measured leaves the light alone")

-- The Solo arena spans 6,400 studs between opposite walls, and the docks stand behind the wall.
assert(not IndoorLight.isInside(Vector3.new(0, 60, 0), 3200), "The middle of the arena is outside")
assert(not IndoorLight.isInside(Vector3.new(3100, 60, 0), 3200), "A mech just past its airlock is outside")
-- An airlock starts at the arena's wall and ends at the hangar door, 156 studs farther out. Through its window the
-- arena has to look the way it does outside.
assert(
	not IndoorLight.isInside(Vector3.new(0, 70, 3345), 3200),
	"Looking out of an airlock shows the arena's own light"
)
assert(IndoorLight.isInside(Vector3.new(0, 8, 3380), 3200), "Just behind the hangar door is inside")
assert(IndoorLight.isInside(Vector3.new(3500, 6, 0), 3200), "A pilot at a dock is inside")
assert(IndoorLight.isInside(Vector3.new(0, 100, -3500), 3200), "A mech at a dock is inside")
assert(not IndoorLight.isInside(Vector3.new(3500, 600, 0), 3200), "High above the roof is outside")

-- The camera follows about 100 studs behind a mech. Danny's agent measured it at 3,379 from the middle while its mech
-- stood ready in an airlock at 3,278.
assert(
	not IndoorLight.isIndoorView(Vector3.new(0, 90, 3379), Vector3.new(0, 60, 3278), 3200),
	"A pilot who is ready in an airlock sees the arena's own light before the launch"
)
assert(
	IndoorLight.isIndoorView(Vector3.new(0, 90, 3601), Vector3.new(0, 60, 3500), 3200),
	"A pilot whose mech stands at its dock sees the hangar's light"
)

-- Walking out through an airlock fades the light. It never jumps, and it always arrives.
local blend = 1
for _ = 1, 6 do
	local after = IndoorLight.step(blend, false, 1 / 60)
	assert(after < blend and blend - after < 0.1, "The light fades without a jump")
	blend = after
end
for _ = 1, 60 do
	blend = IndoorLight.step(blend, false, 1 / 60)
end
assert(blend == 0, "Outside, the sky's own light is back")
assert(IndoorLight.step(0.99, true, 1) == 1, "A slow frame doesn't overshoot")
print("ok: the hangar keeps its light on every sky")

-- Build mode stands in a closed gray bay. Roblox cuts every part off at 2,048 studs a side, and the sky showed through the
-- gaps when the walls were meant to be longer.
local stage = fs.readFile("src/client/BuilderStage.luau")
local small, onPhone, bay =
	stage:match("then 1 / (%d+) else 1\n"), stage:match("local BAY, WALL = if SCALE < 1 then (%d+) else (%d+)")
small, onPhone, bay = tonumber(small), tonumber(onPhone), tonumber(bay)
assert(
	small and onPhone and bay and bay <= 2048 and onPhone / small <= 2048,
	"The walls of the build bay are longer than Roblox allows, so they leave gaps"
)
