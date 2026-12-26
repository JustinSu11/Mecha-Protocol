--!strict
-- The effect of the remade Warlord cloak (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are
-- Claude's choices, taken from the preview that passed the review. Everything is in studs from the middle of the part, in seconds and
-- in radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes

-- A cloud of smoke. It has its own light, so it looks the same by day and at night, and it covers what is behind it.
local function smoke(
	name: string,
	at: { number },
	color: string,
	rate: number,
	size: { number },
	clear: number,
	speed: { number },
	spread: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = { 3.4, 4.6 },
		size = size,
		speed = speed,
		spread = spread,
		pull = pull,
		to = to,
		shines = true,
		covers = true,
		light = name ~= "Pool",
	}
end

-- Cloak and Dagger: indigo smoke breathes in the lamp, over small warm coals, and creeps out through both slits, over the foot
-- plate and down past its edge. The thick of it lies low in front of each slit.
local function cloakAndDagger(): ShowpieceKit.Scene
	local made = scene("WarlordCloak", {
		hot = { 255, 190, 80 },
		warm = { 255, 122, 24 },
		core = { 76, 66, 214 },
		pale = { 144, 132, 255 },
		ink = { 34, 26, 112 },
	}, function(_, now)
		return 0, 0.12 * wave(now, 12, 1), 0, 0, 0.35 * wave(now, 4), 0
	end, function(now)
		return 0.94 + 0.22 * wave(now, 12)
	end)
	made.bones = { LampA = { at = { 0, 0, 0 } } }
	made.air = {
		-- The coals, and their warm light in the bottom of the lamp.
		halo({ 0, -1.4, 0 }, "warm", 4.2, 0.45),
		halo({ 0, -1.5, 0 }, "hot", 1.7, 0.1),
		motes({ 0, -1.4, 0 }, "hot", 0.6, { 0.6, 1.1 }, 35, "Top"),
		-- In the lamp: a dark body first, and the lit smoke that rises through it.
		smoke("Lamp", { 0, -0.4, 0 }, "ink", 0.8, { 2.4, 3.6 }, 0.3, { 0.3, 0.6 }, 30, "Top"),
		smoke("Lamp", { 0, -0.2, 0 }, "core", 0.9, { 1.2, 2.8 }, 0.45, { 0.5, 0.9 }, 30, "Top"),
	}
	for _, s in { -1, 1 } do
		local to = if s < 0 then "Front" else "Back"
		local fall = { 0, -0.75, 0 }
		-- Out through the slit: the dark under the light, so that it shows by day too.
		table.insert(
			made.air,
			smoke("Creep", { 0, -1.8, s * 2.4 }, "ink", 1, { 2.6, 4.8 }, 0.05, { 0.7, 1.1 }, 28, to, fall)
		)
		table.insert(
			made.air,
			smoke("Creep", { 0, -1.3, s * 2.6 }, "pale", 1.45, { 1.8, 3.8 }, 0.08, { 0.8, 1.3 }, 28, to, fall)
		)
		table.insert(made.air, smoke("Pool", { 0, -4.2, s * 5 }, "pale", 0.75, { 2.4, 4.4 }, 0.3, { 0.3, 0.8 }, 70, to))
	end
	local bands: { ShowpieceKit.Band } = {}
	local function tongue(
		color: string,
		points: { { number } },
		out: { number },
		into: { number },
		wide: { number },
		clear: { number },
		on: string?
	)
		table.insert(bands, {
			name = "Tongue",
			color = color,
			from = points[1],
			to = points[2],
			out = out,
			into = into,
			wide = wide,
			clear = clear,
			dots = 1,
			runs = 0.12,
			bright = 1.2,
			shines = 0.25,
			on = on,
			light = color == "pale",
		})
	end
	-- Two tongues that turn inside the cage.
	for _, s in { -1, 1 } do
		tongue(
			"pale",
			{ { s * 0.5, -1.4, 0 }, { -s * 0.6, 2.4, 0 } },
			{ s * 2.4, 1, s },
			{ s * 2, 1, -s },
			{ 0.5, 1.5 },
			{
				0.2,
				0.75,
			},
			"LampA"
		)
	end
	-- And the ones that reach out of each slit and lie over the edge of the plate.
	for _, s in { -1, 1 } do
		for _, k in { -1, 1 } do
			tongue(
				"pale",
				{ { k * 0.5, -1.6, s * 1.8 }, { k * 2.3, -5.6, s * 7 } },
				{ k * 0.8, -0.4, s * 2.8 },
				{ k * 0.4, -1.8, s * 1.4 },
				{ 1.2, 3.8 },
				{ 0.55, 0.9 }
			)
		end
		tongue(
			"core",
			{ { 0, -1.8, s * 2 }, { 0, -4.6, s * 6.6 } },
			{ 0, -0.5, s * 2.5 },
			{ 0, -1.5, s * 1.5 },
			{ 2.2, 5 },
			{
				0.5,
				0.9,
			}
		)
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 0.6, 0 }, color = "core", reach = 10, bright = 1.8, beats = true },
		{ at = { 0, -1.2, 0 }, color = "warm", reach = 7, bright = 1.2, beats = true },
	}
	return made
end

return SceneTools.clean({ cloakAndDagger() })
