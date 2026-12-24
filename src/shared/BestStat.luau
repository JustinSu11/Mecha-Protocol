--!strict
-- The one number from a match that the results show big, picked for each player, as Call of Duty Warzone does. Also
-- the best of each a player ever had, which the save keeps with their feats. See "Best stat" in docs/DESIGN.md.
local UiText = require("./UiText")

local BestStat = {}

-- A fighter's numbers in one match, by the ids below, as whole numbers. A missing one counts as 0.
export type Stats = { [string]: number }
-- `title` and `note` are what the screen says, such as "2,140 DAMAGE" and "Most in the match".
export type Pick = { id: string, value: number, title: string, note: string }

-- A dead tie goes to the one that comes first here. `survived` is in seconds and `longest` in studs.
BestStat.ids = { "damage", "kills", "parts", "longest", "repaired", "scrap", "survived" }

-- Living longer than others only counts for the first few, so it doesn't win in every match.
local SURVIVAL_PLACES = 3

local function key(id: string): string
	return "Best" .. string.upper(string.sub(id, 1, 1)) .. string.sub(id, 2)
end

local function counted(amount: number, one: string, many: string): string
	return `{UiText.number(amount)} {if amount == 1 then one else many}`
end

local function title(id: string, value: number): string
	if id == "damage" then
		return `{UiText.number(value)} DAMAGE`
	elseif id == "kills" then
		return counted(value, "MECH DESTROYED", "MECHS DESTROYED")
	elseif id == "parts" then
		return counted(value, "PART BROKEN OFF", "PARTS BROKEN OFF")
	elseif id == "longest" then
		return `{UiText.number(value)} STUD HIT`
	elseif id == "repaired" then
		return `{UiText.number(value)} HEALTH REPAIRED`
	elseif id == "scrap" then
		return `{UiText.number(value)} SCRAP COLLECTED`
	end
	return string.format("%d:%02d SURVIVED", value // 60, value % 60)
end

-- Such as "5th".
function BestStat.ordinal(place: number): string
	local last, two = place % 10, place % 100
	local ending = if two >= 11 and two <= 13
		then "th"
		elseif last == 1 then "st"
		elseif last == 2 then "nd"
		elseif last == 3 then "rd"
		else "th"
	return `{place}{ending}`
end

-- The player's best numbers so far, out of their save's feats.
function BestStat.bests(feats: { [string]: number }): Stats
	local bests: Stats = {}
	for _, id in BestStat.ids do
		bests[id] = feats[key(id)]
	end
	return bests
end

-- Writes down every number that beats the best one so far.
function BestStat.keep(feats: { [string]: number }, mine: Stats)
	for _, id in BestStat.ids do
		local value = mine[id] or 0
		if value > (feats[key(id)] or 0) then
			feats[key(id)] = value
		end
	end
end

-- `others` is every other fighter in the match, bots too, and `bests` this player's best numbers from before it.
-- Nothing if they have no number above 0 that is worth showing.
function BestStat.pick(mine: Stats, others: { Stats }, bests: Stats): Pick?
	local picked: Pick? = nil
	-- Lower is better for the tier and the place, higher for how far above the match's average it is.
	local bestTier, bestPlace, bestAbove = math.huge, math.huge, 0
	for _, id in BestStat.ids do
		local value = mine[id] or 0
		if value <= 0 then
			continue
		end
		local higher, level, total = 0, 0, value
		for _, other in others do
			local theirs = other[id] or 0
			total += theirs
			if theirs > value then
				higher += 1
			elseif theirs == value then
				level += 1
			end
		end
		if id == "survived" and higher + level >= SURVIVAL_PLACES then
			continue
		end
		local place = higher + 1
		local above = value / (total / (#others + 1))
		local tier: number, note: string
		if place == 1 and level == 0 then
			tier, note = 1, "Most in the match"
		elseif place == 1 then
			tier, note = 2, "Tied for most in the match"
		elseif value > (bests[id] or 0) then
			tier, note = 3, "Your best yet"
		else
			tier, note = 4, `{BestStat.ordinal(place)} of {#others + 1}`
		end
		local isBetter = tier < bestTier
			or (tier == bestTier and place < bestPlace)
			or (tier == bestTier and place == bestPlace and above > bestAbove)
		if isBetter then
			bestTier, bestPlace, bestAbove = tier, place, above
			picked = { id = id, value = value, title = title(id, value), note = note }
		end
	end
	return picked
end

return BestStat
