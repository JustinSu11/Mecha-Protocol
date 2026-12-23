--!strict
-- Roman Candle: a blowtorch burns at the tail, its sparks fall from the end of the fuse, and a bead of fire sits on the fuse. The
-- stars in the torn window smoulder.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local TIP = { 2.47, -1.8, 9.6 }
local NOZZLE = { 1.76, -3.05, 10.3 }
local THROAT = { 2.76, 1.5, 7.9 }
local STARS = { 4.6, 2.4, -1.6 }

local scene = SceneTools.scene(
	"JunkMissile",
	{
		hot = { 255, 236, 190 },
		warm = { 255, 170, 50 },
		core = { 255, 120, 24 },
		blue = { 90, 160, 255 },
		smoke = { 168, 160, 156 },
	},
	SceneTools.still,
	function(now)
		return 0.85 + 0.1 * wave(now, 61) + 0.06 * wave(now, 173, 1)
	end
)
-- Sparks fly out of the burning end and drop.
local function sparks(rate: number, color: string, speed: { number }, spread: number)
	local made = SceneTools.motes(TIP, color, rate, speed, spread, "Back", { 0, -9, 0 })
	made.size = { 0.8, 0.25 }
	made.lasts = { 0.8, 1.3 }
	made.clear = 0
	made.light = color == "warm"
	return made
end
scene.air = {
	SceneTools.halo(TIP, "core", 5.2, 0.15),
	SceneTools.halo(TIP, "warm", 3.8, 0),
	SceneTools.halo(TIP, "hot", 2.6, 0),
	sparks(13, "warm", { 6, 9 }, 75),
	sparks(8, "hot", { 3, 8 }, 120),
	SceneTools.halo(THROAT, "core", 2.4, 0.6),
	SceneTools.halo(STARS, "warm", 3, 0.7),
	SceneTools.puffs("Smoke", TIP, "smoke", 1.8, { 0.7, 3 }, 0.72, { 1.4, 2 }, 14, "Top", { 0, 0.4, 0.3 }),
}
local function streak(from: { number }, to: { number }, color: string, wide: number, spreads: number)
	local made = SceneTools.ray(from, to, color, wide, 0.15)
	made.from, made.to, made.wide, made.spreads = from, to, wide, spreads
	made.streaks, made.speed, made.picture = 1, 4, "Dot"
	return made
end
local lines = {
	-- The blue cone of the torch and its ragged yellow tongue.
	streak(NOZZLE, TIP, "blue", 0.8, 0.35),
	streak(TIP, { 2.8, -0.4, 9.2 }, "warm", 1.3, 0.2),
	streak(TIP, { 3.4, -1.3, 10.6 }, "core", 0.7, 0.1),
}
scene.lines = lines
for _, line in lines do
	line.light = true
end
scene.lamps = { { at = { 4.4, -1.8, 9.6 }, color = "core", reach = 14, bright = 3.5, beats = true } }
return scene
