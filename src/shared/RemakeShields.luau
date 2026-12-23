--!strict
-- The effects of the remade shields (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Microwave: a ball of plasma glows in the lit oven with its light bobbing, soft rounded waves walk out through the door, sparks leave the magnetron and a
-- faint shield curves past both sides.
local function microwave(): ShowpieceKit.Scene
	local made = scene(
		"JunkShield",
		{ hot = { 255, 222, 150 }, warm = { 255, 184, 60 }, core = { 255, 140, 20 } },
		function(_, now)
			return 0, 0.16 * wave(now, 40), 0, 0, 0, 0
		end,
		function(now)
			return 0.93 + 0.07 * wave(now, 30) + 0.04 * wave(now, 111, 1)
		end
	)
	-- The plasma ball, in the middle of the oven.
	local ball = { 1.5, 0.18, -1.98 }
	made.bones = { Slide = { at = ball } }
	made.air = {
		halo(ball, "core", 4.6, 0.55, "Slide"),
		halo({ 1.5, 0.3, -2.5 }, "hot", 2.2, 0.55, "Slide"),
		motes({ 0.5, 5.8, 2.4 }, "warm", 5, { 1, 2 }, 40, "Top"),
		motes({ 1.5, -1, -2.6 }, "hot", 3, { 0.4, 0.9 }, 30, "Top"),
		halo({ 0.5, 5.7, 2.4 }, "warm", 1.6, 0.4),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- A point in front of the door, which leans back: across it, up it and away from it.
	local function door(across: number, up: number, away: number): { number }
		local y = 0.2 + away * 0.927 - up * 0.375
		return { 1.5 + across, -0.75 + away * 0.375 + up * 0.927, -y }
	end
	local upward, flat = { 0, 0.927, 0.375 }, { 1, 0, 0 }
	local function times(way: { number }, by: number): { number }
		return { way[1] * by, way[2] * by, way[3] * by }
	end
	-- Three waves, further out and bigger each. Two of them show at a time, and they walk outward.
	for k = 0, 2 do
		local away, w, h = 5.1 + 1.15 * k, 3 + 0.55 * k, 2.4 + 0.5 * k
		local function out(now: number): boolean
			return (now / 1.25 - k) % 3 < 2
		end
		for _, x in { -1, 1 } do
			for _, z in { -1, 1 } do
				table.insert(bands, {
					name = "Wave",
					color = "warm",
					from = door(x * w, 0, away),
					to = door(0, z * h, away),
					out = times(upward, z * h * 0.95),
					into = times(flat, -x * w * 0.95),
					wide = { 0.28, 0.28 },
					clear = { 0.25 + 0.2 * k, 0.25 + 0.2 * k },
					dots = 3,
					runs = 0,
					bright = 2,
					shines = 0.8,
					isOut = out,
					light = k == 0,
				})
			end
		end
	end
	-- The shield, a pane's outline past each side: thin upright curves.
	for _, side in { -1, 1 } do
		for i, z in { -3, 0, 3 } do
			local x = side * (if i == 2 then 6.9 else 6.2)
			table.insert(bands, {
				name = "Shield",
				color = "core",
				from = { x, -3, z },
				to = { x, 4, z },
				out = { side * 2, 2.2, 0 },
				into = { -side * 2, 2.2, 0 },
				wide = { 0.18, 0.18 },
				clear = { 0.5, 0.5 },
				dots = 3,
				runs = 0.1 * i,
				bright = 1.6,
				shines = 1,
			})
		end
	end
	made.lamps = {
		{ at = { 1.5, 1, -5.6 }, color = "warm", reach = 12, bright = 2.5, beats = true, to = "Front" },
		{ at = { 0.5, 7.5, 2 }, color = "core", reach = 8, bright = 2 },
	}
	return made
end

-- Satellite Dish: rings of light walk out from the middle of the mirror to the horn's side and back, the horn shines and motes are
-- drawn into the dish. A thin shield curves past both sides.
local function satelliteDish(): ShowpieceKit.Scene
	local made = scene(
		"SalvageShield",
		{ hot = { 214, 250, 255 }, warm = { 110, 226, 255 }, core = { 30, 190, 235 } },
		still,
		function(now)
			return 0.92 + 0.08 * wave(now, 33)
		end
	)
	-- The dish looks up and forward. `on` gives a point `h` out along its axis and `r` to the side of it, at the angle `a`.
	local c, s = 0.695, 0.719
	local function on(h: number, r: number, a: number): { number }
		local x, v = r * math.cos(a), r * math.sin(a)
		return { x, -0.15 + h * c + v * s, 0.55 - h * s + v * c }
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- A ring of two half circles.
	local function ring(
		name: string,
		h: number,
		r: number,
		color: string,
		wide: number,
		clear: number,
		isOut: ((number) -> boolean)?
	)
		for _, half in { 1, -1 } do
			local pull = on(0, half * r * 4 / 3, math.pi / 2)
			local way = { pull[1], pull[2] + 0.15, pull[3] - 0.55 }
			table.insert(bands, {
				name = name,
				color = color,
				from = on(h, r, 0),
				to = on(h, r, math.pi),
				out = way,
				into = { -way[1], -way[2], -way[3] },
				wide = { wide, wide },
				clear = { clear, clear },
				dots = 3,
				runs = 0.3 * half,
				bright = 1.8,
				shines = 0.7,
				isOut = isOut,
				light = half == 1,
			})
		end
	end
	-- Four rings from the hub to the rim, and a brighter one that walks over them.
	for i, r in { 1.4, 2.5, 3.6, 4.7 } do
		local h = r * r / 22.4 + 0.5
		ring("Ripple", h, r, "core", 0.2, 0.3, nil)
		ring("Walk", h + 0.1, r, "warm", 0.45, 0.2, function(now)
			return (now / 0.625 - i) % 4 < 1
		end)
	end
	local horn = on(6.6, 0, 0)
	made.air = {
		halo(horn, "warm", 3.4, 0.35),
		halo(horn, "hot", 1.3, 0.1),
		halo(on(3.9, 0, 0), "core", 3.2, 0.55),
		halo(on(1.6, 0, 0), "warm", 2.6, 0.5),
		motes(on(1, 0, 0), "warm", 7, { 1.2, 3 }, 55, "Top", { 0, 0, -0.5 }),
	}
	-- The shield, a pane's outline past each side: thin upright curves.
	for _, side in { -1, 1 } do
		for i, z in { -3, 0, 3 } do
			local x = side * (if i == 2 then 6.9 else 6.2)
			table.insert(bands, {
				name = "Shield",
				color = "core",
				from = { x, -2.6, z },
				to = { x, 4.4, z },
				out = { side * 2, 2.2, 0 },
				into = { -side * 2, 2.2, 0 },
				wide = { 0.18, 0.18 },
				clear = { 0.5, 0.5 },
				dots = 3,
				runs = 0.1 * i,
				bright = 1.6,
				shines = 1,
			})
		end
	end
	made.lines = { ray(on(2, 0, 0), horn, "hot", 1.1, 0.55) }
	made.lamps = { { at = on(6, 0, 0), color = "warm", reach = 14, bright = 2.5, beats = true, to = "Front" } }
	return made
end

-- Subwoofer: the dust cap pumps to the beat, violet and hot pink standing waves hang in front of the cone and swell one after the
-- other, motes dance on them and a thin shield curves past both sides.
local function subwoofer(): ShowpieceKit.Scene
	-- The speaker looks up and forward. `on` gives a point `h` out along its axis and `r` to the side of it, at the angle `a`.
	local c, s = 0.643, 0.766
	local function on(h: number, r: number, a: number): { number }
		local x, v = r * math.cos(a), r * math.sin(a)
		return { x, 0.85 + h * c + v * s, -1.55 - h * s + v * c }
	end
	local made = scene(
		"StreetShield",
		{ hot = { 255, 150, 222 }, warm = { 255, 50, 160 }, core = { 150, 60, 255 } },
		function(_, now)
			local push = 0.3 * wave(now, 36)
			return 0, push * c, -push * s, 0, 0, 0
		end,
		function(now)
			return 0.9 + 0.14 * wave(now, 36)
		end
	)
	made.bones = { Slide = { at = on(-1.7, 0, 0) } }
	made.meshes = { ["Body_Primary.Slide"] = "Slide" }
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	local function ring(h: number, r: number, color: string, wide: number, clear: number, isOut: ((number) -> boolean)?)
		for _, half in { 1, -1 } do
			local side, up = half * r * 4 / 3 * s, half * r * 4 / 3 * c
			table.insert(bands, {
				name = "Wave",
				color = color,
				from = on(h, r, 0),
				to = on(h, r, math.pi),
				out = { 0, side, up },
				into = { 0, -side, -up },
				wide = { wide, wide },
				clear = { clear, clear },
				dots = 3,
				runs = 0.4 * half,
				bright = 2,
				shines = 0.6,
				isOut = isOut,
				light = half == 1,
			})
		end
	end
	for i, r in { 4.6, 3.8, 3, 2.2 } do
		local h = 0.75 + 1.15 * i
		local color = if i % 2 == 0 then "warm" else "core"
		ring(h, r, color, 0.17, 0.3, nil)
		ring(h, r, color, 0.5, 0.35, function(now)
			return (now / 0.3125 - i) % 4 < 1
		end)
	end
	made.air = {
		halo(on(-0.6, 0, 0), "warm", 3.6, 0.62),
		motes(on(1.2, 0, 0), "hot", 5, { 1, 2.2 }, 45, "Top", { 0, 0, -0.6 }),
		motes(on(1.2, 0, 0), "core", 4, { 1.4, 2.6 }, 65, "Front", { 0, 0.8, 0 }),
	}
	-- The shield, a pane's outline past each side: thin upright curves.
	for _, side in { -1, 1 } do
		for i, z in { -3, 0, 3 } do
			local x = side * (if i == 2 then 7 else 6.4)
			table.insert(bands, {
				name = "Shield",
				color = "core",
				from = { x, -2.6, z },
				to = { x, 4.6, z },
				out = { side * 2, 2.2, 0 },
				into = { -side * 2, 2.2, 0 },
				wide = { 0.18, 0.18 },
				clear = { 0.5, 0.5 },
				dots = 3,
				runs = 0.1 * i,
				bright = 1.6,
				shines = 1,
			})
		end
	end
	made.lamps = { { at = on(4.5, 0, 0), color = "warm", reach = 14, bright = 2, beats = true, to = "Front" } }
	return made
end

-- Riot Screen: the edges of the six smoked shields light up one after the other round the drum, the vanes turn round the slotted
-- lamp at the free end and the lens on top shines blue.
local function riotScreen(): ShowpieceKit.Scene
	local made = scene(
		"RiotShield",
		{ hot = { 196, 228, 255 }, warm = { 70, 160, 255 }, core = { 20, 96, 255 } },
		function(_, now)
			return 0, 0, 0, 0, turns(now, 4), 0
		end,
		function(now)
			return 0.85 + 0.1 * wave(now, 21)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Hardware.HaloA"] = "HaloA" }
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- Beside the lit edge of each shield, in the order the light runs.
	for i, edge in
		{
			{ 5.94, -2.67 },
			{ 0.66, -6.48 },
			{ -5.29, -3.81 },
			{ -5.94, 2.67 },
			{ -0.66, 6.48 },
			{ 5.29, 3.81 },
		}
	do
		table.insert(bands, {
			name = "Edge",
			color = "warm",
			from = { edge[1] * 0.97, -2.2, edge[2] * 0.97 },
			to = { edge[1] * 0.97, 1.8, edge[2] * 0.97 },
			out = { 0, 1.4, 0 },
			into = { 0, 1.4, 0 },
			wide = { 0.5, 0.5 },
			clear = { 0.2, 0.2 },
			dots = 3,
			runs = 0.5,
			bright = 2,
			shines = 0.7,
			isOut = function(now: number): boolean
				return (now / 0.9 - i) % 6 < 1.4
			end,
			light = true,
		})
	end
	made.air = {
		halo({ 0, 4.8, 0 }, "core", 8.5, 0.72),
		halo({ 0, 7.4, 0 }, "warm", 3, 0.5),
		motes({ 0, 7.4, 0 }, "hot", 4, { 0.6, 1.2 }, 24, "Top"),
		puffs("Shaft", { 0, 7.2, 0 }, "core", 2.5, { 1.2, 2.4 }, 0.72, { 0.9, 1.4 }, 6, "Top"),
	}
	made.lamps = {
		{ at = { 0, 8.8, 0 }, color = "core", reach = 10, bright = 2.5, beats = true },
	}
	return made
end

-- Radar Dome: the antenna turns inside the dome and its green beam goes round with it, fading out behind, while a ring of light
-- breathes around the base.
local function radarDome(): ShowpieceKit.Scene
	local made = scene(
		"MilitaryShield",
		{ hot = { 214, 255, 224 }, warm = { 90, 255, 150 }, core = { 20, 205, 90 } },
		function(_, now)
			return 0, 0, 0, 0, turns(now, 4), 0
		end,
		function(now)
			return 0.9 + 0.1 * wave(now, 25)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- The sweep: blades of light from the face of the antenna to the dome, each further behind and fainter.
	for i, trail in { 0, 0.22, 0.46 } do
		local x, z = math.sin(trail), -math.cos(trail)
		table.insert(bands, {
			name = "Sweep",
			color = if i == 1 then "warm" else "core",
			from = { x * 1.2, 0.8, z * 1.2 },
			to = { x * 6, 0.8, z * 6 },
			out = { x, 0, z },
			into = { x, 0, z },
			wide = { 1.6, 6.2 },
			clear = { 0.2 + 0.22 * i, 0.55 + 0.14 * i },
			dots = 3,
			runs = 0.6,
			bright = 2,
			shines = 0.8,
			on = "HaloA",
			light = i == 1,
		})
	end
	-- The ring around the base.
	for _, half in { 1, -1 } do
		for layer, wide in { 0.22, 0.9 } do
			table.insert(bands, {
				name = "Ring",
				color = if layer == 1 then "warm" else "core",
				from = { 6.8, -3.1, 0 },
				to = { -6.8, -3.1, 0 },
				out = { 0, 0, half * 9.07 },
				into = { 0, 0, -half * 9.07 },
				wide = { wide, wide },
				clear = if layer == 1 then { 0.25, 0.25 } else { 0.72, 0.72 },
				dots = 3,
				runs = 0.25 * half,
				bright = 1.8,
				shines = 0.8,
				light = layer == 1,
			})
		end
	end
	-- The shield round the dome, a few thin curves past each side.
	for _, side in { -1, 1 } do
		for i, z in { -2.6, 0, 2.6 } do
			local x = side * (if i == 2 then 6.8 else 6.2)
			table.insert(bands, {
				name = "Shield",
				color = "core",
				from = { x, -2, z },
				to = { x, 4.5, z },
				out = { side * 1.6, 2.2, 0 },
				into = { -side * 1.6, 2.2, 0 },
				wide = { 0.16, 0.16 },
				clear = { 0.55, 0.55 },
				dots = 3,
				runs = 0.1 * i,
				bright = 1.5,
				shines = 1,
			})
		end
	end
	made.air = {
		halo({ 0, 0.3, 0 }, "core", 10, 0.7),
		halo({ 0, 0.3, 0 }, "warm", 4, 0.6),
		halo({ 0, 6.9, 0 }, "warm", 1.6, 0.25),
		motes({ 0, -2.4, 0 }, "warm", 5, { 0.8, 2 }, 60, "Top"),
	}
	made.lamps = { { at = { 0, 1.2, -8.5 }, color = "core", reach = 12, bright = 2.5, beats = true } }
	return made
end

-- Rampart: the furnace swells slowly, the iron shutter over its mouth lifts and settles on the heat, embers rise through the clear
-- pane and the light stands out of the five fire mouths between the bastions.
local function rampart(): ShowpieceKit.Scene
	local made = scene(
		"SiegeShield",
		{ hot = { 255, 216, 150 }, warm = { 255, 136, 36 }, core = { 236, 74, 10 } },
		function(_, now)
			return 0, 0.18 + 0.18 * wave(now, 13), 0, 0, 0, 0
		end,
		function(now)
			return 0.9 + 0.13 * wave(now, 20) + 0.04 * wave(now, 97, 1)
		end
	)
	made.bones = { Slide = { at = { 0, 4.4, 0 } } }
	made.meshes = { ["Body_Hardware.Slide"] = "Slide" }
	local lines: { ShowpieceKit.Line } = {}
	made.lines = lines
	-- The fire mouths sit halfway between the bastions, the first one 36 degrees past the front bastion.
	for k = 0, 4 do
		local a = math.rad(90 + 36 + 72 * k)
		local x, z = math.cos(a), -math.sin(a)
		table.insert(lines, {
			from = { x * 3.9, -0.9, z * 3.9 },
			to = { x * 7.4, -0.9, z * 7.4 },
			color = "warm",
			wide = 0.8,
			spreads = 2,
			bright = 1.3,
			clear = { 0.72, 1 },
			streaks = 0.5,
			speed = 0,
		})
	end
	made.air = {
		halo({ 0, 4.2, 0 }, "core", 8, 0.7),
		halo({ 0, 4.6, 0 }, "hot", 3, 0.6),
		motes({ 0, 6, 0 }, "warm", 8, { 1.2, 2.6 }, 30, "Top"),
	}
	made.lamps = {
		{ at = { 0, 7.8, 0 }, color = "warm", reach = 14, bright = 3, beats = true },
		{ at = { 0, -0.9, -8.6 }, color = "core", reach = 8, bright = 2, beats = true, to = "Front" },
	}
	return made
end

-- Warlord's Ward: the gold war crests turn round the pink-red heart between the four sails, torn red ribbons stir by the foot, gold
-- motes drift out and two thin panes of the ward stand just outside.
local function warlordsWard(): ShowpieceKit.Scene
	local made = scene(
		"WarlordShield",
		{ hot = { 255, 170, 180 }, warm = { 255, 56, 92 }, core = { 214, 12, 52 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0, 0, 0, turns(now, 4), 0
			end
			return 0, 0, 0, 0, 0.14 * wave(now, 19), 0
		end,
		function(now)
			return 0.9 + 0.09 * wave(now, 30)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- The torn ribbons, tied low at the four corners.
	for i, deg in { 45, 135, 225, 315 } do
		local a = math.rad(deg)
		local x, z = math.cos(a), -math.sin(a)
		table.insert(bands, {
			name = "Ribbon",
			color = if i % 2 == 0 then "warm" else "core",
			from = { x * 4, -3.4, z * 4 },
			to = { x * 5.6 - math.sin(a) * 2, -4.8, z * 5.6 - math.cos(a) * 2 },
			out = { x * 1.6, 0.4, z * 1.6 },
			into = { -math.sin(a) * 1.4, -1.2, -math.cos(a) * 1.4 },
			wide = { 0.55, 0.15 },
			clear = { 0.05, 0.5 },
			dots = 3,
			runs = 0.3,
			bright = 1.2,
			shines = 0.2,
			on = "HaloB",
			light = i % 2 == 1,
		})
	end
	-- The panes of the ward, one in front and one behind, each a bent net of thin curves.
	for _, side in { -1, 1 } do
		for i, x in { -2.8, 0, 2.8 } do
			local z = side * (if i == 2 then 7.8 else 7.2)
			table.insert(bands, {
				name = "Ward",
				color = "warm",
				from = { x, -2.5, z },
				to = { x, 3.8, z },
				out = { 0, 2, side },
				into = { 0, 2, -side },
				wide = { 0.1, 0.1 },
				clear = { 0.65, 0.65 },
				dots = 3,
				runs = 0.15 * i,
				bright = 1.4,
				shines = 1,
			})
		end
	end
	made.air = {
		halo({ 0, 0, 0 }, "core", 10, 0.75),
		halo({ 0, 0, 0 }, "warm", 4, 0.6),
		motes({ 0, 0, 0 }, "hot", 8, { 1.8, 2.8 }, 180, "Front", { 0, 0.4, 0 }),
	}
	made.lamps = {
		{ at = { 0, 0, -8.5 }, color = "warm", reach = 12, bright = 2.5, beats = true },
		{ at = { 0, 8.5, 0 }, color = "warm", reach = 9, bright = 2, beats = true },
	}
	return made
end

-- Mountain Heart: the crystals in the split geode breathe with light, loose ones float in the gap, motes rise out of it and threads
-- of light jump between the two halves.
local function mountainHeart(): ShowpieceKit.Scene
	local made = scene(
		"ColossusShield",
		{ hot = { 196, 255, 240 }, warm = { 52, 236, 196 }, core = { 0, 170, 140 } },
		function(_, now)
			return 0, 0.32 * wave(now, 17), 0, 0, 0.16 * wave(now, 11), 0
		end,
		function(now)
			return 0.86 + 0.18 * wave(now, 20)
		end
	)
	made.bones = { HaloA = { at = { 0, 1, -1.5 } } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA" }
	made.air = {
		halo({ 0, 0.5, -0.5 }, "core", 10, 0.72),
		halo({ 0, -1.6, -1.5 }, "warm", 4.5, 0.62),
		motes({ 0, -2, -1 }, "warm", 6, { 1.2, 2.8 }, 35, "Top", { 0, 0.2, -0.3 }),
		motes({ 0, 0, -1 }, "hot", 3, { 1, 2.2 }, 80, "Front"),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- Where each thread leaves one half and gets to the other, and which way it sags.
	for i, thread in
		{
			{ { -2.2, 2.6, -2 }, { 2.3, 1.2, -2.6 }, 1.4 },
			{ { -2.3, -0.8, -2.6 }, { 2.2, 1.9, -1 }, -1.2 },
			{ { -2.2, 1.4, 0.6 }, { 2.3, 3, 1.4 }, 1.6 },
		}
	do
		local from, to, sag = thread[1] :: { number }, thread[2] :: { number }, thread[3] :: number
		table.insert(bands, {
			name = "Thread",
			color = "hot",
			from = from,
			to = to,
			out = { 1.6, sag, -0.8 },
			into = { 1.6, -sag, 0.8 },
			wide = { 0.14, 0.14 },
			clear = { 0.15, 0.15 },
			dots = 4,
			runs = 1.2,
			bright = 2.4,
			shines = 0.8,
			isOut = function(now: number): boolean
				return (now / 1.3 + i * 0.9) % 3 < 0.8
			end,
			light = i == 1,
		})
	end
	-- The panes of the ward, past each side.
	for _, side in { -1, 1 } do
		for i, z in { -3, 0, 3 } do
			local x = side * (if i == 2 then 7.6 else 7)
			table.insert(bands, {
				name = "Ward",
				color = "warm",
				from = { x, -3, z },
				to = { x, 4, z },
				out = { side * 1.4, 2.2, 0 },
				into = { -side * 1.4, 2.2, 0 },
				wide = { 0.14, 0.14 },
				clear = { 0.62, 0.62 },
				dots = 3,
				runs = 0.12 * i,
				bright = 1.4,
				shines = 1,
			})
		end
	end
	made.lamps = {
		{ at = { 0, 2.5, -5 }, color = "warm", reach = 14, bright = 2.5, beats = true },
		{ at = { 0, 1, 0 }, color = "core", reach = 8, bright = 4, beats = true },
	}
	return made
end

-- Stormwall: two rings of vanes turn against each other round the calm eye, torn roof metal goes with them, wind streaks circle
-- the casing, rain is dragged round and mist hangs about it.
local function stormwall(): ShowpieceKit.Scene
	local made = scene(
		"CataclysmShield",
		{ hot = { 208, 255, 248 }, warm = { 80, 230, 220 }, core = { 20, 200, 200 }, mist = { 120, 160, 170 } },
		function(name, now)
			local turn = if name == "HaloA"
				then turns(now, 3)
				elseif name == "HaloB" then -turns(now, 4)
				else turns(now, 4)
			return 0, 0, 0, 0, 0, turn
		end,
		function(now)
			return 0.9 + 0.1 * wave(now, 19) + 0.04 * wave(now, 89)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } }, Wind = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Accent.HaloB"] = "HaloB" }
	made.air = {
		halo({ 0, 0, -5 }, "warm", 5, 0.68),
		halo({ 0, 0, 5 }, "warm", 5, 0.68),
		halo({ 0, 0, 0 }, "core", 17, 0.7),
		motes({ 6, 4, -2 }, "hot", 2.5, { 3, 5 }, 40, "Bottom", { -3, -2, 0 }),
		motes({ -6, -3, 2 }, "hot", 2.5, { 3, 5 }, 40, "Top", { 3, 2, 0 }),
		puffs("MistA", { 6.5, -3, 0 }, "mist", 1.2, { 2, 4.5 }, 0.8, { 1, 2 }, 60, "Top"),
		puffs("MistB", { -6.5, 3, 0 }, "mist", 1.2, { 2, 4.5 }, 0.8, { 1, 2 }, 60, "Bottom"),
	}
	local bands: { ShowpieceKit.Band } = {}
	local function arc(a: number, sweep: number, r: number, z: number, wide: number, clear: number, on: string)
		local k = 4 / 3 * math.tan(sweep / 4) * r
		local b = a + sweep
		table.insert(bands, {
			name = "Wind",
			color = if wide > 0.4 then "core" else "hot",
			from = { math.cos(a) * r, math.sin(a) * r, z },
			to = { math.cos(b) * r, math.sin(b) * r, z },
			out = { -math.sin(a) * k, math.cos(a) * k, 0 },
			into = { -math.sin(b) * k, math.cos(b) * k, 0 },
			wide = { 0.05, wide },
			clear = { 0.9, clear },
			dots = 8,
			runs = 0,
			bright = 1.6,
			shines = 0.8,
			on = on,
			light = z < 0,
		})
	end
	-- Wind round the casing.
	for i = 0, 5 do
		arc(i * math.pi / 3, 1.1, 7.6 + 0.5 * (i % 3), -4.5 + 1.8 * i, if i % 2 == 0 then 0.7 else 0.25, 0.45, "Wind")
	end
	-- Thin lines of spray that turn with the inner ring, in front of the eye and behind it.
	for i = 0, 2 do
		arc(i * 2 * math.pi / 3, -1.4, 3.4, -5.2, 0.22, 0.3, "HaloB")
		arc(i * 2 * math.pi / 3 + 1, -1.4, 3.4, 5.2, 0.22, 0.3, "HaloB")
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 0, -8 }, color = "core", reach = 14, bright = 3, beats = true, to = "Front" },
		{ at = { 0, 0, 8 }, color = "core", reach = 8, bright = 2, beats = true, to = "Back" },
	}
	return made
end

-- Amber Shell: the scutes of the turtle's back rise and sink on the light of the amber, the toothed rim turns slowly round it,
-- bone dust hangs in the glow and a faint field of amber arcs stands around it.
local function amberShell(): ShowpieceKit.Scene
	local made = scene(
		"ExtinctionShield",
		{ hot = { 255, 222, 150 }, warm = { 255, 160, 40 }, core = { 255, 88, 4 }, dust = { 214, 176, 120 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0, 0, 0, turns(now, 1), 0
			end
			return 0, 0.22 + 0.22 * wave(now, 17), 0, 0, 0, 0
		end,
		function(now)
			return 0.82 + 0.08 * wave(now, 17, 0.8) + 0.03 * wave(now, 67)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, Slide = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Primary.Slide"] = "Slide" }
	made.air = {
		halo({ 0, 0, 0 }, "core", 13, 0.88),
		halo({ 0, -5, 0 }, "warm", 5, 0.8),
		motes({ 0, -3, 0 }, "hot", 3, { 1, 2.2 }, 140, "Top"),
		motes({ 0, 2, 0 }, "warm", 3, { 1.6, 2.8 }, 180, "Top"),
		puffs("Dust", { 0, -5, 0 }, "dust", 1.4, { 2, 5 }, 0.8, { 0.5, 1 }, 90, "Top"),
	}
	local field: { ShowpieceKit.Band } = {}
	-- Three faint cells of a honeycomb a side, bent around the shell: a piece of the field of plates.
	local function on(side: number, y: number, z: number): { number }
		return { side * math.sqrt(7.3 * 7.3 - y * y - z * z), y, z }
	end
	local cell = 1.75
	local drawn: { [string]: boolean } = {}
	for _, side in { -1, 1 } do
		for _, middle in { { 1.5, 0 }, { -1.12, 1.52 }, { -1.12, -1.52 } } do
			for i = 0, 5 do
				local a, b = i * math.pi / 3, (i + 1) * math.pi / 3
				local from = on(side, middle[1] + cell * math.sin(a), middle[2] + cell * math.cos(a))
				local to = on(side, middle[1] + cell * math.sin(b), middle[2] + cell * math.cos(b))
				-- Two cells that touch share an edge, which is only drawn once.
				local key = `{side} {math.round((from[2] + to[2]) * 2)} {math.round((from[3] + to[3]) * 2)}`
				if drawn[key] then
					continue
				end
				drawn[key] = true
				local third = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
				table.insert(field, {
					name = "Field",
					color = "warm",
					from = from,
					to = to,
					out = third,
					into = third,
					wide = { 0.14, 0.14 },
					clear = { 0.66, 0.66 },
					dots = 3,
					runs = 0.3,
					bright = 1.4,
					shines = 0.9,
				})
			end
		end
	end
	made.bands = field
	made.lamps = {
		{ at = { 0, 0, -8 }, color = "warm", reach = 9, bright = 2, beats = true, to = "Front" },
		{ at = { 0, 7.5, 0 }, color = "core", reach = 8, bright = 2, beats = true, to = "Top" },
	}
	return made
end

-- Untouchable: a cube in four dimensions. The room inside sways in the frame with a faint ghost of itself around it, a second
-- faint cube of light hangs between the room and the frame, and specks of light drift up through both.
local function untouchable(): ShowpieceKit.Scene
	local made = scene(
		"ForbiddenShield",
		{ hot = { 224, 198, 255 }, warm = { 150, 52, 255 }, core = { 110, 36, 255 }, cyan = { 90, 196, 255 } },
		function(_, now)
			return 0, 0.2 * wave(now, 13), 0, 0, 0.16 * wave(now, 5), 0
		end,
		function(now)
			return 0.85 + 0.1 * wave(now, 23) + 0.05 * wave(now, 61, 1)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
	made.air = {
		halo({ 0, 0, 0 }, "core", 11, 0.64),
		halo({ 0, -5, 0 }, "warm", 4, 0.6),
		motes({ 0, -3, 0 }, "hot", 3, { 1.2, 2.4 }, 80, "Top"),
		motes({ 0, 0, 0 }, "cyan", 2.5, { 1.8, 3 }, 180, "Top"),
	}
	local bands: { ShowpieceKit.Band } = {}
	local function line(a: { number }, b: { number }, color: string, clear: number)
		local third = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, (b[3] - a[3]) / 3 }
		table.insert(bands, {
			name = "Ghost",
			color = color,
			from = a,
			to = b,
			out = third,
			into = third,
			wide = { 0.24, 0.24 },
			clear = { clear, clear },
			dots = 3,
			runs = 0.25,
			bright = 1.4,
			shines = 0.9,
			on = "HaloA",
			light = color ~= "cyan",
		})
	end
	local size = 5.1
	for _, s in { -1, 1 } do
		for _, t in { -1, 1 } do
			local color = if s * t > 0 then "cyan" else "warm"
			line({ -size, s * size, t * size }, { size, s * size, t * size }, color, 0.15)
			line({ s * size, -size, t * size }, { s * size, size, t * size }, color, 0.15)
			line({ s * size, t * size, -size }, { s * size, t * size, size }, color, 0.15)
		end
	end
	made.bands = bands
	made.lamps = {
		{ at = { -8, 0, -3 }, color = "warm", reach = 11, bright = 2.4, beats = true },
		{ at = { 8, 0, 3 }, color = "cyan", reach = 11, bright = 2, beats = true },
	}
	return made
end

return {
	microwave(),
	satelliteDish(),
	subwoofer(),
	riotScreen(),
	radarDome(),
	rampart(),
	warlordsWard(),
	mountainHeart(),
	stormwall(),
	amberShell(),
	untouchable(),
}
