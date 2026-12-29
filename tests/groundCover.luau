--!strict
-- Justin on 2026-12-25: "Have an agent critique the details of the map". Two critics looked at pictures from Roblox and gave the
-- ground 4 of 10: large flat sheets of one tan with hardly any plants or stones on them. They asked for at least one group of
-- pebbles or dry shrubs for every 150 to 200 studs of open ground, in groups and not evenly sown, and nothing on lifts or cliffs.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3
-- Stand-ins for what only Roblox has: repeatable numbers, and a soft noise.
local function random(seed: number)
	local state = seed % 2147483647
	local function step(): number
		state = (state * 48271 + 11) % 2147483647
		return state / 2147483647
	end
	for _ = 1, 4 do
		step()
	end
	return {
		NextNumber = function(_, least: number?, most: number?): number
			local low, high = least or 0, most or 1
			return low + (high - low) * step()
		end,
	}
end
local Cover = luau.load(fs.readFile("src/shared/GroundCover.luau"), {
	debugName = "GroundCover",
	environment = setmetatable({ Vector3 = Vector3, Random = { new = random } }, { __index = getfenv() }),
})()

assert(Cover.CELL <= 200, "There is room for a group at least every 200 studs")
local corner = Cover.cell(Vector3.new(-1, 40, Cover.CELL + 1))
assert(corner.X == -1 and corner.Z == 1 and corner.Y == 0, "Squares go on on both sides of the middle, on one level")

local there, plants, stones, count = 0, 0, 0, 0
for x = -40, 39 do
	for z = -40, 39 do
		count += 1
		local cell: any = Vector3.new(x, 0, z)
		local patch = Cover.patch(cell)
		local again = Cover.patch(cell)
		assert((patch == nil) == (again == nil), "A square has the same answer each time")
		if patch and again then
			there += 1
			assert(patch.at == again.at and patch.turn == again.turn, "A patch comes back to the same spot")
			assert(patch.at.X > 0 and patch.at.X < Cover.CELL, "A patch lies in its own square")
			assert(patch.at.Z > 0 and patch.at.Z < Cover.CELL, "A patch lies in its own square")
			local grows, size = Cover.fits(patch, "loose")
			assert(grows ~= nil and size > 0, "Loose ground takes every patch")
			plants += if grows then 1 else 0
			stones += if grows then 0 else 1
			assert(Cover.fits(patch, "steep") == nil, "Nothing stays on a cliff")
			assert(Cover.fits(patch, "road") ~= true, "Nothing grows on a road")
		end
	end
end
local share = there / count
assert(share > 0.5 and share < 0.95, `Most squares have a patch, but not all: {share}`)
assert(plants > there * 0.3 and stones > there * 0.3, "There are plants and stones")

-- An outside critic on 2026-12-26 on pictures of Old Fairground from Roblox: "Lavender patches look like spilled paint", with no
-- plants in them, and "Cover 60 % or more of each lavender area with 3D tufts". A patch is about 65 by 45 studs before it's grown.
local covered, squares = 0, 0
for x = 0, 19 do
	for z = 0, 19 do
		squares += 1
		for level = 0, Cover.MEADOW do
			local patch = Cover.patch(Vector3.new(x, level, z) :: any)
			if patch then
				local grows, size = Cover.fits(patch, "meadow")
				if level > 0 then
					assert(grows == true, "Only plants fill a meadow")
					assert(Cover.fits(patch, "loose") == nil, "The carpet ends where the meadow ends")
					assert(Cover.fits(patch, "road") == nil, "No meadow grows on a road")
				end
				covered += if grows then 65 * 45 * size * size else 0
			end
		end
	end
end
local carpet = covered / (squares * Cover.CELL * Cover.CELL)
assert(carpet > 0.6, `Plants cover more than 60 % of a meadow: {carpet}`)

-- Outside critics on 2026-12-26 on The Crevasse and The Caldera: "flat stains with sparse identical tufts" and "large, bare
-- red ground". With small stones on most of it, the next one saw "the same chip confetti everywhere". So they lie in drifts on a
-- third to two thirds of the open ground, on fewer spots of a road, and nowhere on cliffs or between a meadow's flowers.
local open, driven, patches = 0, 0, 0
for x = 0, 39 do
	for z = 0, 39 do
		for level = 1, Cover.MEADOW do
			local patch = assert(Cover.patch(Vector3.new(x, level, z) :: any), "A carpet is always asked about")
			patches += 1
			local size = Cover.litter(patch, "loose")
			assert(size == nil or size > 0.5 and size < 2, `Stones are not as large as rocks: {size}`)
			open += if size then 1 else 0
			driven += if Cover.litter(patch, "road") then 1 else 0
			assert(Cover.litter(patch, "steep") == nil, "Nothing stays on a cliff")
			assert(Cover.litter(patch, "meadow") == nil, "No stones between the flowers")
		end
		local first = Cover.patch(Vector3.new(x, 0, z) :: any)
		assert(not first or Cover.litter(first, "loose") == nil, "Plants and single stones stay what they are")
	end
end
assert(open / patches > 0.33 and open / patches < 0.67, `A third to two thirds have litter: {open / patches}`)
assert(driven / patches > 0.05 and driven < open * 0.6, `A road has less of it: {driven / patches}`)

-- Two outside critics on 2026-12-26: from the lifts the tufts were "thin, evenly strewn" specks. The brief for the fix: 70% of
-- the plants in patches 60 to 150 studs wide, with bare ground between them, and bushes 1.5 to 2 times as large.
local inPatches, alone, lushSquares, all = 0, 0, 0, 0
for x = -40, 39 do
	for z = -40, 39 do
		all += 1
		local first = Cover.patch(Vector3.new(x, 0, z) :: any)
		local groups = 0
		for more = 1, Cover.CLUMP do
			local patch = Cover.patch(Vector3.new(x, -more, z) :: any)
			assert(patch and patch.isExtra, "A further group is always asked about")
			local grows, size = Cover.fits(patch, "loose")
			assert(grows ~= false, "Only plants make a patch")
			assert(Cover.fits(patch, "road") == nil, "No patch grows on a road")
			if grows then
				groups += 1
				assert(size >= 2 and size <= 3.5, `A plant is 1.5 times as large as it was, not {size}`)
			end
		end
		local grows = first ~= nil and Cover.fits(first, "loose") == true
		if groups > 0 then
			lushSquares += 1
			inPatches += groups + (if grows then 1 else 0)
		elseif grows then
			alone += 1
		end
	end
end
local patched = inPatches / (inPatches + alone)
assert(patched > 0.6 and patched < 0.85, `About 70% of the plants stand in patches, not {patched}`)
assert(lushSquares / all < 0.35, `Most of the ground between the patches is bare: {lushSquares / all} is not`)

-- Pictures from Roblox on 2026-12-26: plants grew through the metal rim of lifts. A lift's steel frame is 400 studs wide, and
-- nothing may reach over it, however wide the patch is.
for _, reach in { 10, 80, 230 } do
	for x = -600, 600, 10 do
		for z = -600, 600, 10 do
			if not Cover.isOnLift(x, z, reach) then
				local away = math.sqrt(math.max(math.abs(x) - 200, 0) ^ 2 + math.max(math.abs(z) - 200, 0) ^ 2)
				assert(away >= reach, `A patch at {x}, {z} that goes out {reach} studs reaches over the frame`)
			end
		end
	end
	assert(not Cover.isOnLift(200 + reach + 60, 0, reach), "Farther out the ground has its plants")
end

-- Pictures from Roblox on 2026-12-26: small stones stood in dead straight rows on open grass. A carpet of litter is stiff, so in a
-- hollow or over a ridge all of it but one line is under the ground. Its stones are 2 to 16 studs high.
local up = Vector3.new(-0.3, 1, 0).Unit
local side = Vector3.new(1, 0.3, 0).Unit
local function carpet(sag: number): boolean
	local spots = {}
	for _, x in { -40, 0, 40 } do
		for _, z in { -30, 0, 30 } do
			table.insert(spots, side * x + Vector3.new(0, 0, z) + up * sag * (x / 40) ^ 2)
		end
	end
	return Cover.liesFlat(Vector3.zero, up, spots)
end
assert(carpet(0), "Litter lies on an even slope")
assert(not carpet(6) and not carpet(-6), "No litter where the ground bends 6 studs away from it")

-- The critic of The Watch Hill on 2026-12-26: "Grey stones lie in strings, one leading straight into a tree trunk". A strip of rubble is
-- 120 studs long and belongs to the foot of a cliff, so it never lies alone. Groups of stones do.
for _, name in { "RubbleStrip1", "RubbleStrip2" } do
	assert(not Cover.isLoose(name), `{name} would be a straight row of stones on open ground`)
end
for _, name in { "Rubble1", "Rubble3", "Brush1", "Grass2", "Meadow1", "LitterShells1" } do
	assert(Cover.isLoose(name), `{name} can lie anywhere`)
end

-- Three critics on 2026-12-27 took one stone in every square for confetti, and asked for heaps with bare ground between them.
do
	local stony, alike, squares = 0, 0, 0
	for x = -40, 39 do
		for z = -40, 39 do
			squares += 1
			local here = Cover.isStony(Vector3.new(x, 0, z) :: any)
			stony += if here then 1 else 0
			alike += if here == Cover.isStony(Vector3.new(x + 1, 0, z) :: any) then 1 else 0
		end
	end
	assert(stony > squares * 0.2 and stony < squares * 0.5, `Most of the ground has no loose stones: {stony / squares}`)
	assert(alike > squares * 0.7, `Stones lie in drifts, not in every other square: {alike / squares}`)
end

-- Justin on 2026-12-28: "Im having a lot of frame drops periodically and at no specific part". Patches came up in bursts. Now a
-- frame puts up only a few, but still enough that the ground ahead of the fastest part, wings with 288 studs a second
-- (docs/DESIGN.md), is ready at 60 frames a second. PCs show patches up to 1,200 studs away, so a mech that crosses into the next
-- square needs a row of 15 squares.
do
	local rows, needed = 0, 0
	for x = -40, 39 do
		for z = -40, 24 do
			rows += 1
			for across = 0, 14 do
				for level = -Cover.CLUMP - 2, Cover.MEADOW do
					local cell: any = Vector3.new(x, level, z + across)
					local patch = Cover.patch(cell)
					local grows = if patch then Cover.fits(patch, "earth") else nil
					if patch and (grows or Cover.isStony(cell) and (grows ~= nil or Cover.litter(patch, "earth"))) then
						needed += 1
					end
				end
			end
		end
	end
	local perSecond = needed / rows * 288 / Cover.CELL
	assert(Cover.AT_ONCE * 60 >= perSecond, `The ground ahead of a fast mech needs {perSecond} patches a second`)
end
