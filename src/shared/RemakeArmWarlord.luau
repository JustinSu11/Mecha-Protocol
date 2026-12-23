--!strict
-- The effect of the punching arm Warlord's Fist, in the format of `RemakeScenes`. The numbers are Claude's choices, taken from the
-- approved preview: a green ember sleeps in the cage on the back of the hand and breathes slowly, and green breath and motes rise
-- from the cage and from the grate over the coals of the forearm.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- The middle of the cage on the hand, and the grate on the forearm.
local CAGE = { 5.4, -26.9, -1.7 }
local GRATE = { 4.4, -3.3, -1.8 }

-- One breath of the ember, a little over five seconds long.
local function breath(now: number): number
	return 0.5 + 0.5 * wave(now, 22)
end

local warlord = scene("WarlordFist", {
	hot = { 196, 255, 110 },
	warm = { 100, 235, 40 },
	core = { 44, 190, 24 },
	breath = { 72, 190, 44 },
}, function(_name, now)
	-- The ember swells out toward the bars and rolls a little in its sleep.
	return 0.5 * wave(now, 22), 0, 0, 0.1 * wave(now, 22, 1.2), 0, 0
end, function(now)
	return 0.82 + 0.3 * breath(now)
end)
warlord.hangs = "Hand"
warlord.bones = { HaloB = { at = { CAGE[1], CAGE[2], CAGE[3] } } }
warlord.meshes = { ["Body_Glow.HaloB"] = "HaloB" }

local function on(piece: string, air: ShowpieceKit.Air): ShowpieceKit.Air
	air.hangs, air.light = piece, true
	return air
end

local smoke = puffs("Breath", { 10.6, -26, -1.7 }, "breath", 3, { 3, 8 }, 0.3, { 0.6, 1.2 }, 55, "Right", { 0, 1.1, 0 })
smoke.shines, smoke.covers = true, true
local seep = puffs("Seep", { 5, -3, -2.6 }, "breath", 1.6, { 2.4, 6 }, 0.4, { 0.5, 1 }, 40, "Right", { 0, 1.1, 0 })
seep.shines, seep.covers = true, true
local sparks = motes({ 10.4, -26, -1.7 }, "hot", 3.6, { 0.4, 1.4 }, 75, "Top", { 0, 0.7, 0 })
sparks.size = { 1.2, 0.4 }
local rising = motes({ 5.6, -2.6, -3 }, "hot", 1.5, { 0.4, 1.2 }, 60, "Top", { 0, 0.7, 0 })
rising.size = { 0.9, 0.3 }

-- The wide soft light around the cage swells with each breath.
local wide = halo({ 11.4, CAGE[2], CAGE[3] }, "core", 17, 0.55)
local heart = halo({ 10.6, CAGE[2] + 0.4, CAGE[3] }, "warm", 7.5, 0.6)

warlord.air = {
	on("Hand", wide),
	on("Hand", heart),
	on("Hand", smoke),
	on("Hand", sparks),
	on("Fore", halo({ GRATE[1] + 1.4, GRATE[2], GRATE[3] - 1.6 }, "core", 10, 0.65)),
	on("Fore", seep),
	on("Fore", rising),
	on("Upper", halo({ 13, 33.4, 3 }, "warm", 3.2, 0.72)),
}
warlord.lamps = {
	{ hangs = "Hand", at = { 12.6, -25.5, -3.5 }, color = "warm", reach = 12, bright = 1.7, beats = true },
	{ hangs = "Fore", at = { 7.5, -3, -5.5 }, color = "warm", reach = 9, bright = 1, beats = true },
}

return { warlord }
