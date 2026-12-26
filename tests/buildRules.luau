--!strict
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local OldParts = require("../src/shared/OldParts")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local plenty: { [string]: number } = {}
local kinds: { [string]: number } = {}
local names: { [string]: boolean } = {}
for id, part in Parts.list do
	plenty[id] = 100
	if part.grade == 1 and Parts.first[id] == id and not Parts.block[id] then
		kinds[part.kind] = (kinds[part.kind] or 0) + 1
	end
	assert(not names[part.name], `Two parts are called {part.name}`)
	names[part.name] = true
	assert(part.grade >= 1 and part.grade <= 12 and part.grade % 1 == 0, `{id} has a bad grade`)
	assert(part.power > 0 and part.health > 0 and part.weight > 0, `{id} has an empty stat`)
	assert(#part.size == 3, `{id} needs three sizes`)
	for _, side in part.size do
		assert(side > 0 and side <= 120, `{id} is too big`)
	end
	assert(part.mount, `{id} needs a mount`)
	for _, snap in part.snaps do
		assert(math.abs(snap.shift) <= 1, `{id} has a snap outside its face`)
		-- Only the big block has one on the side it sits on, where builds from before the grid put their legs.
		local isBlock = part.kind == "Structure" and #part.snaps == 6
		assert(isBlock or snap.face ~= part.mount, `{id} has a snap where it joins its parent`)
	end
end
-- The Junk-Grade parts: those of the MVP in the design doc without the plate, the shield, the arched spider leg, the
-- three newer kinds of legs, the rotor, the wing and the railgun, scattergun, splash launcher, mortar, flak, missile and
-- seeker, the repair beam, the three ability parts, the drone and the five kinds of rod. tests/chassis.luau checks the
-- body blocks.
for kind, count in { Structure = 6, Movement = 10, Weapon = 12, Utility = 7 } do
	assert(kinds[kind] == count, `Expected {count} {kind} parts, got {kinds[kind]}`)
end

local function problems(build: BuildRules.Build, owned: { [string]: number }?): string
	return table.concat(BuildRules.problems(build, owned or plenty), "\n")
end

assert(problems(StarterKit.build, StarterKit.owned) == "", "The starter mech has to be valid")
assert(BuildRules.onGrid(StarterKit.build), "The starter mech is built on the grid")

local function starterWith(change: (BuildRules.Build) -> ()): BuildRules.Build
	local copy: BuildRules.Build = {}
	for _, placed in StarterKit.build do
		table.insert(copy, table.clone(placed))
	end
	change(copy)
	return copy
end

-- The server checks the rules and then the shape, as it does when a player saves.
local function rejects(words: string, change: (BuildRules.Build) -> (), owned: { [string]: number }?)
	local build = starterWith(change)
	local found = problems(build, owned)
	if found == "" then
		found = table.concat(MechLayout.problems(build), "\n")
	end
	assert(string.find(found, words, 1, true), `Expected "{words}", got "{found}"`)
end
local function find(id: string): number
	for index, placed in StarterKit.build do
		if placed.id == id then
			return index
		end
	end
	error(`The starter mech has no {id}`)
end

assert(string.find(problems({}), "needs a movement part", 1, true), "An empty build is not a mech")
rejects("needs a weapon", function(build)
	table.remove(build, find("JunkCannon"))
end)
rejects("needs a movement part", function(build)
	for index = #build, 1, -1 do
		if build[index].id == "JunkLeg" then
			table.remove(build, index)
		end
	end
end)
-- Any block can come first, since a mech has no CPU any more.
local swapped = starterWith(function(build)
	build[1], build[2] = build[2], build[1]
end)
assert(
	problems(swapped, StarterKit.owned) == "" and #MechLayout.problems(swapped) == 0,
	"The first block has to be special"
)
-- The parts that left the game are gone for good: a build that names one isn't valid.
for _, gone in { "JunkCpu", "GodCpu", "JunkBeam", "JunkHinge", "JunkArm", "JunkTail" } do
	rejects("doesn't exist", function(build)
		build[4].id = gone
	end)
end
rejects("doesn't exist", function(build)
	build[4].id = "Nope"
end)
rejects("Too many parts", function(build)
	for _ = 1, BuildRules.MAX_PARTS do
		table.insert(build, { id = "JunkRamPlate", cell = { x = 0, y = 2, z = 0 }, face = 1 })
	end
end)
-- On the grid every part needs its own cells and something to hold it, like Robocraft's cubes.
rejects("isn't held by anything", function(build)
	-- Two parts in one cell, on top of the top frame.
	build[find("JunkCannon")].cell = { x = 0, y = 3, z = 0 }
	build[find("JunkCannon")].face = 1
	table.insert(build, { id = "JunkRamPlate", cell = { x = 0, y = 3, z = 0 }, face = 1 })
end)
rejects("isn't held by anything", function(build)
	-- Floating away from the mech.
	build[find("JunkCannon")].cell = { x = 4, y = 4, z = 4 }
end)
rejects("isn't held by anything", function(build)
	-- On a plate, which holds nothing.
	build[find("JunkCannon")].cell = { x = 0, y = 0, z = -3 }
	build[find("JunkCannon")].face = 5
end)
rejects("isn't attached", function(build)
	build[find("JunkCannon")].face = nil
end)
-- Bad cells and sides a cheating client could send are not a build at all.
for _, bad in
	{
		{ cell = { x = 0.5, y = 0, z = 0 } },
		{ cell = { x = 99, y = 0, z = 0 } },
		{ cell = 5 },
		{ face = 7 },
		{ face = 0 },
		{ face = 1.5 },
	}
do
	local raw = starterWith(function() end) :: { any }
	for key, value in bad do
		raw[3][key] = value
	end
	assert(BuildRules.read(raw) == nil, "A bad cell or side was read as a build")
end
-- Players own every copy they use, except the free Scrap Cube and Scrap Frame.
rejects("uses 2, you own 1", function(_) end, { JunkLeg = 1, JunkCannon = 1 })
assert(problems(StarterKit.build, { JunkLeg = 2, JunkCannon = 1 }) == "")

-- Older builds hang from snaps. They still read, and move onto the grid when they load.
local older: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "SalvageFrame", parent = 1, snap = 1 },
	{ id = "JunkLeg", parent = 1, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
	{ id = "JunkRamPlate", parent = 2, snap = 5 },
}
local moved = assert(MechLayout.read(older))
assert(
	BuildRules.onGrid(moved) and moved[1].id == "JunkFrame" and #moved == 5,
	"An older build lost parts moving onto the grid"
)
assert(problems(moved) == "" and #MechLayout.problems(moved) == 0, "An older build broke moving onto the grid")
-- The frame was in one of the looks that left the game.
local plain = table.clone(OldParts.swapCpu(older))
plain[2] = table.clone(plain[2])
plain[2].id = "JunkFrame"
local before, after = MechLayout.place(plain), MechLayout.place(moved)
for index, placed in moved do
	assert(plain[index].id == placed.id, `{placed.id} is in another place of the list`)
	local a, b = before[index].position, after[index].position
	-- Snapping onto the grid moves a part by at most 10 studs each way: half of a frame, the cube that older builds
	-- were made of.
	local most = math.max(math.abs(a.x - b.x), math.abs(a.y - b.y), math.abs(a.z - b.z))
	assert(most <= 10 + 1e-6, `{placed.id} moved {most} studs onto the grid`)
end

-- Legs under a beam, the way mechs stood before the grid, keep both legs and stay valid.
local beamed: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkBeam", parent = 1, snap = 2 },
	{ id = "JunkLeg", parent = 2, snap = 1 },
	{ id = "JunkLeg", parent = 2, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
}
local beamedGrid = assert(MechLayout.read(beamed))
local beamedLegs = 0
for _, placed in beamedGrid do
	beamedLegs += if placed.id == "JunkLeg" then 1 else 0
end
-- The frame in the CPU's place, four cubes for the beam, both legs and the cannon.
assert(BuildRules.onGrid(beamedGrid) and beamedLegs == 2 and #beamedGrid == 8, "Legs under a beam fell off")
assert(problems(beamedGrid) == "" and #MechLayout.problems(beamedGrid) == 0, "Legs under a beam broke on the grid")

-- Random older builds: whatever hung together from snaps moves onto the grid, in one piece and without a part that
-- left the game.
local legacyIds: { string } = {}
for id in Parts.list do
	table.insert(legacyIds, id)
end
for id in OldParts.list do
	table.insert(legacyIds, id)
end
table.sort(legacyIds)
local whole = 0
for _ = 1, 300 do
	local random: BuildRules.Build = { { id = "JunkCpu" } }
	for _ = 1, math.random(1, 12) do
		local parent = math.random(#random)
		local on = random[parent].id
		local snaps = if on == "JunkCpu" then 6 else #(Parts.list[on] or OldParts.list[on]).snaps
		if snaps > 0 then
			table.insert(random, {
				id = legacyIds[math.random(#legacyIds)],
				parent = parent,
				snap = math.random(snaps),
				turn = if math.random() < 0.3 then math.random(1, 3) else nil,
			})
		end
	end
	local read = assert(MechLayout.read(random), "An older build doesn't load")
	assert(BuildRules.onGrid(read), "An older build isn't on the grid")
	whole += if #read >= #random then 1 else 0
	for index, placed in read do
		assert(Parts.list[placed.id], `{placed.id} is still in a build`)
		assert(index == 1 or placed.parent, `{placed.id} hangs in the air`)
	end
end
assert(whole > 100, `Only {whole} of 300 older builds kept all of their parts`)

-- A part can be spun by 1 to 3 quarter turns. No turn at all is stored as nothing.
local function withTurn(turn: unknown): BuildRules.Build?
	return BuildRules.read({ { id = "JunkFrame" }, { id = "JunkFrame", parent = 1, snap = 1, turn = turn } })
end
for _, turn in { 1, 2, 3 } do
	local read = withTurn(turn)
	assert(read and read[2].turn == turn, "A quarter turn has to survive reading")
end
local unturned = withTurn(0)
assert(unturned and unturned[2].turn == nil, "No turn is stored as nothing")
for _, turn in { 4, -1, 1.5, 0 / 0, math.huge, "1", true, {} } do
	assert(withTurn(turn) == nil, "A turn that isn't 0 to 3 is not a build")
end
print("ok: the Junk parts, the starter mech, every validity rule on the grid, bad cells, older builds and turns")
