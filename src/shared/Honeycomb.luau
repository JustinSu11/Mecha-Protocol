--!strict
-- The honeycomb that a shield's bubble breaks into, without any Roblox objects. Justin asked for it on 2026-12-25: a
-- shield that shatters, "with hexagonal pattern" like the shields in Frieren. `src/client/Honeycombs.luau` draws it. Every
-- length here is a share of the bubble's radius, counted from its middle, and every time is in seconds.
local Honeycomb = {}

-- One tile: the way from the middle of the bubble to it, the way from its middle to one of its corners, and how far
-- away that corner is.
export type Tile = { way: Vector3, up: Vector3, size: number }
-- What becomes of a tile. It lights up `lit` seconds after the hit and comes loose at `free`. Then it flies on from the
-- tile `from`, whole or as a shard, until it is gone `lasts` seconds later. `tint` is how pale it is, from 0 to 1.
export type Piece = {
	tile: Tile,
	from: Tile,
	isShard: boolean,
	size: number,
	lit: number,
	free: number,
	lasts: number,
	way: Vector3,
	speed: number,
	axis: Vector3,
	turns: number,
	tint: number,
}

-- The bubble bursts this long after the hit, when the sound of a breaking shield is loudest.
Honeycomb.BURSTS = 0.2
-- The light takes this long to run around the whole bubble. The tiles on the far side also come loose a little later.
local RUNS, LATER, UNEVEN = 0.17, 0.06, 0.05
-- This share of the tiles breaks into two shards each. The second one takes the place of a tile next to it.
local SPLITS = 1 / 3
-- How fast the pieces slow down, and how far they fall in the first second.
local DRAG, FALL = 1.5, 0.52
-- A tile leaves a thin gap to the next one.
local FILLS = 0.985
-- How long a tile takes to light up, how bright it stays, and how much brighter it is at first and just before the burst.
local LIGHTS_UP, STAYS, FIRST, LAST = 0.03, 1.05, 1.3, 0.8

local function smooth(x: number): number
	local share = math.clamp(x, 0, 1)
	return share * share * (3 - 2 * share)
end

-- How far a tile is from the hit: 0 at the hit and 1 on the other side of the bubble.
local function apart(tile: Tile, hit: Vector3): number
	return math.acos(math.clamp(tile.way:Dot(hit), -1, 1)) / math.pi
end

-- The sides of a ball made of twenty triangles, by the numbers of their corners.
local SIDES = {
	{ 1, 12, 6 },
	{ 1, 6, 2 },
	{ 1, 2, 8 },
	{ 1, 8, 11 },
	{ 1, 11, 12 },
	{ 2, 6, 10 },
	{ 6, 12, 5 },
	{ 12, 11, 3 },
	{ 11, 8, 7 },
	{ 8, 2, 9 },
	{ 4, 10, 5 },
	{ 4, 5, 3 },
	{ 4, 3, 7 },
	{ 4, 7, 9 },
	{ 4, 9, 10 },
	{ 5, 10, 6 },
	{ 3, 5, 12 },
	{ 7, 3, 11 },
	{ 9, 7, 8 },
	{ 10, 9, 2 },
}

-- A ball of 10 * fine ^ 2 + 2 tiles. Twelve of them have five neighbors, because hexagons alone never close a ball. Each
-- triangle of the ball is cut into smaller ones: their corners are the tiles, and their middles the corners of the tiles.
function Honeycomb.tiles(fine: number): { Tile }
	local long = (1 + math.sqrt(5)) / 2
	local corners = {}
	for _, at in
		{
			Vector3.new(-1, long, 0),
			Vector3.new(1, long, 0),
			Vector3.new(-1, -long, 0),
			Vector3.new(1, -long, 0),
			Vector3.new(0, -1, long),
			Vector3.new(0, 1, long),
			Vector3.new(0, -1, -long),
			Vector3.new(0, 1, -long),
			Vector3.new(long, 0, -1),
			Vector3.new(long, 0, 1),
			Vector3.new(-long, 0, -1),
			Vector3.new(-long, 0, 1),
		}
	do
		table.insert(corners, at.Unit)
	end
	-- Sides share the tiles on their edges, so each tile is found again by its place.
	local found: { [string]: { way: Vector3, around: { Vector3 } } } = {}
	local order: { string } = {}
	for _, side in SIDES do
		local a, b, c = corners[side[1]], corners[side[2]], corners[side[3]]
		local function spot(i: number, j: number): Vector3
			return (a * (fine - i - j) + b * i + c * j).Unit
		end
		local function triangle(one: Vector3, two: Vector3, three: Vector3)
			local middle = (one + two + three).Unit
			for _, way in { one, two, three } do
				-- Adding 0 turns a rounded -0 into 0.
				local key = `{math.round(way.X * 1e4) + 0} {math.round(way.Y * 1e4) + 0} {math.round(way.Z * 1e4) + 0}`
				if not found[key] then
					found[key] = { way = way, around = {} }
					table.insert(order, key)
				end
				table.insert(found[key].around, middle)
			end
		end
		for i = 0, fine - 1 do
			for j = 0, fine - 1 - i do
				triangle(spot(i, j), spot(i + 1, j), spot(i, j + 1))
				if i + j < fine - 1 then
					triangle(spot(i + 1, j), spot(i + 1, j + 1), spot(i, j + 1))
				end
			end
		end
	end
	local tiles = {}
	for _, key in order do
		local way, around = found[key].way, found[key].around
		local size = 0
		for _, corner in around do
			size += (corner - way).Magnitude / #around
		end
		local toCorner = around[1] - way
		table.insert(tiles, { way = way, up = (toCorner - way * toCorner:Dot(way)).Unit, size = size * FILLS })
	end
	return tiles
end

-- What the tiles of a bubble do when it breaks. `hit` is the way from its middle to where it was hit.
function Honeycomb.pieces(tiles: { Tile }, hit: Vector3, random: Random): { Piece }
	local function any(): Vector3
		return Vector3.new(random:NextNumber(-1, 1), random:NextNumber(-1, 1), random:NextNumber(-1, 1))
	end
	local function piece(tile: Tile, from: Tile, isShard: boolean): Piece
		local far = apart(tile, hit)
		return {
			tile = tile,
			from = from,
			isShard = isShard,
			size = if isShard then random:NextNumber(0.35, 0.62) else 0.94,
			lit = far * RUNS,
			free = Honeycomb.BURSTS + far * LATER + random:NextNumber(0, UNEVEN),
			lasts = if isShard then random:NextNumber(0.5, 1) else random:NextNumber(0.65, 1.25),
			way = if isShard then (from.way + any() * 0.35).Unit else from.way,
			speed = if isShard then random:NextNumber(0.45, 1.6) else random:NextNumber(0.24, 1.06),
			axis = (any() + from.up * 1e-3).Unit,
			turns = if isShard then random:NextNumber(3, 9) else random:NextNumber(1, 5),
			tint = random:NextNumber(0, 1),
		}
	end
	local pieces = {}
	local i = 1
	while i <= #tiles do
		local tile, beside = tiles[i], tiles[i + 1]
		if beside and random:NextNumber(0, 1) < SPLITS then
			table.insert(pieces, piece(tile, tile, true))
			table.insert(pieces, piece(beside, tile, true))
			i += 2
		else
			table.insert(pieces, piece(tile, tile, false))
			i += 1
		end
	end
	return pieces
end

-- How a tile lies on the bubble: its x axis points to a corner, its y axis to the middle of a side and its z axis away
-- from the bubble.
function Honeycomb.lies(tile: Tile): CFrame
	return CFrame.fromMatrix(tile.way, tile.up, tile.way:Cross(tile.up), tile.way)
end

-- The tiles around a hit, by their number: how far away each is, and how strongly it lights up, from 0 to 1. `reach` is
-- how far the light runs. Both distances are 1 on the other side of the bubble.
function Honeycomb.near(
	tiles: { Tile },
	hit: Vector3,
	reach: number
): { [number]: { tile: Tile, far: number, strength: number } }
	local found = {}
	for i, tile in tiles do
		local far = apart(tile, hit)
		if far < reach then
			found[i] = { tile = tile, far = far, strength = (1 - far / reach) ^ 0.6 }
		end
	end
	return found
end

-- Where a piece is `age` seconds after the hit, and how it lies. `down` is the way things fall.
function Honeycomb.place(piece: Piece, age: number, down: Vector3): CFrame
	local flown = age - piece.free
	local tile = if flown < 0 then piece.tile else piece.from
	local lies = Honeycomb.lies(tile)
	if flown < 0 then
		return lies
	end
	local out = piece.way * piece.speed * (1 - math.exp(-DRAG * flown)) / DRAG
	local turn = CFrame.fromAxisAngle(piece.axis, piece.turns * flown)
	return turn * lies.Rotation + tile.way + out + down * FALL * flown * flown
end

-- How much of a piece shows at that time, from 0 to 1, and how bright it is.
function Honeycomb.shine(piece: Piece, age: number): (number, number)
	local lit, flown = age - piece.lit, age - piece.free
	if lit < 0 or flown >= piece.lasts then
		return 0, 0
	elseif flown < 0 then
		local ready = smooth((age - Honeycomb.BURSTS + 0.07) / 0.06)
		return smooth(lit / LIGHTS_UP), STAYS + FIRST * math.exp(-lit / 0.05) + LAST * ready
	end
	return 1 - smooth((flown / piece.lasts - 0.4) / 0.6), STAYS + math.exp(-flown / 0.1)
end

return Honeycomb
