--!strict
-- The effects of the hover stabilizers that were remade from the parts guide, in the format of `RemakeScenes`.
local ShowpieceKit = require("./ShowpieceKit")

local scenes: { ShowpieceKit.Scene } = {}

-- Washing Drum: the drum turns its laundry (HaloA), soapy light shines inside, bubbles squeeze past the door and rise.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local MID = { 0, -0.24, 0 }
	local junk = scene("JunkHoverStabilizer", {
		hot = { 226, 252, 255 },
		core = { 60, 210, 232 },
		foam = { 232, 244, 248 },
		red = { 255, 70, 50 },
		gold = { 255, 186, 50 },
	}, function(_, now)
		return 0, 0, 0, 0, 0, turns(now, 4)
	end, function(now)
		return 0.92 + 0.1 * wave(now, 26)
	end)
	junk.bones = { HaloA = { at = MID } }
	junk.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	local bubbles = motes({ 0, 0.4, 4.6 }, "hot", 5, { 0.7, 1.4 }, 65, "Top", { 0, 0.3, 0.2 })
	bubbles.size = { 0.7, 1.1 }
	junk.air = {
		halo({ 0, -0.24, 1.2 }, "core", 4.6, 0.72),
		halo({ -2.6, 4.5, 4.6 }, "red", 1.1, 0.25),
		halo({ -2.05, 4.5, 4.6 }, "gold", 1.1, 0.25),
		bubbles,
		puffs("Suds", { 0, -2.5, 4.2 }, "foam", 4, { 0.5, 1.5 }, 0.55, { 0.7, 0.9 }, 80, "Top"),
	}
	junk.lamps = { { at = { 0, -0.24, 2 }, color = "core", reach = 7, bright = 1.5, beats = true } }
	table.insert(scenes, junk)
end

-- Gyroscope: the level ring and the rotor in it rock together on the trunnions (HaloB, HaloA), the rotor turns as well, and
-- streaks of green light run round with its rim.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes = SceneTools.halo, SceneTools.motes
	local MID = { 0, -0.1, 0 }
	-- Both rock by the same angle, or the rotor would leave its ring.
	local function rock(now: number): number
		return 0.24 * wave(now, 15)
	end
	local gyro = scene("MilitaryHoverStabilizer", {
		hot = { 208, 255, 220 },
		core = { 56, 236, 120 },
		deep = { 20, 170, 80 },
	}, function(name, now)
		return 0, 0, 0, rock(now), 0, if name == "HaloA" then turns(now, 4) else 0
	end, function(now)
		return 0.92 + 0.1 * wave(now, 29)
	end)
	gyro.bones = { HaloA = { at = MID }, HaloB = { at = MID } }
	gyro.meshes = {
		["Body_Detail.HaloA"] = "HaloA",
		["Body_Glow.HaloA"] = "HaloA",
		["Body_Accent.HaloB"] = "HaloB",
	}
	gyro.air = {
		halo(MID, "core", 4.4, 0.72, "HaloA"),
		motes(MID, "hot", 4, { 1.4, 2.2 }, 180, "Front"),
	}
	local streaks: { ShowpieceKit.Band } = {}
	gyro.bands = streaks
	-- A quarter circle on each side of the rotor, twice.
	local R, K = 3.5, 0.5523
	for _, z in { 1.1, -1.1 } do
		for _, s in { 1, -1 } do
			table.insert(streaks, {
				name = "Streak",
				color = "core",
				from = { s * R, -0.1, z },
				to = { 0, -0.1 + s * R, z },
				out = { 0, s * R * K, 0 },
				into = { -s * R * K, 0, 0 },
				wide = { 0.08, 0.4 },
				clear = { 0.8, 0.1 },
				dots = 1,
				runs = 0.7,
				bright = 2,
				shines = 0.8,
				on = "HaloA",
			})
		end
	end
	gyro.lamps = { { at = { 0, -0.1, 2.6 }, color = "core", reach = 7, bright = 1.6, beats = true } }
	table.insert(scenes, gyro)
end

-- War Compass: the indigo card (HaloA) swings around the mount axis as it hunts for north, and rocks a little on its pivot.
do
	local SceneTools = require("./SceneTools")
	local scene, wave = SceneTools.scene, SceneTools.wave
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local compass = scene("WarlordHoverStabilizer", {
		hot = { 255, 214, 140 },
		amber = { 255, 160, 40 },
		core = { 100, 92, 255 },
		smoke = { 54, 40, 150 },
	}, function(name, now)
		if name == "HaloB" then
			return 0, 0, 0, 0.07 * wave(now, 11), 0, 0
		end
		-- The card swings about its own tipped axis.
		local swing = 0.38 * wave(now, 10) + 0.03 * wave(now, 23)
		return 0, 0, 0, 0, 0.866 * swing, 0.5 * swing
	end, function(now)
		return 0.92 + 0.1 * wave(now, 21)
	end)
	compass.bones = { HaloA = { at = { 0, -0.43, 0 } }, HaloB = { at = { 0, 0.43, 0 } } }
	compass.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Accent.HaloB"] = "HaloB" }
	local sparks = motes({ 0, -0.4, 0 }, "amber", 3, { 2, 3 }, 180, "Top", { 0, 0.2, 0 })
	sparks.size = { 0.9, 0.3 }
	compass.air = {
		halo({ 0, 5, -3.4 }, "amber", 2.4, 0.6, "HaloB"),
		halo({ 0, 0.2, 0.3 }, "core", 8, 0.8),
		sparks,
		puffs("Wisp", { 0, -1, 0 }, "core", 3, { 1, 2.6 }, 0.72, { 1.6, 2 }, 110, "Top"),
		puffs("Smoke", { 0, -4.4, 0 }, "smoke", 3, { 1.6, 3.6 }, 0.6, { 1, 1.6 }, 80, "Bottom"),
	}
	compass.lamps = { { at = { 0, 4, 3 }, color = "core", reach = 6, bright = 1, beats = true } }
	table.insert(scenes, compass)
end

-- Eye of the Storm: the fin ring (HaloA) and the cup ring (HaloB) turn against each other, the ring of rain (LawA) wheels
-- between them and drips.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local MID = { 0, 0, 0 }
	local storm = scene("CataclysmHoverStabilizer", {
		hot = { 225, 250, 255 },
		core = { 60, 200, 255 },
		mist = { 150, 200, 225 },
	}, function(name, now)
		return 0, 0, 0, 0, turns(now, if name == "HaloB" then -4 else 4), 0
	end, function(now)
		return 0.93 + 0.08 * wave(now, 23)
	end)
	storm.bones = { HaloA = { at = MID }, HaloB = { at = MID }, LawA = { at = MID } }
	storm.meshes = {
		["Body_Primary.HaloA"] = "HaloA",
		["Body_Secondary.HaloB"] = "HaloB",
		["Body_Glow.LawA"] = "LawA",
	}
	local drops = motes({ 0, 0.6, 0 }, "hot", 4, { 1.6, 2.4 }, 180, "Front")
	drops.size = { 0.5, 0.2 }
	storm.air = {
		halo({ 0, 0.55, 0 }, "core", 11, 0.66),
		halo({ 0, 2.6, -2.6 }, "hot", 3, 0.7),
		drops,
		puffs("Mist", { 0, -4.8, 0 }, "mist", 4, { 1.2, 3 }, 0.68, { 1.2, 2 }, 110, "Bottom"),
	}
	for i, at in { { 5.3, 0.4, 0 }, { -5.3, 0.4, 0 }, { 0, 0.4, 5.3 }, { 0, 0.4, -5.3 } } do
		table.insert(storm.air, {
			name = `Drip{i}`,
			picture = "Dot",
			color = "hot",
			clear = 0.25,
			at = at,
			on = "LawA",
			rate = 3,
			lasts = { 0.6, 0.9 },
			size = { 0.45, 0.25 },
			speed = { 3, 4 },
			spread = 8,
			to = "Bottom",
			shines = true,
		})
	end
	storm.lamps = { { at = { 0, 0.55, -3 }, color = "core", reach = 8, bright = 1.8, beats = true } }
	table.insert(scenes, storm)
end

-- Divine Balance: the sun ring (HaloA) turns slowly, the ring with the two pans rocks on its pivots, and the bolts rock with it
-- (both on LawA) inside a blue violet edge of light.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes = SceneTools.halo, SceneTools.motes
	local PIVOT = { 0, -2.7, 0 }
	local balance = scene("GodHoverStabilizer", {
		hot = { 255, 244, 205 },
		gold = { 255, 206, 70 },
		violet = { 110, 70, 255 },
	}, function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, 0, turns(now, 4), 0
		end
		return 0, 0, 0, 0, 0, 0.13 * wave(now, 15)
	end, function(now)
		return 0.95 + 0.05 * wave(now, 113) + 0.04 * wave(now, 227, 1)
	end)
	balance.bones = { HaloA = { at = { 0, 0, 0 } }, LawA = { at = PIVOT } }
	balance.meshes = {
		["Body_Accent.HaloA"] = "HaloA",
		["Body_Accent.LawA"] = "LawA",
		["Body_Glow.LawA"] = "LawA",
	}
	local sparks = motes({ 0, -1, 0 }, "gold", 4, { 1.8, 2.8 }, 180, "Top", { 0, 0.2, 0 })
	sparks.size = { 0.5, 0.15 }
	balance.air = { halo({ 0, 0.3, 0 }, "gold", 3.4, 0.6), sparks }
	local edges: { ShowpieceKit.Band } = {}
	balance.bands = edges
	-- The height of the pans, how far out they hang, and the corners of the trunk of each bolt.
	local OUT, RIM = 4.25, -0.5
	local trunks = {
		{
			{ -4.24, -0.5 },
			{ -4.39, 0.12 },
			{ -4.77, 0.74 },
			{ -3.91, 1.37 },
			{ -4.11, 1.99 },
			{ -4.39, 2.61 },
			{ -4.81, 3.86 },
			{ -4.19, 4.48 },
			{ -4.58, 5.1 },
		},
		{
			{ 4.24, -0.5 },
			{ 4.26, 0.12 },
			{ 3.79, 0.74 },
			{ 4.32, 1.37 },
			{ 4.26, 2.61 },
			{ 4.71, 3.23 },
			{ 4.54, 3.86 },
			{ 4.21, 4.48 },
			{ 4.58, 5.1 },
		},
	}
	for _, s in { -1, 1 } do
		local trunk = trunks[if s < 0 then 1 else 2]
		for i = 1, #trunk - 1 do
			local a, b = trunk[i], trunk[i + 1]
			table.insert(edges, {
				name = "Edge",
				color = "violet",
				from = { a[1], a[2], 0 },
				to = { b[1], b[2], 0 },
				out = { 0, 0, 0 },
				into = { 0, 0, 0 },
				wide = { 1.1 - 0.09 * i, 1 - 0.09 * i },
				clear = { 0.35, 0.35 },
				dots = 1,
				runs = 0.4,
				bright = 1.6,
				shines = 0.7,
				on = "LawA",
				light = i % 2 == 1,
			})
		end
		table.insert(balance.air, halo({ s * OUT, RIM + 0.3, 0 }, "violet", 3, 0.55, "LawA"))
	end
	balance.lamps = { { at = { 0, 3, -3 }, color = "gold", reach = 6, bright = 0.7, beats = true } }
	table.insert(scenes, balance)
end

-- Flywheel: the wheel turns in its bearings (HaloA), the carbide lamp throws warm rays out between the spokes, oil drips from the
-- front oiler and the belt raises dust at its rollers.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local MID = { 0, 0.45, 0 }
	local wheel = scene("SalvageHoverStabilizer", {
		hot = { 255, 226, 160 },
		core = { 255, 150, 40 },
		oil = { 255, 168, 30 },
		dust = { 160, 128, 100 },
	}, function(_, now)
		return 0, 0, 0, 0, 0, turns(now, 4)
	end, function(now)
		return 0.92 + 0.06 * wave(now, 97) + 0.04 * wave(now, 151, 1)
	end)
	wheel.bones = { HaloA = { at = MID } }
	wheel.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Detail.HaloA"] = "HaloA" }
	local sparks = motes({ 0, 0.45, -1.2 }, "core", 2, { 1.4, 2.4 }, 180, "Front")
	sparks.size = { 0.55, 0.15 }
	wheel.air = {
		halo({ 0, 0.45, -1.4 }, "hot", 4.6, 0.6),
		halo({ 0, 0.45, 0.6 }, "core", 8, 0.78),
		sparks,
		puffs("Dust", { 5.1, -4.3, -0.7 }, "dust", 1, { 0.6, 1.8 }, 0.68, { 0.5, 1 }, 40, "Right"),
		puffs("Smoke", { -5.1, -4.3, -0.7 }, "dust", 1, { 0.6, 1.8 }, 0.68, { 0.5, 1 }, 40, "Left"),
		{
			name = "Drip",
			picture = "Dot",
			color = "oil",
			clear = 0.05,
			at = { 0, 2.8, 2.9 },
			rate = 1.5,
			lasts = { 0.7, 0.7 },
			size = { 0.35, 0.3 },
			speed = { 0.2, 0.2 },
			spread = 0,
			pull = { 0, -12, 0 },
			to = "Bottom",
		},
	}
	local rays: { ShowpieceKit.Band } = {}
	wheel.bands = rays
	-- One ray in each gap between the spokes, so they turn with the wheel.
	for i = 0, 4 do
		local a = 2 * math.pi * i / 5 + 0.6 + math.pi / 5 + 0.2
		local x, y = math.cos(a), math.sin(a)
		table.insert(rays, {
			name = "Ray",
			color = "core",
			from = { 1.6 * x, 0.45 + 1.6 * y, -1.3 },
			to = { 4.4 * x, 0.45 + 4.4 * y, 2.2 },
			out = { 0, 0, 0 },
			into = { 0, 0, 0 },
			wide = { 0.8, 1.8 },
			clear = { 0.6, 0.95 },
			dots = 1,
			runs = 0,
			bright = 1.3,
			shines = 0.8,
			on = "HaloA",
		})
	end
	wheel.lamps = { { at = { 0, 0.45, 2.6 }, color = "core", reach = 7, bright = 1.5, beats = true } }
	table.insert(scenes, wheel)
end

-- Disc Brake: the two discs turn against each other (HaloA, HaloB), light runs along the two arcs of the neon ring and sparks fall
-- from the pads.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes = SceneTools.halo, SceneTools.motes
	local brake = scene("StreetHoverStabilizer", {
		hot = { 215, 252, 255 },
		core = { 30, 220, 255 },
		spark = { 255, 150, 40 },
		pink = { 255, 40, 150 },
	}, function(name, now)
		return 0, 0, 0, 0, 0, turns(now, if name == "HaloB" then -4 else 4)
	end, function(now)
		return 0.9 + 0.1 * wave(now, 33)
	end)
	brake.bones = { HaloA = { at = { 0, 0.45, 1.35 } }, HaloB = { at = { 0, 0.45, -1.15 } } }
	brake.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Detail.HaloB"] = "HaloB" }
	-- The pads throw their sparks the way their disc runs past them.
	local function pad(name: string, at: { number }, to: string): ShowpieceKit.Air
		return {
			name = name,
			picture = "Dot",
			color = "spark",
			clear = 0.05,
			at = at,
			rate = 5,
			lasts = { 0.5, 0.8 },
			size = { 0.4, 0.12 },
			speed = { 3, 6 },
			spread = 24,
			pull = { 0, -9, 0 },
			to = to,
			shines = true,
		}
	end
	brake.air = {
		halo({ 0, 0.45, 2.2 }, "pink", 2.6, 0.7),
		motes({ 0, 0.45, 0 }, "core", 1.5, { 1.6, 2.4 }, 180, "Front"),
		pad("Sparks", { 4, 0.95, 1.4 }, "Bottom"),
		pad("Embers", { -1.8, -3.9, -1.15 }, "Right"),
	}
	local streaks: { ShowpieceKit.Band } = {}
	brake.bands = streaks
	-- Two quarter circles on each arc of the neon ring.
	local R, K = 5.26, 0.265
	for _, start in { 72, 129, 252, 309 } do
		local a, b = math.rad(start), math.rad(start + 57)
		table.insert(streaks, {
			name = "Neon",
			color = "core",
			from = { R * math.cos(a), 0.45 + R * math.sin(a), 0.2 },
			to = { R * math.cos(b), 0.45 + R * math.sin(b), 0.2 },
			out = { -math.sin(a) * R * K * 1.3, math.cos(a) * R * K * 1.3, 0 },
			into = { math.sin(b) * R * K * 1.3, -math.cos(b) * R * K * 1.3, 0 },
			wide = { 0.7, 0.7 },
			clear = { 0.5, 0.5 },
			dots = 2,
			runs = 0.6,
			bright = 2,
			shines = 0.7,
			light = true,
		})
	end
	brake.lamps = { { at = { 0, 0.45, 3 }, color = "core", reach = 7, bright = 1.3, beats = true } }
	table.insert(scenes, brake)
end

-- Steady Hand: the glass and its fittings rock in the yoke (HaloA), the clear bubble rides it and runs uphill (LawA), the lamp
-- behind it lights the liquid, and the police lamps over it take turns.
do
	local SceneTools = require("./SceneTools")
	local scene, wave = SceneTools.scene, SceneTools.wave
	local halo = SceneTools.halo
	local MID = { 0, 0.59, 0 }
	local function rock(now: number): number
		return 0.07 * wave(now, 11)
	end
	local level = scene("RiotHoverStabilizer", {
		core = { 150, 230, 30 },
		red = { 255, 50, 40 },
		blue = { 40, 110, 255 },
	}, function(name, now)
		local tilt = rock(now)
		if name ~= "LawA" then
			return 0, 0, 0, 0, 0, tilt
		end
		local along = 0.8 * wave(now, 11, 0.5)
		return along * math.cos(tilt), along * math.sin(tilt), 0, 0, 0, tilt
	end, function(now)
		return 0.8 + 0.07 * wave(now, 29)
	end)
	level.bones = { HaloA = { at = MID }, LawA = { at = MID } }
	level.meshes = {
		["Body_Detail.HaloA"] = "HaloA",
		["Body_Glow.HaloA"] = "HaloA",
		["Body_Glow.LawA"] = "LawA",
	}
	level.air = { halo(MID, "core", 4.5, 0.92, "HaloA") }
	for i, lamp in { "red", "blue" } do
		local glow = halo({ if i == 1 then -1.3 else 1.3, 5.5, 0 }, lamp, 1.8, 0.45)
		glow.name = `Beacon{i}`
		glow.rate = 4
		glow.lasts = { 0.5, 0.5 }
		glow.isOut = function(now: number): boolean
			return (wave(now, 40) > 0) == (i == 1)
		end
		table.insert(level.air, glow)
	end
	level.lamps = { { at = { 0, 1.6, -4 }, color = "core", reach = 6, bright = 2, beats = true } }
	table.insert(scenes, level)
end

-- Counterweight: the jibs with their chains and weights turn slowly around the bare hot shaft (HaloA), the bearing under it
-- throws sparks.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes = SceneTools.halo, SceneTools.motes
	local weights = scene("SiegeHoverStabilizer", {
		hot = { 255, 205, 110 },
		core = { 255, 112, 24 },
	}, function(_name, now)
		return 0, 0, 0, 0, turns(now, 3), 0
	end, function(now)
		return 0.7 + 0.08 * wave(now, 25)
	end)
	weights.bones = { HaloA = { at = { 0, 0, 0 } } }
	weights.meshes = { ["Body_Primary.HaloA"] = "HaloA" }
	local sparks = motes({ 0, -3.4, 0 }, "hot", 5, { 1.6, 2.6 }, 180, "Top", { 0, -2, 0 })
	sparks.size = { 0.45, 0.15 }
	weights.air = {
		halo({ 0, 0, 0 }, "core", 3.6, 0.82),
		halo({ 0, 3.2, 0 }, "core", 2.6, 0.8),
		halo({ 0, -3.7, 0 }, "core", 2.6, 0.8),
		sparks,
	}
	weights.lamps = { { at = { 0, 0, -5 }, color = "core", reach = 7, bright = 2, beats = true } }
	table.insert(scenes, weights)
end

-- Keystone: the hanging stone swings a little on its chains (HaloA), the lava breathes, embers and heat rise from the bowl.
do
	local SceneTools = require("./SceneTools")
	local scene, wave = SceneTools.scene, SceneTools.wave
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local keystone = scene("ColossusHoverStabilizer", {
		hot = { 255, 214, 130 },
		core = { 255, 104, 20 },
		heat = { 255, 70, 16 },
	}, function(_, now)
		return 0, 0, 0, 0.06 * wave(now, 13), 0, 0.05 * wave(now, 11, 1)
	end, function(now)
		return 0.66 + 0.08 * wave(now, 25)
	end)
	keystone.bones = { HaloA = { at = { 0, 5, 0 } } }
	keystone.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
	local embers = motes({ 0, -3.4, 0 }, "hot", 5, { 1.4, 2.6 }, 40, "Top", { 0, 0.3, 0 })
	embers.size = { 0.5, 0.15 }
	keystone.air = {
		halo({ 0, -3, 0 }, "core", 5.5, 0.78),
		halo({ 0, -0.8, 0 }, "heat", 2.6, 0.72, "HaloA"),
		embers,
		puffs("Heat", { 0, -3.2, 0 }, "heat", 3, { 1.2, 2.8 }, 0.78, { 0.8, 1.4 }, 30, "Top"),
	}
	keystone.lamps = { { at = { 0, -2.4, 0 }, color = "core", reach = 6, bright = 1.6, beats = true } }
	table.insert(scenes, keystone)
end

-- Still Point: the frozen top turns very slowly (HaloA), its armor plates drift round the other way (HaloB), frost hangs still.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local still = scene("ExtinctionHoverStabilizer", {
		hot = { 240, 250, 255 },
		core = { 100, 200, 255 },
		mist = { 190, 225, 245 },
	}, function(name, now)
		if name == "HaloB" then
			return 0, 0.2 * wave(now, 15), 0, 0, turns(now, -4), 0
		end
		return 0, 0, 0, 0, turns(now, 4), 0
	end, function(now)
		return 0.66 + 0.08 * wave(now, 21)
	end)
	still.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
	still.meshes = {
		["Body_Primary.HaloA"] = "HaloA",
		["Body_Glow.HaloA"] = "HaloA",
		["Body_Secondary.HaloB"] = "HaloB",
	}
	-- Ice needles that hang where they are and only fade in and out.
	local needles = motes({ 0, 3.4, 0 }, "hot", 3, { 0, 0 }, 0, "Top")
	needles.size = { 0.5, 0.5 }
	still.air = {
		halo({ 0, 0.2, 0 }, "core", 8, 0.8),
		halo({ 0, -4.4, 0 }, "core", 3.6, 0.7),
		needles,
		motes({ 0, 0.2, 0 }, "hot", 3, { 1.4, 2.2 }, 180, "Front"),
		puffs("Frost", { 0, -5, 0 }, "mist", 4, { 1.2, 2.8 }, 0.7, { 0.8, 1.4 }, 110, "Bottom"),
	}
	still.lamps = { { at = { 0, 0.2, -5 }, color = "core", reach = 8, bright = 2.2, beats = true } }
	table.insert(scenes, still)
end

-- Dead Center: the lower and upper stairs (HaloA, HaloB) turn slowly against each other around the house, which stands still.
-- Pale green fire burns in its windows and leaves the chimney, under black smoke.
do
	local SceneTools = require("./SceneTools")
	local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
	local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
	local MID = { 0, 0, 0 }
	local house = scene("ForbiddenHoverStabilizer", {
		hot = { 225, 255, 210 },
		core = { 120, 240, 90 },
		smoke = { 14, 12, 18 },
	}, function(name, now)
		return 0, 0, 0, 0, turns(now, if name == "HaloB" then -2 else 3), 0
	end, function(now)
		return 0.86 + 0.08 * wave(now, 37) + 0.05 * wave(now, 83, 1)
	end)
	house.bones = { HaloA = { at = MID }, HaloB = { at = MID } }
	house.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }
	local fire = motes({ -1.7, 4.9, 0.8 }, "core", 8, { 1.2, 2 }, 20, "Top", { 0, 0.3, 0 })
	fire.size, fire.lasts = { 1.1, 0.3 }, { 0.8, 1.2 }
	house.air = {
		halo({ 2.4, 0.9, 0 }, "core", 3.4, 0.66),
		halo({ -2.3, 0.9, 0 }, "core", 3.4, 0.66),
		halo({ 0, 0.2, -2.3 }, "core", 3.4, 0.66),
		halo({ 0, 0.4, 2.3 }, "core", 3, 0.7),
		fire,
		puffs("Smoke", { -1.8, 5.4, 0.9 }, "smoke", 4, { 1, 3.2 }, 0.45, { 0.8, 1.3 }, 25, "Top"),
	}
	house.lamps = { { at = { 0, 0.4, -3 }, color = "core", reach = 7, bright = 1.3, beats = true } }
	table.insert(scenes, house)
end

return scenes
