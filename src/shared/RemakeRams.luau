--!strict
-- The effects of the remade ram plates (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Snowplow: the light in the amber beacon turns and sweeps two soft cones around, steam leaks from a cracked hose and salt falls off
-- the edge.
local function snowplow(): ShowpieceKit.Scene
	local beacon = { 0, 5.8, -1.2 }
	local made = scene(
		"JunkRamPlate",
		{ hot = { 255, 226, 180 }, warm = { 255, 176, 84 }, core = { 255, 130, 20 }, steam = { 204, 210, 216 } },
		function(_, now)
			return 0, 0, 0, 0, turns(now, 4), 0
		end,
		function(now)
			return 0.9 + 0.12 * wave(now, 30)
		end
	)
	made.bones = { Beacon = { at = beacon } }
	made.air = {
		halo(beacon, "core", 7, 0.45),
		halo(beacon, "hot", 2.4, 0.3),
		puffs("Steam", { -4.8, 5.4, 1.4 }, "steam", 2.2, { 0.6, 2.4 }, 0.68, { 0.8, 1.4 }, 14, "Top"),
		motes({ -7, -6.8, -1.2 }, "steam", 3, { 0.4, 1 }, 60, "Bottom", { 0, -2, 0 }),
		motes({ 7, -6.8, -1.2 }, "steam", 3, { 0.4, 1 }, 60, "Bottom", { 0, -2, 0 }),
	}
	-- The two sweeping cones: soft light that gets wider and fainter away from the beacon, with no edge anywhere.
	for _, side in { -1, 1 } do
		table.insert(made.air, halo({ side * 2.8, beacon[2], beacon[3] }, "warm", 3, 0.6, "Beacon"))
		table.insert(made.air, halo({ side * 5.4, beacon[2], beacon[3] }, "warm", 4.6, 0.7, "Beacon"))
	end
	made.lamps = { { at = { 0, 5.8, -3 }, color = "core", reach = 14, bright = 3, beats = true, to = "Front" } }
	return made
end

-- Bull Bar: the radiator fan creeps around in front of its hot core, the four rally lamps burn with a soft hum, heat shimmers
-- up over the grille and the filler cap steams.
local function bullBar(): ShowpieceKit.Scene
	local made = scene(
		"SalvageRamPlate",
		{ hot = { 255, 232, 196 }, warm = { 255, 170, 76 }, core = { 255, 112, 24 }, steam = { 204, 202, 198 } },
		function(_, now)
			return 0, 0, 0, 0, 0, turns(now, 4)
		end,
		function(now)
			return 0.92 + 0.07 * wave(now, 25) + 0.03 * wave(now, 191)
		end
	)
	made.bones = { HaloA = { at = { 0, 1.14, 0.81 } } }
	made.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	local air: { ShowpieceKit.Air } = {
		puffs("Steam", { 1.84, 6.4, 1.5 }, "steam", 3, { 0.5, 2.4 }, 0.6, { 1, 1.6 }, 10, "Top"),
		puffs("Shimmer", { 0, 4.6, -1 }, "warm", 3.5, { 1.4, 3.6 }, 0.88, { 0.9, 1.5 }, 30, "Top"),
		halo({ 0, 1.1, -0.4 }, "core", 8, 0.6),
	}
	for _, x in { -8.4, 8.4 } do
		for _, y in { -2.42, 2.42 } do
			table.insert(air, halo({ x, y, -3.5 }, "warm", 5, 0.45))
			table.insert(air, halo({ x, y, -4 }, "hot", 1.7, 0.5))
		end
	end
	made.air = air
	made.lamps = {
		{ at = { -8.4, 0, -5.4 }, color = "warm", reach = 16, bright = 2.5, beats = true, to = "Front" },
		{ at = { 8.4, 0, -5.4 }, color = "warm", reach = 16, bright = 2.5, beats = true, to = "Front" },
	}
	return made
end

-- Road Grader: both ground edges are ground hot, two grinding spots move back and forth on them and drop sparks, light runs around the
-- toothed turning ring and the drive pinion on top creeps with it.
local function roadGrader(): ShowpieceKit.Scene
	local made = scene(
		"StreetRamPlate",
		{ hot = { 255, 228, 170 }, warm = { 255, 156, 44 }, core = { 255, 100, 10 }, smoke = { 120, 96, 84 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0, 0, 0, 0, turns(now, 4)
			end
			local x = 0.9 * wave(now, 5)
			return if name == "LawA" then x else -x, 0, 0, 0, 0, 0
		end,
		function(now)
			return 0.93 + 0.07 * wave(now, 41) + 0.04 * wave(now, 157)
		end
	)
	made.bones = {
		HaloA = { at = { -2.53, 6.25, -0.86 } },
		LawA = { at = { -4.5, -3.9, -3.3 } },
		LawB = { at = { 4.5, 3.9, -3.3 } },
	}
	made.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	local air: { ShowpieceKit.Air } = {}
	for _, spot in { { "LawA", -4.5, -3.9 }, { "LawB", 4.5, 3.9 } } do
		local bone = spot[1] :: string
		local at = { spot[2] :: number, spot[3] :: number, -3.3 }
		local sparks = motes(at, "warm", 8, { 3, 7 }, 50, "Front", { 0, -12, 0 })
		sparks.on, sparks.size, sparks.lasts = bone, { 0.8, 0.2 }, { 0.5, 0.9 }
		table.insert(air, sparks)
		table.insert(air, halo(at, "core", 3.6, 0.4, bone))
		table.insert(air, halo(at, "hot", 1.3, 0.3, bone))
	end
	for _, x in { -6.2, 6.2 } do
		table.insert(air, halo({ x, 2.2, -3.6 }, "warm", 3.2, 0.55))
	end
	table.insert(air, puffs("Heat", { 0, 4.8, -2 }, "smoke", 2, { 1.2, 3.4 }, 0.8, { 1, 1.6 }, 40, "Top"))
	made.air = air
	local bands: { ShowpieceKit.Band } = {}
	-- Light along both ground edges.
	for _, y in { -3.85, 3.85 } do
		table.insert(bands, {
			name = "Edge",
			color = "core",
			from = { -11, y, -2.6 },
			to = { 11, y, -2.6 },
			out = { 6, 0, -1.6 },
			into = { 6, 0, 1.6 },
			wide = { 2, 2 },
			clear = { 0.7, 0.7 },
			dots = 9,
			runs = if y < 0 then 0.12 else -0.12,
			bright = 1.3,
			shines = 0.7,
		})
	end
	-- The light that runs around the turning ring.
	table.insert(bands, {
		name = "Ring",
		color = "warm",
		from = { -5.6, 3.2, 0.3 },
		to = { 5.6, 3.2, 0.3 },
		out = { 2.6, 4.5, 0 },
		into = { 2.6, -4.5, 0 },
		wide = { 1.2, 1.2 },
		clear = { 0.3, 0.3 },
		dots = 3,
		runs = 0.32,
		bright = 1.4,
		shines = 0.8,
		light = true,
	})
	made.bands = bands
	made.lamps = {
		{ at = { 0, -4.4, -5 }, color = "core", reach = 14, bright = 3, beats = true, to = "Front" },
		{ at = { 0, 4.8, -5 }, color = "warm", reach = 10, bright = 2, beats = true, to = "Front" },
	}
	return made
end

-- Crowd Breaker: the police light bars behind the mesh take turns, blue above and red below, and the two water monitors on the
-- deck spray a fine mist that falls in front of the plate.
local function crowdBreaker(): ShowpieceKit.Scene
	local made = scene(
		"RiotRamPlate",
		{
			hot = { 214, 236, 255 },
			warm = { 255, 36, 48 },
			core = { 36, 96, 255 },
			water = { 196, 220, 250 },
		},
		still,
		function(now)
			return 0.9 + 0.14 * math.abs(wave(now, 32))
		end
	)
	local function blue(now: number): boolean
		return wave(now, 32) > 0
	end
	local function red(now: number): boolean
		return wave(now, 32) <= 0
	end
	local air: { ShowpieceKit.Air } = {}
	for _, s in { -1, 1 } do
		local up = halo({ s * 5.8, 1.6, -1.8 }, "core", 8, 0.3)
		up.isOut = blue
		local down = halo({ s * 5.8, -1.85, -1.8 }, "warm", 8, 0.3)
		down.isOut = red
		table.insert(air, up)
		table.insert(air, down)
		local mist = puffs(
			"Mist",
			{ s * 5.6, 6.05, -2.8 },
			"water",
			7,
			{ 0.8, 3.8 },
			0.25,
			{ 3.5, 5 },
			9,
			"Front",
			{ 0, -6, 0 }
		)
		mist.lasts = { 1.3, 1.8 }
		table.insert(air, mist)
		local drops = motes({ s * 5.6, 6.05, -2.8 }, "hot", 3, { 3, 5 }, 12, "Front", { 0, -8, 0 })
		drops.size, drops.lasts = { 0.35, 0.2 }, { 1, 1.5 }
		table.insert(air, drops)
	end
	made.air = air
	made.lamps = {
		{ at = { -6, 2, -5.4 }, color = "core", reach = 15, bright = 2.5, beats = true, to = "Front" },
		{ at = { 6, -2, -5.4 }, color = "warm", reach = 15, bright = 2.5, beats = true, to = "Front" },
	}
	return made
end

-- Mine Plow: the detector screen goes around, a soft green scan beam sweeps the ground from side to side, and the tines kick up
-- dust where they drag.
local function minePlow(): ShowpieceKit.Scene
	local made = scene(
		"MilitaryRamPlate",
		{ hot = { 214, 255, 200 }, warm = { 120, 240, 110 }, core = { 40, 220, 80 }, dust = { 138, 108, 76 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0, 0, 0, 0, -turns(now, 4)
			end
			return 0, 0, 0, 0, 0, 0.8 * wave(now, 5)
		end,
		function(now)
			return 0.92 + 0.08 * wave(now, 23)
		end
	)
	made.bones = { HaloA = { at = { 0, 1.41, -2.5 } }, LampA = { at = { 0, 1.41, -3.6 } } }
	made.meshes = { ["Body_Glow.HaloA"] = "HaloA" }
	local air: { ShowpieceKit.Air } = {
		halo({ 0, 1.4, -3.8 }, "core", 7, 0.62),
		halo({ 0, -7.6, -6 }, "warm", 3.6, 0.45, "LampA"),
		motes({ 0, 1.4, -3.8 }, "hot", 3, { 0.8, 1.6 }, 70, "Front"),
	}
	for _, x in { -7.5, -3.5, 3.5, 7.5 } do
		table.insert(air, puffs("Dust", { x, -7.6, -2.8 }, "dust", 2, { 1, 3.6 }, 0.55, { 0.8, 1.6 }, 50, "Top"))
	end
	made.air = air
	local bands: { ShowpieceKit.Band } = {}
	for i, clear in { 0.45, 0.72 } do
		table.insert(bands, {
			name = "Scan",
			color = if i == 1 then "hot" else "core",
			from = { 0, 1, -3.6 },
			to = { 0, -7.8, -6 },
			out = { 0, -3, -0.8 },
			into = { 0, -3, -0.8 },
			wide = if i == 1 then { 0.4, 1.4 } else { 1.2, 3.8 },
			clear = { clear, clear + 0.2 },
			dots = 18,
			runs = 0.5,
			bright = 1.6,
			shines = 0.7,
			on = "LampA",
			light = i == 1,
		})
	end
	made.bands = bands
	made.lamps = { { at = { 0, 1.4, -5.6 }, color = "core", reach = 14, bright = 2.5, beats = true, to = "Front" } }
	return made
end

-- Gate Crusher: the head is still hot from the forge. Its corners breathe, embers and thin smoke rise off them, and a winch
-- wheel creeps.
local function gateCrusher(): ShowpieceKit.Scene
	local made = scene(
		"SiegeRamPlate",
		{ hot = { 255, 214, 160 }, warm = { 255, 146, 36 }, core = { 255, 112, 16 }, smoke = { 92, 70, 60 } },
		function(_, now)
			return 0, 0, 0, 0, 0, turns(now, 3)
		end,
		function(now)
			return 0.9 + 0.18 * wave(now, 22) + 0.04 * wave(now, 131)
		end
	)
	made.bones = { HaloA = { at = { -10, -2.88, -1.08 } } }
	made.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
	local air: { ShowpieceKit.Air } = {}
	for _, x in { -3.1, 3.1 } do
		for _, y in { -3.16, 3.16 } do
			table.insert(air, halo({ x, y, -4.2 }, "core", 4.4, 0.74))
			local embers = motes({ x, y + 0.8, -4 }, "warm", 1.5, { 1, 2.4 }, 35, "Top", { 0, 0.6, 0 })
			embers.size, embers.lasts = { 0.45, 0.15 }, { 1.6, 2.4 }
			table.insert(air, embers)
		end
		table.insert(air, puffs("Smoke", { x, 4.4, -3 }, "smoke", 2, { 0.9, 3.4 }, 0.7, { 1, 1.8 }, 16, "Top"))
	end
	table.insert(air, halo({ 0, 0, -3.6 }, "core", 11, 0.84))
	made.air = air
	made.lamps = {
		{ at = { 0, 3.2, -5.8 }, color = "warm", reach = 9, bright = 2, beats = true, to = "Front" },
		{ at = { 0, -4, -5.8 }, color = "core", reach = 16, bright = 3, beats = true, to = "Front" },
	}
	return made
end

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
			clear = { 0.72, 0.96 },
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
	snowplow(),
	bullBar(),
	roadGrader(),
	crowdBreaker(),
	minePlow(),
	gateCrusher(),
	avalanche(),
	landslide(),
	meteorPlow(),
	judgment(),
	continentSplitter(),
})
