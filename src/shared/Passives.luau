--!strict
-- Small effects that some parts have on their own. A mech with several copies still gets each effect once.
-- The server decides when one triggers.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local Passives = {}

-- `job` is the kind of part that has it, whatever its grade.
export type Passive = { name: string, job: string, text: string }

-- Starting values. Times are in seconds and speeds in studs per second.
Passives.CLOAK_TIME = 2
local CLOAK_AGAIN = 20
local BRACE_SPEED = 20
local BRACE_SHARE = 0.8
local OVERPRESSURE_AFTER = 5
local OVERPRESSURE_SHARE = 1.15
-- Holding this much harder means the same push moves the mech 30% less.
Passives.ANCHOR_HOLD = 1 / 0.7
Passives.SECOND_WIND_AFTER = 10
Passives.SECOND_WIND_SHARE = 0.25

Passives.list = {
	{
		name = "Cloak",
		job = "Plate",
		text = "invisible for 2 seconds after a part breaks off, at most once every 20 seconds",
	},
	{ name = "Brace", job = "RamPlate", text = "20% less collision damage taken while charging forward" },
	{
		name = "Overpressure",
		job = "Cannon",
		text = "the first cannon shot after 5 seconds without firing deals 15% more damage",
	},
	{ name = "Grip", job = "SpiderLeg", text = "no speed loss on steep heaps" },
	{ name = "Anchor", job = "Track", text = "pushed around 30% less" },
	{
		name = "Second wind",
		job = "Shield",
		text = "a broken shield comes back after 10 seconds at 25% strength, once per match",
	},
} :: { Passive }

function Passives.of(id: string): Passive?
	for _, passive in Passives.list do
		if passive.job == Parts.jobs[id] then
			return passive
		end
	end
	return nil
end

-- How many parts of a build have a passive. In a fight, `attached` says which parts are still on.
function Passives.count(build: BuildRules.Build, name: string, attached: { boolean }?): number
	local count = 0
	for index, placed in build do
		local passive = Passives.of(placed.id)
		if passive and passive.name == name and (not attached or attached[index]) then
			count += 1
		end
	end
	return count
end

-- `since` is how long ago the mech last cloaked, or nothing if it never did.
function Passives.canCloak(since: number?): boolean
	return not since or since >= CLOAK_AGAIN
end

-- The share of collision damage a mech with Brace takes. `forward` is how fast it moves the way it faces.
function Passives.brace(forward: number): number
	return if forward > BRACE_SPEED then BRACE_SHARE else 1
end

-- The share of damage the first cannon shot deals. `idle` is how long the mech hasn't fired, or nothing if never.
function Passives.overpressure(idle: number?): number
	return if not idle or idle >= OVERPRESSURE_AFTER then OVERPRESSURE_SHARE else 1
end

-- What a build's passives do, one line each, for the builder.
function Passives.describe(build: BuildRules.Build): { string }
	local lines: { string } = {}
	for _, passive in Passives.list do
		local count = Passives.count(build, passive.name)
		if count > 0 then
			local extra = if count > 1 then ". More copies add nothing" else ""
			table.insert(lines, `{passive.name}: {passive.text}{extra}`)
		end
	end
	return lines
end

return Passives
