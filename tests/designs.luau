--!strict
-- Several designs for one part: they are the same part in every way but the look, and crates treat them fairly.
-- docs/DESIGN.md has the rules under "Several designs in each grade". First it checks the designs the game has, then the
-- rules again with three designs of every part, which is where the game is going.
local process = require("@lune/process")
local serde = require("@lune/serde")

local Designs = require("../src/shared/Designs")
local Grades = require("../src/shared/Grades")

local isFull = process.args[1] == "full"
-- Which types each set starts with. Read as text, because loading the sets would load the parts too early.
if isFull then
	local fs = require("@lune/fs")
	local setsOf: { [number]: { { name: string, kinds: { [string]: boolean } } } } = {}
	local name = ""
	local grade = 0
	for line in string.gmatch(fs.readFile("src/shared/Sets.luau"), "[^\r\n]+") do
		name = string.match(line, '^\t\tname = "(.+)",$') or name
		grade = tonumber(string.match(line, "^\t\tgrade = (%d+),$")) or grade
		local kinds = string.match(line, "^\t\tkinds = {(.+)},$")
		if kinds then
			local has: { [string]: boolean } = {}
			for kind in string.gmatch(kinds, '"(%a+)"') do
				has[kind] = true
			end
			setsOf[grade] = setsOf[grade] or {}
			table.insert(setsOf[grade], { name = name, kinds = has })
		end
	end
	-- Body blocks have no grades, so they keep the looks they have.
	local looks = Designs.list.JunkFrame
	table.clear(Designs.list)
	Designs.list.JunkFrame = looks
	for job in Grades.parts do
		for at, gradeName in Grades.names do
			local free: { string? } = {}
			for _, set in setsOf[at] or {} do
				if not set.kinds[job] then
					table.insert(free, set.name)
				end
			end
			Designs.list[gradeName .. job] = {
				{ name = `{gradeName} {job} second`, set = free[1] },
				{ name = `{gradeName} {job} third`, set = free[2] },
			}
		end
	end
end

local Archive = require("../src/shared/Archive")
local BlackMarket = require("../src/shared/BlackMarket")
local BotBuilds = require("../src/server/BotBuilds")
local BuildRules = require("../src/shared/BuildRules")
local Crates = require("../src/shared/Crates")
local Fusing = require("../src/shared/Fusing")
local Inventory = require("../src/shared/Inventory")
local PartInfo = require("../src/shared/PartInfo")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")
local Sets = require("../src/shared/Sets")
local TesterKit = require("../src/shared/TesterKit")

-- The rules for every entry.
local names: { [string]: string } = {}
for id, part in Parts.list do
	local plain = string.gsub(string.lower(part.name), "%W", "")
	assert(not names[plain], `{id} and {names[plain]} have the same name, {part.name}`)
	names[plain] = id
end
for first, more in Designs.list do
	-- tests/chassis.luau checks the looks of the body blocks.
	if Parts.block[first] then
		continue
	end
	assert(Grades.parts[Parts.jobs[first]], `{first} can't have more designs, because its type has no grades`)
	assert(#more > 0 and #Parts.designs[first] == #more + 1, `{first} has the wrong number of designs`)
	local sets: { [string]: boolean } = {}
	for number, id in Parts.designs[first] do
		assert(id == (if number == 1 then first else first .. number), `Design {number} of {first} is called {id}`)
		assert(Parts.first[id] == first and Parts.jobs[id] == Parts.jobs[first], `{id} lost its type`)
		local part, original = Parts.list[id], Parts.list[first] :: any
		for stat, value in part :: any do
			-- Justin approved a hover pad on 2026-12-22 that joins with its side. Only a design that says so may do that.
			local isOwnMount = stat == "mount" and number > 1 and more[number - 1].mount == value
			assert(stat == "name" or isOwnMount or original[stat] == value, `{id} has another {stat} than {first}`)
		end
		for stat in original do
			assert((part :: any)[stat] ~= nil, `{id} has no {stat}`)
		end
		assert(PartPrices.buy(id) == PartPrices.buy(first), `{id} has another price`)
		assert(BuildRules.FREE[id] == BuildRules.FREE[first], `{id} should cost as much as {first}`)
		-- From grade 7 up every design has a set, and two designs of one part never share one.
		local set = Sets.of[id]
		assert((set ~= nil) == (part.grade >= 7), `{id} needs a set of its grade, and only from grade 7 up`)
		local wanted = if number > 1 then more[number - 1].set else nil
		assert(number == 1 or (set and set.name) == wanted, `There is no set called {wanted}, which {id} names`)
		if set then
			assert(set.grade == part.grade, `{id} is in a set of another grade`)
			assert(not sets[set.name], `{set.name} has two designs of {first}`)
			sets[set.name] = true
			assert(table.find(PartInfo.lines(id), `Part of the {set.name} set`), `{id} doesn't say its set`)
		end
	end
end

-- The shop and the fusing page list every part of the types with grades once.
local listed = 0
for grade = 1, #Grades.names do
	local seen: { [string]: boolean } = {}
	for _, id in Parts.ofGrade(grade) do
		assert(Parts.list[id].grade == grade and not seen[id], `Grade {grade} lists {id} wrong`)
		seen[id] = true
		listed += 1
	end
end
local graded = 0
for id in Parts.list do
	graded += if Grades.parts[Parts.jobs[id]] then 1 else 0
end
assert(listed == graded, `The lists have {listed} of {graded} parts`)

if not isFull then
	local result = process.exec("lune", { "run", "tests/designs.luau", "full" }, { stdio = "inherit" })
	assert(result.ok, "The rules break once every part has three designs")
	print("ok: the designs the game has follow the rules")
	return
end

-- Three designs of everything.
for grade = 1, #Grades.names do
	local types = 0
	for _ in Grades.parts do
		types += 1
	end
	local count = types * 3
	assert(#Parts.ofGrade(grade) == count, `Grade {grade} should have {count} parts`)
end

-- A crate's odds for a grade stay what they were. Every type of a choice comes up as often as before, and the designs of
-- a type share its chance evenly. The odds a player reads are the odds that are rolled.
for crateId, crate in Crates.list do
	for _, choice in Crates.CHOICES do
		local perGrade: { [number]: number } = {}
		local perType: { [string]: number } = {}
		local least: { [string]: number }, most: { [string]: number } = {}, {}
		local types: { [string]: boolean } = {}
		local main = Crates.chances(crate, choice)
		for _, chance in main do
			local grade, first = Parts.list[chance.id].grade, Parts.first[chance.id]
			perGrade[grade] = (perGrade[grade] or 0) + chance.percent
			perType[first] = (perType[first] or 0) + chance.percent
			least[first] = math.min(least[first] or 100, chance.percent)
			most[first] = math.max(most[first] or 0, chance.percent)
			types[Parts.jobs[first]] = true
			assert(chance.percent > 0, `{chance.id} shows no chance in {crateId}`)
		end
		local typeCount = 0
		for _ in types do
			typeCount += 1
		end
		for grade, percent in crate.odds do
			assert(math.abs(perGrade[grade] - percent) < 1e-9, `{crateId} shows {perGrade[grade]}% for grade {grade}`)
		end
		for first, percent in perType do
			local fair = crate.odds[Parts.list[first].grade] / typeCount
			-- The screen counts in ten-thousandths of a percent.
			assert(math.abs(percent - fair) < 1.01e-4, `{first} has {percent}% in {crateId}, not {fair}%`)
			assert(most[first] - least[first] < 1.01e-4, `The designs of {first} aren't equally likely in {crateId}`)
		end
	end
end

-- The design is rolled fairly: over every random number in turn, all three come up equally often.
local counts: { [string]: number } = {}
for step = 0, 2999 do
	local at = (step + 0.5) / 3000
	local calls = 0
	local parts = Crates.open(Crates.list.Rustbox, "Weapon", function()
		calls += 1
		-- The grade comes first, then the type, then the design.
		return if calls == 1 then 0.999 elseif calls == 2 then 0 else at
	end)
	counts[parts[1]] = (counts[parts[1]] or 0) + 1
end
local kinds = 0
for id, count in counts do
	kinds += 1
	assert(count == 1000, `{id} came up {count} times in 3000, not 1000`)
end
assert(kinds == 3, "A crate should give all three designs")

-- Ten spare parts of any designs make the design the player picks, and a build only holds back the design it uses.
local owned = { JunkCannon = 4, JunkCannon2 = 3, JunkCannon3 = 3 }
assert(Fusing.problem("SalvageLeg3", owned, owned, {}) == nil, "Designs of one part can be fused together")
local build = { { id = "JunkCannon2" } }
assert(Fusing.spare("JunkCannon2", owned, { build }) == 2 and Fusing.spare("JunkCannon", owned, { build }) == 4)

-- A save from before keeps its parts as the first design, and keeps the new ones after a round trip.
local function stored(owned: { [string]: number }, leg: string): any
	local _, record = SaveRecord.open(nil, "a", 0)
	local save = assert(record).save
	save.owned = owned
	for _, placed in save.builds[1] do
		placed.id = if placed.id == "JunkLeg" then leg else placed.id
	end
	-- What the DataStore gives back.
	return serde.decode("json", serde.encode("json", { save = save }))
end
local state, opened = SaveRecord.open(stored({ GodCannon = 2, JunkLeg = 2 }, "JunkLeg"), "b", 1000)
assert(state == "ok" and opened)
assert(opened.save.owned.GodCannon == 2 and opened.save.owned.GodCannon2 == nil, "An old save changed")
local mixed: any
state, mixed = SaveRecord.open(stored({ GodCannon = 2, GodCannon2 = 1, JunkLeg2 = 2 }, "JunkLeg2"), "b", 1000)
assert(state == "ok" and mixed.save.owned.GodCannon == 2 and mixed.save.owned.GodCannon2 == 1, "A design got lost")
local legs = 0
for _, placed in mixed.save.builds[1] do
	legs += if placed.id == "JunkLeg2" then 1 else 0
end
assert(legs == 2, "A saved mech lost its second design")

-- Testers get every design, and need no copies of what is free.
local save = opened.save
TesterKit.fill(save)
for id in Parts.list do
	assert(BuildRules.FREE[id] or save.owned[id] >= 40, `Testers don't have {id}`)
end

-- The builder lists the designs of a part side by side in a fixed order, and finds them by their set.
local shown = Inventory.entries({ GodCannon3 = 1, GodCannon = 1, GodRailgun = 1, GodCannon2 = 1 }, {}, "Weapon", nil)
local order: { string } = {}
for _, entry in shown do
	table.insert(order, entry.id)
end
assert(table.concat(order, " ") == "GodCannon GodCannon2 GodCannon3 GodRailgun", table.concat(order, " "))
local found = Inventory.entries({ GodCannon = 1, GodCannon2 = 1 }, {}, nil, Sets.of.GodCannon2.name)
assert(#found == 1 and found[1].id == "GodCannon2", "Searching for a set should find its parts")
assert(
	table.find(PartInfo.lines("JunkCannon2"), "Same stats as Scrapshot and Junk Cannon third, only the look differs"),
	"A design should say that it is no stronger"
)

-- The market of the day never fills two of its five places with designs of one part.
local seed = 1
for _ = 1, 300 do
	local offers = BlackMarket.stock(function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end)
	local parts: { [string]: boolean } = {}
	for _, offer in offers do
		assert(not parts[Parts.first[offer.id]], "Two designs of one part are on offer")
		parts[Parts.first[offer.id]] = true
	end
end

-- Every design still belongs to one way to move, or the archive's filter would miss its mechs.
for id, part in Parts.list do
	local found = 0
	for _, movement in Archive.MOVEMENT do
		found += if Archive.movesBy({ { id = id } }, movement) then 1 else 0
	end
	assert(found == (if part.kind == "Movement" then 1 else 0), `The archive filters {id} by {found} ways to move`)
end

-- Bots use all designs, and the two legs of one always match.
local used: { [string]: boolean } = {}
for step = 0, 2 do
	local varied = BotBuilds.varied(BotBuilds.list[1], Parts.designs, function()
		return (step + 0.5) / 3
	end)
	local pair: { string } = {}
	for index, placed in varied do
		assert(Parts.first[placed.id] == BotBuilds.list[1][index].id, "A bot got another part")
		if Parts.jobs[placed.id] == "Leg" then
			table.insert(pair, placed.id)
			used[placed.id] = true
		end
	end
	assert(#pair == 2 and pair[1] == pair[2], "The legs of a bot don't match")
end
assert(used.JunkLeg and used.JunkLeg2 and used.JunkLeg3 and BotBuilds.list[1][7].id == "JunkLeg")
print("ok: three designs of every part keep the odds, the stats and old saves")
