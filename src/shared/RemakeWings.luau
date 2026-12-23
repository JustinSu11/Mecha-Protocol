--!strict
-- The effect of the God thruster, "Wings of Light", in the format of `RemakeScenes`. The numbers are Claude's choices, taken from
-- the approved look. The two wings of light (HaloA, HaloB) breathe slowly, one long soft jet leaves the nozzle, white gold at the
-- throat and pale blue at its end, soft light lies along the wings' trailing edges and small lights drift off them.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes

-- A soft tongue of light from the nozzle to where the jet ends.
local function jet(
	finish: number,
	color: string,
	near: number,
	far: number,
	clear: number,
	bright: number
): ShowpieceKit.Line
	return {
		from = { 0, 0, finish },
		to = { 0, 0, 3.4 },
		color = color,
		wide = far,
		spreads = near,
		bright = bright,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
	}
end

local function flame(name: string, color: string, size: { number }, clear: number, speed: number): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = { 0, 0, 3.8 },
		rate = 9,
		lasts = { 0.6, 0.85 },
		size = size,
		speed = { speed * 0.85, speed },
		spread = 3,
		to = "Back",
		shines = true,
		covers = true,
		light = name == "Flame",
	}
end

-- A wing turns about a line along the engine, through its hinge. 30 breaths in 120 seconds.
local BREATH, FLAP = 30, 0.06
local HINGE = 2.55

local wings = scene("GodThruster", {
	hot = { 255, 236, 184 },
	warm = { 255, 184, 60 },
	core = { 52, 118, 255 },
	deep = { 36, 66, 226 },
	pale = { 150, 196, 255 },
}, function(name, now)
	local side = if name == "HaloA" then 1 else -1
	return 0, 0, 0, 0, 0, side * FLAP * wave(now, BREATH)
end, function(now)
	return 0.94 + 0.06 * wave(now, BREATH) + 0.03 * wave(now, 101, 1)
end)
wings.bones = { HaloA = { at = { HINGE, 0, -1.2 } }, HaloB = { at = { -HINGE, 0, -1.2 } } }
wings.burns = "core"
wings.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }
wings.air = {
	flame("Flame", "core", { 5, 2.2 }, 0.4, 17),
	flame("Heart", "warm", { 2.8, 0.8 }, 0.55, 9),
	halo({ 0, 0, 3.4 }, "warm", 3.6, 0.8),
	halo({ 0, 0, 2.6 }, "hot", 1.8, 0.45),
	motes({ 0, 0, 6 }, "hot", 1, { 5, 9 }, 14, "Back"),
}
-- Where the trailing edge of a wing runs: how far out in the plane of the wing, and how far back.
local EDGE = { { 6.9, -8.8 }, { 5.3, -8.6 }, { 3.9, -5.8 } }
for _, side in { 1, -1 } do
	local bone = if side == 1 then "HaloA" else "HaloB"
	local function at(out: number, back: number): { number }
		local d = (out - 2.6) * 1.22
		return { side * (HINGE + d * 0.5), d * 0.866, -back }
	end
	for k, spot in EDGE do
		local soft = halo(at(spot[1], spot[2]), if k <= 2 then "core" else "pale", 3, 0.74, bone)
		soft.picture, soft.name = "Puff", "Edge"
		soft.light = k == 2
		table.insert(wings.air, soft)
	end
	-- Small feathers of light that come off the wing and sink.
	for _, spot in { { 5.8, -5 } } do
		local drift = motes(at(spot[1], spot[2]), "hot", 1, { 0.8, 1.8 }, 30, "Back", { 0, -0.7, 0 })
		drift.lasts, drift.size = { 2.6, 3.6 }, { 0.75, 0.3 }
		table.insert(wings.air, drift)
	end
end
wings.lines = {
	jet(21, "deep", 6.6, 3.2, 0.2, 2),
	jet(18.5, "core", 5, 1.6, 0.05, 2.4),
	jet(11.5, "warm", 3.8, 1.2, 0.1, 2),
	jet(8, "hot", 2.2, 0.6, 0.15, 1.8),
}
wings.lamps = { { at = { 0, 0, 6 }, color = "warm", reach = 10, bright = 2.5, beats = true } }

return { wings }
