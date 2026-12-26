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

-- The bays for mechs of 33 cubes. They count once the whole ring has them, which the map says with
-- SoloYard.HangarMiddle. A sun shines into the player's own bay, so mechs and docks throw shadows in there too. It comes
-- straight through the roof, whose parts throw no shadow. "Make the hangar look AAA" tuned the values in Studio.
IndoorLight.GIANT = {
	ambient = Color3.fromRGB(168, 161, 151),
	sun = 2.3,
	-- How much the sky shows on metal, and how soft the shadows are. More of the sky gives the dark floor a teal shine.
	specular = 0.15,
	softness = 0.2,
	-- Where the sun stands, seen from the middle of a bay: along the hall, up, and away from the yard.
	toward = Vector3.new(0.55, 0.72, -0.42),
	roof = 440,
	-- This hangar is a place of its own: a ring around a yard under the open sky. How far the gates of its bays, its outer
	-- wall, and everything that belongs to it reach from the middle of the yard, in studs. The arenas start behind that.
	gates = 3575,
	wall = 4480,
	ends = 8100,
}
-- The sun stays where it is until the view has gone this far around the ring, in degrees. Then it moves to the bay there.
-- Two bays are 11.25 degrees apart, so a look into the next one never moves it.
local FOLLOWS = 22
-- How far the earth leans, in degrees. At noon, Roblox's sun stands straight above this latitude.
local EARTH_LEANS = 23.5

local function far(offset: Vector3): number
	return math.sqrt(offset.X ^ 2 + offset.Z ^ 2)
end

-- `offset` is the camera's place seen from the middle of the arena floor, and `apothem` the distance from there to the
-- arena's wall.
function IndoorLight.isInside(offset: Vector3, apothem: number): boolean
	return offset.Y < IndoorLight.ROOF and far(offset) > apothem + IndoorLight.DOORS
end

-- Whether the view gets the hangar's light. `focus` is what the camera looks at, such as the mech. A mech that waits in an
-- airlock has its camera still behind the hangar door, but the pilot already looks out at the arena.
function IndoorLight.isIndoorView(camera: Vector3, focus: Vector3, apothem: number): boolean
	return IndoorLight.isInside(camera, apothem) and IndoorLight.isInside(focus, apothem)
end

-- The same for the bays for mechs of 33 cubes, with both places seen from the middle of the yard. The camera of such a mech
-- rises above the roof of its bay and backs out through the wall behind it, and the bay has to stay lit then.
function IndoorLight.isGiantView(camera: Vector3, focus: Vector3): boolean
	local giant = IndoorLight.GIANT
	return far(camera) > giant.gates and far(focus) > giant.gates and far(focus) < giant.wall and focus.Y < giant.roof
end

-- Whether the view is anywhere in that hangar, in a bay or in the yard, and not in an arena.
function IndoorLight.isHome(focus: Vector3): boolean
	return far(focus) < IndoorLight.GIANT.ends
end

-- Which way the view lies from the middle of the yard, flat and one stud long.
function IndoorLight.outward(focus: Vector3): Vector3
	return if far(focus) > 1 then Vector3.new(focus.X, 0, focus.Z).Unit else Vector3.new(0, 0, 1)
end

-- The time of day and the latitude that put Roblox's sun there. `sun` points at it and is 1 long.
function IndoorLight.clockFor(sun: Vector3): (number, number)
	return math.atan2(sun.X, -sun.Y) * 12 / math.pi % 24, EARTH_LEANS + math.deg(math.asin(sun.Z))
end

-- The same for the sun that the bay wants. `outward` points from the middle of the yard to the bay.
function IndoorLight.sunOver(outward: Vector3): (number, number)
	local toward = IndoorLight.GIANT.toward
	local along = Vector3.new(outward.Z, 0, -outward.X)
	return IndoorLight.clockFor((along * toward.X + Vector3.new(0, toward.Y, 0) + outward * toward.Z).Unit)
end

-- The yard keeps the sun of the bay that the player came from, so nothing moves when they drive out through the open gate.
-- For a bay farther around the ring the sun goes out, moves and comes back, so no shadow sweeps over the floor. `share` is
-- how much of it shines, from 0 to 1. `over` is the bay it shines into and `goal` the one it should, as in `sunOver`.
function IndoorLight.moveSun(share: number, over: Vector3, goal: Vector3, seconds: number): (number, Vector3)
	local stays = over:Dot(goal) >= math.cos(math.rad(FOLLOWS))
	local change = 2 * seconds / IndoorLight.FADE
	share = math.clamp(share + (if stays then change else -change), 0, 1)
	return share, if share == 0 and not stays then goal else over
end

-- Moves `blend` (0 outside, 1 inside) toward where the camera is now.
function IndoorLight.step(blend: number, inside: boolean, seconds: number): number
	local change = seconds / IndoorLight.FADE
	return math.clamp(blend + (if inside then change else -change), 0, 1)
end

return IndoorLight
