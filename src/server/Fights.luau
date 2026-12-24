--!strict
-- Keeps count of what each mech does in a match, and shows its score to its pilot.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local BestStat = require(ReplicatedStorage.Shared.BestStat)
local Rewards = require(ReplicatedStorage.Shared.Rewards)

local Fights = {}

local fights: { [Model]: Rewards.Fight } = {}
local kills: { [Model]: { Achievements.Kill } } = {}
-- The same count, but only against players' mechs. The weekly leaderboard uses it.
local ranked: { [Model]: Rewards.Fight } = {}
-- The bots' mechs, which the leaderboard leaves out. This isn't an attribute, because players' devices could read it.
local unranked: { [Model]: boolean } = {}
-- What else a mech did, for the best stat. `fell` is when it was gone.
-- `since` is when its time starts.
type Tally = { parts: number, longest: number, scrap: number, repaired: number, since: number, fell: number? }
local tallies: { [Model]: Tally } = {}
-- One start for all who were there from the start, so those who are still standing lived equally long.
local began: number? = nil

local function show(mech: Model, fight: Rewards.Fight)
	mech:SetAttribute("Score", Rewards.score(fight))
	mech:SetAttribute("Dealt", math.floor(fight.damage))
	mech:SetAttribute("Kills", #fight.targetPower)
end

-- Call for a bot's mech.
function Fights.unrank(mech: Model)
	unranked[mech] = true
end

-- Starts counting for a mech. Damage dealt by any other mech isn't counted. The time of one that comes late, with
-- `isLate`, starts now.
function Fights.begin(mech: Model, isLate: boolean?)
	local power = mech:GetAttribute("Power")
	assert(typeof(power) == "number", "Missing mech attribute Power")
	local fight: Rewards.Fight = { power = power, damage = 0, targetPower = {}, won = false }
	fights[mech] = fight
	ranked[mech] = { power = power, damage = 0, targetPower = {}, won = false }
	kills[mech] = {}
	local now = os.clock()
	local since = now
	if not isLate then
		since = began or now
		began = since
	end
	tallies[mech] = { parts = 0, longest = 0, scrap = 0, repaired = 0, since = since }
	show(mech, fight)
end

-- `destroyed` is the full Power of the target, if this hit destroyed it. `broke` is how many parts it broke off, and
-- `reach` how far away the part it hit was, in studs.
function Fights.record(
	attacker: Model,
	target: Model,
	dealt: number,
	means: Achievements.Means,
	destroyed: number?,
	broke: number?,
	reach: number?
)
	local fight = fights[attacker]
	if not fight then
		return
	end
	fight.damage += dealt
	local tally = tallies[attacker]
	tally.parts += broke or 0
	if dealt > 0 then
		tally.longest = math.max(tally.longest, reach or 0)
	end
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

-- Scrap the mech picked up in the arena.
function Fights.loot(mech: Model, scrap: number)
	local tally = tallies[mech]
	if tally then
		tally.scrap += scrap
	end
end

-- Health the mech gave back to a squadmate.
function Fights.mended(mech: Model, health: number)
	local tally = tallies[mech]
	if tally then
		tally.repaired += health
	end
end

-- Call all through the fight. Notes which mechs are gone, because that is as long as they lived.
function Fights.tick()
	local now = os.clock()
	for mech, tally in tallies do
		if not tally.fell and not mech.Parent then
			tally.fell = now
		end
	end
end

-- The mech's numbers for the best stat, and those of everyone else in the match. Nothing if it didn't fight.
function Fights.stats(mech: Model): (BestStat.Stats?, { BestStat.Stats })
	local others: { BestStat.Stats } = {}
	local own = tallies[mech]
	if not own then
		return nil, others
	end
	Fights.tick()
	local now = os.clock()
	local function read(of: Model, tally: Tally): BestStat.Stats
		local fight = fights[of]
		return {
			damage = math.floor(fight.damage),
			kills = #fight.targetPower,
			parts = tally.parts,
			longest = math.floor(tally.longest),
			repaired = math.floor(tally.repaired),
			scrap = math.floor(tally.scrap),
			survived = math.floor((tally.fell or now) - tally.since),
		}
	end
	local mine = read(mech, own)
	for other, tally in tallies do
		if other ~= mech then
			local theirs = read(other, tally)
			-- Of two who started together, whoever still stands outlives someone who is out, also when both round to the same
			-- second.
			local together = own.since == tally.since
			if together and own.fell and not tally.fell then
				theirs.survived = math.max(theirs.survived, mine.survived + 1)
			elseif together and tally.fell and not own.fell then
				theirs.survived = math.min(theirs.survived, mine.survived - 1)
			end
			table.insert(others, theirs)
		end
	end
	return mine, others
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

-- Drops everything counted for a mech, for a bot that was sent off. A bot's mech stays off the leaderboard, so a shot
-- that still lands on it counts for nothing there.
function Fights.forget(mech: Model)
	fights[mech] = nil
	kills[mech] = nil
	ranked[mech] = nil
	tallies[mech] = nil
end

-- Forgets the last match.
function Fights.clear()
	table.clear(fights)
	table.clear(kills)
	table.clear(ranked)
	table.clear(unranked)
	table.clear(tallies)
	began = nil
end

return Fights
