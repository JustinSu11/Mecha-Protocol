--!strict
-- How strongly the screen reacts in a fight: a red flash when the player's mech is hit, and a slow pulse while it is
-- close to exploding. Strengths go from 0, nothing, to 1, solid red, and never get close to solid.
local Damage = require("./Damage")

local FightFeel = {}

-- The pulse starts when this share of the mech's Power is left.
FightFeel.DANGER = 0.4
-- Seconds a flash takes to fade from its strongest.
local FADE = 0.6
local WEAKEST_FLASH, STRONGEST_FLASH = 0.25, 0.7
local PULSE, PULSE_SWING = 0.12, 0.12
-- Pulses a second.
local PULSE_RATE = 0.8

-- The flash for losing `lost` of the mech's Power in one hit, as a share from 0 to 1. A scratch still shows.
function FightFeel.flash(lost: number): number
	if lost <= 0 then
		return 0
	end
	return math.clamp(WEAKEST_FLASH + lost * 3, WEAKEST_FLASH, STRONGEST_FLASH)
end

-- What is left of a flash after `seconds`.
function FightFeel.fade(strength: number, seconds: number): number
	return math.max(0, strength - seconds * STRONGEST_FLASH / FADE)
end

-- The pulse at `seconds` on any running clock, for a mech with `powerLeft` of its Power. Nothing while the mech is
-- healthy, or once it has exploded.
function FightFeel.pulse(powerLeft: number, seconds: number): number
	if powerLeft > FightFeel.DANGER or powerLeft <= Damage.EXPLODES_AT then
		return 0
	end
	local wave = 0.5 + 0.5 * math.sin(seconds * PULSE_RATE * 2 * math.pi)
	return PULSE + PULSE_SWING * wave
end

return FightFeel
