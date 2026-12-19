-- Walks from all 32 docks of Solo into a practice arena, always straight at the marker, with the real code for the way.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local PracticeRoute = luau.load(fs.readFile("src/server/PracticeRoute.luau"), {
	environment = { Vector3 = Vector3, CFrame = CFrame },
})()

-- Solo's second practice arena.
local arena = CFrame.new(4740.1396484375, 105, 942.8643798828125) * CFrame.Angles(0, 1.3744541226316778, 0)
local RING = 3490
local STEP = 12

-- How far a point in the hallway is from the middle of the hallway, along the arena's own sides.
local function offHallway(at): number
	local place = arena:PointToObjectSpace(at)
	local x, z = place.X, place.Z
	local first = math.max(math.abs(x - 238), z + 705, 0)
	local second = math.max(math.abs(z + 705), x - 238, -162 - x, 0)
	local third = math.max(math.abs(x + 162), -705 - z, 0)
	return math.min(first, second, third)
end

for dock = 1, 32 do
	local angle = dock / 32 * 2 * math.pi
	local at = Vector3.new(math.cos(angle), 0, math.sin(angle)) * 3850 + Vector3.new(0, 60, 0)
	local walked, hasReachedRing = 0, false
	while true do
		local goal = PracticeRoute.next(at, arena, Vector3.zero)
		if not goal then
			break
		end
		assert(goal.Y == at.Y, "The marker changes height")
		at += (goal - at).Unit * STEP
		walked += STEP
		assert(walked < 14000, `Dock {dock} never gets there`)
		local radius = Vector3.new(at.X, 0, at.Z).Magnitude
		local place = arena:PointToObjectSpace(at)
		hasReachedRing = hasReachedRing or radius < RING + 61
		if hasReachedRing and place.Z > -1063 and math.abs(place.X) < 1000 then
			assert(offHallway(at) <= 51, `Dock {dock} cuts a corner by {offHallway(at)} studs`)
		elseif hasReachedRing then
			assert(radius > RING - 10, `Dock {dock} leaves the walkway`)
		end
	end
	local place = arena:PointToObjectSpace(at)
	assert(hasReachedRing and math.abs(place.X) < 365 and math.abs(place.Z) < 365, `Dock {dock} ends outside`)
	-- Half the ring at most, and the way in.
	assert(walked < math.pi * RING + 2200, `Dock {dock} takes the long way around: {walked} studs`)
end

-- Someone who turns the wrong way in the hallway is led back, and not through a wall.
local lost = arena:PointToWorldSpace(Vector3.new(238, 0, -600))
local back = arena:PointToObjectSpace(assert(PracticeRoute.next(lost, arena, Vector3.zero)))
assert(math.abs(back.Z + 705) < 1)
print("ok: the marker leads from every dock around the corners into the practice arena")
