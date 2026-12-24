--!strict
local Damage = require("../src/shared/Damage")
local LoadTestBuild = require("../src/shared/LoadTestBuild")
local Parts = require("../src/shared/Parts")
local Repair = require("../src/shared/Repair")
local StarterKit = require("../src/shared/StarterKit")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-3
end

-- By the design doc, a Junk-Grade cannon has 305 health.
assert(Parts.list.JunkCannon.health == 305)
local state = Damage.new(StarterKit.build)
local spent, joined = Repair.step(state, 10, 1000)
assert(spent == 0 and #joined == 0, "A whole mech has nothing to repair")
assert(Repair.condition(state) == 1)

-- A scratch is quick, and what is restored stays when the repair stops.
Damage.hit(state, 9, 100)
spent = Repair.step(state, 1, 1000)
assert(near(state.health[9], 245) and near(spent, 16))
spent = Repair.step(state, 100, 1000)
assert(near(state.health[9], 305) and near(spent, 24), "It only costs what it restores")

-- It stops when the Scrap runs out.
Damage.hit(state, 9, 100)
spent = Repair.step(state, 100, 8)
assert(near(spent, 8) and near(state.health[9], 225))

-- A part that broke off costs double, and comes back only once it is whole.
Damage.hit(state, 9, 1000)
assert(not state.attached[9])
local whole = 0
for _, placed in StarterKit.build do
	whole += Parts.list[placed.id].health
end
assert(near(Repair.condition(state), 1 - Parts.list.JunkCannon.health / whole), "A broken part counts as no health")
spent, joined = Repair.step(state, 4, 1000)
assert(#joined == 0 and not state.attached[9] and near(spent, 128))
spent, joined = Repair.step(state, 3, 1000)
assert(#joined == 0 and near(spent, 96), "280 of its 305 health is back")
spent, joined = Repair.step(state, 1, 1000)
assert(#joined == 1 and joined[1] == 9 and state.attached[9] and near(spent, 20))

-- A leg that fell with its frame comes back after it, and the frame first.
Damage.hit(state, 2, 10000)
assert(state.health[7] == 0 and not state.attached[7], "Parts that fell off have to be built again")
spent, joined = Repair.step(state, 1000, 1000)
assert(table.concat(joined, " ") == "2 7" and Damage.powerLeft(state) == 1)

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
assert(Repair.step(state, 100, 1000) == 0, "Repaired a mech that exploded")

-- Random fights with repairs: the mech stays in one piece, and enough Scrap always makes it whole again.
local heavy = LoadTestBuild()
for _ = 1, 300 do
	state = Damage.new(heavy)
	for _ = 1, 60 do
		if Damage.hit(state, math.random(#heavy), math.random(0, 400)).exploded then
			break
		end
		local purse = math.random() * 160
		spent = Repair.step(state, math.random() * 5, purse)
		assert(spent >= 0 and spent <= purse, "Spent more Scrap than the player had")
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
		Repair.step(state, 1e6, 1e7)
		assert(Damage.powerLeft(state) == 1 and Repair.next(state) == nil, "A full repair left something broken")
	end
end
-- A squadmate's repair beam gives health back for free, in the same order: damaged parts first, then lost ones.
local beamed = Damage.new(StarterKit.build)
Damage.hit(beamed, 9, 100)
assert(#Repair.mend(beamed, 60) == 0 and near(beamed.health[9], 265))
Repair.mend(beamed, 1000)
assert(near(beamed.health[9], 305), "A beam doesn't give more than full health")
Damage.hit(beamed, 9, 1e6)
assert(not beamed.attached[9])
local back = Repair.mend(beamed, 1e6)
assert(beamed.attached[9] and table.find(back, 9), "A beam brings a lost part back")
-- The healer sees whether the beam works, and how far a lost part is, but only once that part's turn has come.
local watched = Damage.new(StarterKit.build)
local _, gave = Repair.mend(watched, 8)
assert(not gave and Repair.rebuilding(watched) == nil, "Healed a whole mech")
Damage.hit(watched, 9, 1e6)
assert(Repair.rebuilding(watched) == 0)
_, gave = Repair.mend(watched, 50)
assert(gave and near(Repair.rebuilding(watched) or 0, 50 / 305), "A lost part doesn't show its progress")
Damage.hit(watched, 2, 1)
assert(Repair.rebuilding(watched) == nil, "Damaged parts come first")
Repair.mend(watched, 1e6)
assert(Repair.rebuilding(watched) == nil and watched.attached[9])
-- A repair beam is no weapon: a mech needs something else to deal damage, and it adds no firepower.
local beam = Parts.list.JunkRepairBeam
assert(beam.kind == "Utility" and beam.gun and beam.gun.mend)
for id, part in Parts.list do
	assert(not (part.gun and part.gun.mend) or part.kind ~= "Weapon", `{id} counts as a weapon`)
end
print("ok: partial repairs, costs, broken parts, exploded mechs and 300 random fights")

-- A pilot learns why a repair stopped by itself, and that they have to stand still while it runs.
local running, isGood = Repair.says(true, nil, 0)
assert(running == "Repairing, stay still" and isGood)
assert(Repair.says(false, Repair.whyStopped(true, false, 0.5), 0) == "Stand still to repair")
assert(Repair.says(false, Repair.whyStopped(false, true, 0.5), 0) == "Hit! Repair stopped")
assert(Repair.says(false, Repair.whyStopped(true, true, 0.5), 0) == "Hit! Repair stopped", "A shove is a hit")
assert(Repair.says(false, Repair.whyStopped(false, false, 0.5), 0) == "Out of Scrap")
assert(Repair.says(false, Repair.whyStopped(false, false, 1), 0) == "Fully repaired")
assert(Repair.says(false, "Moving", 10) == nil, "The line goes away again")
assert(Repair.says(false, nil, 0) == nil, "Stopping it yourself says nothing")
-- In a match only looted Scrap pays. Outside of one repairs are free.
assert(Repair.isOutOfScrap(true, 0) and not Repair.isOutOfScrap(true, 40))
assert(not Repair.isOutOfScrap(false, 0))
