-- Walks from all 32 docks of Solo into the practice arena of their hall, always straight at the marker, with the real code for
-- the way.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local PracticeRoute = luau.load(fs.readFile("src/server/PracticeRoute.luau"), {
	environment = { Vector3 = Vector3, CFrame = CFrame },
})()

-- The hangar for mechs of 33 cubes, as tests/giantPractice.luau checks it: eight halls of four docks around the match arena.
-- The practice arena lies behind the middle of the hall, 10,078 studs from the middle of the map.
local HALLS, DOCKS, STEP_BESIDE = 8, 4, 5.25
local LANE, DOCK = 8555, 8970
local STEP = 12

local arenas = {}
for hall = 1, HALLS do
	arenas[hall] = CFrame.Angles(0, math.rad((hall - 1) * 360 / HALLS), 0) * CFrame.new(0, 300, 10078)
end
for dock = 1, HALLS * DOCKS do
	local hall = math.ceil(dock / DOCKS)
	local arena = arenas[hall]
	local beside = (dock - (hall - 1) * DOCKS - (DOCKS + 1) / 2) * STEP_BESIDE
	-- A mech starts in its dock, and its pilot drives out into the lane first.
	local at = arena.Rotation * CFrame.Angles(0, math.rad(beside), 0) * Vector3.new(0, 60, DOCK)
	-- The game picks the nearest practice arena. There is a wall on the way to any other.
	for other, place in arenas do
		local isNearer = (place.Position - at).Magnitude < (arena.Position - at).Magnitude
		assert(other == hall or not isNearer, `Dock {dock} is sent into the hall next door`)
	end
	local walked, hasReachedLane = 0, false
	while true do
		local goal = PracticeRoute.next(at, arena, Vector3.zero)
		if not goal then
			break
		end
		assert(goal.Y == at.Y, "The marker changes height")
		at += (goal - at).Unit * STEP
		walked += STEP
		assert(walked < 6000, `Dock {dock} never gets there`)
		local radius = Vector3.new(at.X, 0, at.Z).Magnitude
		local place = arena:PointToObjectSpace(at)
		hasReachedLane = hasReachedLane or radius < LANE + 61
		if hasReachedLane and radius > LANE + 60 then
			-- The doorway is 360 wide at 9,280, and the biggest mech 330. Before that there is room to cut the corner.
			local most = if radius > 9100 then 15 else 51
			assert(math.abs(place.X) <= most, `Dock {dock} is {place.X} studs off the middle of the way in`)
		elseif hasReachedLane then
			assert(radius > LANE - 15, `Dock {dock} leaves the lane`)
		end
	end
	local place = arena:PointToObjectSpace(at)
	assert(hasReachedLane and math.abs(place.X) < 365 and math.abs(place.Z) < 650, `Dock {dock} ends outside`)
	-- One and a half docks along the lane at most, and the way in.
	assert(walked < math.rad(1.5 * STEP_BESIDE) * LANE + 1900, `Dock {dock} takes the long way around: {walked} studs`)
end

-- Someone who drives off beside the way in is led back to it from the lane, and not through a wall.
local arena = arenas[1]
local lost = arena:PointToWorldSpace(Vector3.new(300, 0, -900))
local back = assert(PracticeRoute.next(lost, arena, Vector3.zero))
assert(math.abs(Vector3.new(back.X, 0, back.Z).Magnitude - LANE) < 1)
print("ok: the marker leads from every dock along the lane and straight into the practice arena")
