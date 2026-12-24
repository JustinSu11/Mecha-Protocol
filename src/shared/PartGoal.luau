--!strict
-- The one part a player works toward: how far their Scrap is, and when the wish is done. Only parts Scrap buys can be
-- picked, so the way there is always playing. See "A part to work toward" in docs/DESIGN.md.
local PartPrices = require("./PartPrices")
local Rewards = require("./Rewards")
local UiText = require("./UiText")

local PartGoal = {}

export type Progress = {
	-- From 0 to 1.
	share: number,
	-- The Scrap they still need.
	missing: number,
}
-- What of a save this reads and changes. `goalHad` is how many copies they had when they picked it.
export type Wish = { owned: { [string]: number }, goal: string?, goalHad: number? }

-- The decent fight of the pay table in the design: 4 minutes, 1,500 damage and 2 equal mechs destroyed, without the win.
local GOOD_FIGHT = Rewards.payout({
	power = 1,
	damage = 1500,
	support = 0,
	survived = 240,
	targetPower = { 1, 1 },
	won = false,
}).scrap

function PartGoal.canPick(id: string): boolean
	return PartPrices.buy(id) ~= nil
end

-- Nothing if Scrap doesn't buy the part, so no goal shows.
function PartGoal.progress(scrap: number, id: string): Progress?
	local price = PartPrices.buy(id)
	if not price then
		return nil
	end
	return { share = math.min(scrap / price, 1), missing = math.max(price - scrap, 0) }
end

function PartGoal.words(missing: number): string
	if missing <= 0 then
		return "Ready to buy"
	end
	local fights = math.ceil(missing / GOOD_FIGHT)
	return `{UiText.number(missing)} Scrap to go, about {fights} good {if fights == 1 then "fight" else "fights"}`
end

-- What the part's page offers: the button that picks it, or how far the player is once it is their goal.
export type Button = { isMine: boolean, share: number, words: string }
PartGoal.SAVE = "SAVE FOR THIS"

-- `goal` is the part the player saves for now. Nothing for a part that Scrap doesn't buy.
function PartGoal.button(id: string, goal: unknown, scrap: number): Button?
	local progress = PartGoal.progress(scrap, id)
	if not progress then
		return nil
	elseif goal ~= id then
		return { isMine = false, share = 0, words = PartGoal.SAVE }
	end
	return { isMine = true, share = progress.share, words = PartGoal.words(progress.missing) }
end

-- Picks a part, or none with "". False if it can't be picked.
function PartGoal.pick(save: Wish, id: string): boolean
	if id == "" then
		save.goal, save.goalHad = nil, nil
	elseif PartGoal.canPick(id) then
		save.goal, save.goalHad = id, save.owned[id] or 0
	else
		return false
	end
	return true
end

-- Call after parts came or went. More copies than before, bought or found, end the goal. After one was sold or fused,
-- the next one counts as more, so a goal never gets stuck.
function PartGoal.settle(save: Wish)
	local id, had = save.goal, save.goalHad
	if not id or not had then
		return
	end
	local has = save.owned[id] or 0
	if has > had then
		save.goal, save.goalHad = nil, nil
	else
		save.goalHad = has
	end
end

return PartGoal
