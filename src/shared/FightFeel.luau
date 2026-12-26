--!strict
-- How strongly the screen reacts in a fight: a red flash when the player's mech is hit, and a slow pulse while it is
-- close to exploding. Strengths go from 0, nothing, to 1, solid red, and never get close to solid.
local Damage = require("./Damage")
local FirstFight = require("./FirstFight")
local UiText = require("./UiText")
local WeaponPick = require("./WeaponPick")

local FightFeel = {}

-- How big the line under the crosshair is, in pixels.
FightFeel.STATUS = { width = 180, height = 20 }
-- From the aim spot to that line.
local STATUS_AT = 34
-- Seconds that line says what a kill repaired.
local HEALED_FOR = 2.5
-- Pixels between the line about lost guns and the weapon buttons beside it.
local LOST_BESIDE = 6
-- How many seconds the line about a lost gun waits for a repair.
local LOST_WAITS = 0.3

-- The pulse starts when this share of the mech's Power is left.
FightFeel.DANGER = 0.4
-- Seconds a flash takes to fade from its strongest.
local FADE = 0.6
-- Seconds after a hit in which a flash stays at least at its weakest. Hits that come quicker than this, such as a
-- machine gun's, make one steady glow and don't blink. Two mechs that lean on each other trade a hit every half second.
local HOLD = 0.55
local WEAKEST_FLASH, STRONGEST_FLASH = 0.25, 0.7
local PULSE, PULSE_SWING = 0.12, 0.12
-- Pulses a second.
local PULSE_RATE = 0.8

-- The flash for a hit that took `lost` of the mech's Power or of its whole health, as a share from 0 to 1. A scratch
-- still shows.
function FightFeel.flash(lost: number): number
	if lost <= 0 then
		return 0
	end
	return math.clamp(WEAKEST_FLASH + lost * 3, WEAKEST_FLASH, STRONGEST_FLASH)
end

-- What is left of a flash after `seconds`, when the last hit was `sinceHit` seconds ago.
function FightFeel.fade(strength: number, seconds: number, sinceHit: number): number
	local least = if sinceHit < HOLD then math.min(strength, WEAKEST_FLASH) else 0
	return math.max(least, strength - seconds * STRONGEST_FLASH / FADE)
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

-- Counts those pulses: a new number each time one begins, or nothing while there is no pulse.
function FightFeel.beat(powerLeft: number, seconds: number): number?
	return if FightFeel.pulse(powerLeft, seconds) > 0 then math.floor(seconds * PULSE_RATE) else nil
end

-- What a pilot reads when guns broke off their mech. `lost` has the kind of each, and `left` is how many guns remain.
-- Without any left it says what they can still do: in a match only a kill or a squadmate repairs them, and out of a
-- practice arena they just drive. Many guns lost at once make one line, not one each. The first of them broke off `age`
-- seconds ago: a new player's first fight gives them back at once, and then the line would only flash.
function FightFeel.lostGuns(lost: { string }, left: number, isInMatch: boolean, age: number): string?
	if #lost == 0 or age < LOST_WAITS then
		return nil
	end
	local what = if #lost == 1 then `{string.upper(WeaponPick.label(lost[1]))} LOST` else `{#lost} GUNS LOST`
	if left > 0 then
		return what
	end
	return `{what}: NO GUNS LEFT\nRam them{if isInMatch
		then ", a kill repairs you"
		else ", or leave the arena to repair"}`
end

-- What a pilot reads for a moment after a kill gave their mech `health` back, `age` seconds ago.
function FightFeel.healed(health: number, age: number): string?
	return if health >= 1 and age < HEALED_FOR then `Kill repair +{UiText.number(math.floor(health))}` else nil
end

-- Where the line under the crosshair goes: the middle of its top edge, in pixels. `x` and `y` are the aim spot on a
-- screen of `width` by `height`. It stays on the screen, and goes above the crosshair when the bottom of the screen or
-- one of `buttons` is in the way.
function FightFeel.statusSpot(
	x: number,
	y: number,
	width: number,
	height: number,
	buttons: { FirstFight.Box }
): (number, number)
	local half, tall = FightFeel.STATUS.width / 2, FightFeel.STATUS.height
	local middle = math.max(half, math.min(x, width - half))
	local below, above = y + STATUS_AT, y - STATUS_AT - tall
	local blocked = below + tall > height
	for _, box in buttons do
		local beside = box.right <= middle - half or box.left >= middle + half
		blocked = blocked or not (beside or box.bottom <= below or box.top >= below + tall)
	end
	return middle, if blocked and above >= 0 then above else math.max(0, math.min(below, height - tall))
end

-- Which side of the crosshair a number goes: 1 for the right, or -1 for the left where one of `buttons` is in the way, as on
-- an upright phone. It starts `from` pixels beside `x` and fills `width` by the pixels from `top` to `bottom`.
function FightFeel.side(
	x: number,
	from: number,
	width: number,
	top: number,
	bottom: number,
	buttons: { FirstFight.Box }
): number
	for _, box in buttons do
		if box.left < x + from + width and box.right > x + from and box.top < bottom and box.bottom > top then
			return -1
		end
	end
	return 1
end

-- The middle of the line above the crosshair about lost guns, `width` by `height` pixels with its lower edge at `bottom`.
-- On a short phone the weapon buttons in `box` reach down to it, so it goes left of them.
function FightFeel.lostSpot(x: number, bottom: number, width: number, height: number, box: FirstFight.Box?): number
	local half = width / 2
	if
		not box
		or box.bottom <= bottom - height
		or box.top >= bottom
		or box.left >= x + half
		or box.right <= x - half
	then
		return x
	end
	return math.max(half, box.left - LOST_BESIDE - half)
end

return FightFeel
