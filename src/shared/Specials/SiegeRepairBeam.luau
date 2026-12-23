--!strict
-- Blacksmith: the two bellows breathe into the furnace, flames lick out of its window over coals with a dark crust, smoke rises
-- from the grate, and a drop of liquid steel swells on the spout and falls.
local SceneTools = require("../SceneTools")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 1, -y * 1 }
end
local TIP = at(1.12, 9.3, -0.95)
local BREATHS = 32
-- From 0 when the bellows are open to 1 when they are shut.
local function shut(now: number, late: number): number
	return 0.5 - 0.5 * math.cos(turns(now, BREATHS) - late)
end

local scene = SceneTools.scene("SiegeRepairBeam", {
	hot = { 255, 226, 140 },
	warm = { 255, 160, 40 },
	core = { 255, 96, 8 },
	red = { 214, 40, 6 },
	smoke = { 112, 96, 90 },
}, function(name, now)
	local way = 0.5 * shut(now, 0)
	return 0, if name == "Upper" then -way else way, 0, 0, 0, 0
end, function(now)
	return 0.86 + 0.2 * shut(now, 0.7) + 0.04 * wave(now, 173, 1)
end)
scene.bones = { Upper = { at = at(-0.15, -6.5, 1.8) }, Lower = { at = at(-0.15, -6.5, -1.8) } }
scene.meshes = { ["Body_Secondary.LampA"] = "Upper", ["Body_Secondary.LampB"] = "Lower" }

local function flames(y: number, z: number, rate: number, big: number)
	local made = motes(at(2.0, y, z), "core", rate, { 1.6, 2.6 }, 12, "Top")
	made.name, made.picture, made.color = "Flame", "Puff", "warm"
	made.size, made.lasts, made.clear = { big, 0.2 }, { 0.5, 0.9 }, 0.45
	made.covers, made.light = true, true
	return made
end
local smoke = SceneTools.puffs("Smoke", at(0.3, 0.3, 2.8), "smoke", 2, { 0.7, 2.4 }, 0.8, { 0.8, 1.4 }, 14, "Top")
local swell = halo(TIP, "hot", 0.9, 0.05)
swell.name = "Drop"
local fall = motes(TIP, "warm", 0.4, { 0.2, 0.2 }, 0, "Bottom", { 0, -10, 0 })
fall.name, fall.size, fall.lasts, fall.clear = "Fall", { 0.5, 0.75 }, { 0.8, 0.8 }, 0
fall.covers, fall.light = true, true
local sparks = motes(TIP, "hot", 6, { 2, 4.5 }, 75, "Top", { 0, -10, 0 })
sparks.size, sparks.lasts, sparks.clear = { 0.3, 0.1 }, { 0.6, 1 }, 0
local leap = motes(at(2.4, 0.3, -0.3), "warm", 5, { 1.2, 2.4 }, 45, "Top", { 0, -3.2, 0 })
leap.size, leap.lasts, leap.clear = { 0.25, 0.1 }, { 0.8, 1.4 }, 0
scene.air = {
	halo(at(3.0, 0.3, -0.2), "core", 4.4, 0.78),
	halo(at(2.5, 5.25, 0), "warm", 3.4, 0.82),
	halo(TIP, "warm", 2.8, 0.35),
	halo(at(2.6, 0.2, -0.6), "warm", 2, 0.62),
	halo(at(2.5, 0.3, -0.9), "hot", 0.9, 0.45),
	halo(at(0.3, 0.3, 2.9), "core", 3, 0.75),
	swell,
	fall,
	sparks,
	leap,
	smoke,
	flames(-0.6, -0.9, 4, 1.1),
	flames(0.6, -0.7, 5, 1.3),
	flames(1.3, -1, 4, 0.7),
}
scene.lamps = {
	{ at = at(4.2, 1.5, 0), color = "core", reach = 13, bright = 2.4, beats = true },
	{ at = at(1.3, 9.3, -1.6), color = "warm", reach = 7, bright = 2 },
}
return scene
