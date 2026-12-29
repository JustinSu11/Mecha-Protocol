--!strict
-- Where small plants and loose stones lie on the open ground of an arena. Every place has its own answer, the same each time and
-- on every device, so nothing has to be saved or sent. Looks only: src/client/GroundCover.luau stands them up around the camera.
local GroundCover = {}

-- The ground is cut into squares of this many studs, and each has room for one patch. A patch is 40 to 140 studs wide.
GroundCover.CELL = 170
-- A meadow is a carpet of plants, so each of its squares has this many patches more. Their squares are counted upward: Y is 0 for
-- the patch that all ground can have, and 1 or more for those of a meadow.
GroundCover.MEADOW = 4
-- On open ground the same patches are litter instead, on maps with models for it (models/map/arenas/litter.py): small stones, and
-- what else lies on such ground. From a lift, ground without it was one even color. A litter is 110 studs wide before it's grown.
-- Plants stand in patches, or they look sown: where a patch of plants is, its square has this many groups more, close around
-- the first. Their squares are counted downward, Y is -1 and -2. Phones have only the first of them.
GroundCover.CLUMP = 2
-- How many patches one frame puts up, and how many it takes away. Up to ten at once, each time a walking mech came into the next
-- square, made a quarter of all frames late (measured in Studio, 2026-12-29).
GroundCover.AT_ONCE = 2

-- `at` is measured from the corner of the square. `pick` and `kind` go from 0 to 1: which piece it is, and whether it grows.
export type Patch = {
	at: Vector3,
	turn: number,
	share: number,
	kind: number,
	pick: number,
	isMeadow: boolean,
	lush: number,
	isExtra: boolean,
}
-- "earth" is the second ground and gravel, which lie in hollows, at the feet of rocks and along the ways.
export type Ground = "loose" | "earth" | "meadow" | "road" | "steep"

-- How likely a patch is where it's dense and where it's bare. The two take turns every 1,500 studs or so, or the ground looks
-- sown.
local DENSE, BARE = 1, 0.35
-- Of the patches on loose ground between the patches of plants, this many are plants. The rest are stones.
local PLANTS = 0.3
-- A square is in a patch of plants where the noise is above this: on loose ground about one in five, on the second ground two.
local LUSH, LUSH_EARTH = 0.24, 0.06
-- How far a further group of a patch stands from the first one, in studs.
local AROUND = { 30, 60 }
-- A road is driven clean. Only a few small stones are left on it.
local ROAD = 0.3
-- How large a patch is, compared to its model.
-- A mech is 100 studs high, so a bush has to be 8 to 20: smaller tufts were specks from its cockpit.
local PLANT_SIZE, MEADOW_SIZE = { 2.2, 3.4 }, { 1.3, 2.2 }
local STONE_SIZE, ROAD_SIZE = { 0.7, 1.6 }, { 0.3, 0.5 }
local LITTER_SIZE = { 0.8, 1.35 }
-- How much of the ground has litter where it's dense and where it's bare, by where the plants stand closer together. Mechs
-- pressed most of it into the roads. Spread evenly it was confetti (critics, 2026-12-26), so it lies in drifts with calm ground between.
local LITTER, LITTER_BARE, LITTER_ROAD = 1, 0.1, 0.15

-- A carpet of litter is one stiff piece and its stones are low. Where the ground is this many studs off its plane, the rest of
-- it is buried, and what still shows stands in a straight row.
local BEND = 2

-- In studs from the middle of a lift: no patch has its middle on the lift or on the slabs around it, and nothing of a patch
-- reaches over its steel frame.
local SLABS, FRAME = 250, 200

-- Whether a carpet that lies at `at`, with `up` as its normal, touches the ground at all of `spots`.
function GroundCover.liesFlat(at: Vector3, up: Vector3, spots: { Vector3 }): boolean
	for _, spot in spots do
		if math.abs((spot - at):Dot(up)) > BEND then
			return false
		end
	end
	return true
end

-- Whether a patch is on a lift. `x` and `z` are its middle as the lift is turned, and `reach` is how far it goes out from there.
function GroundCover.isOnLift(x: number, z: number, reach: number): boolean
	local a, b = math.abs(x), math.abs(z)
	local outside = math.sqrt(math.max(a - FRAME, 0) ^ 2 + math.max(b - FRAME, 0) ^ 2)
	return math.max(a, b) < SLABS or outside < reach
end

-- Whether a model can lie alone on open ground. A strip of rubble is made for the foot of a cliff: alone it's a straight row of
-- stones, and one of them ran into the trunk of a tree (The Watch Hill, 2026-12-26).
function GroundCover.isLoose(name: string): boolean
	return string.match(name, "^RubbleStrip") == nil
end

function GroundCover.cell(position: Vector3): Vector3
	return Vector3.new(position.X // GroundCover.CELL, 0, position.Z // GroundCover.CELL)
end

-- Whether loose stones lie in a square on the maps with litter: in drifts of three or four squares, on about two fifths of the
-- ground. One stone in every square looked like confetti (critics of three maps, 2026-12-27).
function GroundCover.isStony(cell: Vector3): boolean
	return math.noise(cell.X / 3.4 + 0.57, cell.Z / 3.4 + 0.17) > 0.08
end

-- What lies in a square, or nil if it stays empty.
function GroundCover.patch(cell: Vector3): Patch?
	local random = Random.new(cell.X * 73856093 + cell.Z * 19349663 + cell.Y * 83492791)
	local dense = math.clamp(0.5 + math.noise(cell.X / 9 + 0.37, cell.Z / 9 + 0.61) * 1.2, 0, 1)
	if random:NextNumber() > BARE + (DENSE - BARE) * dense and cell.Y == 0 then
		return nil
	end
	local room = GroundCover.CELL
	local at = Vector3.new(random:NextNumber(0.1, 0.9) * room, 0, random:NextNumber(0.1, 0.9) * room)
	if cell.Y < 0 then
		-- Around the first group of its square, whether that one is there or not.
		local first = Random.new(cell.X * 73856093 + cell.Z * 19349663)
		first:NextNumber()
		local x, z = first:NextNumber(0.1, 0.9) * room, first:NextNumber(0.1, 0.9) * room
		local way, far = cell.Y * 2.4 + first:NextNumber(0, 2 * math.pi), random:NextNumber(AROUND[1], AROUND[2])
		at = Vector3.new(math.clamp(x + math.cos(way) * far, 0, room), 0, math.clamp(z + math.sin(way) * far, 0, room))
	end
	return {
		at = at,
		turn = random:NextNumber(0, 2 * math.pi),
		share = random:NextNumber(),
		kind = random:NextNumber(),
		pick = random:NextNumber(),
		isMeadow = cell.Y > 0,
		isExtra = cell.Y < 0,
		lush = math.noise(cell.X / 2.3 + 0.21, cell.Z / 2.3 + 0.83),
	}
end

-- Whether the patch grows there, and how large it is. Nil where nothing stays: on a cliff, and on most of a road.
function GroundCover.fits(patch: Patch, ground: Ground): (boolean?, number)
	local function size(range: { number }): number
		return range[1] + (range[2] - range[1]) * patch.share
	end
	local isLush = patch.lush > (if ground == "earth" then LUSH_EARTH else LUSH)
	if ground == "steep" or ground == "road" and patch.kind > ROAD or patch.isMeadow and ground ~= "meadow" then
		return nil, 0
	elseif patch.isExtra and (ground == "road" or not isLush) then
		return nil, 0
	elseif ground == "road" then
		return false, size(ROAD_SIZE)
	elseif patch.isMeadow then
		return true, size(MEADOW_SIZE)
	elseif isLush or patch.kind < PLANTS then
		return true, size(PLANT_SIZE)
	end
	return false, size(STONE_SIZE)
end

-- How large the litter is that lies there, for a patch that would be a meadow's. Nil where the ground stays bare.
function GroundCover.litter(patch: Patch, ground: Ground): number?
	local share = if ground == "road"
		then LITTER_ROAD
		else LITTER_BARE + (LITTER - LITTER_BARE) * math.clamp(patch.lush * 2 + 0.25, 0, 1)
	if not patch.isMeadow or ground == "steep" or ground == "meadow" or patch.kind > share then
		return nil
	end
	return LITTER_SIZE[1] + (LITTER_SIZE[2] - LITTER_SIZE[1]) * patch.share
end

return GroundCover
