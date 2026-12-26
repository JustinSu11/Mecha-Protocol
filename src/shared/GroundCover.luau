--!strict
-- Where small plants and loose stones lie on the open ground of an arena. Every place has its own answer, the same each time and
-- on every device, so nothing has to be saved or sent. Looks only: src/client/GroundCover.luau stands them up around the camera.
local GroundCover = {}

-- The ground is cut into squares of this many studs, and each has room for one patch. A patch is 40 to 140 studs wide.
GroundCover.CELL = 170
-- A meadow is a carpet of plants, so each of its squares has this many patches more. Their squares are counted upward: Y is 0 for
-- the patch that all ground can have, and 1 or more for those of a meadow.
GroundCover.MEADOW = 4

-- `at` is measured from the corner of the square. `pick` and `kind` go from 0 to 1: which piece it is, and whether it grows.
export type Patch = { at: Vector3, turn: number, share: number, kind: number, pick: number, isMeadow: boolean }
export type Ground = "loose" | "meadow" | "road" | "steep"

-- How likely a patch is where it's dense and where it's bare. The two take turns every 1,500 studs or so, or the ground looks
-- sown.
local DENSE, BARE = 1, 0.35
-- Of the patches on loose ground, this many are plants. The rest are stones.
local PLANTS = 0.62
-- A road is driven clean. Only a few small stones are left on it.
local ROAD = 0.3
-- How large a patch is, compared to its model.
local PLANT_SIZE, STONE_SIZE, ROAD_SIZE = { 1.3, 2.2 }, { 0.7, 1.6 }, { 0.3, 0.5 }

function GroundCover.cell(position: Vector3): Vector3
	return Vector3.new(position.X // GroundCover.CELL, 0, position.Z // GroundCover.CELL)
end

-- What lies in a square, or nil if it stays empty.
function GroundCover.patch(cell: Vector3): Patch?
	local random = Random.new(cell.X * 73856093 + cell.Z * 19349663 + cell.Y * 83492791)
	local dense = math.clamp(0.5 + math.noise(cell.X / 9 + 0.37, cell.Z / 9 + 0.61) * 1.2, 0, 1)
	if random:NextNumber() > BARE + (DENSE - BARE) * dense and cell.Y == 0 then
		return nil
	end
	local room = GroundCover.CELL
	return {
		at = Vector3.new(random:NextNumber(0.1, 0.9) * room, 0, random:NextNumber(0.1, 0.9) * room),
		turn = random:NextNumber(0, 2 * math.pi),
		share = random:NextNumber(),
		kind = random:NextNumber(),
		pick = random:NextNumber(),
		isMeadow = cell.Y > 0,
	}
end

-- Whether the patch grows there, and how large it is. Nil where nothing stays: on a cliff, and on most of a road.
function GroundCover.fits(patch: Patch, ground: Ground): (boolean?, number)
	local function size(range: { number }): number
		return range[1] + (range[2] - range[1]) * patch.share
	end
	if ground == "steep" or ground == "road" and patch.kind > ROAD or patch.isMeadow and ground ~= "meadow" then
		return nil, 0
	elseif ground == "road" then
		return false, size(ROAD_SIZE)
	elseif patch.isMeadow or patch.kind < PLANTS then
		return true, size(PLANT_SIZE)
	end
	return false, size(STONE_SIZE)
end

return GroundCover
