--!strict
-- Reads the tables with odds, prices, goals and limits from the design doc and compares the game with them. The doc is
-- what the game should do, so when this fails, either the code is wrong or a person decided a change that the doc lacks.
local fs = require("@lune/fs")

local Achievements = require("../src/shared/Achievements")
local BuildRules = require("../src/shared/BuildRules")
local Contracts = require("../src/shared/Contracts")
local Crates = require("../src/shared/Crates")
local GameConfig = require("../src/shared/GameConfig")
local Grades = require("../src/shared/Grades")
local Levels = require("../src/shared/Levels")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local WeeklyRewards = require("../src/shared/WeeklyRewards")

local doc = string.gsub(fs.readFile("docs/DESIGN.md"), "\r", "")

-- The rows of the table whose first heading cells are `heading`, each as a list of cells.
local function tableOf(heading: { string }): { { string } }
	local rows: { { string } } = {}
	local isInside = false
	for line in string.gmatch(doc, "([^\n]*)\n") do
		local cells: { string } = {}
		for cell in string.gmatch(line, "|([^|]*)") do
			table.insert(cells, (string.match(cell, "^%s*(.-)%s*$")) or "")
		end
		if isInside then
			if #cells == 0 then
				break
			elseif not string.find(line, "^| ?%-%-") then
				table.insert(rows, cells)
			end
		else
			isInside = #cells > 0
			for index, name in heading do
				isInside = isInside and cells[index] == name
			end
		end
	end
	assert(#rows > 0, `The design doc has no table that starts with {table.concat(heading, ", ")}`)
	return rows
end

-- The first number in a text, such as 1600 in "About 1 fight: 1,600" if it looks after the colon.
local function numberIn(text: string): number
	local digits = string.gsub(text, ",", "")
	return tonumber(string.match(digits, "[%d.]+")) or error(`No number in "{text}"`)
end

local wrong: { string } = {}
local function same(what: string, has: unknown, wanted: unknown)
	if has ~= wanted then
		table.insert(wrong, `{what} is {has}, and the design doc says {wanted}`)
	end
end

-- Match modes
for _, row in tableOf({ "Level", "Squad size" }) do
	local level = GameConfig.Levels[row[1]]
	same(`The squad size of {row[1]}`, level.squadSize, numberIn(row[2]))
	same(`The fewest squads of {row[1]}`, level.minReadySquads, numberIn(row[4]))
end

-- Crate odds
local crateOf: { [string]: Crates.Crate } = {}
for _, crate in Crates.list do
	crateOf[crate.name] = crate
end
local checked = 0
local groups = {
	{ "Rustbox", "Lockbox", "Warden Crate", "Doomsday Crate" },
	{ "Contraband Crate", "Kingpin Crate" },
}
for _, names in groups do
	local rows = tableOf({ "Grade", table.unpack(names) })
	for index, name in names do
		checked += 1
		local written: { [number]: number } = {}
		for _, row in rows do
			if row[index + 1] ~= "" then
				written[numberIn(row[1])] = numberIn(row[index + 1])
			end
		end
		for grade = 1, 12 do
			same(`The chance of grade {grade} in a {name}`, crateOf[name].odds[grade], written[grade])
		end
	end
end
local crates = 0
for _ in Crates.list do
	crates += 1
end
same("The number of crates", crates, checked)

-- Crate prices
for _, row in tableOf({ "Crate", "Price, in Scrap from decent fights" }) do
	local price = string.match(row[2], ": ([%d,]+)$")
	same(`The price of a {row[1]}`, crateOf[row[1]].price, if price then numberIn(price) else nil)
end

-- Part prices. Ram plates, thrusters and hover stabilizers cost half.
local HALF: { [string]: boolean } = { RamPlate = true, Thruster = true, HoverStabilizer = true }
for _, row in tableOf({ "Grade", "Price in Scrap" }) do
	local grade, price = numberIn(row[1]), numberIn(row[2])
	for id, part in Parts.list do
		if part.grade == grade and not BuildRules.FREE[id] then
			local wanted = if HALF[Parts.jobs[id]] then price / 2 else price
			same(`The price of a {id}`, PartPrices.buy(id), wanted)
			same(`What a {id} sells for`, PartPrices.sell(id), wanted / 4)
		end
	end
end

-- What a feat or a contract counts, from its sentence. The first one that fits wins.
local FEATS = {
	{ "twice your Power", "GiantKills" },
	{ "with guns", "ShotKills" },
	{ "by ramming", "RamKills" },
	{ "with blades", "BladeKills" },
	{ "with fists", "PunchKills" },
	{ "^Destroy ", "Kills" },
	{ "^Win ", "Wins" },
	{ "^Deal damage in ", "Fights" },
	{ "^Deal [%d,]+ damage$", "Damage" },
}
local function featIn(text: string): (string, number)
	for _, feat in FEATS do
		if string.find(text, feat[1]) then
			return feat[2], if string.find(text, "%d") then numberIn(text) else 1
		end
	end
	error(`This test can't read "{text}"`)
end

-- Achievements, in the same order
local feats = tableOf({ "Achievement", "Feat", "Reward" })
same("The number of achievements", #Achievements.list, #feats)
for index, row in feats do
	local achievement = Achievements.list[index]
	local feat, goal = featIn(row[2])
	same(`Achievement {index}`, achievement.name, row[1])
	same(`What {row[1]} counts`, achievement.feat, feat)
	same(`The goal of {row[1]}`, achievement.goal, goal)
	local crate, part = achievement.crate, achievement.part
	if crate then
		same(`The reward of {row[1]}`, Crates.list[crate].name, row[3])
	else
		-- "Street ram plate" is StreetRamPlate.
		local id = string.gsub(string.lower(row[3]), " ", "")
		same(`The reward of {row[1]}`, part and string.lower(part), id)
	end
end

-- Daily contracts, by tier. Each gives one Rustbox.
for tier, row in tableOf({ "Tier", "Contracts" }) do
	local index = 0
	for text in string.gmatch(row[2] .. ". ", "(.-)%. ") do
		index += 1
		local contract = Contracts.tiers[tier][index]
		local feat, goal = featIn(text)
		same(`{row[1]} contract {index}`, contract and contract.name, text)
		same(`What "{text}" counts`, contract and contract.feat, feat)
		same(`The goal of "{text}"`, contract and contract.goal, goal)
		same(`The reward of "{text}"`, contract and contract.crate, "Rustbox")
	end
	same(`The number of {row[1]} contracts`, #Contracts.tiers[tier], index)
end

-- Weekly rewards
for _, row in tableOf({ "Place", "Reward" }) do
	local first, last = string.match(row[1], "^(%d+) to (%d+)$")
	assert(first and last, `This test can't read "{row[1]}"`)
	local count = if string.find(row[2], "^%d") then numberIn(row[2]) else 1
	for place = assert(tonumber(first)), assert(tonumber(last)) do
		local reward = WeeklyRewards.forPlace(place)
		same(`The number of crates for place {place}`, reward and reward.count, count)
		local isNamed = reward and string.find(row[2], Crates.list[reward.crate].name, 1, true) ~= nil
		same(`The right crate for place {place}`, isNamed, true)
	end
end

-- Account levels: which crate each gives, and what the curve comes to. An "Every 50th" row stands above the ranges.
local levelRows = tableOf({ "Levels", "Crate for each level" })
local special: { number } = {}
for _, row in levelRows do
	local every = string.match(row[1], "^Every (%d+)th$")
	if every then
		table.insert(special, numberIn(every))
	end
end
for _, row in levelRows do
	local every = string.match(row[1], "^Every (%d+)th$")
	local first, last = string.match(row[1], "^(%d+) to (%d+)$")
	local from = tonumber(first) or numberIn(row[1])
	local upTo = tonumber(last) or from + 100
	for level = from, upTo, if every then from else 1 do
		if not every and special[1] and level % special[1] == 0 then
			continue
		end
		same(`The crate of level {level}`, Crates.list[Levels.crate(level)].name, row[2])
	end
end
local first, step, most, from = string.match(
	doc,
	"level 2 takes (%d+) XP, about one decent fight, and each level after it takes (%d+) more, up to ([%d,]+) XP at level (%d+)"
)
assert(first and step and most and from, "The design doc doesn't say how much XP levels take")
same("The XP for level 2", Levels.xpFor(2), numberIn(first))
same("The XP each level adds", Levels.xpFor(3) - 2 * Levels.xpFor(2), numberIn(step))
same("The XP of a late level", Levels.xpFor(numberIn(from) + 5) - Levels.xpFor(numberIn(from) + 4), numberIn(most))

-- The Junk-Grade numbers of every weapon, written out from the table under "Combat and damage".
type Numbers = { [string]: number }
local weapons: { [string]: Numbers } = {
	MachineGun = { rate = 60, range = 1200 },
	Cannon = { damage = 120, every = 2.5, range = 2000 },
	Railgun = { damage = 300, every = 6, range = 3500 },
	Scattergun = { damage = 12, pellets = 8, spread = 6, every = 1.2, range = 500 },
	Launcher = { damage = 50, every = 2, splash = 30, range = 1500 },
	Mortar = { damage = 160, every = 5, splash = 50, lob = 2, range = 2500 },
	Flak = { damage = 25, every = 0.6, flak = 60, range = 2500 },
	Missile = { damage = 140, every = 4, charge = 1.5, seek = 12, fly = 700, range = 2200 },
	Seeker = { rate = 30, seek = 8, range = 900 },
	Drone = { rate = 40, range = 1000 },
	RepairBeam = { rate = 40, range = 600 },
	Fist = { rate = 120, range = 70 },
}
for job in Grades.parts do
	local gun = Parts.list[`Junk{job}`].gun
	local numbers = weapons[job]
	if not gun then
		same(`Whether a {job} shoots`, false, numbers ~= nil)
		continue
	end
	assert(numbers, `This test has no numbers for a {job}. Take them from the design doc`)
	local every = gun.cooldown + (gun.charge or 0)
	local has: { [string]: number? } = {
		damage = gun.damage,
		every = every,
		rate = gun.damage * (gun.pellets or 1) / every,
		range = gun.range,
		pellets = gun.pellets,
		spread = gun.spread,
		splash = gun.splash,
		lob = gun.lob,
		flak = gun.flak,
		seek = gun.seek,
		charge = gun.charge,
		fly = gun.fly,
	}
	for name, wanted in numbers do
		local real = has[name]
		if not real or math.abs(real - wanted) > 1e-6 then
			same(`The {name} of a Junk {job}`, real, wanted)
		end
	end
end

assert(#wrong == 0, `The game differs from the design doc:\n{table.concat(wrong, "\n")}`)
print("ok: odds, prices, goals, rewards, levels and weapons are the ones in the design doc")
