--!strict
-- How much brighter this player's screen gets while its camera is inside the hangar. The five skies light the whole
-- place at once, so a dark one also darkened the docks: in Studio the same dock averaged 108 of 255 on a clear sky and 40
-- on Floodlit night. Justin said on 2026-12-21 that the garage is too dark overall. The numbers are Claude's choice.
local IndoorLight = {}

-- The light that reaches every corner of the hangar, the same on every sky.
IndoorLight.AMBIENT = Color3.fromRGB(112, 108, 102)
-- How long the change takes when the camera goes in or out, in seconds.
IndoorLight.FADE = 0.6
-- A camera higher than this above the hangar floor is over the roof, in studs.
IndoorLight.ROOF = 235

-- What evens out the rest, in stops: 1 doubles the light, and -1 halves it.
local STOPS = {
	clear = -0.3,
	cloudy = 0.6,
	toxicpall = 0.7,
	rustsunset = 0.9,
	floodlitnight = 1.4,
}

-- `sky` is the name of the preset, however it is spaced or capitalized. An unknown sky changes nothing.
function IndoorLight.stops(sky: string): number
	local key = string.lower((string.gsub(sky, "%A", "")))
	return STOPS[key] or 0
end

-- `offset` is the camera's place seen from the middle of the arena floor, and `apothem` the distance from there to the
-- hangar ring's inner wall.
function IndoorLight.isInside(offset: Vector3, apothem: number): boolean
	return offset.Y < IndoorLight.ROOF and math.sqrt(offset.X ^ 2 + offset.Z ^ 2) > apothem
end

-- Moves `blend` (0 outside, 1 inside) toward where the camera is now.
function IndoorLight.step(blend: number, inside: boolean, seconds: number): number
	local change = seconds / IndoorLight.FADE
	return math.clamp(blend + (if inside then change else -change), 0, 1)
end

return IndoorLight
