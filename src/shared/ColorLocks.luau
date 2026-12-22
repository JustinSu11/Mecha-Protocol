--!strict
-- Which paint colors and finishes a player has. Earned ones follow from their level and what they did in matches. Bought
-- ones are in `extras` of their save.
local Achievements = require("./Achievements")
local BuildRules = require("./BuildRules")
local Paint = require("./Paint")
local Textures = require("./Textures")

local ColorLocks = {}

-- `feats` counts what the player did in matches. See Achievements. `extras` has what they bought, as Products.key names it.
export type Progress = { level: number, feats: { [string]: number }, extras: { [string]: number }? }

local function owns(key: string, progress: Progress): boolean
	return progress.extras ~= nil and (progress.extras[key] or 0) > 0
end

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
	if entry.pack and not owns(`Palette{entry.pack}`, progress) then
		return false
	end
	return progress.level >= (entry.level or 1)
end

-- Whether the builder shows a color. Ones from the shop only appear once the player has them.
function ColorLocks.isListed(color: number, progress: Progress): boolean
	local entry = Paint.palette[color]
	return entry ~= nil and (entry.pack == nil or ColorLocks.isOpen(color, progress))
end

-- `finish` is a position in Paint.FINISHES or a texture. 0 means the part's own look, which is always allowed. Textures are free.
function ColorLocks.hasFinish(finish: number, progress: Progress): boolean
	return finish <= Paint.FREE_FINISHES
		or Textures.get(finish) ~= nil
		or owns(`Finish{Paint.FINISHES[finish]}`, progress)
end

-- How to get a color, or nothing if everyone has it.
function ColorLocks.describe(color: number): string?
	local entry = Paint.palette[color]
	local item = entry and entry.achievement and Achievements.get(entry.achievement)
	if item then
		return `Achievement: {item.name}`
	end
	for _, pack in Paint.packs do
		if entry and entry.pack == pack.id then
			if pack.limited then
				return `Limited: {pack.name}`
			end
			return if pack.season then `Season {pack.season}: {pack.name}` else `Shop: {pack.name}`
		end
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

-- One line for each color and finish in a build that the player doesn't have yet.
function ColorLocks.problems(build: BuildRules.Build, progress: Progress): { string }
	local problems: { string } = {}
	local seen: { [number]: boolean } = {}
	local seenFinish: { [number]: boolean } = {}
	for _, placed in build do
		local finish = placed.finish
		if finish and not seenFinish[finish] and not ColorLocks.hasFinish(finish, progress) then
			seenFinish[finish] = true
			table.insert(problems, `You don't have the finish {Paint.FINISHES[finish]} yet`)
		end
		for _, color in placed.paint or {} do
			if not seen[color] and not ColorLocks.isOpen(color, progress) then
				seen[color] = true
				table.insert(problems, `You don't have the color {Paint.palette[color].name} yet`)
			end
		end
	end
	return problems
end

-- The same build without the colors and finishes the player doesn't have yet.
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
		if placed.finish and not ColorLocks.hasFinish(placed.finish, progress) then
			local part = table.clone(changed[index])
			part.finish = nil
			changed[index] = part
		end
	end
	return changed
end

return ColorLocks
