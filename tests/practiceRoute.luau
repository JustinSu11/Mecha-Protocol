-- Walks from all 32 docks of Solo into a practice arena, always straight at the marker, with the real code for the way.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local PracticeRoute = luau.load(fs.readFile("src/server/PracticeRoute.luau"), {
	environment = { Vector3 = Vector3, CFrame = CFrame },
})()

-- A practice arena of the hangar for mechs of 33 cubes, as tests/giantPractice.luau checks it: between the docks of bay 3 and
-- bay 4, with its middle 5,278 studs from the middle of the map.
local arena = CFrame.Angles(0, math.rad(2.5 * 11.25), 0) * CFrame.new(0, 300, 5278)
local LANE = 3755
local STEP = 12

for dock = 1, 32 do
	local angle = (dock - 1) / 32 * 2 * math.pi
	-- A mech starts in its dock, and its pilot drives out into the lane first.
	local at = Vector3.new(math.sin(angle), 0, math.cos(angle)) * 4170 + Vector3.new(0, 60, 0)
	local walked, hasReachedLane = 0, false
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
		hasReachedLane = hasReachedLane or radius < LANE + 61
		if hasReachedLane and radius > LANE + 60 then
			-- The doorway is 360 wide at 4,480, and the biggest mech 330. Before that there is room to cut the corner.
			local most = if radius > 4300 then 15 else 51
			assert(math.abs(place.X) <= most, `Dock {dock} is {place.X} studs off the middle of the way in`)
		elseif hasReachedLane then
			assert(radius > LANE - 15, `Dock {dock} leaves the lane`)
		end
	end
	local place = arena:PointToObjectSpace(at)
	assert(hasReachedLane and math.abs(place.X) < 365 and math.abs(place.Z) < 650, `Dock {dock} ends outside`)
	-- Half the ring at most, and the way in.
	assert(walked < math.pi * LANE + 1900, `Dock {dock} takes the long way around: {walked} studs`)
end

-- Someone who drives off beside the way in is led back to it from the lane, and not through a wall.
local lost = arena:PointToWorldSpace(Vector3.new(300, 0, -900))
local back = assert(PracticeRoute.next(lost, arena, Vector3.zero))
assert(math.abs(Vector3.new(back.X, 0, back.Z).Magnitude - LANE) < 1)
print("ok: the marker leads from every dock along the lane and straight into the practice arena")
