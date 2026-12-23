--!strict
-- The crates and their odds from docs/DESIGN.md. The odds screen and the server both read this one table.
local Grades = require("./Grades")
local Parts = require("./Parts")

local Crates = {}

-- Seconds the opening animation takes. Server alerts wait for it, so they never spoil the result.
Crates.OPENING_TIME = 5
-- The most crates a player can open at once, so the results still fit on the screen.
Crates.MOST_AT_ONCE = 10

-- `odds` maps a grade to its chance in percent. `price` is in Scrap, and is missing if Scrap can't buy the crate.
-- At least every `guarantee`th crate holds the best grade.
export type Crate = {
	name: string,
	paid: boolean,
	price: number?,
	guarantee: number?,
	odds: { [number]: number },
}
-- One line of the odds screen.
export type Chance = { id: string, percent: number }

local list: { [string]: Crate } = {
	Rustbox = {
		name = "Rustbox",
		paid = false,
		price = 1600,
		odds = { [1] = 40, [2] = 30, [3] = 18, [4] = 9, [5] = 3 },
	},
	Lockbox = {
		name = "Lockbox",
		paid = false,
		price = 4800,
		odds = { [3] = 38, [4] = 31, [5] = 21, [6] = 9.5, [7] = 0.5 },
	},
	Warden = {
		name = "Warden Crate",
		paid = false,
		price = 19200,
		odds = { [4] = 34, [5] = 36, [6] = 27, [7] = 2.5, [8] = 0.5 },
	},
	Doomsday = {
		name = "Doomsday Crate",
		paid = false,
		odds = { [5] = 35, [6] = 53, [7] = 7, [8] = 3, [9] = 1.4, [10] = 0.4, [11] = 0.15, [12] = 0.05 },
	},
	Contraband = {
		name = "Contraband Crate",
		paid = true,
		odds = { [8] = 62, [9] = 28, [10] = 8.5, [11] = 1.4, [12] = 0.1 },
	},
	Kingpin = {
		name = "Kingpin Crate",
		paid = true,
		guarantee = 300,
		odds = { [9] = 65.75, [10] = 30, [11] = 4, [12] = 0.25 },
	},
}

Crates.list = list

-- A crate's own grade, shown on its card: the grade it gives most often. Justin chose this on 2026-12-21, because
-- showing the best grade made every crate that can hold a Forbidden part look the same.
function Crates.usualGrade(crate: Crate): number
	local usual, most = 1, -1
	for grade, chance in crate.odds do
		if chance > most or (chance == most and grade > usual) then
			usual, most = grade, chance
		end
	end
	return usual
end

-- The grade a crate gives for `roll`, a random number from 0 up to but not including 1. Only the server rolls.
function Crates.gradeFor(crate: Crate, roll: number): number
	assert(roll >= 0 and roll < 1, "A roll goes from 0 up to 1")
	local passed, lowest = 0, 0
	for grade = 12, 1, -1 do
		local chance = crate.odds[grade]
		if chance then
			passed += chance
			lowest = grade
			if roll * 100 < passed then
				return grade
			end
		end
	end
	-- Only reachable if adding up the odds lost a sliver to rounding.
	return lowest
end

-- Whether a main part is rare enough to tell the whole server. Every paid crate holds a high grade, so its bar is higher.
function Crates.deservesAlert(crate: Crate, grade: number): boolean
	return grade >= (if crate.paid then 11 else 7)
end

-- A part this good from a crate is announced in every server, not only the one it was pulled in.
Crates.EVERY_SERVER_FROM = 12

function Crates.goesToEveryServer(grade: number): boolean
	return grade >= Crates.EVERY_SERVER_FROM
end

-- The chance of a grade from a crate as players read it, such as "0.25%" or "12%".
function Crates.oddsText(crate: Crate, grade: number): string?
	local percent = crate.odds[grade]
	if not percent then
		return nil
	end
	local text = string.format("%.3f", percent):gsub("0+$", ""):gsub("%.$", "")
	return `{text}%`
end

-- What a player can choose between before opening a crate, and which kinds of part each choice can give.
Crates.CHOICES = { "Weapon", "Movement", "Utility" }
local choiceOf: { [Parts.Kind]: string } = {
	Weapon = "Weapon",
	Movement = "Movement",
	Structure = "Utility",
	Utility = "Utility",
}
-- How many smaller parts come with the main one, and the types they can be. PartPrices has them at half price.
local EXTRAS = 3
Crates.EXTRA_JOBS = { "HoverStabilizer", "RamPlate", "Thruster" }

-- The jobs that a choice can give as the main part, each just as likely.
local mainJobs: { [string]: { string } } = { Weapon = {}, Movement = {}, Utility = {} }
for job in Grades.parts do
	table.insert(mainJobs[choiceOf[Parts.list[`Junk{job}`].kind]], job)
end

-- Keeps the odds screen in the same order every time.
for _, jobs in mainJobs do
	table.sort(jobs)
end

local function lowestGrade(crate: Crate): number
	local lowest = 12
	for grade in crate.odds do
		lowest = math.min(lowest, grade)
	end
	return lowest
end

-- The designs of each type that a grade can give, without the held parts. Types with none left drop out, and the others
-- share their chance. A grade never ends up empty: if every type would drop out, nothing is held.
local function pool(jobs: { string }, grade: number, held: { [string]: boolean }?): { { string } }
	local all: { { string } }, left: { { string } } = {}, {}
	for _, job in jobs do
		local designs = Parts.designs[Grades.names[grade] .. job]
		table.insert(all, designs)
		local free: { string } = {}
		for _, id in designs do
			if not (held and held[id]) then
				table.insert(free, id)
			end
		end
		if #free > 0 then
			table.insert(left, free)
		end
	end
	return if #left > 0 then left else all
end

-- Splits a chance evenly over the types, and that of a type evenly over its designs. It counts in ten-thousandths of a
-- percent, so that the shown numbers add up to it exactly.
local function split(chances: { Chance }, types: { { string } }, percent: number)
	local units = math.round(percent * 10000)
	for index, designs in types do
		local share = units // #types + (if index <= units % #types then 1 else 0)
		for number, id in designs do
			local part = share // #designs + (if number <= share % #designs then 1 else 0)
			table.insert(chances, { id = id, percent = part / 10000 })
		end
	end
end

-- Everything a crate can hold for a choice. Each list adds up to 100%, and the second one is rolled three times.
-- `held` are parts that no crate gives right now, from HeldParts. Pass the same ones to Crates.open.
function Crates.chances(crate: Crate, choice: string, held: { [string]: boolean }?): ({ Chance }, { Chance })
	local main: { Chance }, extra: { Chance } = {}, {}
	for grade = 12, 1, -1 do
		local percent = crate.odds[grade]
		if percent then
			split(main, pool(mainJobs[choice], grade, held), percent)
		end
	end
	split(extra, pool(Crates.EXTRA_JOBS, lowestGrade(crate), held), 100)
	return main, extra
end

-- First the type and then the design, so a type with more designs doesn't come up more often.
local function anyOf(types: { { string } }, random: () -> number): string
	local designs = types[math.floor(random() * #types) + 1]
	return designs[math.floor(random() * #designs) + 1]
end

-- The parts in a crate, with the main one first. `random` returns numbers from 0 up to but not including 1.
-- `dry` is how many crates of this kind in a row didn't hold the best grade.
function Crates.open(
	crate: Crate,
	choice: string,
	random: () -> number,
	dry: number?,
	held: { [string]: boolean }?
): { string }
	local jobs = mainJobs[choice]
	assert(jobs, `There is no choice called {choice}`)
	local isDue = crate.guarantee ~= nil and (dry or 0) >= crate.guarantee - 1
	-- The lowest roll always gives the best grade.
	local grade = Crates.gradeFor(crate, if isDue then 0 else random())
	local parts = { anyOf(pool(jobs, grade, held), random) }
	local extras = pool(Crates.EXTRA_JOBS, lowestGrade(crate), held)
	for _ = 1, EXTRAS do
		table.insert(parts, anyOf(extras, random))
	end
	return parts
end

-- The part of the highest grade, and the first one if several share it.
function Crates.best(parts: { string }): string
	local best = parts[1]
	for _, id in parts do
		if Parts.list[id].grade > Parts.list[best].grade then
			best = id
		end
	end
	return best
end

return Crates
