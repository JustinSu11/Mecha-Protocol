--!strict
-- Keeps count of what each mech does in a match, and shows its score to its pilot.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local Rewards = require(ReplicatedStorage.Shared.Rewards)

local Fights = {}

local fights: { [Model]: Rewards.Fight } = {}
local kills: { [Model]: { Achievements.Kill } } = {}
-- The same count, but only against players' mechs. The weekly leaderboard uses it.
local ranked: { [Model]: Rewards.Fight } = {}
-- The bots' mechs, which the leaderboard leaves out. This isn't an attribute, because players' devices could read it.
local unranked: { [Model]: boolean } = {}

local function show(mech: Model, fight: Rewards.Fight)
	mech:SetAttribute("Score", Rewards.score(fight))
	mech:SetAttribute("Dealt", math.floor(fight.damage))
	mech:SetAttribute("Kills", #fight.targetPower)
end

-- Call for a bot's mech.
function Fights.unrank(mech: Model)
	unranked[mech] = true
end

-- Starts counting for a mech. Damage dealt by any other mech isn't counted.
function Fights.begin(mech: Model)
	local power = mech:GetAttribute("Power")
	assert(typeof(power) == "number", "Missing mech attribute Power")
	local fight: Rewards.Fight = { power = power, damage = 0, targetPower = {}, won = false }
	fights[mech] = fight
	ranked[mech] = { power = power, damage = 0, targetPower = {}, won = false }
	kills[mech] = {}
	show(mech, fight)
end

-- `destroyed` is the full Power of the target, if this hit destroyed it.
function Fights.record(attacker: Model, target: Model, dealt: number, means: Achievements.Means, destroyed: number?)
	local fight = fights[attacker]
	if not fight then
		return
	end
	fight.damage += dealt
	if destroyed then
		table.insert(fight.targetPower, destroyed)
		table.insert(kills[attacker], { targetPower = destroyed, means = means })
	end
	if not unranked[target] then
		local counted = ranked[attacker]
		counted.damage += dealt
		if destroyed then
			table.insert(counted.targetPower, destroyed)
		end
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

-- The score against other players, for the weekly leaderboard.
function Fights.rankedScore(mech: Model): number
	local fight = ranked[mech]
	return if fight then Rewards.score(fight) else 0
end

-- What the mech's player earned, without the Scrap they still hold.
function Fights.payout(mech: Model, won: boolean): Rewards.Payout
	local fight = fights[mech]
	if not fight then
		return { scrap = 0, xp = 0 }
	end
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
	table.clear(ranked)
	table.clear(unranked)
end

return Fights
