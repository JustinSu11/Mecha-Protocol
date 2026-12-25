--!strict
-- The rules of the ability key, without any Roblox objects. Times are in seconds, from any one clock.
local Energy = require("./Energy")
local Parts = require("./Parts")

local Ability = {}

-- How much of a blinking mech's height is checked for things in the way. The rest, at its feet, may pass over
-- low scrap and the slope of the ground.
Ability.BODY_SHARE = 0.7
-- A blink stops this many studs short of whatever is in its way.
Ability.GAP = 2

-- The ability of the first part in the list that has one. A valid build has at most one.
function Ability.of(ids: { string }): Parts.Ability?
	for _, id in ids do
		local part = Parts.list[id]
		if part and part.ability then
			return part.ability
		end
	end
	return nil
end

-- Whether a time that was set has passed. Nothing set means there is nothing to wait for.
function Ability.isOver(untilTime: number?, now: number): boolean
	return untilTime == nil or now >= untilTime
end

-- What players read for each ability.
local labels: { [string]: string } = { Blink = "Blink", Emp = "EMP", Cloak = "Cloak" }
Ability.LABELS = labels

-- Whole seconds until a time that was set, rounded up, so it never says 0 too early. 0 once it has passed.
function Ability.left(untilTime: number?, now: number): number
	return if untilTime then math.max(0, math.ceil(untilTime - now)) else 0
end

-- What is left of a cloak that is on, with `energy` in the mech's pool, for a part that lasts `lasts` seconds with a
-- full one: the whole seconds, rounded up, and the share of the pool from 0 to 1.
function Ability.cloakLeft(energy: number, lasts: number): (number, number)
	local share = math.clamp(energy / Energy.FULL, 0, 1)
	-- The server takes energy in small steps, whose sum can end a hair over a whole second.
	return math.ceil(share * lasts - 1e-6), share
end

-- How far a blink carries a mech. `blockedAt` is how far away the first thing in its way is, if anything is.
function Ability.jump(far: number, blockedAt: number?): number
	return if blockedAt then math.clamp(blockedAt - Ability.GAP, 0, far) else far
end

return Ability
