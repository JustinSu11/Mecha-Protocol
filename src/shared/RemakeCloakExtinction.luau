--!strict
-- The effect of the remade Extinction cloak, played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's choices, taken
-- from the preview that passed the review. Everything is in studs from the middle of the part, in seconds and in radians. The front
-- of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- How much of the green light adds up. The rest covers what is behind it, or the mist is pale in the bright arena.
local GLOWS = 0.2

-- Hollow Shroud: the two halves float and breathe on their own, green mist stands round the empty shape between them, and black
-- smoke and torn ribbons leave the hem and creep on round the part.
local function shroud(): ShowpieceKit.Scene
	local made = scene(
		"ExtinctionCloak",
		{ hot = { 170, 255, 200 }, warm = { 46, 230, 120 }, core = { 14, 150, 80 }, dark = { 2, 6, 8 } },
		function(name, now)
			if name == "Trail" then
				return 0, 0, 0, 0, -turns(now, 3), 0
			end
			local side, late = 1, 0
			if name == "HaloB" then
				side, late = -1, 1.9
			end
			return side * (0.09 + 0.07 * wave(now, 11, late)),
				0.18 * wave(now, 9, late * 2),
				0,
				0,
				0.035 * wave(now, 6, late),
				0
		end,
		function(now)
			return 0.96 + 0.1 * wave(now, 15)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } }, Trail = { at = { 0, 0, 0 } } }
	made.meshes = {
		["Body_Primary.HaloA"] = "HaloA",
		["Body_Glow.HaloA"] = "HaloA",
		["Body_Primary.HaloB"] = "HaloB",
		["Body_Glow.HaloB"] = "HaloB",
	}
	-- The glow that fills the folds: nothing of it stands in the middle, which stays black.
	made.air = {
		halo({ 0, 6.3, 0 }, "core", 5.5, 0.4),
		halo({ -3.1, 3, 0 }, "core", 5, 0.4),
		halo({ 3.1, 3, 0 }, "core", 5, 0.4),
		halo({ -3.2, -1.2, 0 }, "core", 5.5, 0.4),
		halo({ 3.2, -1.2, 0 }, "core", 5.5, 0.4),
	}
	-- The rays of a dot look like scratches in front of a bright sky.
	for _, glow in made.air do
		glow.picture = "Puff"
	end
	-- The mist that stands up over the empty neck.
	local mist = puffs("Mist", { 0, 5.4, 0 }, "warm", 1.6, { 2.6, 4 }, 0.8, { 0.3, 0.6 }, 20, "Top")
	mist.shines, mist.covers, mist.light = true, true, true
	table.insert(made.air, mist)
	-- The mist that the empty shape ends in.
	local low = puffs("Breath", { 0, -4.2, 0 }, "core", 1.2, { 2.8, 4.4 }, 0.4, { 0.4, 0.9 }, 60, "Top")
	low.shines, low.covers = true, true
	table.insert(made.air, low)
	table.insert(made.air, motes({ 2.8, -3, 0 }, "hot", 1, { 1, 2 }, 30, "Top"))
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- The mist is brightest right round the empty shape and fills the space out to the folds: two soft lights along each side.
	local edge = {
		{ 2.6, -4.6 },
		{ 2.36, 0 },
		{ 2.34, 1.55 },
		{ 2.72, 2.05 },
		{ 2.75, 2.9 },
		{ 2.45, 3.3 },
		{ 0.95, 3.85 },
	}
	-- One more that stands behind the neck and goes up out of the cloak.
	table.insert(bands, {
		name = "Aura",
		color = "core",
		from = { 0, 4.6, 0 },
		to = { 0, 7.3, 0 },
		out = { 0, 0, 0 },
		into = { 0, 0, 0 },
		wide = { 2.6, 1.6 },
		clear = { 0.45, 0.92 },
		dots = 1,
		runs = 0,
		soft = true,
		bright = 1.6,
		shines = GLOWS,
		light = true,
	})
	for _, side in { -1, 1 } do
		for i = 1, #edge - 1 do
			local a, b = edge[i], edge[i + 1]
			-- on the shoulders the light lies above the edge, beside the body it lies outward of it
			local out, up = 1.05, 0
			if i >= 5 then
				out, up = 0.3, 1.15
			end
			table.insert(bands, {
				name = "Aura",
				color = "core",
				from = { side * (a[1] + out), a[2] + up, 0 },
				to = { side * (b[1] + out), b[2] + up, 0 },
				out = { 0, 0, 0 },
				into = { 0, 0, 0 },
				wide = { 2.4, 2.4 },
				clear = { 0.45, 0.45 },
				dots = 1,
				runs = 0,
				soft = true,
				bright = 1.6,
				shines = GLOWS,
				light = true,
			})
		end
		table.insert(bands, {
			name = "Aura",
			color = "core",
			from = { side * 3.3, -4.4, 0 },
			to = { side * 2.2, 5.8, 0 },
			out = { side * 0.5, 3.5, 0 },
			into = { side * -1.4, 2.5, 0 },
			wide = { 3.2, 2.6 },
			clear = { 0.66, 0.66 },
			dots = 1,
			runs = 0,
			soft = true,
			bright = 1.4,
			shines = GLOWS,
			light = true,
		})
	end
	-- The dark trail: it leaves the hem at six places and sweeps on round, torn thin, with a green edge.
	for i = 0, 5 do
		local a = math.rad(60 * i + 20)
		local b = a - (1.5 + 0.2 * (i % 3))
		local r, far = 5.7, 7.6 + 0.6 * (i % 2)
		local y = if i % 2 == 0 then -3.4 else -4.2
		local rise = if i % 3 == 0 then 1.8 else -0.6
		local pull = r * 4 / 3 * math.tan((a - b) / 4)
		local from = { math.cos(a) * r, y, -math.sin(a) * r }
		local to = { math.cos(b) * far, y + rise, -math.sin(b) * far }
		local out = { math.sin(a) * pull, 0, math.cos(a) * pull }
		local into = { math.sin(b) * pull, 0.8, math.cos(b) * pull }
		local smoke = puffs("Smoke", from, "dark", 0.9, { 1.8, 4.2 }, 0.08, { 0.6, 1.2 }, 40, "Top", {
			math.sin(a) * 1.4,
			-0.5,
			math.cos(a) * 1.4,
		})
		smoke.on = "Trail"
		smoke.light = i % 2 == 0
		table.insert(made.air, smoke)
		table.insert(bands, {
			name = "Ribbon",
			color = "dark",
			from = from,
			to = to,
			out = out,
			into = into,
			wide = { 4, 2 },
			clear = { 0, 0.5 },
			dots = 1,
			runs = 0,
			soft = true,
			flat = true,
			bright = 1,
			shines = 0,
			on = "Trail",
			light = true,
		})
		-- One soft band is only gray by day. A narrow one in its middle makes it black, and still shows from the side.
		table.insert(bands, {
			name = "Ribbon",
			color = "dark",
			from = from,
			to = to,
			out = out,
			into = into,
			wide = { 1.4, 0.7 },
			clear = { 0, 0.4 },
			dots = 1,
			runs = 0,
			soft = true,
			bright = 1,
			shines = 0,
			on = "Trail",
		})
		table.insert(bands, {
			name = "Edge",
			color = "core",
			from = { from[1], from[2] + 0.75, from[3] },
			to = to,
			out = out,
			into = into,
			wide = { 1.1, 0.6 },
			clear = { 0.25, 0.75 },
			dots = 1,
			runs = 0,
			soft = true,
			bright = 1.6,
			shines = GLOWS,
			on = "Trail",
			light = i % 2 == 0,
		})
	end
	-- The smoke closes to one black band round the hem, green in its middle. It takes two layers everywhere to be black by day,
	-- and one of each pair covers where the other one fades. The wide pair lies flat, so it stays a slim band in front of the
	-- base. Seen from its edge it is gone, and there the narrow pair that faces the camera is left.
	local function band(
		color: string,
		wide: number,
		streaks: number,
		clear: number,
		phase: number,
		flat: boolean
	): ShowpieceKit.Ring
		return {
			at = { 0, -3.8, 0 },
			lean = { 0.06, 0.1 },
			color = color,
			radius = 6.3,
			wide = wide,
			streaks = streaks,
			turns = -0.04,
			bright = 1,
			clear = clear,
			flat = flat,
			soft = true,
			phase = phase,
			light = true,
		}
	end
	made.rings = {
		band("dark", 3.4, 6, 0, 0, true),
		band("dark", 3.4, 6, 0, 0.5, true),
		band("dark", 1.3, 4, 0, 0.25, false),
		band("dark", 1.3, 4, 0, 0.75, false),
		band("core", 0.7, 3, 0.5, 0, false),
	}
	made.lamps = { { at = { 0, 1.5, 0 }, color = "warm", reach = 12, bright = 1.8, beats = true } }
	return made
end

return SceneTools.clean({ shroud() })
