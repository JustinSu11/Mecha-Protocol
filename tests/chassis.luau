--!strict
-- The body blocks. Justin decided on 2026-12-22 to do them the way Robocraft does: four kinds, all shapes of a kind with
-- the same numbers, free, and without rarity.
local fs = require("@lune/fs")

local BlackMarket = require("../src/shared/BlackMarket")
local BuildRules = require("../src/shared/BuildRules")
local Chassis = require("../src/shared/Chassis")
local Crates = require("../src/shared/Crates")
local Fusing = require("../src/shared/Fusing")
local Grades = require("../src/shared/Grades")
local Levels = require("../src/shared/Levels")
local MechLayout = require("../src/shared/MechLayout")
local OldPlates = require("../src/shared/OldPlates")
local PartInfo = require("../src/shared/PartInfo")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local Passives = require("../src/shared/Passives")
local Sets = require("../src/shared/Sets")

-- The table in the design doc, for one cell: Power, health and weight.
type Numbers = { power: number, health: number, weight: number }
local kinds: { [string]: Numbers } = {}
for line in string.gmatch(fs.readFile("docs/DESIGN.md"), "[^\r\n]+") do
	local name, power, health, weight = string.match(line, "^| (%a+) | (%d+) | (%d+) | ([%d.]+) | [^|]+ |$")
	if name == "Medium" or name == "Heavy" or name == "Light" or name == "Compact" then
		kinds[name] = {
			power = assert(tonumber(power)),
			health = assert(tonumber(health)),
			weight = assert(tonumber(weight)),
		}
	end
end

-- Robocraft's own numbers in its last version, from the sheet that DESIGN links. Ours stand to each other the same way, up to
-- what rounding to a whole health point and a tenth of weight changes.
local ROBOCRAFT: { [string]: Numbers } = {
	Medium = { power = 1, health = 2100, weight = 10 },
	Heavy = { power = 1, health = 2800, weight = 70 },
	Light = { power = 1, health = 1500, weight = 0.8 },
	Compact = { power = 3, health = 4500, weight = 2.5 },
}
for name, theirs in ROBOCRAFT do
	local ours, medium = assert(kinds[name], `The design doc has no {name} block`), kinds.Medium
	assert(ours.power / medium.power == theirs.power / ROBOCRAFT.Medium.power, name)
	assert(math.abs(ours.health / medium.health - theirs.health / ROBOCRAFT.Medium.health) < 0.5 / medium.health, name)
	assert(math.abs(ours.weight / medium.weight - theirs.weight / ROBOCRAFT.Medium.weight) < 0.05, name)
end

-- Every shape comes in all four kinds, with the numbers of its kind for each cell it fills.
local function volume(part: Parts.Part): number
	return part.size[1] * part.size[2] * part.size[3] / MechLayout.CELL ^ 3
end
local shapes: { [string]: { [string]: boolean } } = {}
for id, name in Parts.block do
	local part, numbers = Parts.list[id], kinds[name]
	local cells = volume(part)
	assert(cells == 1 or cells == 8, `{id} fills {cells} cells`)
	assert(part.power == numbers.power * cells and part.health == numbers.health * cells, `{id} isn't {name}`)
	assert(math.abs(part.weight - numbers.weight * cells) < 1e-9, `{id} weighs {part.weight}`)
	local shape = Parts.shape[id]
	shapes[shape] = shapes[shape] or {}
	shapes[shape][name] = true
	-- It holds other parts like the medium one it is made from.
	local plain = Parts.list[shape]
	assert(part.shape == plain.shape and part.mount == plain.mount and part.snaps == plain.snaps, id)
	assert(Parts.block[shape] == "Medium" and Parts.jobs[id] == Parts.jobs[shape], id)
	-- Free, and never a reward or for sale. It has no rarity, so no set and no passive either.
	assert(BuildRules.have({}, id) == math.huge, `{id} isn't free`)
	assert(not PartPrices.buy(id) and not PartPrices.sell(id), `{id} has a price`)
	assert(part.grade == 1 and not Sets.of[id] and not Passives.of(id), `{id} still has a rarity`)
	assert(Fusing.problem(id, { JunkLeg = 10 }, { JunkLeg = 10 }, {}) ~= nil, `{id} can be fused`)
	assert(not string.find(table.concat(PartInfo.lines(id), "\n"), "Grade", 1, true), `{id} says it has a grade`)
	assert(string.find(PartInfo.lines(id)[1], name, 1, true), `{id} doesn't say what kind it is`)
end
local count = 0
for shape, has in shapes do
	count += 1
	assert(has.Medium and has.Heavy and has.Light and has.Compact, `{shape} doesn't come in all kinds`)
end
-- The cube, the thirteen other shapes and the big cube.
assert(count == 15, `There are {count} shapes`)
-- The 36 looks of the big block left the game. An old mech gets the plain block of the same kind for each.
for _, grade in Grades.names do
	for _, design in { "", "2", "3" } do
		for _, kind in Chassis.KINDS do
			local look = `{kind.prefix}{grade}Frame{design}`
			if look ~= `{kind.prefix}JunkFrame` then
				assert(not Parts.list[look], `{look} still is a part`)
				assert(OldPlates.bigBlock(look) == `{kind.prefix}JunkFrame`, look)
			end
		end
	end
end

for grade = 1, 12 do
	for _, id in Parts.ofGrade(grade) do
		assert(not Parts.block[id], `The shop lists {id}`)
	end
end
for id, crate in Crates.list do
	for _, choice in Crates.CHOICES do
		local main, extra = Crates.chances(crate, choice)
		for _, chances in { main, extra } do
			for _, chance in chances do
				assert(not BuildRules.FREE[chance.id], `{id} can hold {chance.id}, which is free`)
			end
		end
	end
end
for level = 2, Levels.HIGHEST do
	local reward = Levels.reward(level)
	assert(reward and not BuildRules.FREE[reward.id], `Level {level} gives something free`)
end
for _ = 1, 300 do
	for _, offer in BlackMarket.stock(math.random) do
		assert(not BuildRules.FREE[offer.id], `The Black Market sells {offer.id}, which is free`)
	end
end

-- A mech saved with looks of the big block opens with plain ones of the same kind, and needs no copies of them.
local old = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
	{ id = "GodFrame", cell = { x = 1, y = 0, z = 0 }, face = 4, paint = { 4, 2, 7 }, finish = 2 },
	{ id = "HeavyWarlordFrame2", cell = { x = -2, y = -1, z = 0 }, face = 3 },
}
local read = assert(MechLayout.read(old))
assert(#read == 3 and read[2].id == "JunkFrame" and read[3].id == "HeavyJunkFrame")
assert(read[2].paint and read[2].paint[1] == 4 and read[2].finish == 2, "An old block lost its paint")
for _, problem in BuildRules.problems(read, {}) do
	assert(not string.find(problem, "you own", 1, true), problem)
end
-- A compact block takes three times as much of the build limit, as in Robocraft. All other parts count once.
local mixed = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
	{ id = "CompactJunkCube", cell = { x = 1, y = 0, z = 0 }, face = 4 },
	{ id = "CompactJunkFrame", cell = { x = -1, y = 1, z = 0 }, face = 1 },
	{ id = "HeavyJunkCube", cell = { x = -2, y = 0, z = 0 }, face = 3 },
}
assert(BuildRules.partCount(mixed) == 1 + 3 + 3 + 1)
local many: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 } }
for at = 1, 133 do
	table.insert(many, { id = "CompactJunkCube", cell = { x = at, y = 0, z = 0 }, face = 4 })
end
assert(not string.find(table.concat(BuildRules.problems(many, {})), "Too many parts", 1, true), "400 parts are allowed")
table.insert(many, { id = "CompactJunkCube", cell = { x = 0, y = 5, z = 0 }, face = 1 })
assert(BuildRules.problems(many, {})[1] == "Too many parts: 403 of 400")

-- Picking another kind in the builder keeps the shape in hand, and other parts have no kind.
assert(Parts.inKind("JunkSlope", "Heavy") == "HeavyJunkSlope")
assert(Parts.inKind("CompactJunkFrame", "Medium") == "JunkFrame")
assert(Parts.inKind("JunkRod", "Heavy") == nil and Parts.inKind("JunkRamPlate", "Light") == nil)

print(`ok: {count} shapes in four kinds, free, without rarity, with Robocraft's proportions`)
