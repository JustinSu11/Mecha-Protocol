--!strict
-- The effect of the Titan Fist, the arm of the bronze giant, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved preview.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- A soft streak of liquid gold that lies on the vein. `out` and `into` bend it.
local function stream(
	hangs: string,
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	color: string,
	wide: number,
	clear: number,
	dots: number,
	runs: number
): ShowpieceKit.Band
	return {
		hangs = hangs,
		name = "Stream",
		color = color,
		from = from,
		to = to,
		out = out,
		into = into,
		wide = { wide, wide },
		clear = { clear, clear },
		dots = dots,
		runs = runs,
		bright = 1.1,
		shines = 0.5,
		light = true,
	}
end

-- The gold in the forearm churns: it slides up and down the line of the arm, and the light breathes.
local titan = scene(
	"ColossusFist",
	{ hot = { 255, 222, 110 }, warm = { 255, 170, 30 }, core = { 236, 126, 0 }, heat = { 160, 82, 8 } },
	function(_, now)
		local slide = 0.6 * wave(now, 15)
		return 0, -0.945 * slide, -0.326 * slide, 0, 0, 0
	end,
	function(now)
		return 0.95 + 0.14 * wave(now, 21) + 0.04 * wave(now, 53, 1)
	end
)
titan.hangs = "Fore"
titan.bones = { HaloA = { at = { 0, -5.8, 3.8 } } }
titan.meshes = { ["Body_Glow.HaloA"] = "HaloA" }

-- The soft light in front of the open forearm.
titan.air = {
	halo({ 5.6, -0.6, -0.4 }, "core", 7, 0.77),
	halo({ 5.9, -6.2, -2.2 }, "core", 10, 0.74),
	halo({ 5.4, -11.6, -3.4 }, "core", 7, 0.77),
	-- Gold motes and a little heat come out of the split and rise.
	motes({ 6, -8, -3.4 }, "hot", 3.2, { 0.8, 1.8 }, 55, "Top", { 0, 0.5, 0 }),
	motes({ 5.4, -2, -1.8 }, "warm", 2, { 0.8, 1.6 }, 55, "Top", { 0, 0.5, 0 }),
	puffs("Heat", { 6, -5, -4 }, "heat", 1.6, { 2, 5 }, 0.86, { 1, 1.6 }, 25, "Top", { 0, 0.4, 0 }),
}
titan.air[#titan.air].shines = true
-- The nail that closes the vein.
table.insert(titan.air, halo({ 8.6, -12.9, -7.1 }, "warm", 3.6, 0.66))

-- Gold that flows down the vein, from the neck of the shoulder to the nail.
titan.bands = {
	stream("Upper", { -7.6, 34.8, -1.6 }, { 1, 35.1, -7.9 }, { 2, 0.4, -4 }, { -4, 0, 0 }, "warm", 1.5, 0.6, 7, 0.5),
	stream("Upper", { 1, 35.1, -7.9 }, { 8.9, 28.8, -6 }, { 5, -0.4, 0.6 }, { 0.2, 4, -0.4 }, "warm", 1.5, 0.6, 7, 0.5),
	stream("Upper", { 8.9, 28.8, -6 }, { 5.8, 17.8, 1.4 }, { -0.4, -4, -0.2 }, { 1, 3, -3 }, "warm", 1.5, 0.6, 7, 0.5),
	stream("Upper", { 5.8, 17.8, 1.4 }, { 8.7, 8, 6.9 }, { -1, -4, 2 }, { -2.6, 1.4, -2 }, "warm", 1.5, 0.6, 7, 0.5),
	stream("Fore", { 8.7, 7.6, 6.6 }, { 3.6, 4.3, 4.5 }, { -0.8, -1, -0.8 }, { 2, 0.8, 0.4 }, "warm", 1.4, 0.6, 4, 0.5),
	stream(
		"Fore",
		{ 4.8, -8, -1 },
		{ 7.9, -10.9, -6 },
		{ 1.2, -0.6, -2.6 },
		{ -0.8, 0.8, 0.2 },
		"warm",
		1.4,
		0.58,
		4,
		0.5
	),
	stream(
		"Fore",
		{ 7.9, -10.9, -6 },
		{ 6.8, -13.3, -5.4 },
		{ 0.6, -0.8, 0 },
		{ 0.6, 0.4, -0.4 },
		"warm",
		1.3,
		0.6,
		2,
		0.5
	),
}

titan.lamps = { { at = { 7.6, -7, -1 }, color = "warm", reach = 12, bright = 1.6, beats = true } }

return { titan }
