--!strict
-- How a part in the shop compares with the part of the same kind on the player's mech: what gets better and what gets
-- worse. The same kind means the same job, such as railgun against railgun. The words say which way it goes, so it
-- never hangs on the color.
local BuildRules = require("./BuildRules")
local PartInfo = require("./PartInfo")
local Parts = require("./Parts")
local UiText = require("./UiText")

local PartCompare = {}

export type Change = { text: string, isBetter: boolean }

-- A gun's numbers per second, because a harder hit that reloads much slower is no gain.
local function each(part: Parts.Part, mends: boolean): number?
	local gun = part.gun
	if not gun or (gun.mend == true) ~= mends then
		return nil
	end
	return gun.damage * (gun.pellets or 1) / (gun.cooldown + (gun.charge or 0))
end

type Stat = { name: string, read: (Parts.Part) -> number?, lessIsBetter: boolean? }

local STATS: { Stat } = {
	{
		name = "Damage a second",
		read = function(part)
			return each(part, false)
		end,
	},
	{
		name = "Repair a second",
		read = function(part)
			return each(part, true)
		end,
	},
	{
		name = "Range",
		read = function(part)
			return part.gun and part.gun.range
		end,
	},
	{
		name = "Burst size",
		read = function(part)
			return part.gun and (part.gun.splash or part.gun.flak)
		end,
	},
	{
		name = "Health",
		read = function(part)
			return part.health
		end,
	},
	{
		name = "Speed",
		read = function(part)
			return part.speed
		end,
	},
	{
		name = "Carries",
		read = function(part)
			return part.carry
		end,
	},
	{
		name = "Jump",
		read = function(part)
			return part.jump
		end,
	},
	{
		name = "Shield",
		read = function(part)
			return part.shield
		end,
	},
	{
		name = "Thrust",
		read = function(part)
			return part.thrust
		end,
	},
	{
		name = "Ram damage",
		read = function(part)
			return part.impact
		end,
	},
	{
		name = "Ability reach",
		read = function(part)
			return part.ability and part.ability.far
		end,
	},
	{
		name = "Ability wait",
		lessIsBetter = true,
		read = function(part)
			return part.ability and part.ability.wait
		end,
	},
	{
		name = "Jam time",
		read = function(part)
			return part.ability and part.ability.lasts
		end,
	},
	{
		name = "Hover time",
		read = function(part)
			return part.float
		end,
	},
	{
		name = "Spin left (%)",
		lessIsBetter = true,
		read = function(part)
			return part.steady and part.steady * 100
		end,
	},
	{
		name = "Weight",
		lessIsBetter = true,
		read = function(part)
			return part.weight
		end,
	},
	-- More Power is a cost, as in the approved picture: it can put the mech in a harder bracket.
	{
		name = "Power",
		lessIsBetter = true,
		read = function(part)
			return part.power
		end,
	},
}

-- The highest grade part on the mech that does the same job as `id`, or nothing if it has none.
function PartCompare.mine(id: string, build: BuildRules.Build): string?
	local job = Parts.jobs[id]
	local best: string? = nil
	for _, placed in build do
		if job and Parts.jobs[placed.id] == job then
			if not best or Parts.list[placed.id].grade > Parts.list[best].grade then
				best = placed.id
			end
		end
	end
	return best
end

-- What changes from `mine` to `part`. A number only one of them has counts as 0 on the other.
function PartCompare.changes(part: Parts.Part, mine: Parts.Part): { Change }
	local changes: { Change } = {}
	for _, stat in STATS do
		local difference = math.round(((stat.read(part) or 0) - (stat.read(mine) or 0)) * 10) / 10
		if difference ~= 0 then
			local sign = if difference > 0 then "+" else "-"
			table.insert(changes, {
				text = `{sign}{PartInfo.number(math.abs(difference))} {stat.name}`,
				isBetter = (difference > 0) ~= (stat.lessIsBetter == true),
			})
		end
	end
	return changes
end

-- The lines under a part's bars, for a label that reads tags. Nothing if no number differs.
function PartCompare.text(mine: string, changes: { Change }, goodHex: string, badHex: string): string?
	if #changes == 0 then
		return nil
	end
	local lines = { `vs your {UiText.escape(mine)}:` }
	for _, side in
		{ { word = "Better", isBetter = true, hex = goodHex }, { word = "Worse", isBetter = false, hex = badHex } }
	do
		local found: { string } = {}
		for _, change in changes do
			if change.isBetter == side.isBetter then
				table.insert(found, change.text)
			end
		end
		if #found > 0 then
			table.insert(lines, UiText.colored(`{side.word}: {table.concat(found, ", ")}`, side.hex))
		end
	end
	return table.concat(lines, "\n")
end

return PartCompare
