--!strict
-- The effects of the remade ram plates (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Avalanche: deep blue light breathes in the two crevasses beside the steel stem, loose ice floes bob in front of them, snow
-- slides off the ledges, and a low frost fog rolls out underneath.
local function avalanche(): ShowpieceKit.Scene
	local made = scene("ColossusRamPlate", {
		hot = { 150, 205, 255 },
		warm = { 40, 122, 255 },
		core = { 8, 62, 235 },
		snow = { 232, 242, 255 },
		fog = { 156, 196, 234 },
	}, function(_, now)
		return 0, 0.28 * wave(now, 16), 0, 0, 0, 0.02 * wave(now, 11, 1)
	end, function(now)
		return 0.9 + 0.12 * wave(now, 21)
	end)
	made.bones = { HaloA = { at = { 0, 0, -1 } } }
	made.meshes = { ["Body_Hardware.HaloA"] = "HaloA" }
	local air: { ShowpieceKit.Air } = {
		halo({ -3.2, 0, -1.4 }, "core", 5, 0.68),
		halo({ 3.2, 0, -1.4 }, "core", 5, 0.68),
		motes({ 0, 3, -3.6 }, "hot", 3, { 1, 2.4 }, 180, "Front", { 0, -1.2, 0 }),
		halo({ 0, 0, -1 }, "warm", 11, 0.72),
	}
	for _, at in { { 4.2, 3.7, -2 }, { 4.8, -3.7, -1.6 }, { -4, -1.3, -2.2 }, { -5, 6, -1 } } do
		local snow = puffs("Snow", at, "snow", 2, { 0.4, 1.5 }, 0.25, { 0.4, 0.9 }, 20, "Front", { 0, -5, 0 })
		snow.lasts = { 1.4, 2 }
		table.insert(air, snow)
	end
	for _, x in { -5, 0, 5 } do
		table.insert(air, puffs("Fog", { x, -6.4, -3 }, "fog", 1.2, { 2.4, 6 }, 0.66, { 1, 1.8 }, 25, "Front"))
	end
	-- The motes live shorter than usual, so the whole cloud stays light on phones.
	air[3].lasts = { 2, 3 }
	made.air = air
	made.lamps = {
		{ at = { -3.2, 1, -5.4 }, color = "core", reach = 10, bright = 2, beats = true, to = "Front" },
		{ at = { 3.2, -1, -5.4 }, color = "core", reach = 10, bright = 2, beats = true, to = "Front" },
	}
	return made
end

-- Landslide: the deep seam through the rock is molten and breathes, loose boulders hang around the plate and rock in the air,
-- dust and grit pour from the torn net and embers creep out of the seam.
local function landslide(): ShowpieceKit.Scene
	local made = scene("CataclysmRamPlate", {
		hot = { 255, 226, 150 },
		warm = { 255, 160, 34 },
		core = { 255, 98, 8 },
		dust = { 152, 116, 80 },
		grit = { 176, 112, 52 },
	}, function(_, now)
		return 0, 0.35 * wave(now, 13), 0, 0, 0, 0.045 * wave(now, 7)
	end, function(now)
		return 0.92 + 0.14 * wave(now, 20)
	end)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	local air: { ShowpieceKit.Air } = {}
	for i, at in { { -6.4, -0.1 }, { 0, 1.1 }, { 6.4, 0 } } do
		table.insert(air, halo({ at[1], at[2], -1.8 }, "core", 5.4, 0.62))
		local embers = motes({ at[1], at[2], -3 }, "warm", 1.5, { 0.8, 2 }, 60, "Front", { 0, 1, 0 })
		embers.size, embers.lasts = { 0.45, 0.15 }, { 1.6, 2.4 }
		table.insert(air, embers)
		local x = ({ -6.6, 2.2, 8.8 })[i]
		local fall = puffs(
			"Dust",
			{ x, -2, -3.6 },
			"dust",
			2,
			{ 0.5, 2.8 },
			0.45,
			{ 0.4, 1 },
			15,
			"Bottom",
			{ 0, -3, 0 }
		)
		fall.lasts = { 1.6, 2.2 }
		table.insert(air, fall)
	end
	local grit = motes({ -2.2, 2, -3.8 }, "grit", 4, { 0.4, 1.2 }, 20, "Bottom", { 0, -9, 0 })
	grit.size, grit.lasts, grit.shines = { 0.35, 0.3 }, { 0.9, 1.3 }, false
	table.insert(air, grit)
	made.air = air
	made.lamps = {
		{ at = { -4, 1, -5.4 }, color = "core", reach = 12, bright = 2.5, beats = true, to = "Front" },
		{ at = { 4, 0.5, -5.2 }, color = "warm", reach = 12, bright = 2.5, beats = true, to = "Front" },
	}
	return made
end

-- Meteor Plow: the prow falls through fire. White heat sits on its leading edge, thin sheets of flame run down both slopes and
-- tear off behind, sparks and soot fly back, and the lifted black tiles breathe in a wave from the nose outwards.
local function meteorPlow(): ShowpieceKit.Scene
	local nose = { 0, 0, -4.2 }
	local made = scene(
		"ExtinctionRamPlate",
		{ hot = { 255, 232, 190 }, warm = { 255, 148, 40 }, core = { 255, 84, 14 }, soot = { 92, 56, 44 } },
		function(name, now)
			-- The wave reaches the outer tiles later than the inner ones.
			local late = if name == "Fork" then 2 else 0
			local out = 0.22 * wave(now, 22, late) + 0.04 * wave(now, 36, late * 2)
			return 0, 0, -out, 0, 0, 0
		end,
		function(now)
			return 1 + 0.1 * wave(now, 22) + 0.05 * wave(now, 131, 1)
		end
	)
	made.bones = { Slide = { at = { 0, 0, 0 } }, Fork = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.Slide"] = "Slide", ["Body_Secondary.Fork"] = "Fork" }
	made.air = {
		halo(nose, "hot", 2.6, 0.5),
		halo(nose, "warm", 6, 0.65),
		halo(nose, "core", 13, 0.75),
		motes(nose, "warm", 3, { 9, 14 }, 75, "Back"),
		puffs("Soot", { 0, 6, 1 }, "soot", 1.6, { 2, 6 }, 0.75, { 5, 7 }, 25, "Back", { 0, 1, 0 }),
	}
	for i, at in { { -11.2, 1, 1 }, { 11.2, 1, 1 }, { -3, 6.6, -1.5 }, { 3, -6.6, -1.5 } } do
		table.insert(made.air, {
			name = "Tear" .. i,
			picture = "Puff",
			color = "core",
			clear = 0.35,
			at = at,
			rate = 4,
			lasts = { 0.45, 0.7 },
			size = { 3, 0.6 },
			speed = { 10, 15 },
			spread = 10,
			to = "Back",
			shines = true,
			covers = true,
			light = true,
		})
	end
	local sheets: { ShowpieceKit.Band } = {}
	-- Where each sheet of fire starts and ends: it leaves the leading edge, runs down a slope of the prow and tears off behind.
	for i, way in
		{
			{ 0.7, 0.3, 14, 0.8 },
			{ 0.7, 2.6, 13, 3.4 },
			{ -0.7, 0.3, -14, 0.8 },
			{ -0.7, 2.6, -13, 3.4 },
			{ 0.7, -2.4, 13, -3.2 },
			{ -0.7, -2.4, -13, -3.2 },
			{ 0.5, 4.8, 8, 8.4 },
			{ -0.5, -4.8, -8, -8.4 },
		}
	do
		local x0, y0, x1, y1 = way[1], way[2], way[3], way[4]
		table.insert(sheets, {
			name = "Sheet",
			color = if i % 2 == 0 then "core" else "warm",
			from = { x0, y0, -4.5 },
			to = { x1, y1, 2 },
			out = { (x1 - x0) * 0.3, (y1 - y0) * 0.45, -3 },
			into = { (x1 - x0) * 0.1, (y1 - y0) * 0.1, 3 },
			wide = { 2.8, 0.5 },
			clear = { 0.45, 0.9 },
			dots = 7,
			runs = 0.9 + 0.1 * (i % 3),
			bright = 1.6,
			shines = 0.9,
			light = i % 2 == 1,
		})
	end
	made.bands = sheets
	made.lamps = {
		{ at = { 0, 0, -6 }, color = "warm", reach = 14, bright = 3, beats = true, to = "Front" },
	}
	return made
end

-- Judgment: the broken collar turns round the die with its lit slots. A white gleam runs round the rim, thin bolts strike from
-- the collar into the scales, short shafts of light stand out at the sides and gold motes rise.
local function judgment(): ShowpieceKit.Scene
	local made = scene(
		"GodRamPlate",
		{ hot = { 255, 238, 186 }, warm = { 255, 186, 62 }, core = { 255, 140, 24 } },
		-- The collar turns one way, and the gleam the other way, faster.
		function(name, now)
			return 0, 0, 0, 0, 0, if name == "Gleam" then -turns(now, 4) else turns(now, 2)
		end,
		function(now)
			return 0.92 + 0.08 * wave(now, 27)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, Gleam = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
	made.air = {
		halo({ 0, 0, -4.4 }, "warm", 2.6, 0.78),
		halo({ 0, 0, -4.2 }, "core", 14, 0.86),
		motes({ 0, -4, -4.5 }, "warm", 3, { 1, 2.2 }, 60, "Top"),
		motes({ 0, 6, -3 }, "hot", 2, { 0.6, 1.6 }, 160, "Top"),
	}
	local bands: { ShowpieceKit.Band } = {}
	-- Two white gleams run round the collar, across from each other.
	for _, s in { 1, -1 } do
		for layer, wide in { 0.3, 1.1 } do
			table.insert(bands, {
				name = "Gleam",
				color = if layer == 1 then "hot" else "warm",
				from = { s * 7.6, 0, -4.3 },
				to = { s * 3.8, s * 6.6, -4.3 },
				out = { 0, s * 2.8, 0 },
				into = { -s * 2.4, s * 1.4, 0 },
				wide = { wide, 0.1 },
				clear = { if layer == 1 then 0.1 else 0.55, 0.9 },
				dots = 7,
				runs = 0,
				bright = 2,
				shines = 0.9,
				on = "Gleam",
				light = layer == 1,
			})
		end
	end
	for i = 0, 2 do
		local a = 2 * math.pi * i / 3 + 0.4
		local c, s = math.cos(a), math.sin(a)
		table.insert(bands, {
			name = "Bolt",
			color = "hot",
			from = { c * 7, s * 7, -4.2 },
			to = { c * 0.8, s * 0.8, -4.6 },
			out = { -s * 3, c * 3, -0.5 },
			into = { s * 3, -c * 3, 0 },
			wide = { 0.3, 0.2 },
			clear = { 0.05, 0.1 },
			dots = 10,
			runs = 0,
			bright = 3,
			shines = 0.6,
			-- Each one strikes for a short moment, one after the other.
			isOut = function(now: number): boolean
				return (now + i * 1.1) % 3.2 < 0.3
			end,
		})
	end
	made.bands = bands
	local shafts: { ShowpieceKit.Line } = {}
	for _, side in { -1, 1 } do
		for _, lift in { -0.45, 0, 0.45 } do
			local x, y = side * math.cos(lift), math.sin(lift)
			table.insert(shafts, ray({ x * 10, y * 7, -2.4 }, { x * 15.5, y * 10, -2.4 }, "warm", 1.1, 0.35))
		end
	end
	made.lines = shafts
	made.lamps = { { at = { 0, 0, -6 }, color = "warm", reach = 14, bright = 2, beats = true, to = "Front" } }
	return made
end

-- Continent Splitter: the wedge drives two small continents apart and they come back. Magma glows in the rift, fire stands out of
-- both of its ends and leaps over to the lands, ice blue sparks come off the edge, and clouds and a belt of air hang around them.
local function continentSplitter(): ShowpieceKit.Scene
	local made = scene("ForbiddenRamPlate", {
		hot = { 255, 214, 140 },
		warm = { 255, 130, 30 },
		core = { 255, 74, 12 },
		ice = { 110, 200, 255 },
		cloud = { 212, 220, 236 },
	}, function(name, now)
		local apart = 0.2 + 0.25 * wave(now, 14)
		return if name == "Slide" then -apart else apart, 0, 0, 0, 0, 0
	end, function(now)
		return 1 + 0.14 * wave(now, 25) + 0.05 * wave(now, 101, 2)
	end)
	made.bones = { Slide = { at = { 0, 0, 0 } }, Fork = { at = { 0, 0, 0 } } }
	made.meshes = {
		["Body_Secondary.Slide"] = "Slide",
		["Body_Secondary.Fork"] = "Fork",
		["Body_Glow.Slide"] = "Slide",
		["Body_Glow.Fork"] = "Fork",
	}
	made.air = {
		halo({ -2.8, 0, -0.6 }, "core", 5, 0.8),
		halo({ 2.8, 0, -0.6 }, "core", 5, 0.8),
		motes({ 0, 2, -5 }, "ice", 1.4, { 3, 6 }, 80, "Front", { 0, -3, 0 }),
		puffs("CloudL", { -6.5, 2.5, -4.6 }, "cloud", 0.45, { 1.2, 2.6 }, 0.65, { 0.3, 0.5 }, 70, "Top"),
		puffs("CloudR", { 6.5, -1.5, -4.6 }, "cloud", 0.45, { 1.2, 2.6 }, 0.65, { 0.3, 0.5 }, 70, "Top"),
	}
	for _, up in { -1, 1 } do
		table.insert(made.air, {
			name = "Jet",
			picture = "Puff",
			color = "warm",
			clear = 0.15,
			at = { 0, up * 7, -1 },
			rate = 6,
			lasts = { 0.4, 0.65 },
			size = { 3.4, 0.6 },
			speed = { 6, 9 },
			spread = 9,
			to = if up > 0 then "Top" else "Bottom",
			shines = true,
			covers = true,
			light = true,
		})
	end
	-- Tongues of flame that lick up out of the cracks on both sides of the wedge.
	for i, spot in { { -2.7, -4.4 }, { 2.8, -1.8 }, { -3, 0.8 }, { 2.6, 3 } } do
		table.insert(made.air, {
			name = "Lick" .. i,
			picture = "Puff",
			color = if i % 2 == 0 then "warm" else "core",
			clear = 0.2,
			at = { spot[1], spot[2], -1.4 },
			rate = 7,
			lasts = { 0.35, 0.6 },
			size = { 2.6, 0.3 },
			speed = { 2.5, 5 },
			spread = 14,
			to = "Top",
			shines = true,
			covers = true,
			light = i == 1,
		})
	end
	local bands: { ShowpieceKit.Band } = {}
	-- Flames that stand up out of the widest cracks and flicker.
	for i, flame in
		{
			{ -2.6, -4.6, 2.6, 0.5 },
			{ 2.9, -3.2, 3.2, -0.6 },
			{ -3, -0.8, 2.2, -0.4 },
			{ 2.5, 0.6, 2.8, 0.5 },
			{ -2.5, 2.4, 2.4, 0.6 },
			{ 3, 3.6, 1.8, -0.3 },
		}
	do
		local x, y, high, lean = flame[1], flame[2], flame[3], flame[4]
		for layer, wide in { 1.2, 0.45 } do
			table.insert(bands, {
				name = "Flame",
				color = if layer == 1 then "core" else "warm",
				from = { x, y, -1.3 - 0.1 * layer },
				to = { x + lean, y + high / layer ^ 0.4, -1.6 },
				out = { -lean, high * 0.45, 0 },
				into = { lean * 0.8, high * 0.35, 0 },
				wide = { wide, 0.04 },
				clear = { 0.25, 0.65 },
				dots = 6,
				runs = 1.3 + 0.1 * i,
				bright = 2.2,
				shines = 0.75,
				isOut = function(now: number): boolean
					return (now / 0.7 + i * 0.29) % 1 < 0.82
				end,
				light = i == 1 and layer == 1,
			})
		end
	end
	for _, x in { -1, 1 } do
		for _, y in { -1, 1 } do
			-- Thin, ragged arcs of fire from an end of the rift over to a continent: a bright one and two wisps that come and go.
			for i, strand in
				{
					{ 6.5, 4.4, 3.5, 3, 0.36, 0.07 },
					{ 5.2, 5.6, 1.8, 3.8, 0.16, 0.04 },
					{ 7.4, 2.8, 5, 1.8, 0.04, 0.13 },
				}
			do
				table.insert(bands, {
					name = "Leap",
					color = if i == 1 then "warm" else "core",
					from = { x * (i - 1) * 0.25, y * (8 - (i - 1) * 0.3), -1 },
					to = { x * strand[1], y * strand[2], -3.6 },
					out = { x * strand[3], y * strand[4], -1 },
					into = { -x * (2 - i), -y * (2 + i), 0 },
					wide = { strand[5], strand[6] },
					clear = { 0.12 + 0.1 * i, 0.55 },
					dots = 11,
					runs = 0.5 + 0.2 * i,
					bright = 2.4,
					shines = 0.7,
					isOut = if i == 1
						then nil
						else function(now: number): boolean
							return (now / 0.9 + i * 0.37 + x * 0.21 + y * 0.13) % 1 < 0.65
						end,
					light = y == 1 and i == 1,
				})
			end
		end
		-- The thin blue air along the outer edge of each world.
		table.insert(bands, {
			name = "Sky",
			color = "ice",
			from = { x * 6, 7.6, -1.5 },
			to = { x * 6, -7.6, -1.5 },
			out = { x * 8.5, -2, 0 },
			into = { -x * 8.5, -2, 0 },
			wide = { 0.3, 0.3 },
			clear = { 0.45, 0.45 },
			dots = 6,
			runs = 0.15,
			bright = 1.4,
			shines = 0.8,
		})
	end
	made.bands = bands
	made.lamps = {
		{ at = { 0, 8, -2 }, color = "core", reach = 12, bright = 3, beats = true },
		{ at = { 0, -8, -2 }, color = "core", reach = 12, bright = 3, beats = true },
	}
	return made
end

return SceneTools.clean({
	avalanche(),
	landslide(),
	meteorPlow(),
	judgment(),
	continentSplitter(),
})
