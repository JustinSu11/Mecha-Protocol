--!strict
-- What the second and third launcher of every grade do differently from the first. The numbers come from
-- docs/DESIGN.md, under "Several designs in each grade". tests/joinedCubes.luau fires them.
local Grades = require("../src/shared/Grades")
local PartInfo = require("../src/shared/PartInfo")
local Parts = require("../src/shared/Parts")
local Passives = require("../src/shared/Passives")
local Splash = require("../src/shared/Splash")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

for _, grade in Grades.names do
	local first = assert(Parts.list[`{grade}Launcher`].gun)
	local direct = assert(Parts.list[`{grade}Launcher2`].gun)
	local splinters = assert(Parts.list[`{grade}Launcher3`].gun)
	assert(not first.direct and not first.splinters, `{grade}: the first launcher stays as it is`)

	assert(direct.damage == first.damage and direct.direct == 1.4, `{grade}: 40% more, only on a direct hit`)
	assert(near(direct.cooldown, first.cooldown * 1.4), `{grade}: reloads 40% slower`)
	assert(near(assert(direct.splash), assert(first.splash) / 3), `{grade}: a third of the burst`)
	assert(not direct.splinters)

	assert(near(splinters.damage, first.damage * 0.9), `{grade}: the hit is 10% weaker`)
	assert(splinters.cooldown == first.cooldown and splinters.splash == first.splash and not splinters.direct)
	local small = assert(splinters.splinters)
	assert(small.count == 3 and small.share == 0.08 and small.reach == 30, `{grade}: three splinters of 8%`)

	-- All three use the same energy a second and reach as far.
	for _, gun in { direct, splinters } do
		assert(near(gun.energy / gun.cooldown, first.energy / first.cooldown) and gun.range == first.range)
	end
	-- Neither deals more than a tenth more a second than the first one, if every shot lands.
	for _, gun in { direct, splinters } do
		local share = Parts.shotDamage(gun) / gun.cooldown / (Parts.shotDamage(first) / first.cooldown)
		assert(share > 0.95 and share < 1.13, `{grade}: {share} times the damage a second`)
	end
end

-- The splinters take the nearest other parts, and no more than there are.
local distances = { [1] = 0, [2] = 12, [3] = 5, [4] = 30, [5] = 30.1, [6] = 12 }
assert(table.concat(Splash.splinters(distances, 1, 3, 30), " ") == "3 2 6")
assert(table.concat(Splash.splinters(distances, 1, 9, 30), " ") == "3 2 6 4")
assert(#Splash.splinters({ [7] = 0 }, 7, 3, 30) == 0)

-- The player reads it on the part, and the builder doesn't say that a second gun adds nothing.
local lines = table.concat(PartInfo.lines("ForbiddenLauncher2"), "\n")
assert(string.find(lines, "Direct hit: deals 40% more damage", 1, true))
assert(string.find(lines, "Same stats as Singularity Seed and Splinter Sun, apart from their passives", 1, true))
local build = { { id = "JunkFrame" }, { id = "GodLauncher3", parent = 1 }, { id = "GodLauncher3", parent = 1 } }
local said = Passives.describe(build :: any)
assert(#said == 1 and not string.find(said[1], "More copies", 1, true))
print("ok: the second launcher hits harder where it lands, and the third throws splinters")
