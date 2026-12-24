--!strict
local BotBuilds = require("../src/server/BotBuilds")
local ReadyBuilds = require("../src/shared/ReadyBuilds")
local Brackets = require("../src/shared/Brackets")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")

local plenty: { [string]: number } = {}
for id, part in Parts.list do
	-- Only what a new player can own.
	plenty[id] = if part.grade == 1 then 100 else 0
end

local wrong: { string } = {}
local builds = table.clone(BotBuilds.list)
for _, ready in ReadyBuilds.list do
	table.insert(builds, ready.build)
end
for number, build in builds do
	local function report(text: string)
		table.insert(wrong, `Build {number}: {text}`)
	end
	local problems = BuildRules.problems(build, plenty)
	for _, problem in problems do
		report(problem)
	end
	if #problems > 0 then
		continue
	end
	for _, problem in MechLayout.problems(build) do
		report(problem)
	end
	-- Bots are built on the grid, like players' mechs, and every part has cells of its own.
	if not BuildRules.onGrid(build) then
		report("it isn't on the grid")
	end
	local _, dropped = MechLayout.tidy(build)
	if dropped > 0 then
		report(`{dropped} parts share a cell or hang from nothing`)
	end
	local spots = MechLayout.place(build)
	for index, placed in build do
		local part = Parts.list[placed.id]
		-- The front of a mech is at minus z. A blade may face any side, because it cuts whatever touches it.
		if part.gun and spots[index].back.z < 0.99 then
			report(`part {index}, {placed.id}, doesn't face forward`)
		end
	end
	if MechLayout.hanging(build, spots) then
		report("some of its legs or wheels hang in the air")
	end
	if Brackets.of(BuildRules.power(build)) ~= "Rookie" then
		report("it is too strong for Rookie")
	end
	local stats = MechStats.of(build)
	if stats.weight > stats.carry then
		report(`it weighs {stats.weight}, but only carries {stats.carry}`)
	end
	if math.abs(stats.spin) > 0 then
		report("it spins")
	end
end
assert(#wrong == 0, table.concat(wrong, "\n"))
assert(#BotBuilds.list >= 10)

for _, coat in BotBuilds.COATS do
	assert(Paint.read(coat), "A coat isn't valid paint")
	for _, color in coat do
		local from = Paint.palette[color]
		assert(not from.level and not from.achievement, `A new player doesn't have {from.name}`)
	end
end
local painted = BotBuilds.painted(BotBuilds.list[1], BotBuilds.COATS[2])
assert(#painted == #BotBuilds.list[1] and painted[3].paint == BotBuilds.COATS[2])
assert(BotBuilds.list[1][3].paint == nil, "Painting a bot changed the saved build")
print("ok: bot mechs that are valid, solid, face forward and fit the Rookie bracket")
