--!strict
-- Two big teams: friends fight side by side, and both teams are equally big once the bots are in.
local BotPlan = require("../src/server/BotPlan")
local Teams = require("../src/shared/Teams")

local function counts(teamOf: { [number]: number }): (number, number)
	local first, second = 0, 0
	for _, team in teamOf do
		if team == Teams.IDS[1] then
			first += 1
		else
			second += 1
		end
	end
	return first, second
end

-- Any mix of squads of up to 3: nobody is left out, no squad is split, and bots make the teams even. A match has 16 to 32 mechs.
for _ = 1, 300 do
	local squads: { { number } } = {}
	local total = 0
	local most = math.random(1, 29)
	while total < most do
		local squad: { number } = {}
		for _ = 1, math.random(1, 3) do
			total += 1
			table.insert(squad, total)
		end
		table.insert(squads, squad)
	end
	local teamOf = Teams.split(squads)
	for _, squad in squads do
		for _, member in squad do
			assert(teamOf[member] and teamOf[member] == teamOf[squad[1]], "A squad was split")
		end
	end
	local bots = BotPlan.count(total, Teams.gap(teamOf), total, 32, 4)
	local first, second = counts(teamOf)
	for _, team in Teams.fill(teamOf, bots) do
		if team == Teams.IDS[1] then
			first += 1
		else
			second += 1
		end
	end
	assert(first == second, `{total} players and {bots} bots make {first} against {second}`)
	assert(first + second >= 16 and first + second <= 32, `{first + second} mechs`)
end

-- Friends who didn't squad up fight on the same team too, also through each other. Strangers even it out.
local function near(a: number, b: number): boolean
	return math.abs(a - b) == 1 and math.max(a, b) <= 5
end
local teamOf = Teams.split({ { 1 }, { 6 }, { 3 }, { 7 }, { 5 }, { 4 }, { 8 }, { 2 }, { 9 }, { 10 } }, near)
for friend = 2, 5 do
	assert(teamOf[friend] == teamOf[1], "Two friends are enemies")
end
local first, second = counts(teamOf)
assert(first == 5 and second == 5)

-- A server full of friends still gets two teams of the same size.
local all: { { number } } = {}
for index = 1, 32 do
	all[index] = { index }
end
first, second = counts(Teams.split(all, function()
	return true
end))
assert(first == 16 and second == 16, `32 friends make {first} against {second}`)

-- A lone player never fights alone against everyone.
local one = Teams.split({ { 1 } })
local mates = 0
for _, team in Teams.fill(one, 15) do
	mates += if team == one[1] then 1 else 0
end
assert(mates == 7, `A lone player gets {mates} teammates`)
assert(Teams.other(Teams.IDS[1]) == Teams.IDS[2] and Teams.other(Teams.IDS[2]) == Teams.IDS[1])
assert(Teams.name(Teams.IDS[1]) == "Team 1" and Teams.name(Teams.IDS[2]) == "Team 2")
print("ok: squads and friends share a team, and the teams are even")
