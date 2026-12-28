--!strict
-- Machine guns spread while the trigger is held, as in Robocraft, where holding fire "increases the size of the
-- reticle, resulting in a large decrease of accuracy" and tap-firing stays on target. "Heat" counts the seconds of
-- fire without a pause: it reaches its top after RISE seconds and settles back to nothing in SETTLE seconds once the
-- guns stop. MOST and RISE are from Robocraft's last version, of November 2023. The rest is Claude's choice.
local Bloom = {}

-- The kind of gun that spreads.
Bloom.JOB = "MachineGun"
-- In degrees off the aim, at full heat.
Bloom.MOST = 1.5
-- Seconds of fire to reach full spread.
Bloom.RISE = 1
-- Shots closer together than this, in seconds, count as one stream.
Bloom.GAP = 0.35
-- Seconds from full spread back to none, counted from the end of GAP.
Bloom.SETTLE = 0.5

-- The heat now, when the last shot left it at `heat` at time `at`.
function Bloom.heat(heat: number, at: number, now: number): number
	local quiet = now - at
	if quiet <= Bloom.GAP then
		return heat
	end
	return math.max(0, heat - (quiet - Bloom.GAP) * Bloom.RISE / Bloom.SETTLE)
end

-- The heat right after a shot at `now`.
function Bloom.shot(heat: number, at: number, now: number): number
	local quiet = now - at
	if quiet <= Bloom.GAP then
		return math.min(Bloom.RISE, heat + math.max(quiet, 0))
	end
	return Bloom.heat(heat, at, now)
end

-- How far, in degrees, a shot can land off the aim at this heat.
function Bloom.degrees(heat: number): number
	return Bloom.MOST * math.clamp(heat / Bloom.RISE, 0, 1)
end

-- The mech's spread in degrees now, from what the server keeps on it.
function Bloom.of(mech: Instance, now: number): number
	local heat, at = mech:GetAttribute("BloomHeat"), mech:GetAttribute("BloomAt")
	if typeof(heat) ~= "number" or typeof(at) ~= "number" then
		return 0
	end
	return Bloom.degrees(Bloom.heat(heat, at, now))
end

-- Writes down a machine-gun shot at `now`.
function Bloom.fired(mech: Instance, now: number)
	local heat, at = mech:GetAttribute("BloomHeat"), mech:GetAttribute("BloomAt")
	local was = if typeof(heat) == "number" and typeof(at) == "number" then Bloom.shot(heat, at, now) else 0
	mech:SetAttribute("BloomHeat", was)
	mech:SetAttribute("BloomAt", now)
end

return Bloom
