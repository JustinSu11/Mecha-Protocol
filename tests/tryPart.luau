-- Justin approved on 2026-12-24: "TRY IT on a part's page puts it on your own mech for a minute in the yard." The part
-- takes the place of one of the same type, size and mount, and every copy of it, so a pair of legs stays a pair. Only
-- parts that the store or a Robux page sells can be tried.
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")
local TryPart = require("../src/shared/TryPart")
local WildMechs = require("./lib/wildMechs")

assert(TryPart.SECONDS == 60, "A trial lasts a minute")

-- What the shop sells: parts for Scrap. It never sells the free blocks, or anything of grade 7 or higher.
assert(TryPart.isSold("SalvageCannon") and TryPart.isSold("SalvageLeg"), "The store sells these")
assert(not TryPart.isSold("JunkCube"), "A free block is not for sale")
assert(not TryPart.isSold("ForbiddenCannon"), "Nothing sells a part of the highest grade")
assert(not TryPart.isSold("NoSuchPart") and not TryPart.isSold(""), "Not a part")

local function count(build: BuildRules.Build, id: string): number
	local total = 0
	for _, placed in build do
		total += if placed.id == id then 1 else 0
	end
	return total
end

local function copy(build: BuildRules.Build): BuildRules.Build
	local made: BuildRules.Build = {}
	for index, placed in build do
		made[index] = table.clone(placed)
	end
	return made
end

local starter = copy(StarterKit.build)
local legs = assert(TryPart.swap(starter, "SalvageLeg"), "The starter mech has legs")
assert(count(legs, "SalvageLeg") == 2 and count(legs, "JunkLeg") == 0, "A pair of legs stays a pair")
assert(count(starter, "JunkLeg") == 2 and count(starter, "SalvageLeg") == 0, "Their own build is not touched")
assert(#legs == #starter and count(legs, "JunkCannon") == 1, "Nothing else changes")
assert(#MechLayout.problems(legs) == 0, "The mech with the tried legs still stands")
local gun = assert(TryPart.swap(starter, "SalvageCannon"), "The starter mech has a cannon")
assert(count(gun, "SalvageCannon") == 1)

-- Nothing to take the place of.
assert(TryPart.swap(starter, "SalvageRailgun") == nil, "A mech without a railgun has no place for one")
assert(TryPart.swap(starter, "SalvageWheel") == nil, "Legs are not swapped for wheels")
assert(TryPart.swap(starter, "NoSuchPart") == nil)
assert(TryPart.swap(legs, "SalvageLeg") == nil, "It has only that part already")

-- A wheeled mech: the starter's body on wheels.
local wheeled = copy(StarterKit.build)
for _, placed in wheeled do
	if placed.id == "JunkLeg" then
		placed.id = "JunkWheel"
	end
end
local tires = assert(TryPart.swap(wheeled, "SalvageWheel"), "A wheeled mech can try a wheel")
assert(count(tires, "SalvageWheel") == 2 and count(tires, "JunkWheel") == 0, "Every copy of the wheel is swapped")
assert(TryPart.swap(wheeled, "SalvageLeg") == nil, "Wheels are not swapped for legs")

-- With two different cannons, one kind of them is swapped: the one there is most of.
local mixed = copy(StarterKit.build)
table.insert(mixed, { id = "MilitaryCannon" })
table.insert(mixed, { id = "MilitaryCannon" })
local most = assert(TryPart.swap(mixed, "SalvageCannon"))
assert(count(most, "SalvageCannon") == 2 and count(most, "MilitaryCannon") == 0 and count(most, "JunkCannon") == 1)

-- Wild mechs, every part they could try.
local sold: { string } = {}
for id in Parts.list do
	if TryPart.isSold(id) then
		table.insert(sold, id)
	end
end
table.sort(sold)
assert(#sold > 0)
local swapped = 0
for seed = 1, 60 do
	local random = WildMechs.random(seed)
	local size: WildMechs.Size = if seed % 3 == 0 then "big" elseif seed % 3 == 1 then "small" else "tiny"
	local build = WildMechs.wildMech(random, size)
	local before = #MechLayout.problems(build)
	for _ = 1, 40 do
		local id = sold[random(#sold)]
		local tried = TryPart.swap(build, id)
		if not tried then
			continue
		end
		swapped += 1
		local out: string? = nil
		for index, placed in tried do
			local was = build[index]
			assert(placed.cell == was.cell and placed.face == was.face and placed.turn == was.turn, "A part moved")
			if placed.id ~= was.id then
				assert(placed.id == id, "Something else came along")
				out = out or was.id
				assert(was.id == out, "Two kinds of part were swapped")
				assert(Parts.jobs[was.id] == Parts.jobs[id], "Another type of part was swapped")
				assert(Parts.list[was.id].mount == Parts.list[id].mount)
				for axis = 1, 3 do
					assert(Parts.list[was.id].size[axis] == Parts.list[id].size[axis], "Another size was swapped")
				end
			end
		end
		assert(out and count(tried, out) == 0, "A copy was left behind")
		assert(#MechLayout.problems(tried) == before, `{id} changed what holds the mech of seed {seed}`)
	end
end
assert(swapped > 100, `Only {swapped} trials on wild mechs`)

print("ok: a tried part takes the place of every copy of one like it, and only for sale parts can be tried")
