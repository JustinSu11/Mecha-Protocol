--!strict
-- The effects of the remade shields (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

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
		halo({ 0, 0.5, -0.5 }, "core", 10, 0.78),
		halo({ 0, -1.6, -1.5 }, "warm", 4, 0.68),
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

return SceneTools.clean({
	warlordsWard(),
	mountainHeart(),
	stormwall(),
	amberShell(),
	untouchable(),
})
