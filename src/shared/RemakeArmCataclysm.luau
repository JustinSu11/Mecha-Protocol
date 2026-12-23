--!strict
-- The effect of the Earthshaker arm (CataclysmFist), in the format of `RemakeScenes`. The numbers are Claude's choices, taken
-- from the approved preview.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Molten rock that creeps down one stretch of the rift.
local function flow(on: string, from: { number }, to: { number }, wide: number, dots: number): ShowpieceKit.Band
	return {
		name = "Flow",
		hangs = on,
		color = "core",
		from = from,
		to = to,
		out = { 0.4, -2.6, -0.8 },
		into = { 0.4, -2.6, -0.8 },
		wide = { wide, wide },
		clear = { 0.68, 0.68 },
		dots = dots,
		runs = 0.35,
		bright = 1.1,
		shines = 0.6,
		light = true,
	}
end

local function on(hangs: string, air: ShowpieceKit.Air): ShowpieceKit.Air
	air.hangs = hangs
	return air
end

-- Earthshaker: lava creeps down the break in the crust, embers rise out of it, grit falls and the broken stones hang in the air.
local quake = scene(
	"CataclysmFist",
	{ hot = { 255, 214, 110 }, core = { 255, 140, 16 }, deep = { 220, 62, 8 }, dust = { 140, 100, 64 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0.6 * wave(now, 13), 0, 0, 0.035 * wave(now, 7), 0
		end
		return 0, 0.6 * wave(now, 13, 2), 0, 0, -0.035 * wave(now, 9), 0
	end,
	function(now)
		return 0.95 + 0.12 * wave(now, 17)
	end
)
quake.hangs = "Fore"
quake.bones = { HaloA = { at = { 0, -4, 0 } }, LampA = { at = { 3, 15, -8 } } }
quake.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Primary.LampA"] = "LampA" }

local embers = motes({ 4.6, -5, -2.4 }, "hot", 3, { 1.4, 3 }, 50, "Top", { 0.3, 0.6, -0.3 })
embers.size, embers.lasts = { 1.1, 0.4 }, { 2.4, 3.6 }
local low = motes({ 7, -25, -9 }, "hot", 2.5, { 1.2, 2.6 }, 55, "Top", { 0.4, 0.6, -0.4 })
low.size, low.lasts = { 1, 0.35 }, { 2.2, 3.2 }
local grit = puffs("Grit", { 6, -18, -5 }, "dust", 2, { 1, 3 }, 0.55, { 2, 3.5 }, 70, "Bottom", { 0, -1.5, 0 })

quake.air = {
	halo({ 4, 0, 0.4 }, "deep", 5, 0.7),
	halo({ 5.6, -8, -4.4 }, "core", 6.5, 0.6),
	halo({ 6.6, -15, -7.2 }, "core", 6.5, 0.6),
	on("Hand", halo({ 6.8, -22, -8.6 }, "core", 6, 0.6)),
	on("Hand", halo({ 7.4, -28, -10.6 }, "core", 5, 0.6)),
	on("Hand", halo({ 7, -33, -11.2 }, "deep", 3.5, 0.7)),
	embers,
	on("Hand", low),
	grit,
}
quake.bands = {
	flow("Fore", { 2.6, 3.5, 3 }, { 4.4, -8, -3.4 }, 1.3, 3),
	flow("Fore", { 4.4, -8, -3.4 }, { 6, -18, -7 }, 1.8, 3),
	flow("Hand", { 6, -18.4, -7.4 }, { 6.6, -27, -9.6 }, 1.8, 3),
	flow("Hand", { 6.6, -27, -9.6 }, { 6.4, -33.5, -11 }, 1.1, 2),
}
quake.lamps = {
	{ hangs = "Fore", at = { 9, -9, -7 }, color = "core", reach = 12, bright = 1.6, beats = true },
	{ hangs = "Hand", at = { 9.5, -25, -12 }, color = "core", reach = 11, bright = 1.4, beats = true },
}

return { quake }
