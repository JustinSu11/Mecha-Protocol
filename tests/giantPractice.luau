--!nocheck
-- The way into a practice arena in the new hangar, as models/map/giant_practice.luau builds it between two bays: a mech of 330
-- studs in every direction gets from the lane into the arena past the docks on both sides, has ground under it all the way, and
-- can't get out of the arena anywhere else. Its doorway can be seen from the lane, even next to two of the biggest mechs.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local MECH = 330
-- The practice arena of the first hall lies between its two middle bays.
local SLOT = 2
-- Distances from the middle of the match arena, in studs: the middle of the lane, a dock and the outer wall.
local ARENA = GiantBayKit.plan.ARENA
local LANE, DOCK, WALL = ARENA + 553, ARENA + 968, ARENA + 1278
-- Half the angle between two bays of a hall.
local HALF_TURN = math.rad(GiantBayKit.plan.STEP / 2)

local Entrances = luau.load(fs.readFile("models/map/entrances.luau"))()
local ClearSpot = fs.readFile("src/server/ClearSpot.luau")

-- The way in runs beside the line between the two bays, towards the next one, clear of the lift of the first.
local ASIDE = 20
local between = GiantBayKit.turn(SLOT, 0.5) * CFrame.new(ASIDE, 0, 0)
local zone, stop
local solids, ofDocks = {}, {}
-- Each side of the way in belongs to another bay.
for slot, side in { [SLOT] = "Right", [SLOT + 1] = "Left" } do
	local _, ring, dock = GiantBayKit.build(slot, side)
	for _, solid in GiantBayKit.solids(between, ring, dock, true) do
		local isPractice = solid.part:IsDescendantOf(ring.PracticeArenas)
		-- The kit closes both ends of its bay. The end wall on this side isn't there with the next bay beside it.
		if not (solid.part.Name == "EndWall") and not (isPractice and slot ~= SLOT) then
			solid.isPractice = isPractice
			table.insert(solids, solid)
		end
	end
	for _, solid in GiantBayKit.solids(between, ring, dock, false) do
		if solid.part:IsDescendantOf(dock) then
			table.insert(ofDocks, solid)
		end
	end
	if slot == SLOT then
		zone = ring.PracticeArenas.Practice01.Zone
		stop = ring.TravelStops:FindFirstChild("Practice arena 1")
	end
end

-- Nothing solid touches the biggest mech on its way in.
local half = MECH / 2
local far = GiantBayKit.boxOf(between, zone)
for _, solid in solids do
	local isClear = solid.high.Y <= 1
		or solid.low.Y >= MECH + 5
		or solid.high.X <= -half - 5
		or solid.low.X >= half + 5
		or solid.high.Z <= LANE
		or solid.low.Z >= far.low.Z + 100
	assert(isClear, `The biggest mech hits {solid.name} on its way into practice, {solid.low} to {solid.high}`)
end

-- It goes through the pieces of a dock, but that looks wrong, so none of them stands in its way either.
for _, solid in ofDocks do
	local isClear = solid.high.Y <= 1 or solid.high.X <= -half or solid.low.X >= half
	assert(isClear, `The biggest mech walks through {solid.name} on its way into practice, {solid.low} to {solid.high}`)
end

-- There is ground under it from the lane to the far wall, and it is level.
for z = LANE, far.high.Z - 5, 10 do
	for x = -half, half, 15 do
		local top = -math.huge
		for _, solid in solids do
			local isUnder = x >= solid.low.X and x <= solid.high.X and z >= solid.low.Z and z <= solid.high.Z
			-- The floor of a bay is turned, so its box in these axes is larger than it is.
			if isUnder and solid.high.Y < 1 then
				local at = solid.part.CFrame:PointToObjectSpace(between * Vector3.new(x, solid.high.Y, z))
				local size = solid.part.Size / 2
				if solid.part:IsA("WedgePart") or math.max(math.abs(at.X) - size.X, math.abs(at.Z) - size.Z) < 0.01 then
					top = math.max(top, solid.high.Y)
				end
			end
		end
		assert(math.abs(top) < 0.5, `The ground at {x}, {z} is at {top}`)
	end
end

-- The arena is closed on every side and above, except for the doorway.
local middle = (far.low + far.high) / 2
assert(
	math.min(far.high.X - far.low.X, far.high.Z - far.low.Z) >= 3 * MECH,
	"Too small for a fight of the biggest mechs"
)
local function hits(from: Vector3, line: Vector3): string?
	for _, solid in solids do
		local enter, leave = 0, 1
		for _, axis in { "X", "Y", "Z" } do
			if math.abs(line[axis]) < 1e-6 then
				if from[axis] <= solid.low[axis] or from[axis] >= solid.high[axis] then
					leave = -1
				end
			else
				local a, b = (solid.low[axis] - from[axis]) / line[axis], (solid.high[axis] - from[axis]) / line[axis]
				enter, leave = math.max(enter, math.min(a, b)), math.min(leave, math.max(a, b))
			end
		end
		if solid.isPractice and enter <= leave then
			return solid.part.Name
		end
	end
	return nil
end
for turn = 0, 355, 5 do
	for y = 20, 880, 80 do
		local way = CFrame.Angles(0, math.rad(turn), 0) * Vector3.new(0, 0, -3000)
		local isDoor = math.abs(way.X / way.Z * (middle.Z - far.low.Z)) < 185 and way.Z < 0 and y < 350
		local wall = hits(Vector3.new(0, y, middle.Z), way)
		assert(isDoor or wall, `A mech gets out of the arena at {turn} degrees, {y} studs up`)
	end
end
assert(hits(middle, Vector3.new(0, 2000, 0)) == "Containment", "A mech jumps out of the arena")

-- The spots where a mech is put stay free, for the biggest one too.
local shares = assert(string.match(ClearSpot, "SHARES = {(.-)}"))
local free = 0
for x in string.gmatch(shares, "[%-%.%d]+") do
	for z in string.gmatch(shares, "[%-%.%d]+") do
		local at = middle
			+ Vector3.new(tonumber(x) * (far.high.X - far.low.X), 0, tonumber(z) * (far.high.Z - far.low.Z))
		local isFree = true
		for _, solid in solids do
			isFree = isFree
				and (
					solid.high.Y <= 1
					or solid.low.Y >= MECH + 10
					or math.abs(at.X - math.clamp(at.X, solid.low.X, solid.high.X)) >= half
					or math.abs(at.Z - math.clamp(at.Z, solid.low.Z, solid.high.Z)) >= half
				)
		end
		free += if isFree then 1 else 0
	end
end
assert(free == 9, `Only {free} of 9 spots for the biggest mech`)

-- From the lane the doorway shows from both sides, with a mech in each of the two docks beside it: from 480 studs away like
-- every entrance, and from 320, about five seconds ahead, between two of the biggest.
for _, case in { { MECH, 320 }, { 120, 480 } } do
	local size, seen = case[1], case[2]
	local boxes = {}
	for _, s in { -1, 1 } do
		local turned = CFrame.Angles(0, s * HALF_TURN, 0)
		local at = turned * Vector3.new(0, 0, DOCK)
		local wide = size / 2 * (math.cos(HALF_TURN) + math.sin(HALF_TURN))
		table.insert(boxes, {
			name = `A mech of {size}`,
			left = at.X - wide,
			right = at.X + wide,
			near = at.Z - wide,
			far = at.Z + wide,
			tall = size,
		})
	end
	Entrances.CLEAR, Entrances.SEEN = 0, seen
	local problems = Entrances.problems({ name = "the doorway", left = -180, right = 180, out = WALL }, boxes, LANE)
	assert(#problems == 0, table.concat(problems, "\n"))
end

-- Pilots on foot arrive beside the way in, clear of the lane.
local stands = between:Inverse() * stop.CFrame.Position
assert(stands.Z > ARENA + 734 and stands.Z < WALL and math.abs(stands.X) < 180, "The travel stop is in the wrong place")
print("ok: the biggest mech gets into a practice arena between two docks, and only through its doorway")
