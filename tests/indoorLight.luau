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

-- The hangar for mechs of 33 cubes is a ring around an open yard, far from the arenas. Seen from the yard's middle, the hall
-- of the docks starts at 3,575 studs, a dock is at 4,170 and the outer wall at 4,480, and its roof is 440 high, as
-- docs/maps/giant-bay.md says.
local function sees(cameraAt: number, cameraUp: number, focusAt: number, focusUp: number): boolean
	return IndoorLight.isGiantView(Vector3.new(0, cameraUp, cameraAt), Vector3.new(0, focusUp, focusAt))
end
assert(not sees(300, 200, 0, 100), "The yard has the light of the sky")
assert(not sees(3700, 200, 3400, 100), "A mech in its gate looks out into the light of the yard")
assert(sees(3600, 20, 3700, 8), "Just behind the gate is inside")
assert(sees(3700, 600, 4170, 160), "A pilot who looks down at a big mech from above the roof sees its bay lit")
assert(sees(4700, 250, 4170, 160), "So does one whose camera backs out through the outer wall")
assert(not sees(4170, 4000, 4100, 4000), "High above the hangar is outside")

-- The arenas stand 16,200 studs from the hangar, middle to middle, and come no closer than 8,100.
assert(IndoorLight.isHome(Vector3.new(0, 100, 4170)), "A dock belongs to the hangar")
assert(IndoorLight.isHome(Vector3.new(2300, 100, 0)), "So does the yard")
assert(not IndoorLight.isHome(Vector3.new(0, 100, 16200)), "An arena doesn't")
assert(not IndoorLight.isHome(Vector3.new(0, 100, 8200)), "Its edge on the side of the hangar doesn't either")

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

-- The sun stands up, to the side and toward the yard, in every bay alike.
for slot = 1, 32 do
	local angle = math.rad(slot * 360 / 32)
	local outward = Vector3.new(math.sin(angle), 0, math.cos(angle))
	-- To the right of someone who looks into the bay from the yard is the hall's -x, as in a map CFrame.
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

-- For a bay on another side of the ring, the sun goes out first, and only then comes up over there. It never jumps.
local north, east = Vector3.new(0, 0, 1), Vector3.new(1, 0, 0)
local share, over = 1, north
local moved = false
for _ = 1, 60 do
	local after, place = IndoorLight.moveSun(share, over, east, 1 / 60)
	assert(math.abs(after - share) < 0.1, "The sun fades without a jump")
	if place ~= over then
		assert(after == 0, "The sun only moves while it is out")
		moved = true
	end
	share, over = after, place
end
assert(moved and share == 1 and over == east, "The other bay's sun shines in the end")
-- The 32 bays stand side by side, 11.25 degrees apart. A look into the next bay may not change the light, and the far side
-- of the ring gets the sun from its own side.
local function around(degrees: number): Vector3
	return Vector3.new(math.sin(math.rad(degrees)), 0, math.cos(math.rad(degrees)))
end
assert(IndoorLight.moveSun(1, north, around(11.25), 1 / 60) == 1, "The sun moves for the next bay")
assert(IndoorLight.moveSun(1, north, around(90), 1 / 60) < 1, "A quarter of the ring farther, it stays behind")
print("ok: the bays for mechs of 33 cubes have a sun of their own")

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
