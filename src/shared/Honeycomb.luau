--!strict
-- The honeycomb of a shield's bubble, without any Roblox objects. Justin asked for it on 2026-12-25: a shield that
-- shatters, "with hexagonal pattern" like the shields in Frieren, and later that day for a better looking one.
-- `src/client/Honeycombs.luau` draws it. Every length here is a share of the bubble's radius, counted from its middle, and
-- every time is in seconds.
local Honeycomb = {}

-- One tile: the way from the middle of the bubble to it, the way from its middle to one of its corners, and how far
-- away that corner is. `beside` are the numbers of its neighbors, and `tint` is where its color lies, from 0 to 1.
export type Tile = { way: Vector3, up: Vector3, size: number, beside: { number }, tint: number }
-- A piece of a bubble that breaks: the tiles that stay together, and the middle of the bubble between them. It comes loose
-- `free` seconds after the hit and is gone `lasts` seconds later. One that doesn't fly only flares up and shrinks.
export type Piece = {
	tiles: { Tile },
	middle: Vector3,
	flies: boolean,
	free: number,
	lasts: number,
	way: Vector3,
	speed: number,
	axis: Vector3,
	turns: number,
}

-- The ripple of one hit: how far it runs, for how long, the numbers of the tiles that it gets to, how far each of them is
-- from the hit, and how weak the ripple is there.
export type Wave = { reach: number, lasts: number, numbers: { number }, far: { number }, weak: { number } }

-- How finely a bubble is divided: into 642 tiles.
Honeycomb.FINE = 8
-- The bubble bursts this long after the hit, when the sound of a breaking shield is loudest.
Honeycomb.BURSTS = 0.2

-- A tile shows only while the ripple of a hit passes over it. These are the seconds that a ripple around the whole bubble
-- would take, how wide it is ahead of its front and behind it when it runs halfway around, how fast it gets weaker on its
-- way, how much of a tile it shows at most, and how fast it loses its heat.
local LASTS, AHEAD, BEHIND, WEAKENS, SHOWS, COOLS = 1.2, 0.045, 0.11, 0.55, 0.5, 0.2
-- A tile that shows less than this doesn't show at all.
local LEAST = 0.03
-- When a shield breaks, the light takes this long to run around the whole bubble. The tiles on the far side also come
-- loose a little later, and no two at the same moment.
local RUNS, LATER, UNEVEN = 0.17, 0.05, 0.07
-- How often pieces are slabs of many tiles or small groups. All others are single tiles.
local SLABS, GROUPS = 0.16, 0.5
-- This share of the single tiles and of the groups doesn't fly. Slabs always do.
local STAY_ONE, STAY_GROUP = 0.72, 0.42
local FLARES = 0.22
-- How fast the pieces slow down, and how far they fall in the first second.
local DRAG, FALL = 1.7, 0.53
-- How much of a tile shows while its shield breaks: when the light passes, after that, more just before it bursts, and as
-- a piece that flies off.
local PASSES, STAYS, SWELLS, FLIES = 0.32, 0.1, 0.12, 0.42

local function smooth(x: number): number
	local share = math.clamp(x, 0, 1)
	return share * share * (3 - 2 * share)
end

-- How far a place on the bubble is from another one: 0 for the same and 1 for the other side of the bubble.
local function apart(one: Vector3, other: Vector3): number
	return math.acos(math.clamp(one:Dot(other), -1, 1)) / math.pi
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

-- A tile while it is being built: the corners around it, and which tiles share them.
type Spot = { way: Vector3, around: { Vector3 }, beside: { [number]: boolean } }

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
	local found: { [string]: number } = {}
	local spots: { Spot } = {}
	for _, side in SIDES do
		local a, b, c = corners[side[1]], corners[side[2]], corners[side[3]]
		local function at(i: number, j: number): Vector3
			return (a * (fine - i - j) + b * i + c * j).Unit
		end
		local function triangle(one: Vector3, two: Vector3, three: Vector3)
			local middle = (one + two + three).Unit
			local numbers = {}
			for _, way in { one, two, three } do
				-- Adding 0 turns a rounded -0 into 0.
				local key = `{math.round(way.X * 1e4) + 0} {math.round(way.Y * 1e4) + 0} {math.round(way.Z * 1e4) + 0}`
				local number = found[key]
				if not number then
					local spot: Spot = { way = way, around = {}, beside = {} }
					table.insert(spots, spot)
					number = #spots
					found[key] = number
				end
				table.insert(spots[number].around, middle)
				table.insert(numbers, number)
			end
			for _, number in numbers do
				for _, other in numbers do
					if other ~= number then
						spots[number].beside[other] = true
					end
				end
			end
		end
		for i = 0, fine - 1 do
			for j = 0, fine - 1 - i do
				triangle(at(i, j), at(i + 1, j), at(i, j + 1))
				if i + j < fine - 1 then
					triangle(at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
				end
			end
		end
	end
	local tiles = {}
	for _, one in spots do
		local way, around = one.way, one.around
		local size = 0
		for _, corner in around do
			size += (corner - way).Magnitude / #around
		end
		local toCorner = around[1] - way
		local beside = {}
		for number in one.beside do
			table.insert(beside, number)
		end
		table.sort(beside)
		table.insert(tiles, {
			way = way,
			up = (toCorner - way * toCorner:Dot(way)).Unit,
			size = size,
			beside = beside,
			-- It changes slowly over the bubble, so the colors form soft clouds.
			tint = 0.5 + 0.5 * math.sin(way.X * 3.1 + 1.7 * math.sin(way.Y * 2.3 + 0.6) + way.Z * 2.2),
		})
	end
	return tiles
end

-- How a tile lies on the bubble: its y axis points to a corner, its x axis to the middle of a side and its z axis away
-- from the bubble, like the mesh of a tile.
function Honeycomb.lies(tile: Tile): CFrame
	return CFrame.fromMatrix(tile.way, tile.up:Cross(tile.way), tile.up, tile.way)
end

-- The ripple that a hit will send over the bubble. `hit` is the way from the middle of the bubble to where it was hit, and
-- `reach` is how far the ripple runs: 1 is the other side of the bubble.
function Honeycomb.wave(tiles: { Tile }, hit: Vector3, reach: number): Wave
	local wave: Wave = { reach = reach, lasts = LASTS * math.sqrt(reach), numbers = {}, far = {}, weak = {} }
	for i, tile in tiles do
		local far = apart(tile.way, hit)
		if far < reach then
			table.insert(wave.numbers, i)
			table.insert(wave.far, far)
			table.insert(wave.weak, (1 - far / reach) ^ WEAKENS)
		end
	end
	return wave
end

-- What that ripple does `age` seconds after the hit: how much of each tile shows, and how hot it is, by the tile's number.
-- Both are from 0 to 1. A tile that other hits light up already keeps the brighter of both.
function Honeycomb.glow(wave: Wave, age: number, shows: { [number]: number }, hot: { [number]: number })
	local front = wave.reach * (1 - (1 - math.min(age / wave.lasts, 1)) ^ 1.7)
	local cools = math.exp(-age / COOLS)
	-- A small ripple is narrower. Each gets slow at its end, so it fades out there.
	local wide = BEHIND * math.sqrt(wave.reach * 2)
	local ends = 1 - smooth((age / wave.lasts - 0.7) / 0.3)
	for k, i in wave.numbers do
		local behind = front - wave.far[k]
		local lit = if behind < 0 then 1 - smooth(-behind / AHEAD) else math.exp(-(behind / wide) ^ 1.5)
		local share = lit * wave.weak[k] * SHOWS * ends
		if share >= LEAST then
			shows[i] = math.max(shows[i] or 0, share)
			hot[i] = math.max(hot[i] or 0, share * cools)
		end
	end
end

-- What a bubble breaks into: slabs of tiles that stay together, small groups and single tiles, as a shell breaks. `hit` is
-- the way from its middle to where it was hit. They have at most `most` tiles. The ones that fly come first. With
-- `behind`, the way to the side that nobody sees, the tiles there are the ones that are left out, so the side in sight
-- has no holes. Without it, they are missing all over.
function Honeycomb.pieces(tiles: { Tile }, hit: Vector3, random: Random, most: number, behind: Vector3?): { Piece }
	local order, taken = {}, {}
	for i = 1, #tiles do
		table.insert(order, random:NextInteger(1, i), i)
	end
	if behind then
		local hidden = table.clone(order)
		table.sort(hidden, function(a: number, b: number): boolean
			return tiles[a].way:Dot(behind) > tiles[b].way:Dot(behind)
		end)
		for i = 1, #tiles - most do
			taken[hidden[i]] = true
		end
	end
	local flying, staying = {}, {}
	for _, first in order do
		if taken[first] then
			continue
		end
		local kind = random:NextNumber()
		local wanted = if kind < SLABS
			then random:NextInteger(5, 9)
			elseif kind < GROUPS then random:NextInteger(2, 3)
			else 1
		local own = { first }
		taken[first] = true
		while #own < wanted do
			local free = {}
			for _, i in own do
				for _, other in tiles[i].beside do
					if not taken[other] then
						table.insert(free, other)
					end
				end
			end
			if #free == 0 then
				break
			end
			local more = free[random:NextInteger(1, #free)]
			taken[more] = true
			table.insert(own, more)
		end
		local its, sum = {}, Vector3.zero
		for _, i in own do
			table.insert(its, tiles[i])
			sum += tiles[i].way
		end
		local isSlab, middle, far = #own >= 5, sum.Unit, apart(sum.Unit, hit)
		local flies = isSlab or random:NextNumber() >= (if #own == 1 then STAY_ONE else STAY_GROUP)
		local side = Vector3.new(random:NextNumber(-1, 1), random:NextNumber(-1, 1), random:NextNumber(-1, 1))
		-- What was hit flies fastest, and what is bigger flies and turns slower.
		local heavy = if isSlab then 0.62 elseif #own > 1 then 0.8 else 1
		table.insert(if flies then flying else staying, {
			tiles = its,
			middle = middle,
			flies = flies,
			free = Honeycomb.BURSTS + far * LATER + random:NextNumber(0, UNEVEN),
			lasts = if not flies then FLARES else random:NextNumber(0.75, if isSlab then 1.5 else 1.25),
			way = (middle + side * 0.28).Unit,
			speed = (0.4 + 1.2 * random:NextNumber() ^ 1.6) * heavy * (0.8 + 1.1 * (1 - far) ^ 2),
			axis = (side + Vector3.new(0, 1e-3, 0)).Unit,
			turns = random:NextNumber(0.6, if isSlab then 1.6 else 5.5),
		})
	end
	local pieces, left = {}, most
	for _, list in { flying, staying } do
		for _, piece in list do
			if #piece.tiles <= left then
				left -= #piece.tiles
				table.insert(pieces, piece)
			end
		end
	end
	return pieces
end

-- How a piece has moved since it lay on the bubble, `age` seconds after the hit. `down` is the way things fall.
function Honeycomb.moved(piece: Piece, age: number, down: Vector3): CFrame
	local flown = math.max(age - piece.free, 0)
	if not piece.flies then
		return CFrame.new(piece.middle * flown / 3)
	end
	local out = piece.way * piece.speed * (1 - math.exp(-DRAG * flown)) / DRAG
	local turn = CFrame.fromAxisAngle(piece.axis, piece.turns * flown)
	return CFrame.new(piece.middle + out + down * FALL * flown * flown) * turn * CFrame.new(-piece.middle)
end

-- How much of a tile of a breaking bubble shows at that time, how hot it is, and how big it is. All are from 0 to 1.
function Honeycomb.shine(piece: Piece, tile: Tile, hit: Vector3, age: number): (number, number, number)
	local lit, flown = age - apart(tile.way, hit) * RUNS, age - piece.free
	if lit < 0 or flown >= piece.lasts then
		return 0, 0, 1
	elseif age < Honeycomb.BURSTS then
		local first, last = math.exp(-lit / 0.06), smooth((age - Honeycomb.BURSTS + 0.07) / 0.07)
		return STAYS + PASSES * first + SWELLS * last, 0.45 * first + 0.1 * last, 1
	elseif flown < 0 then
		return FLIES, 0.3, 1
	elseif not piece.flies then
		return FLIES * (1 - smooth(flown / piece.lasts)), 0.3, 1 - 1.6 * flown
	end
	return FLIES * (1 - smooth((flown / piece.lasts - 0.45) / 0.55)), 0.3 * math.exp(-flown / 0.07), 1
end

return Honeycomb
