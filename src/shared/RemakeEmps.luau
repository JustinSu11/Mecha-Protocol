--!strict
-- The effects of the remade EMP parts (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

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
	silencer(),
	thunderstone(),
	deadAir(),
	hush(),
	heatDeath(),
})
