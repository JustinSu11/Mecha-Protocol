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
	}, function(_, now)
		return 0, 0, 0, 0.045 * wave(now, 25), 0.42 * wave(now, 10), 0.045 * wave(now, 17, 1)
	end, function(now)
		return 0.92 + 0.1 * wave(now, 21)
	end)
	compass.bones = { HaloA = { at = { 0, 1.6, 0 } } }
	compass.meshes = { ["Body_Primary.HaloA"] = "HaloA" }
	local sparks = motes({ 0, 0, 0 }, "amber", 3, { 2, 3 }, 180, "Top", { 0, 0.2, 0 })
	sparks.size = { 0.9, 0.3 }
	compass.air = {
		halo({ 0, 4, 0 }, "amber", 2, 0.65),
		halo({ 0, 0.6, 0 }, "core", 13, 0.72),
		sparks,
		puffs("Wisp", { 0, 0.4, 0 }, "core", 3, { 1, 2.6 }, 0.72, { 1.6, 2 }, 110, "Top"),
		puffs("Smoke", { 0, -3.8, 0 }, "smoke", 3, { 1.6, 3.6 }, 0.6, { 1, 1.6 }, 80, "Bottom"),
	}
	compass.lamps = { { at = { 0, 5, -3 }, color = "core", reach = 8, bright = 1.6, beats = true } }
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
	local PIVOT = { 0, -0.35, 0 }
	local balance = scene("GodHoverStabilizer", {
		hot = { 255, 244, 205 },
		gold = { 255, 206, 70 },
		violet = { 110, 70, 255 },
	}, function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, 0, turns(now, 4), 0
		end
		return 0, 0, 0, 0, 0, 0.24 * wave(now, 15)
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
	-- The height of the pans, and the corners of the trunk of a bolt over its pan: out from the middle and up.
	local OUT, RIM = 4.35, 0.45
	local trunk = { { 0, 0 }, { 0.45, 1.05 }, { -0.3, 1.6 }, { 0.3, 2.7 }, { -0.2, 3.15 }, { 0.15, 4.3 } }
	for _, s in { -1, 1 } do
		for i = 1, #trunk - 1 do
			local a, b = trunk[i], trunk[i + 1]
			table.insert(edges, {
				name = "Edge",
				color = "violet",
				from = { s * (OUT + a[1]), RIM + a[2], 0 },
				to = { s * (OUT + b[1]), RIM + b[2], 0 },
				out = { 0, 0, 0 },
				into = { 0, 0, 0 },
				wide = { 1.6 - 0.2 * i, 1.4 - 0.2 * i },
				clear = { 0.35, 0.35 },
				dots = 2,
				runs = 0.4,
				bright = 1.6,
				shines = 0.7,
				on = "LawA",
				light = i % 2 == 1,
			})
		end
		table.insert(balance.air, halo({ s * OUT, RIM + 0.3, 0 }, "violet", 3, 0.55, "LawA"))
	end
	balance.lamps = { { at = { 0, 3, -3 }, color = "gold", reach = 8, bright = 1.4, beats = true } }
	table.insert(scenes, balance)
end

return scenes
