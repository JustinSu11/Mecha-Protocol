--!strict
-- Weightless Void, the Forbidden hover pad, in the format of `RemakeScenes`. A black hole with a sea hung over it: the accretion
-- disc (HaloA) turns slowly, water and light are drawn in, and the lighthouse shines into the hole. The numbers are Claude's
-- choices, taken from the approved preview.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, ray = SceneTools.halo, SceneTools.motes, SceneTools.ray

-- The middle of the black ball.
local EYE = { 0, -1.05, 0 }
local LAMP = { 6.8, -3.45, -1.38 }

local void = scene("ForbiddenHoverPad", {
	hot = { 255, 232, 196 },
	core = { 175, 120, 255 },
	violet = { 150, 80, 255 },
	magenta = { 236, 60, 200 },
	water = { 90, 220, 230 },
	warm = { 255, 164, 60 },
}, function(_, now)
	-- The outer ends of the spiral vanes trail.
	return 0, 0, 0, 0, -turns(now, 4), 0
end, function(now)
	return 0.94 + 0.06 * wave(now, 17)
end)
void.bones = { HaloA = { at = EYE } }
void.meshes = { ["Body_Glow.HaloA"] = "HaloA" }

-- The billboards sit in the middle of the black ball, which hides their middle. What is left is a soft light around it, outside
-- the bright rim that the model has.
local inward = motes(EYE, "core", 4, { 1.2, 1.8 }, 180, "Top")
inward.falls, inward.size = 7.5, { 0.7, 0.2 }
local drops = motes(EYE, "water", 2.5, { 1.2, 1.8 }, 180, "Top")
drops.falls, drops.size = 7, { 0.55, 0.15 }
-- A thicker picture than a halo's, so that enough of it shows past the ball.
local function corona(color: string, size: number, clear: number): ShowpieceKit.Air
	local made = halo(EYE, color, size, clear)
	made.name, made.picture, made.covers = "Corona", "Puff", false
	return made
end
void.air = {
	corona("hot", 6.8, 0.35),
	corona("magenta", 9.4, 0.35),
	halo(LAMP, "warm", 2.6, 0.3),
	halo({ -1.4, -1.57, -7.27 }, "warm", 1.8, 0.5),
	halo({ -8.07, -2.25, 0.53 }, "warm", 1.8, 0.5),
	halo({ -6.98, -2.18, 1.98 }, "warm", 1.8, 0.5),
	halo({ 1.3, -1.26, 7.69 }, "warm", 1.8, 0.5),
	inward,
	drops,
}

-- Threads of light that bend into the hole, one from each gap between the islands.
local threads: { ShowpieceKit.Band } = {}
void.bands = threads
for i = 0, 3 do
	local a = 2 * math.pi * i / 4 + 0.95
	local b = a + 1.9
	table.insert(threads, {
		name = "Thread",
		color = if i % 2 == 0 then "hot" else "core",
		from = { math.cos(a) * 7.2, -2.3, -math.sin(a) * 7.2 },
		to = { math.cos(b) * 2.8, -1.1, -math.sin(b) * 2.8 },
		out = { -math.sin(a) * 4, 0, -math.cos(a) * 4 },
		into = { -math.cos(b) * 3, 0, math.sin(b) * 3 },
		wide = { 0.15, 0.6 },
		clear = { 0.8, 0.15 },
		dots = 2,
		runs = 0.25,
		bright = 2,
		shines = 1,
	})
end

void.lines = { ray(LAMP, { 2.6, -1.6, -0.5 }, "warm", 0.8, 0.55, 1.5) }
void.lamps = {
	{ at = LAMP, color = "warm", reach = 7, bright = 2.5 },
	{ at = { 0, -3.8, 0 }, color = "violet", reach = 10, bright = 2.5, beats = true },
}

return { void } :: { ShowpieceKit.Scene }
