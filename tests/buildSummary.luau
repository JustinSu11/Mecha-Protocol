--!strict
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local BuildSummary = require("../src/shared/BuildSummary")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local function check(summary: BuildSummary.Summary, name: string): BuildSummary.Check
	for _, item in summary.checks do
		if item.name == name then
			return item
		end
	end
	error(`No check named {name}`)
end

-- The starter mech on the grid: a frame with another on every side but the bottom, a leg under each side
-- frame, and the cannon beside the top frame. 9 parts, ready to fight.
local starter = BuildSummary.of(StarterKit.build, StarterKit.owned)
assert(starter.ready and #starter.problems == 0)
assert(starter.power == 40 * 6 + 80 * 2 + 100 and starter.bracket == "Rookie" and starter.parts == 9)
assert(starter.health == 256 * 6 + 590 * 2 + 305)
assert(starter.weight == 16 * 6 + 25 * 2 + 25 and starter.carry == 240 and starter.speed == 205)
assert(math.abs(starter.firepower - 224 / 1.5) < 1e-9 and starter.shield == 0)
-- From the outer side of one leg to the other, from the leg tips 60 below the middle to the top of the cannon 31
-- above it, and from the front of the front frame to the back of the back one.
assert(starter.size[1] == 62 and starter.size[2] == 91 and starter.size[3] == 60, table.concat(starter.size, " x "))
for _, item in starter.checks do
	assert(item.ok, `{item.name} should pass on the starter mech`)
end
assert(check(starter, "Movement").text == "Reaches the ground" and check(starter, "Weapon").text == "1 weapon")
assert(check(starter, "Parts").text == "9 of 400" and check(starter, "Size").text == "62 x 91 x 60 studs")

-- Without legs it can't leave the dock, and the check says what to add.
local function without(id: string): BuildRules.Build
	local build = StarterKit.build
	for index = #build, 1, -1 do
		if build[index].id == id then
			build = BuildEdit.remove(build, index)
		end
	end
	return build
end
local legless = BuildSummary.of(without("JunkLeg"), StarterKit.owned)
assert(not legless.ready and not check(legless, "Movement").ok and check(legless, "Weapon").ok)
assert(check(legless, "Movement").text == "Add legs, wheels, tracks, rotors or wings")
assert(legless.speed == 0)

-- A leg on top of a tower of frames doesn't touch the ground: the bottom frame is lower than the leg.
local sideways: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
sideways = BuildEdit.add(sideways, "JunkFrame", { cell = { x = -1, y = -2, z = 0 }, face = 2 })
sideways = BuildEdit.add(sideways, "JunkLeg", { cell = { x = 1, y = 0, z = 0 }, face = 4 })
sideways = BuildEdit.add(sideways, "JunkCannon", { cell = { x = -2, y = 0, z = 0 }, face = 3 })
local floating = BuildSummary.of(sideways, { JunkLeg = 1, JunkCannon = 1 })
assert(not floating.ready and check(floating, "Movement").text == "No movement part reaches the ground")

-- Parts the player doesn't own, a missing weapon and a shield.
local unarmed = BuildEdit.add(without("JunkCannon"), "JunkShield", { cell = { x = 0, y = 3, z = 0 }, face = 1 })
local borrowed = BuildSummary.of(unarmed, StarterKit.owned)
assert(not borrowed.ready and borrowed.shield == 600 and borrowed.firepower == 0)
-- The garage adds shields up as a fight does: a second Junk one adds a quarter of its 600.
local double = BuildEdit.add(unarmed, "JunkShield", { cell = { x = 1, y = 3, z = 0 }, face = 1 })
assert(BuildSummary.of(double, StarterKit.owned).shield == 750, "A second shield doesn't show in the garage")
assert(check(borrowed, "Weapon").text == "Add a weapon" and check(borrowed, "Owned").text == "1 part you don't own")

-- A fist counts toward firepower, and the World-Breaker's charge counts toward its reload.
local breaker = Parts.list.ForbiddenCannon.gun
assert(breaker and breaker.charge)
local heavy: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "ForbiddenCannon", cell = { x = 1, y = 0, z = 0 }, face = 4 },
}
local expected = breaker.damage / (breaker.cooldown + breaker.charge)
assert(math.abs(BuildSummary.of(heavy, {}).firepower - expected) < 1e-9)
table.insert(heavy, { id = "RiotHoverStabilizer", cell = { x = 0, y = 1, z = 0 }, face = 1 })
assert(math.abs(BuildSummary.of(heavy, {}).firepower - expected / 0.95) < 1e-9, "Overclock adds firepower")

-- Too tall: the size check fails and names the limit.
local tower: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
for height = 1, 16 do
	-- Each frame is two cells tall and sits right over the first.
	table.insert(tower, { id = "JunkFrame", cell = { x = -1, y = 2 * height - 1, z = 0 }, face = 1 })
end
local tall = BuildSummary.of(tower, {})
assert(not check(tall, "Size").ok and check(tall, "Size").text == "20 x 340 x 20 studs, the limit is 330")

-- Whatever a player builds, the checks agree with the rules the server uses.
local plenty: { [string]: number } = {}
local ids: { string } = {}
for id in Parts.list do
	plenty[id] = 3
	table.insert(ids, id)
end
table.sort(ids)
-- Every free side next to a part that holds things, as a builder would point at it.
local function freeSides(build: BuildRules.Build): { BuildEdit.Snap }
	local each, taken = MechLayout.cells(build)
	local sides: { BuildEdit.Snap } = {}
	for index, placed in build do
		if MechLayout.holds(placed.id) then
			for _, c in each[index] do
				for face = 1, 6 do
					local out = MechLayout.faceOut(face)
					local next = { x = c.x + out.x, y = c.y + out.y, z = c.z + out.z }
					if not taken[MechLayout.cellKey(next)] then
						table.insert(sides, { cell = next, face = face })
					end
				end
			end
		end
	end
	return sides
end
-- A fixed seed: every run checks the same builds, so this can't fail by chance.
math.randomseed(20261224)
local build = StarterKit.build
local readyOnes = 0
for _ = 1, 3000 do
	local free = freeSides(build)
	if #free > 0 and #build < BuildRules.MAX_PARTS and math.random() < 0.6 then
		local id = ids[math.random(#ids)]
		local steps = BuildEdit.plan(
			build,
			MechLayout.place(build),
			id,
			free[math.random(#free)],
			math.random(0, 3),
			false,
			plenty
		)
		build = BuildEdit.commit(build, id, steps)
	else
		build = BuildEdit.remove(build, math.random(#build))
	end
	-- The builder shows the numbers of what saving would keep.
	local kept = BuildEdit.joined(build)
	local summary = BuildSummary.of(kept, plenty)
	local allOk = true
	for _, item in summary.checks do
		allOk = allOk and item.ok
	end
	local rules = BuildRules.problems(kept, plenty)
	local valid = #rules == 0 and #MechLayout.problems(kept) == 0
	assert(summary.ready == valid, "Ready has to mean what the server means")
	assert(allOk == valid, `The checks disagree with the rules: {table.concat(summary.problems, "; ")}`)
	readyOnes += if valid then 1 else 0
end
assert(readyOnes > 50, "The random builds were hardly ever valid")
-- Without the frame it stands on, a leg is loose. It is one thing to fix, named, though the mech without it is fine.
local function fixes(summary: BuildSummary.Summary): number
	local count = 0
	for _, item in summary.checks do
		count += if item.ok then 0 else 1
	end
	return count
end
local joined = BuildSummary.of(StarterKit.build, StarterKit.owned)
BuildSummary.loose(joined, {})
assert(joined.ready and fixes(joined) == 0, "Nothing is loose")
BuildSummary.loose(joined, { "JunkLeg" })
assert(not joined.ready and fixes(joined) == 1, `{fixes(joined)} things to fix with a loose leg`)
local leg = Parts.list.JunkLeg.name
assert(check(joined, "Parts").text == `{leg} isn't joined`, check(joined, "Parts").text)
assert(joined.problems[1] == `{leg} isn't joined. Join it again, or saving takes it off`, joined.problems[1])
local two = BuildSummary.of(StarterKit.build, StarterKit.owned)
BuildSummary.loose(two, { "JunkLeg", "JunkCannon", "JunkLeg" })
assert(fixes(two) == 1 and check(two, "Parts").text == `{leg} and 2 more aren't joined`)

print("ok: the starter mech's numbers, each check and 3000 random builds")
