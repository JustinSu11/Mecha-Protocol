--!strict
-- The effects of the remade EMP parts (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Car Battery: a bare arc crawls and crackles between the two jumper clamps, which tremble under it. Sparks fall from them, and the
-- acid in the cracked cases glows and fumes.
local function carBattery(): ShowpieceKit.Scene
	-- The two ends of the arc, at the jaws of the clamps.
	local left, right, height = -1.15, 1.15, 5.65
	local made = scene("JunkEmp", {
		hot = { 214, 236, 255 },
		warm = { 112, 186, 255 },
		core = { 46, 130, 255 },
		acid = { 140, 235, 30 },
		fume = { 150, 180, 96 },
	}, function(_, now)
		return 0.03 * wave(now, 240), 0.04 * wave(now, 260, 1), 0, 0, 0, 0
	end, function(now)
		return 1 + 0.18 * wave(now, 25) + 0.06 * wave(now, 131)
	end)
	made.bones = { Slide = { at = { 0, height, 0 } } }
	made.meshes = { ["Body_Accent.Slide"] = "Slide" }
	made.air = {
		halo({ 0, height, 0 }, "core", 6.6, 0.3),
		halo({ 0, height, 0 }, "hot", 2.8, 0.15),
		halo({ left, height, 0 }, "warm", 1.7, 0.2),
		halo({ right, height, 0 }, "warm", 1.7, 0.2),
	}
	-- Sparks that jump off both jaws and fall.
	for _, x in { left, right } do
		table.insert(made.air, {
			name = "Sparks",
			picture = "Dot",
			color = "hot",
			clear = 0,
			at = { x, height, 0 },
			rate = 7,
			lasts = { 0.5, 0.9 },
			size = { 0.5, 0.15 },
			speed = { 4, 8 },
			spread = 70,
			to = "Top",
			pull = { 0, -22, 0 },
			shines = true,
			light = true,
		})
	end
	-- The four cracked cases: a green light on each, and fumes that rise from two of them at the front and back.
	for _, hole in { { 6.6, -2.4, 0 }, { 0, -2.4, -6.6 }, { -6.6, -2.4, 0 }, { 0, -2.4, 6.6 } } do
		table.insert(made.air, halo(hole, "acid", 2.8, 0.72))
		table.insert(
			made.air,
			puffs("Fume", { hole[1], hole[2] + 0.6, hole[3] }, "fume", 1, { 0.7, 2.4 }, 0.72, { 0.8, 1.3 }, 16, "Top")
		)
	end
	-- Three shapes of the main arc and two of a thin one, which take turns, so it jumps like a real arc.
	local shapes = {
		{ { -0.5, 1.2, 0.3 }, { 0.45, 0.4, -0.3 } },
		{ { -0.3, -0.25, -0.45 }, { 0.6, 1.35, 0.25 } },
		{ { -0.65, 0.55, -0.15 }, { 0.2, 1.5, 0.4 } },
	}
	local arcs: { ShowpieceKit.Band } = {}
	for i, shape in shapes do
		local points = {
			{ left, height, 0 },
			{ shape[1][1], height + shape[1][2], shape[1][3] },
			{ shape[2][1], height + shape[2][2], shape[2][3] },
			{ right, height, 0 },
		}
		local function shows(now: number): boolean
			return math.floor(now * 11) % 3 == i - 1
		end
		for k = 1, 3 do
			local a, b = points[k], points[k + 1]
			local along = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, (b[3] - a[3]) / 3 }
			for layer, wide in { 0.34, 1.1 } do
				table.insert(arcs, {
					name = "Arc",
					color = if layer == 1 then "hot" else "core",
					from = a,
					to = b,
					out = along,
					into = along,
					wide = { wide, wide },
					clear = if layer == 1 then { 0, 0 } else { 0.5, 0.5 },
					dots = 5,
					runs = 0,
					bright = 3,
					shines = 0.8,
					isOut = shows,
					light = layer == 1,
				})
			end
		end
	end
	-- A small tongue that licks down to the coil now and then.
	table.insert(arcs, {
		name = "Lick",
		color = "warm",
		from = { 0, height + 0.3, 0 },
		to = { 0, 5.2, -0.8 },
		out = { -0.7, -0.2, -0.3 },
		into = { 0.4, 0.4, 0 },
		wide = { 0.3, 0.12 },
		clear = { 0.05, 0.3 },
		dots = 5,
		runs = 0,
		bright = 2.5,
		shines = 0.8,
		isOut = function(now: number): boolean
			return math.floor(now * 5) % 4 == 1
		end,
	})
	made.bands = arcs
	made.lamps = {
		{ at = { 0, 6.8, 0 }, color = "warm", reach = 18, bright = 3.5, beats = true },
		{ at = { 0, -2.4, -8 }, color = "acid", reach = 8, bright = 2, to = "Front" },
	}
	return made
end

-- Fridge Magnet: light flows in arches along the magnet's field, from the middle pole out to the ring, small arcs jump across the
-- pole face, the scraps that cling to it float and circle, the winding swirls with light and the cold coils breathe frost.
local function fridgeMagnet(): ShowpieceKit.Scene
	-- The height of the pole face.
	local face = 5.5
	local made = scene(
		"SalvageEmp",
		{ hot = { 210, 236, 255 }, warm = { 116, 190, 255 }, core = { 56, 140, 255 }, frost = { 196, 230, 244 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0, 0, 0, turns(now, 4), 0
			end
			return 0, 0.55 + 0.25 * wave(now, 33), 0, 0, turns(now, 3), 0
		end,
		function(now: number)
			return 1 + 0.1 * wave(now, 31) + 0.05 * wave(now, 97)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, LampA = { at = { 0, face, 0 } } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Accent.LampA"] = "LampA" }
	made.air = {
		halo({ 0, face + 0.5, 0 }, "core", 8, 0.72),
		motes({ 0, face + 0.8, 0 }, "hot", 4, { 1, 2.2 }, 80, "Top"),
	}
	-- The bare coil between pot and frame shines out on four sides.
	for _, side in { { 1, 0 }, { 0, -1 }, { -1, 0 }, { 0, 1 } } do
		table.insert(made.air, halo({ side[1] * 3.7, 0.55, side[2] * 3.7 }, "core", 2.8, 0.6))
	end
	-- Cold air that sinks off the fridge coils at the front and back.
	for _, side in { -1, 1 } do
		table.insert(
			made.air,
			puffs(
				"Frost",
				{ 0, -1.8, side * 5.8 },
				"frost",
				2.4,
				{ 0.8, 2.4 },
				0.7,
				{ 0.8, 1.4 },
				40,
				"Bottom",
				{ 0, -0.6, 0 }
			)
		)
	end
	local bands: { ShowpieceKit.Band } = {}
	for i = 0, 7 do
		local a = 2 * math.pi * i / 8 + 0.2
		local x, z = math.cos(a), math.sin(a)
		local tall = if i % 2 == 0 then 2.8 else 2
		table.insert(bands, {
			name = "Field",
			color = "warm",
			from = { x * 1.5, face, z * 1.5 },
			to = { x * 5.4, face, z * 5.4 },
			out = { -x * 0.2, tall, -z * 0.2 },
			into = { x * 0.2, -tall, z * 0.2 },
			wide = { 0.22, 0.22 },
			clear = { 0.5, 0.5 },
			dots = 7,
			runs = 0.55,
			bright = 2,
			shines = 0.6,
			light = true,
		})
	end
	-- Arcs that crawl over the winding, one after the other.
	for i = 0, 3 do
		local a = i * 2.4
		local from = { math.cos(a) * 2.5, face - 0.1, math.sin(a) * 2.5 }
		local to = { math.cos(a + 0.6) * 5, face, math.sin(a + 0.6) * 5 }
		table.insert(bands, {
			name = "Zap",
			color = "hot",
			from = from,
			to = to,
			out = { math.cos(a + 1.4) * 1.6, 1.1, math.sin(a + 1.4) * 1.6 },
			into = { math.cos(a - 1) * 1.4, -0.9, math.sin(a - 1) * 1.4 },
			wide = { 0.2, 0.2 },
			clear = { 0, 0 },
			dots = 8,
			runs = 0,
			bright = 3,
			shines = 0.8,
			isOut = function(now: number): boolean
				return math.floor(now * 8) % 7 == i
			end,
		})
	end
	made.bands = bands
	made.lamps = { { at = { 0, 7.8, 0 }, color = "warm", reach = 18, bright = 2.5, beats = true } }
	return made
end

-- Blackout: the upper ring of neon tubes circles the transformer, the light of the lengths goes out one after the other and comes
-- back, violet light sits at the tips of the bushings and small arcs lick off them.
local function blackout(): ShowpieceKit.Scene
	local made = scene(
		"StreetEmp",
		{ hot = { 236, 220, 255 }, warm = { 255, 40, 150 }, core = { 160, 80, 255 }, cyan = { 20, 205, 255 } },
		function(_, now)
			return 0, 0, 0, 0, turns(now, 3), 0
		end,
		function(now: number)
			return 0.95 + 0.12 * wave(now, 40) + 0.05 * wave(now, 173)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Hardware.HaloA"] = "HaloA" }
	local tips = {
		{ -3.2, 6.5, -0.75 },
		{ 0, 6.9, -1.15 },
		{ 3.2, 6.5, -0.75 },
		{ 6.9, 0.46, 0 },
		{ 0, 0.46, -6.9 },
		{ -6.9, 0.46, 0 },
		{ 0, 0.46, 6.9 },
	}
	for _, tip in tips do
		table.insert(made.air, halo(tip, "core", 3, 0.2))
	end
	-- The windows on the winding, front and back.
	table.insert(made.air, halo({ 0, -2.75, -4.2 }, "core", 3.4, 0.6))
	table.insert(made.air, halo({ 0, -2.75, 4.2 }, "core", 3.4, 0.6))
	for _, i in { 2, 4, 6 } do
		table.insert(made.air, motes(tips[i], "hot", 1.6, { 1.5, 3 }, 70, "Top", { 0, -5, 0 }))
	end
	local bands: { ShowpieceKit.Band } = {}
	local R = 5.6
	-- A glow along each tube. One after the other goes dark for a while.
	for ring, height in { 2.05, -1.55 } do
		for k = 0, 7 do
			local a = 2 * math.pi * k / 8
			local a0, a1 = a - 0.3, a + 0.3
			local reach = 4 / 3 * math.tan(0.6 / 4) * R
			local order = if ring == 1 then k else 8 + (k + 4) % 8
			table.insert(bands, {
				name = "Tube",
				color = if (k + ring - 1) % 2 == 0 then "warm" else "cyan",
				from = { math.cos(a0) * R, height, -math.sin(a0) * R },
				to = { math.cos(a1) * R, height, -math.sin(a1) * R },
				out = { -math.sin(a0) * reach, 0, -math.cos(a0) * reach },
				into = { -math.sin(a1) * reach, 0, -math.cos(a1) * reach },
				wide = { 1.1, 1.1 },
				clear = { 0.48, 0.48 },
				dots = 6,
				runs = 0,
				bright = 2,
				shines = 0.7,
				on = if ring == 1 then "HaloA" else nil,
				isOut = function(now: number): boolean
					return (now + order * 0.5) % 8 >= 1.6
				end,
				light = true,
			})
		end
	end
	-- Arcs from tip to tip on top, and short ones that lick off every bushing.
	local function arc(
		name: string,
		from: { number },
		to: { number },
		out: { number },
		wide: number,
		beat: number,
		turn: number
	)
		table.insert(bands, {
			name = name,
			color = "hot",
			from = from,
			to = to,
			out = out,
			into = { out[1], -out[2], -out[3] },
			wide = { wide, wide * 0.5 },
			clear = { 0, 0.15 },
			dots = 9,
			runs = 0,
			bright = 3,
			shines = 0.8,
			isOut = function(now: number): boolean
				return math.floor(now * beat) % 9 == turn
			end,
		})
	end
	arc("Cross", tips[1], tips[2], { 0.4, 1.4, 0.7 }, 0.18, 9, 1)
	arc("Cross", tips[2], tips[3], { 1.6, 0.9, -0.6 }, 0.18, 9, 5)
	arc("Cross", tips[1], tips[2], { 1.6, -0.8, -0.5 }, 0.18, 9, 7)
	for i, tip in tips do
		local out = if i <= 3 then { 0, 1, 0 } else { tip[1] / 6.9, 0, tip[3] / 6.9 }
		local to = { tip[1] + out[1] * 0.9 + 0.7, tip[2] + out[2] * 0.6 + 0.3, tip[3] + out[3] * 0.9 }
		arc("Lick", tip, to, { -0.6, 1, 0.5 }, 0.16, 7 + i % 3, i)
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 7.6, -1 }, color = "core", reach = 16, bright = 3, beats = true },
		{ at = { 0, 0, -8 }, color = "warm", reach = 10, bright = 2, beats = true, to = "Front" },
	}
	return made
end

-- Stun Baton: the charge in the capacitors rises and falls, then a blue arc starts low between the four electrodes and climbs to
-- their tips, with sparks falling off it.
local function stunBaton(): ShowpieceKit.Scene
	local made = scene(
		"RiotEmp",
		{ hot = { 220, 240, 255 }, warm = { 110, 190, 255 }, core = { 34, 134, 255 } },
		function(_, now)
			return 0, 0.4 + 0.4 * wave(now, 24), 0, 0, 0, 0
		end,
		function(now: number)
			return 0.95 + 0.15 * wave(now, 50) + 0.05 * wave(now, 191)
		end
	)
	made.bones = { LampA = { at = { 0, -2.4, 0 } } }
	made.meshes = { ["Body_Glow.LampA"] = "LampA" }
	made.air = {
		halo({ 0, 5.8, 0 }, "core", 5, 0.55),
		halo({ 0, 4.3, -4.6 }, "warm", 1.8, 0.5),
		halo({ 0, -1.2, -5.2 }, "core", 3.6, 0.7),
		halo({ 5.2, -1.2, 0 }, "core", 3.6, 0.7),
		halo({ -5.2, -1.2, 0 }, "core", 3.6, 0.7),
		halo({ 0, -1.2, 5.2 }, "core", 3.6, 0.7),
		{
			name = "Sparks",
			picture = "Dot",
			color = "hot",
			clear = 0,
			at = { 0, 6, 0 },
			rate = 11,
			lasts = { 0.5, 0.8 },
			size = { 0.45, 0.15 },
			speed = { 6, 10 },
			spread = 75,
			to = "Top",
			pull = { 0, -24, 0 },
			shines = true,
			light = true,
		},
	}
	-- Where the four electrodes start and end.
	local low, high, up = 1.94, 2.0, { 5.1, 6.45 }
	local bands: { ShowpieceKit.Band } = {}
	local corners = { { 1, -1 }, { -1, -1 }, { -1, 1 }, { 1, 1 } }
	local STEPS, TURN = 6, 2.4
	-- The arc climbs in six steps, and at each step it flickers between two shapes.
	for step = 0, STEPS - 1 do
		local u = step / (STEPS - 1)
		local r, y = low + (high - low) * u, up[1] + (up[2] - up[1]) * u
		for shape = 0, 1 do
			local function shows(now: number): boolean
				return math.floor((now % TURN) / TURN * STEPS) == step and math.floor(now * 12) % 2 == shape
			end
			for i = 1, 4 do
				local a, b = corners[i], corners[i % 4 + 1]
				local jump = (if (i + shape + step) % 2 == 0 then 1 else -0.7) * (0.6 + 0.5 * u)
				table.insert(bands, {
					name = "Arc",
					color = "warm",
					from = { a[1] * r, y, a[2] * r },
					to = { b[1] * r, y, b[2] * r },
					out = { (b[1] - a[1]) * 0.7, jump * 1.3, (b[2] - a[2]) * 0.7 },
					into = { (b[1] - a[1]) * 0.7, jump * 1.3, (b[2] - a[2]) * 0.7 },
					wide = { 0.34, 0.34 },
					clear = { 0, 0 },
					dots = 3,
					runs = 0,
					bright = 3,
					shines = 0.8,
					isOut = shows,
					light = true,
				})
			end
		end
	end
	-- A thin arc that always jumps across the top.
	for i, side in { 1, -1 } do
		table.insert(bands, {
			name = "Cross",
			color = "warm",
			from = { -high, up[2], side * high },
			to = { high, up[2], -side * high },
			out = { 0.6, 1.2 * side, 0.6 },
			into = { 0.8, -1, -0.4 },
			wide = { 0.14, 0.14 },
			clear = { 0.05, 0.05 },
			dots = 11,
			runs = 0,
			bright = 2.5,
			shines = 0.8,
			isOut = function(now: number): boolean
				return math.floor(now * 9) % 5 == i * 2 - 1
			end,
		})
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 7.4, 0 }, color = "warm", reach = 18, bright = 3.5, beats = true },
		{ at = { 0, -1.2, -8 }, color = "core", reach = 9, bright = 2, beats = true, to = "Front" },
	}
	return made
end

-- Jammer: the calm green wave on the screen breaks into amber noise and settles again, light turns on the antenna on top, and
-- broken rings leave the four spiral antennas.
local function jammer(): ShowpieceKit.Scene
	local made = scene(
		"MilitaryEmp",
		{ hot = { 255, 232, 170 }, warm = { 255, 180, 50 }, core = { 255, 150, 20 }, green = { 60, 255, 110 } },
		function(_, now)
			return 0, 0, 0, 0, turns(now, 4), 0
		end,
		function(now: number)
			return 0.95 + 0.1 * wave(now, 42) + 0.05 * wave(now, 157)
		end
	)
	made.bones = { HaloA = { at = { 0, 4.95, 0 } } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA" }
	local function noisy(now: number): boolean
		return now % 6 >= 3.4
	end
	made.air = {
		halo({ 6.9, -2.3, 0 }, "core", 4.4, 0.6),
		halo({ -6.9, -2.3, 0 }, "core", 4.4, 0.6),
		halo({ 0, -2.3, 6.9 }, "core", 4.4, 0.6),
		halo({ 0, 5.6, 0 }, "core", 4, 0.6),
		halo({ 0, -1, -4.8 }, "green", 3, 0.75),
	}
	for _, x in { -3.5, 3.5 } do
		for _, z in { -3.5, 3.5 } do
			table.insert(made.air, halo({ x, 6.85, z }, "warm", 1.3, 0.25))
		end
	end
	local bands: { ShowpieceKit.Band } = {}
	-- The noise on the screen, in two shapes that flicker.
	for shape = 0, 1 do
		local points: { { number } } = {}
		for k = 0, 12 do
			local jump = math.sin(k * (7.3 + shape * 2.1)) * 0.75
			table.insert(points, { -2.05 + 4.1 * k / 12, -1 + jump, -4.4 })
		end
		for k = 1, 12 do
			local a, b = points[k], points[k + 1]
			local along = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, 0 }
			table.insert(bands, {
				name = "Noise",
				color = "warm",
				from = a,
				to = b,
				out = along,
				into = along,
				wide = { 0.17, 0.17 },
				clear = { 0, 0 },
				dots = 5,
				runs = 0,
				bright = 2.5,
				shines = 0.7,
				isOut = function(now: number): boolean
					return noisy(now) and math.floor(now * 14) % 2 == shape
				end,
				light = true,
			})
		end
	end
	-- Broken rings that step away from each antenna: the way it faces, then two ways across it.
	local antennas = {
		{ at = { 6.45, -2.3, 0 }, e = { 1, 0, 0 }, s = { 0, 1, 0 }, t = { 0, 0, 1 }, r = 2.75 },
		{ at = { -6.45, -2.3, 0 }, e = { -1, 0, 0 }, s = { 0, 1, 0 }, t = { 0, 0, 1 }, r = 2.75 },
		{ at = { 0, -2.3, 6.45 }, e = { 0, 0, 1 }, s = { 0, 1, 0 }, t = { 1, 0, 0 }, r = 2.75 },
		{ at = { 0, 4.95, 0 }, e = { 0, 1, 0 }, s = { 1, 0, 0 }, t = { 0, 0, 1 }, r = 2.45 },
	}
	for i, ant in antennas do
		for step = 0, 3 do
			local far, r = 0.5 + 0.55 * step, 1.5 + 0.55 * step
			local function spot(a: number): { number }
				local p = {}
				for n = 1, 3 do
					p[n] = ant.at[n] + ant.e[n] * far + ant.s[n] * math.cos(a) * r + ant.t[n] * math.sin(a) * r
				end
				return p
			end
			local function way(a: number): { number }
				local p = {}
				local reach = 4 / 3 * math.tan(1.4 / 4) * r
				for n = 1, 3 do
					p[n] = (-ant.s[n] * math.sin(a) + ant.t[n] * math.cos(a)) * reach
				end
				return p
			end
			for k = 0, 2 do
				local a = k * 2 * math.pi / 3 + i + step * 0.3
				table.insert(bands, {
					name = "Ring",
					color = "warm",
					from = spot(a),
					to = spot(a + 1.4),
					out = way(a),
					into = way(a + 1.4),
					wide = { 0.3, 0.3 },
					clear = { 0.35 + 0.15 * step, 0.35 + 0.15 * step },
					dots = 7,
					runs = 0,
					bright = 2,
					shines = 0.6,
					isOut = function(now: number): boolean
						return math.floor((now + i * 0.5) * 5) % 8 == step
					end,
				})
			end
		end
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 7.5, 0 }, color = "core", reach = 18, bright = 2.5, beats = true },
		{ at = { 0, -1, -7 }, color = "green", reach = 7, bright = 2, to = "Front" },
	}
	return made
end

-- Bell Ringer: two electromagnets arc to the armature of the striker, its head trembles on the rim and strikes sparks, and a ring
-- of light runs out over the gong face from the boss and leaves over the edge.
local function bellRinger(): ShowpieceKit.Scene
	local BEAT = 2.4
	-- How hard the last strike still rings, from 1 to 0.
	local function strike(now: number): number
		return math.exp(-(now % BEAT) / BEAT * 4)
	end
	local made = scene(
		"SiegeEmp",
		{ hot = { 255, 226, 170 }, warm = { 255, 164, 60 }, core = { 255, 122, 20 } },
		function(_, now)
			return 0, 0, 0, (0.004 + 0.009 * strike(now)) * math.sin(turns(now, 230)), 0, 0
		end,
		function(now: number)
			return 0.85 + 0.45 * strike(now)
		end
	)
	made.bones = { Slide = { at = { 0, -4.5, 2.3 } } }
	made.meshes = { ["Body_Accent.Slide"] = "Slide" }
	local contact = { 0, 1.1, -6.1 }
	made.air = {
		halo({ 1.15, 0.9, 0 }, "warm", 1.6, 0.45),
		halo({ -1.15, 0.9, 0 }, "warm", 1.6, 0.45),
		halo({ 0, -2, 0 }, "core", 6, 0.75),
		{
			name = "Sparks",
			picture = "Dot",
			color = "hot",
			clear = 0,
			at = contact,
			rate = 11,
			lasts = { 0.35, 0.6 },
			size = { 0.45, 0.15 },
			speed = { 5, 9 },
			spread = 60,
			to = "Front",
			pull = { 0, -24, 0 },
			shines = true,
			light = true,
		},
	}
	local bands: { ShowpieceKit.Band } = {}
	-- The gong leans 22 degrees to the front. A point or a direction on the flat face, moved onto the leaning one.
	local cosine, sine = math.cos(math.rad(22)), math.sin(math.rad(22))
	local function leaned(x: number, z: number, h: number): { number }
		return { x, 3.65 - z * sine + h * cosine, -(z * cosine + h * sine) }
	end
	-- Rings of light over the gong face, each wider than the one before. Radius, height over the middle of the gong, when it
	-- lights, how thick and how see-through.
	local rings = {
		{ 1.5, 3, 0.02, 0.22, 0.2 },
		{ 2.8, 2.05, 0.09, 0.24, 0.15 },
		{ 4, 1.8, 0.18, 0.26, 0.15 },
		{ 5, 1.55, 0.27, 0.28, 0.15 },
		{ 5.8, 1.1, 0.36, 0.3, 0.15 },
		{ 6.7, 0.45, 0.46, 0.36, 0.2 },
		{ 7.3, 0.1, 0.6, 0.4, 0.4 },
		{ 7.9, -0.2, 0.72, 0.5, 0.65 },
	}
	local reach = 4 / 3 * math.tan(math.pi / 8)
	for n, ring in rings do
		local r, h, when = ring[1], ring[2], ring[3]
		local last = if n < #rings then rings[n + 1][3] else 0.86
		for k = 0, 3 do
			local a0, a1 = k * math.pi / 2, (k + 1) * math.pi / 2
			local d0, d1 = r * reach, r * reach
			local out = { -math.sin(a0) * d0, -math.cos(a0) * d0 * sine, -math.cos(a0) * d0 * cosine }
			local into = { -math.sin(a1) * d1, -math.cos(a1) * d1 * sine, -math.cos(a1) * d1 * cosine }
			table.insert(bands, {
				name = "Ring",
				color = if n < 7 then "hot" else "warm",
				from = leaned(math.cos(a0) * r, math.sin(a0) * r, h),
				to = leaned(math.cos(a1) * r, math.sin(a1) * r, h),
				out = out,
				into = into,
				wide = { ring[4] * 1.4, ring[4] * 1.4 },
				clear = { ring[5] + 0.35, ring[5] + 0.35 },
				dots = 4,
				runs = 0,
				bright = 1.6,
				shines = 0.4,
				isOut = function(now: number): boolean
					local x = (now % BEAT) / BEAT
					return x >= when and x < last
				end,
				light = true,
			})
		end
	end
	-- Thick arcs from both pole tips to the armature, and one that leaps below it from pole to pole. Each has three shapes that
	-- take turns.
	local arcs = {
		{ { -1.95, 0.9, 0 }, { -0.45, 0.9, 0 }, 0.45 },
		{ { 1.95, 0.9, 0 }, { 0.45, 0.9, 0 }, 0.45 },
		{ { -2.1, 0.7, -0.7 }, { 2.1, 0.7, -0.7 }, 0.25 },
	}
	for i, arc in arcs do
		local from, to, wide = arc[1] :: { number }, arc[2] :: { number }, arc[3] :: number
		for shape = 0, 2 do
			local up = (shape - 1) * 0.9 - (if i == 3 then 0.9 else 0)
			table.insert(bands, {
				name = "Arc",
				color = if i == 3 then "warm" else "hot",
				from = from,
				to = to,
				out = { 0, up, -0.5 + 0.5 * shape },
				into = { 0, -up * 0.6, 0.5 - 0.4 * shape },
				wide = { wide, wide },
				clear = { 0, 0 },
				dots = 8,
				runs = 0,
				bright = 3,
				shines = 0.9,
				isOut = function(now: number): boolean
					return math.floor(now * 13 + i) % 3 == shape
				end,
			})
		end
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 7.5, -5 }, color = "core", reach = 18, bright = 3, beats = true },
		{ at = { 0, 0.5, -3.5 }, color = "warm", reach = 7, bright = 3, beats = true },
	}
	return made
end

-- Silencer: the big ember breathes and turns in its claw of blades and throws amber arcs to their tips, indigo smoke rolls out,
-- and rings of sound come from outside, close in and are gone before they reach the blades.
local function silencer(): ShowpieceKit.Scene
	local ember = { 0, -0.2, 0 }
	local made = scene(
		"WarlordEmp",
		{ hot = { 255, 222, 150 }, warm = { 255, 130, 30 }, core = { 122, 80, 255 }, smoke = { 84, 56, 170 } },
		function(_, now)
			return 0, 0.08 * wave(now, 26), 0, 0, turns(now, 3), 0
		end,
		function(now: number)
			return 0.9 + 0.22 * wave(now, 25) + 0.05 * wave(now, 113)
		end
	)
	made.bones = { HaloA = { at = ember } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Detail.HaloA"] = "HaloA" }
	made.air = {
		halo(ember, "warm", 8, 0.72),
		halo(ember, "warm", 4, 0.7),
		motes({ 0, 2.8, 0 }, "hot", 2.5, { 1, 2 }, 25, "Top"),
		puffs("Smoke", { 0, 5.6, 0 }, "smoke", 2.2, { 1, 3.6 }, 0.5, { 0.9, 1.6 }, 30, "Top"),
		puffs("Smoke", { 0, -1, -5.6 }, "smoke", 1.1, { 1, 3 }, 0.62, { 0.7, 1.3 }, 30, "Front", { 0, 0.6, 0 }),
		puffs("Smoke", { 5, -1, 2.9 }, "smoke", 1.1, { 1, 3 }, 0.62, { 0.7, 1.3 }, 30, "Top", { 0.4, 0, 0.2 }),
		puffs("Smoke", { -5, -1, 2.9 }, "smoke", 1.1, { 1, 3 }, 0.62, { 0.7, 1.3 }, 30, "Top", { -0.4, 0, 0.2 }),
		halo({ 0, -4.3, -3.4 }, "core", 2.6, 0.5),
		halo({ 5.4, 0, 3.1 }, "core", 4, 0.68),
		halo({ -5.4, 0, 3.1 }, "core", 4, 0.68),
	}
	local bands: { ShowpieceKit.Band } = {}
	-- Three sides of the lantern, each with a wave front that steps inward and fades.
	for side = 0, 2 do
		local a = side * 2 * math.pi / 3
		for step = 0, 3 do
			local r, tall = 9.4 - 0.85 * step, 4.2 - 0.6 * step
			local bend = 0.9 + 0.3 * step
			local function spot(v: number, back: number): { number }
				return { math.cos(a) * (r - back), -0.3 + v, -math.sin(a) * (r - back) }
			end
			local see = ({ 0.55, 0.3, 0.3, 0.65 })[step + 1]
			table.insert(bands, {
				name = "Sound",
				color = "core",
				from = spot(-tall, bend),
				to = spot(tall, bend),
				out = { math.cos(a) * bend * 1.3, tall * 0.6, -math.sin(a) * bend * 1.3 },
				into = { -math.cos(a) * bend * 1.3, tall * 0.6, math.sin(a) * bend * 1.3 },
				wide = { 0.35, 0.35 },
				clear = { see, see },
				dots = 2,
				runs = 0,
				bright = 2,
				shines = 0.6,
				isOut = function(now: number): boolean
					-- Two fronts at a time, half a period apart.
					return math.floor((now + side * 0.6) % 1.8 / 0.45) % 2 == step % 2
				end,
				light = true,
			})
		end
	end
	-- Amber arcs from the skin of the ember to the six blade tips, three tall and three short. Two shapes take turns.
	for i = 0, 5 do
		local a = math.rad(60 * i + 30)
		local r, high = if i % 2 == 0 then 3.4 else 3.9, if i % 2 == 0 then 6.7 else 4.5
		local tip = { math.cos(a) * r, high, -math.sin(a) * r }
		local far = math.sqrt(r * r + (high + 0.2) * (high + 0.2))
		local skin = { tip[1] * 2.8 / far, -0.2 + (high + 0.2) * 2.8 / far, tip[3] * 2.8 / far }
		-- A jagged bolt: straight pieces between kinks that are thrown to one side or the other.
		for shape = 0, 1 do
			local side = (shape - 0.5) * 0.8
			local points = { skin }
			for k, kick in { side + 0.4, side - 0.45, side + 0.25 } do
				local u = k / 4
				table.insert(points, {
					skin[1] + (tip[1] - skin[1]) * u - math.sin(a) * kick,
					skin[2] + (tip[2] - skin[2]) * u + (if k == 2 then -0.3 else 0.3),
					skin[3] + (tip[3] - skin[3]) * u - math.cos(a) * kick,
				})
			end
			table.insert(points, tip)
			for k = 1, #points - 1 do
				table.insert(bands, {
					name = "Arc",
					color = if shape == 1 then "hot" else "warm",
					from = points[k],
					to = points[k + 1],
					out = { 0, 0, 0 },
					into = { 0, 0, 0 },
					wide = { 0.28, 0.24 },
					clear = { 0, 0 },
					dots = 3,
					runs = 0,
					bright = 3,
					shines = 0.9,
					isOut = function(now: number): boolean
						return math.floor(now * 11 + i * 2) % 2 == shape and (now * 1.7 + i * 0.37) % 1 < 0.8
					end,
					light = true,
				})
			end
		end
	end
	made.bands = bands
	made.lamps = {
		{ at = ember, color = "warm", reach = 16, bright = 4, beats = true },
		{ at = { 0, 7.8, 0 }, color = "warm", reach = 14, bright = 2, beats = true },
	}
	return made
end

-- Thunderstone: the lightning never left the stone. It jumps the gap at the free end, leaps down to the winding, glows through the
-- glass roots, while loose shards and a low dark cloud circle the boulder.
local function thunderstone(): ShowpieceKit.Scene
	local made = scene(
		"ColossusEmp",
		{ hot = { 214, 238, 255 }, warm = { 110, 184, 255 }, core = { 40, 132, 255 }, cloud = { 96, 128, 186 } },
		function(_, now)
			return 0, 0.2 * wave(now, 22), 0, 0, turns(now, 4), 0
		end,
		function(now: number)
			return 1 + 0.14 * wave(now, 29) + 0.08 * wave(now, 223) + 0.06 * wave(now, 337, 2)
		end
	)
	made.bones = { HaloA = { at = { 0, 3, 0 } } }
	made.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	local left, right = { -0.95, 6.55, 0.12 }, { 0.95, 6.55, -0.12 }
	made.air = {
		halo({ 0, 6.55, 0 }, "core", 4.6, 0.55),
		halo({ 0, 6.55, 0 }, "hot", 1.8, 0.3),
		halo({ 0, 2.5, 0 }, "core", 13, 0.88),
		halo({ 1.5, 1.4, -3.9 }, "hot", 1.3, 0.45),
		{
			name = "Sparks",
			picture = "Dot",
			color = "hot",
			clear = 0,
			at = { 0, 6.5, 0 },
			rate = 9,
			lasts = { 0.6, 1 },
			size = { 0.45, 0.15 },
			speed = { 4, 9 },
			spread = 80,
			to = "Top",
			pull = { 0, -18, 0 },
			shines = true,
			light = true,
		},
	}
	-- The storm mist: a few wide, soft clouds around the free end.
	for _, spot in { { 4.8, 5.4, 0 }, { -4.8, 6, 0 }, { 0, 5.2, 4.8 }, { 0, 6.6, -3.5 } } do
		table.insert(made.air, puffs("Cloud", spot, "cloud", 1.3, { 3.6, 6.5 }, 0.28, { 0.3, 0.8 }, 90, "Top"))
	end
	local bands: { ShowpieceKit.Band } = {}
	local function bolt(name: string, points: { { number } }, wide: number, shows: (number) -> boolean)
		for k = 1, #points - 1 do
			local a, b = points[k], points[k + 1]
			local along = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, (b[3] - a[3]) / 3 }
			-- Each stretch of a bolt kinks to one side and back.
			local jag = if k % 2 == 0 then 0.9 else -0.9
			local out = { along[1] + jag, along[2], along[3] - jag }
			local into = { along[1] - jag, along[2], along[3] + jag }
			for layer, much in { 1, 3.2 } do
				table.insert(bands, {
					name = name,
					color = if layer == 1 then "hot" else "core",
					from = a,
					to = b,
					out = out,
					into = into,
					wide = { wide * much, wide * much },
					clear = if layer == 1 then { 0, 0 } else { 0.55, 0.55 },
					dots = 6,
					runs = 0,
					bright = 3,
					shines = 0.8,
					isOut = shows,
					light = layer == 1,
				})
			end
		end
	end
	-- Three shapes of the arc across the gap, which take turns.
	local shapes = {
		{ { -0.35, 7.3, 0.3 }, { 0.4, 6.7, -0.3 } },
		{ { -0.4, 6.4, -0.4 }, { 0.25, 7.5, 0.2 } },
		{ { -0.2, 7.0, 0.1 }, { 0.5, 7.2, 0.35 } },
	}
	for i, shape in shapes do
		bolt("Arc", { left, shape[1], shape[2], right }, 0.22, function(now)
			return math.floor(now * 11) % 3 == i - 1
		end)
	end
	-- Now and then it leaps from a tip down to the winding, on one side after the other.
	for i = 0, 3 do
		local a = i * math.pi / 2 + 0.7
		local x, z = math.cos(a), math.sin(a)
		local from = if x < 0 then left else right
		bolt(
			"Leap",
			{
				from,
				{ x * 3.6 + 0.5, 5.6, z * 3.6 - 0.4 },
				{ x * 4.4 - 0.5, 2.8, z * 4.4 + 0.4 },
				{ x * 5.4, -1.4, z * 5.4 },
			},
			0.16,
			function(now: number)
				local at = now % 4.8 - i * 1.2
				return at >= 0 and at < 0.3
			end
		)
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 8, 0 }, color = "warm", reach = 18, bright = 4, beats = true },
		{ at = { 0, 1, -7.5 }, color = "core", reach = 10, bright = 2, beats = true, to = "Front" },
	}
	return made
end

-- Dead Air: the burst shell and its chips circle the frozen cooler. A broken ring of ice light hangs where the pulse was stopped,
-- cold air rolls off the rims and sinks, short sparks jump around the heart of ice, and needles glint.
local function deadAir(): ShowpieceKit.Scene
	local tip = { 0, 5.6, 0 }
	local made = scene(
		"ExtinctionEmp",
		{ hot = { 214, 240, 255 }, warm = { 120, 196, 255 }, core = { 50, 140, 255 }, air = { 170, 200, 232 } },
		function(name, now)
			if name == "Held" then
				return 0, 0, 0, 0, -turns(now, 1), 0
			end
			return 0, 0.2 * wave(now, 11), 0, 0, turns(now, 2), 0
		end,
		function(now)
			return 0.9 + 0.14 * wave(now, 29) + 0.05 * wave(now, 71)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, Held = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Detail.HaloA"] = "HaloA" }
	made.air = {
		halo(tip, "core", 9, 0.55),
		halo(tip, "warm", 4.6, 0.5),
		halo({ 0, 7.1, 0 }, "hot", 1.8, 0.25),
		motes(tip, "hot", 2.2, { 1.2, 2.6 }, 180, "Top"),
		motes({ 0, -1, 0 }, "warm", 2, { 3, 4.5 }, 180, "Front"),
	}
	-- Needles of ice that hang still where the ring is, and glint.
	for i, at in { { 7.4, 1, 1.6 }, { -3.2, 0.2, -6.8 }, { -6.6, -0.8, 3.6 }, { 2.4, -0.3, 7.2 } } do
		table.insert(made.air, halo(at, "hot", 1 + 0.2 * (i % 2), 0.15))
	end
	-- Cold air rolls off the discs and sinks.
	for i, at in { { 4.8, -4.2, 1.5 }, { -4.2, -2, -2 }, { 1.5, 0.2, -3.5 }, { -1.8, -4.2, 4.5 } } do
		table.insert(
			made.air,
			puffs("Cold" .. i, at, "air", 1, { 1.2, 3.8 }, 0.7, { 0.6, 1.1 }, 30, "Bottom", { 0, -0.6, 0 })
		)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	local function around(a: number): ({ number }, { number })
		local c, s = math.cos(a), math.sin(a)
		return { 7.6 * c, 0.95 * c - 0.75 * s, 7.6 * s }, { -s, -0.125 * s - 0.1 * c, c }
	end
	for i = 0, 2 do
		local a0 = i * 2 * math.pi / 3 + 0.5
		local from, out = around(a0)
		local to, into = around(a0 + 1.55)
		local pull = 7.6 * 4 / 3 * math.tan(1.55 / 4)
		for layer, wide in { 0.42, 1.5 } do
			table.insert(bands, {
				name = "Held",
				color = if layer == 1 then "hot" else "core",
				from = from,
				to = to,
				out = { out[1] * pull, out[2] * pull, out[3] * pull },
				into = { into[1] * pull, into[2] * pull, into[3] * pull },
				wide = { wide, wide * 0.3 },
				clear = { if layer == 1 then 0.05 else 0.6, 0.85 },
				dots = 6,
				runs = 0,
				bright = 1.5,
				shines = 0.8,
				on = "Held",
				light = layer == 1,
			})
		end
	end
	-- Sparks that jump around the heart, one after the other.
	for i = 0, 2 do
		local a = i * 2 * math.pi / 3
		table.insert(bands, {
			name = "Spark",
			color = "hot",
			from = { math.cos(a) * 0.7, 5.8, math.sin(a) * 0.7 },
			to = { math.cos(a + 0.9) * 2.2, 4.2, math.sin(a + 0.9) * 2.2 },
			out = { math.cos(a + 1.6) * 1.2, 0.6, math.sin(a + 1.6) * 1.2 },
			into = { 0, -1.6, 0 },
			wide = { 0.14, 0.08 },
			clear = { 0.05, 0.3 },
			dots = 5,
			runs = 0,
			bright = 2,
			shines = 0.6,
			isOut = function(now: number)
				return (now * 1.5 + i / 3) % 1 < 0.35
			end,
		})
	end
	made.lamps = {
		{ at = { 0, 7.5, 0 }, color = "warm", reach = 16, bright = 3, beats = true },
		{ at = { 0, 0, -8 }, color = "core", reach = 12, bright = 2, beats = true },
	}
	return made
end

-- Hush: the upper shell floats above the bowl and slowly sways with its prayer tablets, and the three gimbal rings rock. Threads of
-- mint light rise out of the bowl, slip through the gaps and wind around the shell, and smoke stands over the ball of mist.
local function hush(): ShowpieceKit.Scene
	local orb = { 0, 2.05, 0 }
	local made = scene(
		"GodEmp",
		{ hot = { 216, 255, 232 }, warm = { 110, 255, 180 }, core = { 30, 214, 140 }, smoke = { 130, 220, 186 } },
		function(name, now)
			if name == "HaloB" then
				return 0, 0, 0, 0.18 * wave(now, 9), 0, 0.14 * wave(now, 7, 2)
			end
			return 0, 0.45 + 0.2 * wave(now, 15), 0, 0, 0.3 * wave(now, 3), 0
		end,
		function(now)
			return 0.9 + 0.12 * wave(now, 17)
		end
	)
	made.bones = { HaloA = { at = { 0, 0.1, 0 } }, HaloB = { at = { 0, 0.1, 0 } } }
	made.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Accent.HaloA"] = "HaloA", ["Body_Accent.HaloB"] = "HaloB" }
	made.air = {
		-- A wide faint glow fills the shell, and a small bright one marks the heart.
		halo(orb, "core", 8.5, 0.72),
		halo(orb, "warm", 5.2, 0.55),
		halo(orb, "hot", 3, 0.2),
		puffs("Smoke", { 0, 3.2, 0 }, "smoke", 3.6, { 0.9, 2.8 }, 0.72, { 1.4, 2.2 }, 12, "Top"),
		motes(orb, "warm", 5, { 1.4, 2.6 }, 180, "Top", { 0, 0.3, 0 }),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	local function at(lo: number, la: number, r: number): { number }
		return { math.cos(la) * math.cos(lo) * r, 0.1 + math.sin(la) * r, -math.cos(la) * math.sin(lo) * r }
	end
	local function thread(
		i: number,
		from: { number },
		to: { number },
		out: { number },
		into: { number },
		wide: { number }
	)
		for layer, much in { 1, 4 } do
			table.insert(bands, {
				name = "Thread",
				color = if layer == 1 then "hot" else "core",
				from = from,
				to = to,
				out = out,
				into = into,
				wide = { wide[1] * much, wide[2] * much },
				clear = { if layer == 1 then 0.1 else 0.72, if layer == 1 then 0.25 else 0.8 },
				-- `SceneTools.clean` draws a thin band with so many dots as a line.
				dots = 9,
				runs = 0.22 + 0.02 * (i % 3),
				bright = 1.8,
				shines = 0.6,
				light = layer == 1,
			})
		end
	end
	local high = { -0.3, 0.55, 0.15, 0.75, -0.42, 0.42 }
	for i = 1, 6 do
		local lo = i * math.pi / 3 + math.pi / 2 + math.pi / 6
		local s = if i % 2 == 1 then 1 else -1
		local mid = at(lo, high[i], 6.9)
		local last = at(lo + s * 1.3, high[i] + 0.22, 7.3)
		local turn = { -math.sin(lo) * s, 0.1, -math.cos(lo) * s }
		local ahead = { -math.sin(lo + s * 1.3) * s, 0.2, -math.cos(lo + s * 1.3) * s }
		thread(
			i,
			{ 0, 0.8, 0 },
			mid,
			{ math.cos(lo) * 2, 4.5, -math.sin(lo) * 2 },
			{ turn[1] * 3, turn[2], turn[3] * 3 },
			{ 0.06, 0.14 }
		)
		thread(
			i,
			mid,
			last,
			{ turn[1] * 3.4, turn[2] * 3.4, turn[3] * 3.4 },
			{ ahead[1] * 3.4, ahead[2] * 3.4, ahead[3] * 3.4 },
			{ 0.14, 0.03 }
		)
	end
	-- Short level bars stand beside the threads, like a sound that dies away.
	for col, lo in { math.pi / 2 + 1, math.pi / 2 - 1.15, math.pi / 2 + 2.9 } do
		for row = 0, 2 do
			local c = at(lo, 0.42 - row * 0.1 - (col % 2) * 0.2, 7.7)
			local wide = 0.5 - 0.1 * row
			local side = { math.sin(lo) * wide, 0, math.cos(lo) * wide }
			table.insert(bands, {
				name = "Sign",
				color = "hot",
				from = { c[1] - side[1], c[2], c[3] - side[3] },
				to = { c[1] + side[1], c[2], c[3] + side[3] },
				out = { side[1] / 2, 0, side[3] / 2 },
				into = { side[1] / 2, 0, side[3] / 2 },
				wide = { 0.14, 0.14 },
				clear = { 0.15, 0.15 },
				dots = 4,
				runs = 0,
				bright = 1.8,
				shines = 0.6,
				isOut = function(now: number)
					return (now / 4 - col / 3 - row / 12) % 1 < 0.75
				end,
			})
		end
	end
	made.lamps = {
		{ at = { 0, 3.2, 0 }, color = "core", reach = 14, bright = 2.8, beats = true },
		{ at = { 0, -4, -8 }, color = "warm", reach = 10, bright = 2, beats = true },
	}
	return made
end

-- Heat Death: the last galaxy turns in its cooler on a tilted plane, with red shards of fins around it. The twelve sinks of the
-- clock float in and out of that plane, two thin orbits of light stand round it, a cross of light flares from the middle and
-- the last stars fall in from the rim.
local function heatDeath(): ShowpieceKit.Scene
	-- The way the galaxy looks: up and to the front.
	local ny, nz = 0.643, -0.766
	local middle = { 0, 0.2, 0 }
	local made = scene(
		"ForbiddenEmp",
		{ hot = { 255, 205, 215 }, warm = { 255, 70, 110 }, core = { 235, 14, 60 } },
		function(name, now)
			if name == "HaloA" then
				-- A turn round the tilted axis, written as turns round x, y and z.
				local a = turns(now, 2)
				local c, s = math.cos(a), math.sin(a)
				local rx = math.atan2(-ny * nz * (1 - c), c + nz * nz * (1 - c))
				-- The last angle keeps counting instead of jumping from half a turn to minus half a turn.
				local rz = math.atan2(nz * s, c)
				rz -= 2 * math.pi * math.round((rz + a) / (2 * math.pi))
				return 0, 0, 0, rx, math.asin(ny * s), rz
			end
			local out = 0.28 * wave(now, 12)
			return 0, ny * out, nz * out, 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.08 * wave(now, 60) + 0.05 * wave(now, 17)
		end
	)
	made.bones = { HaloA = { at = middle }, Slide = { at = middle } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Primary.Slide"] = "Slide", ["Body_Glow.Slide"] = "Slide" }
	local front = { 0, middle[2] + ny * 1.2, middle[3] + nz * 1.2 }
	made.air = {
		-- Faint glows only, so the galaxy stands on darkness.
		halo(front, "warm", 5, 0.86),
		halo(middle, "core", 14, 0.84),
		motes(front, "warm", 2, { 1, 2.4 }, 180, "Top"),
	}
	-- Bright stars that ride round with the galaxy, out along its arms.
	for i = 0, 5 do
		local r = 1.5 + 0.42 * i
		local a = math.pi * (i % 2) + 3.6 * math.log(r / 0.8)
		local x, up = math.sin(a) * r, math.cos(a) * r
		-- "Up" in the galaxy's plane leans back, and its face looks to the front.
		local at = { x, middle[2] - up * nz + ny * 0.4, middle[3] + up * ny + nz * 0.4 }
		table.insert(made.air, halo(at, "hot", if i % 3 == 0 then 0.85 else 0.6, 0.15, "HaloA"))
	end
	table.insert(made.air, {
		name = "Falling",
		picture = "Dot",
		color = "hot",
		clear = 0.15,
		at = front,
		rate = 5,
		lasts = { 1.4, 2 },
		size = { 0.6, 0.15 },
		speed = { 2.6, 3.6 },
		spread = 180,
		falls = 6,
		shines = true,
		light = true,
	})
	-- Two thin orbits of light, one in the galaxy's plane and one across it.
	local bands: { ShowpieceKit.Band } = {}
	local orbits: { { u: { number }, v: { number }, r: number, runs: number } } = {
		{ u = { 1, 0, 0 }, v = { 0, -nz, ny }, r = 5.6, runs = 0.2 },
		{ u = { 0.8, 0.6 * -nz, 0.6 * ny }, v = { 0, ny, nz }, r = 5.9, runs = -0.15 },
	}
	for _, orbit in orbits do
		local u, v, r, runs = orbit.u, orbit.v, orbit.r, orbit.runs
		local function point(a: number, along: number): { number }
			local c, s = math.cos(a) * r, math.sin(a) * r
			local dc, ds = -math.sin(a) * r * along, math.cos(a) * r * along
			if along ~= 0 then
				c, s = dc, ds
			end
			return {
				u[1] * c + v[1] * s + (if along == 0 then middle[1] else 0),
				u[2] * c + v[2] * s + (if along == 0 then middle[2] else 0),
				u[3] * c + v[3] * s + (if along == 0 then middle[3] else 0),
			}
		end
		for i = 0, 3 do
			local a, b = i * math.pi / 2, (i + 1) * math.pi / 2
			table.insert(bands, {
				name = "Orbit",
				color = "warm",
				from = point(a, 0),
				to = point(b, 0),
				out = point(a, 0.5523),
				into = point(b, 0.5523),
				wide = { 0.14, 0.14 },
				clear = { 0.3, 0.3 },
				dots = 5,
				runs = runs,
				bright = 1.8,
				shines = 0.9,
				light = true,
			})
		end
	end
	made.bands = bands
	local flare: { ShowpieceKit.Line } = {}
	for _, way in { { 7, 0 }, { -7, 0 }, { 0, 6 }, { 0, -5 } } do
		table.insert(flare, ray(front, { way[1], front[2] + way[2], front[3] }, "warm", 0.3, 0.55))
	end
	made.lines = flare
	made.lamps = {
		{ at = { 0, 4, -7 }, color = "core", reach = 12, bright = 2, beats = true },
	}
	return made
end

return SceneTools.clean({
	carBattery(),
	fridgeMagnet(),
	blackout(),
	stunBaton(),
	jammer(),
	bellRinger(),
	silencer(),
	thunderstone(),
	deadAir(),
	hush(),
	heatDeath(),
})
