--!strict
-- Server boosts: one player pays Robux, and everyone in that server gets more Scrap or XP from match rewards for a while.
-- Scrap looted in the arena is never boosted, so a boost can't buy a win. See "Server boosts" in docs/DESIGN.md.
local Rewards = require("./Rewards")

local ServerBoost = {}

export type Kind = "Scrap" | "XP"

ServerBoost.KINDS = { "Scrap", "XP" } :: { Kind }
-- How long one purchase lasts, in seconds. Buying again adds this much to the time that is left.
ServerBoost.LASTS = 30 * 60
ServerBoost.MULTIPLIER = 2
-- The attribute on ReplicatedStorage that holds when a boost ends, in seconds as given by os.time.
function ServerBoost.attribute(kind: Kind): string
	return `Boost{kind}Ends`
end

-- When a boost ends after one more purchase. `endsAt` is when it ends now, if it is on.
function ServerBoost.extend(endsAt: number?, now: number): number
	return math.max(endsAt or 0, now) + ServerBoost.LASTS
end

function ServerBoost.isOn(endsAt: number?, now: number): boolean
	return endsAt ~= nil and endsAt > now
end

-- When a boost ends for a player who has two of them: the one of the server they are on, and their own, which came along
-- from another server. Both come from attributes, so anything but a number counts as none.
function ServerBoost.later(server: unknown, own: unknown): number?
	local first = if type(server) == "number" then server else nil
	local second = if type(own) == "number" then own else nil
	return if first and second then math.max(first, second) else first or second
end

-- The seconds a boost has left, never below 0.
function ServerBoost.left(endsAt: number?, now: number): number
	return if endsAt then math.max(0, math.floor(endsAt - now)) else 0
end

-- A match's normal pay with the boosts that are on. `ends` maps a kind to when it ends.
function ServerBoost.apply(payout: Rewards.Payout, ends: { [Kind]: number }, now: number): Rewards.Payout
	local scrapTimes = if ServerBoost.isOn(ends.Scrap, now) then ServerBoost.MULTIPLIER else 1
	local xpTimes = if ServerBoost.isOn(ends.XP, now) then ServerBoost.MULTIPLIER else 1
	return { scrap = payout.scrap * scrapTimes, xp = payout.xp * xpTimes }
end

return ServerBoost
