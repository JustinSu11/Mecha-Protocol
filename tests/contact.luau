-- Finds where blocks touch with the real code. Roblox's own types are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Damage = require("../src/shared/Damage")
local Parts = require("../src/shared/Parts")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Contact = luau.load(fs.readFile("src/server/Contact.luau"), { environment = { Vector3 = Vector3 } })()

-- A blade 52 studs out on a mech that spins at 0.45 radians a second hits a standing blade with its tip.
local SIZE = Vector3.new(4, 12, 44)
local blade = CFrame.new(52, 0, 0) * CFrame.Angles(0, math.rad(90), 0)
local standing = CFrame.new(72, 0, -24)
for _, at in { Contact.between(blade, SIZE, standing, SIZE), Contact.between(standing, SIZE, blade, SIZE) } do
	assert(at.X > 69.9 and at.X < 74.1 and math.abs(at.Z + 2) < 0.1, `They touch at the tip, not at {at}`)
	local toward = (standing.Position - blade.Position).Unit
	local speed = Vector3.new(0, 0.45, 0):Cross(at):Dot(toward)
	assert(speed > 23 and speed < 26, `The tip moves in at {speed}`)
	local _, struck = Damage.clash(Parts.list.JunkBlade, Parts.list.JunkBlade, speed, 0, 1, 1)
	assert(struck > 0, "A spinning tip should cut")
end
-- Close to the middle of the mech the same blade is slow, so a touch there is still a bump.
local inner = CFrame.new(32, 0, -24)
local near = Contact.between(blade, SIZE, inner, SIZE)
assert(near.X < 34.1 and Vector3.new(0, 0.45, 0):Cross(near).Magnitude < 20, `They touch near the mount, not at {near}`)

-- A glancing hit: only one edge of the other blade touches, far out on the spinning one.
local long = CFrame.new(52, 0, 0) * CFrame.Angles(0, math.rad(-90), 0)
local glancing = CFrame.new(46.681526, 0, -7.789875) * CFrame.Angles(0, math.rad(-100), 0)
local first = Contact.between(long, SIZE, glancing, SIZE)
local second = Contact.between(glancing, SIZE, long, SIZE)
assert((first - Vector3.new(68, 0, -2)).Magnitude < 0.1, `The edge touches at {first}`)
assert((first - second).Magnitude < 1e-3, "The order of the two blocks changed where they touch")

-- Another corner is close by here, but only one edge really touches.
local turned = CFrame.Angles(0, math.rad(-175), 0)
local edge = turned + (Vector3.new(68, 0, -2) - turned * Vector3.new(2, 0, -22))
for _, at in { Contact.between(long, SIZE, edge, SIZE), Contact.between(edge, SIZE, long, SIZE) } do
	assert((at - Vector3.new(68, 0, -2)).Magnitude < 0.1, `A corner close by moved the hit to {at}`)
end

-- Two blades that cross have no corner there.
local crossing = CFrame.new(60, 11, 0) * CFrame.Angles(math.rad(90), 0, 0)
local cross = Contact.between(blade, SIZE, crossing, SIZE)
assert(math.abs(cross.X - 60) < 4 and math.abs(cross.Y) <= 6.1, `Crossing blades touch at {cross}`)
assert((cross - Contact.between(crossing, SIZE, blade, SIZE)).Magnitude < 1e-3)

-- Two blocks face to face touch between their middles.
local face =
	Contact.between(CFrame.new(0, 0, 0), Vector3.new(10, 10, 10), CFrame.new(10, 0, 0), Vector3.new(10, 10, 10))
assert((face - Vector3.new(5, 0, 0)).Magnitude < 1e-3, `They touch at {face}`)
-- Several cubes can share a block. A ram that hits such a wall damages each cube it touches, and no others.
local CUBE = Vector3.new(10, 10, 10)
local wall: { any } = {}
for x = 0, 5 do
	table.insert(wall, { index = x + 1, frame = CFrame.new(x * 10, 0, 0), size = CUBE })
end
local ram = { { index = 9, frame = CFrame.new(15, 0, 9), size = Vector3.new(16, 8, 8) } }
local struck: { [number]: boolean } = {}
for _, pair in Contact.pairs(wall, ram) do
	struck[pair.one.index] = true
	assert(pair.other.index == 9)
end
assert(struck[2] and struck[3], "The ram reaches from 7 to 23, so it is on the cubes from 5 to 15 and 15 to 25")
assert(not struck[1] and not struck[4], "The cubes beside the ram are not touched")
ram[1].frame = CFrame.new(0, 0, 14)
assert(#Contact.pairs(wall, ram) == 1, "A ram that moved on a little still hits the closest cube")
-- A big one-color body is one block that stands for hundreds of cubes, so only the cubes near the other block are
-- looked at. What that finds is the same as looking at every two of them.
local SLACK = 0.5

local function nearest(frame: any, size: any, point: any): any
	local at = frame:PointToObjectSpace(point)
	return frame
		* Vector3.new(
			math.clamp(at.X, -size.X / 2, size.X / 2),
			math.clamp(at.Y, -size.Y / 2, size.Y / 2),
			math.clamp(at.Z, -size.Z / 2, size.Z / 2)
		)
end

local function gapBetween(one: any, other: any): number
	local point = (one.frame.Position + other.frame.Position) / 2
	for _ = 1, 4 do
		point = nearest(other.frame, other.size, nearest(one.frame, one.size, point))
	end
	return (point - nearest(one.frame, one.size, point)).Magnitude
end

local function key(pair: any): string
	return `{pair.one.index} {pair.other.index}`
end

-- Every two compared, the slow way. Returns the keys, and where they touch.
local function everyTwo(ones: any, others: any, traded: ((number, number) -> boolean)?): { string }
	local found: { any }, best: any, closest = {}, nil, math.huge
	for _, one in ones do
		for _, other in others do
			local gap = if #ones * #others == 1 then 0 else gapBetween(one, other)
			if gap <= SLACK then
				table.insert(found, { one = one, other = other })
			end
			if gap < closest then
				best, closest = { one = one, other = other }, gap
			end
		end
	end
	local listed: { string } = {}
	for _, pair in if #found == 0 and best then { best } else found do
		if not (traded and traded(pair.one.index, pair.other.index)) then
			local at = Contact.between(pair.one.frame, pair.one.size, pair.other.frame, pair.other.size)
			table.insert(listed, `{key(pair)} at {at}`)
		end
	end
	return listed
end

local function listed(ones: any, others: any, traded: ((number, number) -> boolean)?): { string }
	local all: { string } = {}
	for _, pair in Contact.pairs(ones, others, traded) do
		table.insert(all, `{key(pair)} at {pair.at}`)
	end
	return all
end

-- A block of cubes, `wide` by `high` by `deep`, standing where `frame` says.
local function cubes(frame: any, wide: number, high: number, deep: number): { any }
	local boxes: { any } = {}
	for x = 0, wide - 1 do
		for y = 0, high - 1 do
			for z = 0, deep - 1 do
				local middle = Vector3.new(x - (wide - 1) / 2, y - (high - 1) / 2, z - (deep - 1) / 2) * 10
				table.insert(boxes, { index = #boxes + 1, frame = frame * CFrame.new(middle), size = CUBE })
			end
		end
	end
	return boxes
end

math.randomseed(7)
local function between(low: number, high: number): number
	return low + math.random() * (high - low)
end
local touching, apartOnly, turnedOnes = 0, 0, 0
for pose = 1, 400 do
	local function count(): number
		return math.random(1, 3)
	end
	local function angle(): number
		return math.rad(between(-180, 180))
	end
	local first = CFrame.new(0, 0, 0)
	local ones = cubes(first, count(), count(), count())
	local spot = Vector3.new(between(-35, 35), between(-35, 35), between(-35, 35))
	-- Some line up with the first block, some are turned flat, some any way, and some are one long part.
	local turn = if pose % 4 == 0
		then CFrame.identity
		elseif pose % 4 == 1 then CFrame.Angles(0, angle(), 0)
		else CFrame.Angles(angle(), angle(), angle())
	if pose % 4 == 0 then
		spot = Vector3.new(math.round(spot.X / 5) * 5, math.round(spot.Y / 10) * 10, math.round(spot.Z / 10) * 10)
	else
		turnedOnes += 1
	end
	local others = if pose % 4 == 3
		then { { index = 1, frame = turn + spot, size = SIZE } }
		else cubes(turn + spot, count(), count(), count())
	local recent: ((number, number) -> boolean)? = nil
	if pose % 3 == 0 then
		recent = function(index: number, otherIndex: number): boolean
			return (index * 7 + otherIndex + pose) % 3 ~= 0
		end
	end
	for _, order in { { ones, others }, { others, ones } } do
		local slow, fast = everyTwo(order[1], order[2], recent), listed(order[1], order[2], recent)
		assert(table.concat(slow, "; ") == table.concat(fast, "; "), `Pose {pose}: {#slow} slow, {#fast} fast`)
	end
	local quite = false
	for _, one in ones do
		for _, other in others do
			quite = quite or gapBetween(one, other) <= SLACK
		end
	end
	if quite then
		touching += 1
	else
		apartOnly += 1
	end
end
assert(touching > 60 and apartOnly > 60 and turnedOnes > 200, `Only {touching} poses touch and {apartOnly} don't`)

-- Two big walls of cubes must not stop the server: one touch of 288 or 1000 cubes against as many is over in a moment.
-- Comparing every two takes seconds. The limit leaves room for a slow machine.
local MOST_SECONDS = 0.5
for _, dims in { { 6, 6, 8 }, { 10, 10, 10 } } do
	local wide, high, deep = dims[1], dims[2], dims[3]
	local across, up, along = wide * 10, high * 10, deep * 10
	local ones = cubes(CFrame.new(0, 0, 0), wide, high, deep)
	for name, spot in
		{
			corner = Vector3.new(across, up, along),
			edge = Vector3.new(across, up, 0),
			face = Vector3.new(across, 0, 0),
			["not quite"] = Vector3.new(across + 2, 0, 0),
		}
	do
		local others = cubes(CFrame.new(spot), wide, high, deep)
		local start = os.clock()
		local found = Contact.pairs(ones, others)
		local seconds = os.clock() - start
		print(`{#ones} on {#others}, {name}: {#found} pairs in {math.ceil(seconds * 1000)} ms`)
		assert(#found >= 1 and seconds < MOST_SECONDS, `{#ones} cubes on {name} took {seconds} seconds`)
		-- Grinding on: what touched a moment ago is dropped before the slow work.
		local again = os.clock()
		assert(#Contact.pairs(ones, others, function()
			return true
		end) == 0)
		assert(os.clock() - again < MOST_SECONDS, `{name} takes too long while it grinds`)
	end
end
print(
	"ok: spinning tips, glancing edges, crossing blades, a touch near the mount, blocks face to face, and big blocks of cubes"
)
