--!strict
-- Keeps count of what each mech does in a match, and shows its score to its pilot.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local Rewards = require(ReplicatedStorage.Shared.Rewards)

local Fights = {}

local fights: { [Model]: Rewards.Fight } = {}
local kills: { [Model]: { Achievements.Kill } } = {}

local function show(mech: Model, fight: Rewards.Fight)
	mech:SetAttribute("Score", Rewards.score(fight))
	mech:SetAttribute("Dealt", math.floor(fight.damage))
end

-- Starts counting for a mech. Damage dealt by any other mech isn't counted.
function Fights.begin(mech: Model)
	local power = mech:GetAttribute("Power")
	assert(typeof(power) == "number", "Missing mech attribute Power")
	local fight: Rewards.Fight = { power = power, damage = 0, targetPower = {}, squadsBeaten = 0, won = false }
	fights[mech] = fight
	kills[mech] = {}
	show(mech, fight)
end

-- `destroyed` is the full Power of the target, if this hit destroyed it.
function Fights.record(attacker: Model, dealt: number, means: Achievements.Means, destroyed: number?)
	local fight = fights[attacker]
	if not fight then
		return
	end
	fight.damage += dealt
	if destroyed then
		table.insert(fight.targetPower, destroyed)
		table.insert(kills[attacker], { targetPower = destroyed, means = means })
	end
	show(attacker, fight)
end

-- Standing still doesn't count as fighting.
function Fights.dealtDamage(mech: Model): boolean
	local fight = fights[mech]
	return fight ~= nil and fight.damage > 0
end

function Fights.score(mech: Model): number
	local fight = fights[mech]
	return if fight then Rewards.score(fight) else 0
end

-- What the mech's player earned, without the Scrap they looted.
function Fights.payout(mech: Model, squadsBeaten: number, won: boolean): Rewards.Payout
	local fight = fights[mech]
	if not fight then
		return { scrap = 0, xp = 0 }
	end
	fight.squadsBeaten = squadsBeaten
	fight.won = won
	return Rewards.payout(fight)
end

-- What the mech did, for its player's achievements.
function Fights.feats(mech: Model, won: boolean): Achievements.Match?
	local fight = fights[mech]
	return if fight then { power = fight.power, damage = fight.damage, kills = kills[mech], won = won } else nil
end

-- Forgets the last match.
function Fights.clear()
	table.clear(fights)
	table.clear(kills)
end

return Fights
