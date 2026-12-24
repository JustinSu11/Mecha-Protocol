--!strict
local Damage = require("../src/shared/Damage")
local LoadTestBuild = require("../src/shared/LoadTestBuild")
local Parts = require("../src/shared/Parts")
local Repair = require("../src/shared/Repair")
local StarterKit = require("../src/shared/StarterKit")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-3
end

local state = Damage.new(StarterKit.build)
local joined, restored = Repair.mend(state, 400)
assert(restored == 0 and #joined == 0, "A whole mech has nothing to repair")
assert(Repair.condition(state) == 1)

-- It never gives more than what is missing.
Damage.hit(state, 9, 100)
joined, restored = Repair.mend(state, 40)
assert(near(state.health[9], 140) and near(restored, 40))
joined, restored = Repair.mend(state, 4000)
assert(near(state.health[9], 200) and near(restored, 60), "It gave more than was missing")

-- A part that broke off comes back only once it is whole.
Damage.hit(state, 9, 1000)
assert(not state.attached[9])
local whole = 0
for _, placed in StarterKit.build do
	whole += Parts.list[placed.id].health
end
assert(near(Repair.condition(state), 1 - Parts.list.JunkCannon.health / whole), "A broken part counts as no health")
joined, restored = Repair.mend(state, 160)
assert(#joined == 0 and not state.attached[9] and near(restored, 160))
joined, restored = Repair.mend(state, 40)
assert(#joined == 1 and joined[1] == 9 and state.attached[9] and near(restored, 40))

-- A leg that fell with its frame comes back after it, and the frame first.
Damage.hit(state, 2, 10000)
assert(state.health[7] == 0 and not state.attached[7], "Parts that fell off have to be built again")
joined, restored = Repair.mend(state, math.huge)
assert(table.concat(joined, " ") == "2 7" and Damage.powerLeft(state) == 1)

-- As much health as a mech had when it was whole repairs one of the same build completely, however hurt it is.
Damage.hit(state, 2, 10000)
Damage.hit(state, 9, 150)
Repair.mend(state, Damage.wholeHealth(Damage.new(StarterKit.build)))
assert(Repair.condition(state) == 1, "An equal mech's health didn't repair everything")

-- An exploded mech can't be repaired.
state = Damage.new({
	{ id = "JunkFrame" },
	{ id = "JunkCannon", parent = 1, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
	{ id = "JunkCannon", parent = 1, snap = 1 },
})
Damage.hit(state, 2, 1000)
Damage.hit(state, 3, 1000)
assert(Damage.hit(state, 4, 1000).exploded)
joined, restored = Repair.mend(state, 4000)
assert(#joined == 0 and restored == 0, "Repaired a mech that exploded")

-- Random fights with repairs: the mech stays in one piece, and enough health always makes it whole again.
local heavy = LoadTestBuild()
for _ = 1, 300 do
	state = Damage.new(heavy)
	for _ = 1, 60 do
		if Damage.hit(state, math.random(#heavy), math.random(0, 400)).exploded then
			break
		end
		local given = math.random() * 200
		joined, restored = Repair.mend(state, given)
		assert(restored >= 0 and restored <= given + 1e-3, "It gave more health than there was")
		-- Every attached part reaches every other one through attached parts: one piece.
		local first = 1
		while not state.attached[first] do
			first += 1
		end
		local seen, queue = { [first] = true }, { first }
		local head = 1
		while queue[head] do
			for _, other in state.links[queue[head]] do
				if state.attached[other] and not seen[other] then
					seen[other] = true
					table.insert(queue, other)
				end
			end
			head += 1
		end
		for index, placed in heavy do
			assert(state.health[index] <= Parts.list[placed.id].health, "Repaired past full health")
			assert((seen[index] == true) == state.attached[index], "A repair left the mech in two pieces")
		end
	end
	if Damage.powerLeft(state) > 0.25 then
		Repair.mend(state, math.huge)
		assert(Damage.powerLeft(state) == 1 and Repair.next(state) == nil, "A full repair left something broken")
	end
end
-- A squadmate's repair beam gives health back in the same order: damaged parts first, then lost ones.
local beamed = Damage.new(StarterKit.build)
Damage.hit(beamed, 9, 100)
assert(#Repair.mend(beamed, 60) == 0 and near(beamed.health[9], 160))
Repair.mend(beamed, 1000)
assert(near(beamed.health[9], 200), "A beam doesn't give more than full health")
Damage.hit(beamed, 9, 1e6)
assert(not beamed.attached[9])
local back = Repair.mend(beamed, 1e6)
assert(beamed.attached[9] and table.find(back, 9), "A beam brings a lost part back")
-- The healer sees whether the beam works, and how far a lost part is, but only once that part's turn has come.
local watched = Damage.new(StarterKit.build)
local _, gave = Repair.mend(watched, 8)
assert(gave == 0 and Repair.rebuilding(watched) == nil, "Healed a whole mech")
Damage.hit(watched, 9, 1e6)
assert(Repair.rebuilding(watched) == 0)
_, gave = Repair.mend(watched, 50)
assert(gave == 50 and near(Repair.rebuilding(watched) or 0, 0.25), "A lost part doesn't show its progress")
Damage.hit(watched, 2, 1)
assert(Repair.rebuilding(watched) == nil, "Damaged parts come first")
Repair.mend(watched, 1e6)
assert(Repair.rebuilding(watched) == nil and watched.attached[9])
-- A repair beam is no weapon: a mech needs something else to deal damage, and it adds no firepower.
local beam = Parts.list.JunkRepairBeam
assert(beam.kind == "Utility" and beam.gun and beam.gun.mend and beam.gun.damage / beam.gun.cooldown == 40)
for id, part in Parts.list do
	assert(not (part.gun and part.gun.mend) or part.kind ~= "Weapon", `{id} counts as a weapon`)
end
print("ok: partial repairs, broken parts, exploded mechs and 300 random fights")
