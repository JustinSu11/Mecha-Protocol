--!strict
local BuildRules = require("../src/shared/BuildRules")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local plenty: { [string]: number } = {}
local kinds: { [string]: number } = {}
local names: { [string]: boolean } = {}
for id, part in Parts.list do
	plenty[id] = 100
	if part.grade == 1 then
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
	assert((part.mount == nil) == (part.kind == "Cpu"), `{id}: every part but the CPU needs a mount`)
	for _, snap in part.snaps do
		assert(math.abs(snap.shift) <= 1, `{id} has a snap outside its face`)
		assert(snap.face ~= part.mount, `{id} has a snap where it joins its parent`)
	end
end
-- The Junk-Grade parts: the 20 MVP ones in the design doc, the shield, the three newer kinds of legs, and the
-- railgun, scattergun, splash launcher, mortar, flak, missile and seeker, the repair beam, the two ability
-- parts, and the drone.
for kind, count in { Cpu = 1, Structure = 4, Movement = 8, Joint = 2, Arm = 2, Weapon = 12, Utility = 6 } do
	assert(kinds[kind] == count, `Expected {count} {kind} parts, got {kinds[kind]}`)
end

local function problems(build: BuildRules.Build, owned: { [string]: number }?): string
	return table.concat(BuildRules.problems(build, owned or plenty), "\n")
end

assert(problems(StarterKit.build, StarterKit.owned) == "", "The starter mech has to be valid")
assert(BuildRules.power(StarterKit.build) == 520)

local function starterWith(change: (BuildRules.Build) -> ()): BuildRules.Build
	local copy: BuildRules.Build = {}
	for _, placed in StarterKit.build do
		table.insert(copy, table.clone(placed))
	end
	change(copy)
	return copy
end

local function rejects(words: string, change: (BuildRules.Build) -> (), owned: { [string]: number }?)
	local found = problems(starterWith(change), owned)
	assert(string.find(found, words, 1, true), `Expected "{words}", got "{found}"`)
end

assert(string.find(problems({}), "exactly one CPU", 1, true), "An empty build is not a mech")
rejects("needs a weapon", function(build)
	table.remove(build, 8)
end)
rejects("needs a movement part", function(build)
	table.remove(build, 4)
	table.remove(build, 3)
	for index = 3, #build do
		build[index].parent = 1
	end
end)
rejects("exactly one CPU", function(build)
	table.insert(build, { id = "JunkCpu", parent = 5, snap = 1 })
end)
rejects("start from a CPU", function(build)
	build[1], build[2] = build[2], build[1]
end)
rejects("same spot", function(build)
	build[4].snap = 1
end)
rejects("doesn't exist", function(build)
	build[4].id = "Nope"
end)
rejects("Too many parts", function(build)
	for _ = 1, 40 do
		table.insert(build, { id = "JunkPlate", parent = 5, snap = 1 })
	end
end)
-- Bad links a cheating client could send: itself, a later part, nothing, a fraction, or a snap that isn't there.
for _, parent in { 4, 5, 0, -1, 1.5, 0 / 0, math.huge } do
	rejects("isn't attached", function(build)
		build[4].parent = parent
	end)
end
for _, snap in { 0, 5, 1.5, 0 / 0 } do
	rejects("isn't attached", function(build)
		build[4].snap = snap
	end)
end
rejects("uses 2, you own 1", function(_) end, {
	JunkCpu = 1,
	JunkBeam = 1,
	JunkLeg = 1,
	JunkFrame = 1,
	JunkPlate = 2,
	JunkCannon = 1,
})
-- A part can be spun by 1 to 3 quarter turns. No turn at all is stored as nothing.
local function withTurn(turn: unknown): BuildRules.Build?
	return BuildRules.read({ { id = "JunkCpu" }, { id = "JunkFrame", parent = 1, snap = 1, turn = turn } })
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
print("ok: the Junk parts, the starter mech, every validity rule, bad links and turns")
