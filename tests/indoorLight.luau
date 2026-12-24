local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local environment = setmetatable({ Color3 = roblox.Color3, Vector3 = roblox.Vector3 }, { __index = getfenv() })
local IndoorLight = luau.load(fs.readFile("src/shared/IndoorLight.luau"), { environment = environment })()
local Vector3 = roblox.Vector3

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

-- The ring of bays for mechs of 33 cubes: its doors stand at 3,575 studs from the middle, its roof is 440 high, and a dock
-- is at 4,170, as docs/maps/giant-bay.md says.
assert(not IndoorLight.isInside(Vector3.new(0, 100, 3500), 3202, true), "The deeper airlocks have the arena's light")
assert(IndoorLight.isInside(Vector3.new(0, 100, 3600), 3202, true), "Just behind the higher door is inside")
assert(
	IndoorLight.isIndoorView(Vector3.new(0, 600, 3700), Vector3.new(0, 160, 4170), 3202, true),
	"A pilot who looks down at a mech of 33 cubes from above the roof still sees its bay lit"
)
assert(
	not IndoorLight.isIndoorView(Vector3.new(0, 4000, 4170), Vector3.new(0, 4000, 4100), 3202, true),
	"High above the hangar is outside"
)

-- Where Roblox puts the sun. The numbers were measured in Studio with Lighting:GetSunDirection() on 2026-12-24.
local function direction(clock: number, latitude: number)
	local turn, lean = math.rad(clock * 15), math.rad(latitude - 23.5)
	return Vector3.new(math.sin(turn) * math.cos(lean), -math.cos(turn) * math.cos(lean), math.sin(lean))
end
for _, seen in
	{
		{ 6, 0, Vector3.new(0.91706, 0, -0.39875) },
		{ 12, 23.5, Vector3.new(0, 1, 0) },
		{ 12, -30, Vector3.new(0, 0.59483, -0.80385) },
		{ 14.5, 41.733, Vector3.new(-0.57819, 0.75352, 0.3129) },
		{ 10, -20, Vector3.new(0.36269, 0.6282, -0.68835) },
		{ 8, 67, Vector3.new(0.62819, 0.36268, 0.68836) },
	}
do
	assert((direction(seen[1], seen[2]) - seen[3]).Magnitude < 0.001, `The sun at {seen[1]}, {seen[2]} is elsewhere`)
end

-- The sun stands up, to the side and toward the arena, in every bay alike.
for slot = 1, 32 do
	local angle = math.rad(slot * 360 / 32)
	local outward = Vector3.new(math.sin(angle), 0, math.cos(angle))
	-- To the right of someone who looks into the bay from the arena's side is the hall's -x, as in a map CFrame.
	local along = Vector3.new(0, 1, 0):Cross(outward)
	local clock, latitude = IndoorLight.sunOver(outward)
	assert(
		clock > 6 and clock < 18 and math.abs(latitude) <= 90,
		`Bay {slot}: Roblox has no sun at {clock}, {latitude}`
	)
	local sun = direction(clock, latitude)
	for name, share in { along = { along, 0.55 }, up = { Vector3.new(0, 1, 0), 0.72 }, out = { outward, -0.42 } } do
		assert(math.abs(sun:Dot(share[1]) - share[2]) < 0.01, `Bay {slot}: the sun is off {name}`)
	end
end

-- Going in, the sky's sun goes out first, and only then the bay's comes up. It never jumps from one place to the other.
local north = Vector3.new(0, 0, 1)
local share, over = 1, nil
local moved = false
for _ = 1, 60 do
	local after, place = IndoorLight.moveSun(share, over, north, 1 / 60)
	assert(math.abs(after - share) < 0.1, "The sun fades without a jump")
	if place ~= over then
		assert(after == 0, "The sun only moves while it is out")
		moved = true
	end
	share, over = after, place
end
assert(moved and share == 1 and over == north, "The bay's own sun shines in the end")
-- The bays stand in 8 halls of 4, 5.25 degrees apart (models/map/giant_plan.luau). No light may change while a player walks
-- or drives through a hall, and every hall gets the sun from its own side.
local function around(degrees: number): Vector3
	return Vector3.new(math.sin(math.rad(degrees)), 0, math.cos(math.rad(degrees)))
end
local LONG = 3 * 5.25
assert(IndoorLight.moveSun(1, north, around(LONG), 1 / 60) == 1, "The sun moves inside a hall")
assert(IndoorLight.moveSun(1, north, around(45 - LONG), 1 / 60) < 1, "The next hall has the sun of the one before")
assert(IndoorLight.moveSun(1, north, nil, 1 / 60) < 1, "On the way out, it goes back to the sky")
print("ok: the bays for mechs of 33 cubes have a sun of their own")

-- Build mode stands in a closed gray bay. Roblox cuts every part off at 2,048 studs a side, and the sky showed through the
-- gaps when the walls were meant to be longer.
local bay = tonumber(fs.readFile("src/client/BuilderStage.luau"):match("local BAY, WALL = (%d+)"))
assert(bay and bay <= 2048, "The walls of the build bay are longer than Roblox allows, so they leave gaps")
