--!strict
-- How much brighter this player's screen gets while its camera is inside the hangar. Justin said on 2026-12-21 that the
-- garage is too dark overall, and on 2026-12-24 that the game should be lit like a casino floor. The numbers are Claude's
-- choice, tuned in Studio at the highest graphics quality.
local IndoorLight = {}

-- The light that reaches every corner of the hangar, the same on every sky.
IndoorLight.AMBIENT = Color3.fromRGB(255, 248, 236)
-- On top of the arena's exposure, in stops: 1 doubles the light, and -1 halves it.
IndoorLight.STOPS = 0.15
-- How long the change takes when the camera goes in or out, in seconds.
IndoorLight.FADE = 0.6
-- A camera higher than this above the hangar floor is over the roof, in studs.
IndoorLight.ROOF = 235
-- How far the hangar doors stand behind the arena's wall, in studs. The airlocks lie between the two. In there the
-- arena still has its own light, so the view through the window is what the pilot gets outside.
IndoorLight.DOORS = 156

-- The light in build mode, the same on every sky: a clear afternoon, with light from the sides too so a dark mech keeps
-- its shape. Danny's agent picked the outdoor ambient in Studio, where the inside corners of a black mech got lost.
IndoorLight.WORKSHOP = {
	ambient = Color3.fromRGB(120, 124, 132),
	outdoorAmbient = Color3.fromRGB(170, 174, 182),
	sun = 2.5,
	clock = 14.5,
	stops = 0.6,
}

-- `offset` is the camera's place seen from the middle of the arena floor, and `apothem` the distance from there to the
-- arena's wall.
function IndoorLight.isInside(offset: Vector3, apothem: number): boolean
	return offset.Y < IndoorLight.ROOF and math.sqrt(offset.X ^ 2 + offset.Z ^ 2) > apothem + IndoorLight.DOORS
end

-- Whether the view gets the hangar's light. `focus` is what the camera looks at, such as the mech. A mech that waits in an
-- airlock has its camera still behind the hangar door, but the pilot already looks out at the arena.
function IndoorLight.isIndoorView(camera: Vector3, focus: Vector3, apothem: number): boolean
	return IndoorLight.isInside(camera, apothem) and IndoorLight.isInside(focus, apothem)
end

-- Moves `blend` (0 outside, 1 inside) toward where the camera is now.
function IndoorLight.step(blend: number, inside: boolean, seconds: number): number
	local change = seconds / IndoorLight.FADE
	return math.clamp(blend + (if inside then change else -change), 0, 1)
end

return IndoorLight
