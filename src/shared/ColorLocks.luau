--!strict
-- Which paint colors a player has earned. It follows from their level and what they did in matches, so it isn't saved.
local Achievements = require("./Achievements")
local BuildRules = require("./BuildRules")
local Paint = require("./Paint")

local ColorLocks = {}

-- `feats` counts what the player did in matches. See Achievements.
export type Progress = { level: number, feats: { [string]: number } }

-- `color` is a palette number. 0 means no paint, which is always allowed.
function ColorLocks.isOpen(color: number, progress: Progress): boolean
	local entry = Paint.palette[color]
	if not entry then
		return color == 0
	end
	local item = entry.achievement and Achievements.get(entry.achievement)
	if item and (progress.feats[item.feat] or 0) < item.goal then
		return false
	end
	return progress.level >= (entry.level or 1)
end

-- How to get a color, or nothing if everyone has it.
function ColorLocks.describe(color: number): string?
	local entry = Paint.palette[color]
	local item = entry and entry.achievement and Achievements.get(entry.achievement)
	if item then
		return `Achievement: {item.name}`
	end
	return if entry and entry.level then `Level {entry.level}` else nil
end

function ColorLocks.allOpen(coat: Paint.Coat, progress: Progress): boolean
	for _, color in coat do
		if not ColorLocks.isOpen(color, progress) then
			return false
		end
	end
	return true
end

-- One line for each color in a build that the player doesn't have yet.
function ColorLocks.problems(build: BuildRules.Build, progress: Progress): { string }
	local problems: { string } = {}
	local seen: { [number]: boolean } = {}
	for _, placed in build do
		for _, color in placed.paint or {} do
			if not seen[color] and not ColorLocks.isOpen(color, progress) then
				seen[color] = true
				table.insert(problems, `You don't have the color {Paint.palette[color].name} yet`)
			end
		end
	end
	return problems
end

-- The same build without the colors the player doesn't have yet.
function ColorLocks.strip(build: BuildRules.Build, progress: Progress): BuildRules.Build
	local changed = table.clone(build)
	for index, placed in build do
		if placed.paint and not ColorLocks.allOpen(placed.paint, progress) then
			local part = table.clone(placed)
			local coat: Paint.Coat = {}
			for channel, color in placed.paint do
				coat[channel] = if ColorLocks.isOpen(color, progress) then color else 0
			end
			part.paint = coat
			changed[index] = part
		end
	end
	return changed
end

return ColorLocks
