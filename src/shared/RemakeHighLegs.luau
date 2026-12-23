--!strict
-- The effects of the reverse-joint and skate legs of tier 8 and up that were made from the parts guide, in the format of `RemakeScenes`.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scenes: { ShowpieceKit.Scene } = {}

-- The effect of Canyon Leaper (models/parts/ColossusReverseLeg.py): the river in its slot glows teal, mist stands over the pool,
-- drops spray off the ledges and dust of crystal drifts out of the slot. A script point (x, y, z) is {x, z, -y} here.
do
	local made = SceneTools.scene(
		"ColossusReverseLeg",
		{ hot = { 196, 255, 242 }, warm = { 90, 235, 205 }, core = { 60, 220, 190 } },
		SceneTools.still,
		function(now)
			return 0.92 + 0.08 * SceneTools.wave(now, 45)
		end
	)
	made.hangs = "Thigh"
	made.air = {
		-- Teal light standing in the slot.
		SceneTools.halo({ 0, 14, -6 }, "core", 10, 0.5),
		-- Calm mist over the pool, where the river lands.
		SceneTools.halo({ 0, -20, -7.6 }, "warm", 5, 0.75),
		SceneTools.puffs("Mist", { 0, -20.6, -6.6 }, "hot", 1.2, { 1.5, 3.2 }, 0.78, { 0.3, 0.6 }, 40, "Top"),
		SceneTools.motes({ 0, 12, -4 }, "hot", 1, { 0.4, 0.9 }, 30, "Front", { 0, -1.2, 0 }),
	}
	made.lamps = { { at = { 0, 12, -4.5 }, color = "warm", reach = 11, bright = 1.6, beats = true } }

	table.insert(scenes, made)
end

-- The effect of Tremor Talon, in the format of `RemakeScenes`: the cracked core of its shin glows and lights the broken plates, which
-- ride on the quake, the cracks under its claws glow, and small stones hop around them.
do
	local made = SceneTools.scene(
		"CataclysmReverseLeg",
		{ hot = { 255, 228, 160 }, warm = { 255, 140, 36 }, core = { 240, 96, 12 }, stone = { 150, 108, 66 } },
		function(_, now)
			-- The broken plates lift off the core and settle again, 0.28 studs every 4 seconds.
			local slid = 0.28 * SceneTools.wave(now, 30)
			return 0, 0.514 * slid, -0.857 * slid, 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.08 * SceneTools.wave(now, 48) * SceneTools.wave(now, 300)
		end
	)
	made.hangs = "Shin"
	made.bones = { Plates = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Primary.Shin"] = "Plates" }

	-- Small stones that the shaking throws up, and that fall back.
	local function stones(x: number, z: number): ShowpieceKit.Air
		return {
			name = "Stones",
			picture = "Dot",
			color = "stone",
			clear = 0,
			at = { x, -23.6, z },
			rate = 4,
			lasts = { 0.7, 0.9 },
			size = { 0.75, 0.6 },
			speed = { 7, 11 },
			spread = 28,
			pull = { 0, -24, 0 },
			to = "Top",
			covers = true,
		}
	end

	made.air = {
		SceneTools.halo({ 0, -8, -1 }, "core", 6, 0.7),
		SceneTools.halo({ 0, -23, -5 }, "core", 6, 0.72),
		stones(-4.6, -5),
		stones(4.6, -6),
		SceneTools.motes({ 0, -9, -2 }, "hot", 3, { 1, 2 }, 40, "Top"),
	}
	made.lamps = { { at = { 0, -9, -3.4 }, color = "warm", reach = 12, bright = 1.9, beats = true } }

	table.insert(scenes, made)
end

-- Raptor Leg: the honey amber around its bones breathes and lights them, amber motes drift off it, and its floating knee and shin
-- guards move calmly out and back. In the format of `RemakeScenes`.
do
	local made = SceneTools.scene(
		"ExtinctionReverseLeg",
		{ hot = { 255, 214, 130 }, warm = { 240, 140, 24 }, core = { 210, 110, 14 } },
		function(_, now)
			-- Out of the front of the shin, 0.35 studs each way every 4 seconds.
			local out = 0.35 * SceneTools.wave(now, 30)
			return 0, 0.514 * out, -0.857 * out, 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.08 * SceneTools.wave(now, 24)
		end
	)
	made.hangs = "Thigh"
	made.bones = { Guard = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.Shin"] = "Guard" }
	made.air = {
		-- Faint light around the resin of the thigh and of the shin, and motes that rise from them.
		SceneTools.halo({ 0, 12, 3.5 }, "core", 10, 0.78),
		SceneTools.halo({ 0, -7, 2.5 }, "core", 8, 0.8),
		SceneTools.motes({ 0, 12, 6 }, "warm", 1.6, { 0.4, 1 }, 70, "Top", { 0, 0.3, 0 }),
		SceneTools.motes({ 0, -7, 4 }, "hot", 1.2, { 0.4, 1 }, 70, "Top", { 0, 0.3, 0 }),
	}
	made.lamps = { { at = { 0, 9, 1 }, color = "warm", reach = 13, bright = 1.8, beats = true } }

	table.insert(scenes, made)
end

-- The effect of Angel's Leap, the God reverse-joint leg of models/parts/GodReverseLeg.py: the sky light of its heart, a shine on
-- the drawn nock and a few loose feathers that drift.
do
	local made = SceneTools.scene(
		"GodReverseLeg",
		{ hot = { 238, 250, 255 }, warm = { 120, 205, 255 }, core = { 40, 150, 255 } },
		function(_, now)
			-- The loose feathers float back and forth, up and down.
			local up = 0.45 * SceneTools.wave(now, 18)
			local back = 0.35 * SceneTools.wave(now, 12, 1)
			return 0, up, back, 0.04 * SceneTools.wave(now, 14), 0, 0
		end,
		function(now)
			return 0.92 + 0.1 * SceneTools.wave(now, 30)
		end
	)
	made.hangs = "Thigh"
	made.bones = { Drift = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Detail.Foot"] = "Drift" }
	-- A script point (x, y, z) is {x, z, -y} here.
	made.air = {
		SceneTools.halo({ 4.6, 12.4, 1.7 }, "core", 6.5, 0.6),
		SceneTools.halo({ -4.6, 12.4, 1.7 }, "core", 6.5, 0.6),
		SceneTools.halo({ 0, 3, 3.6 }, "warm", 3, 0.55),
		SceneTools.motes({ 0, 3, 3.6 }, "warm", 1.2, { 0.5, 1.4 }, 60, "Top"),
	}
	made.lamps = { { at = { 0, 12.4, -1 }, color = "warm", reach = 11, bright = 1.6, beats = true } }

	table.insert(scenes, made)
end

-- The effect of Gravity's End, the Forbidden reverse-joint leg: dust falls into the black hole of its knee and the torn pieces over it drift. In the format of `RemakeScenes`.

-- The middle of the hole, where models/parts/ForbiddenReverseLeg.py puts it.
do
	local Y, Z = 3, 6.2

	local made = SceneTools.scene(
		"ForbiddenReverseLeg",
		{ hot = { 255, 216, 170 }, warm = { 255, 158, 70 }, core = { 175, 120, 255 } },
		function(_, now)
			-- The torn pieces lean toward the hole and back, 0.45 studs each way every 6 seconds.
			local slid = 0.45 * SceneTools.wave(now, 20)
			return 0, -0.95 * slid, 0.31 * slid, 0, 0, 0
		end,
		function(now)
			return 0.93 + 0.07 * SceneTools.wave(now, 24)
		end
	)
	made.hangs = "Shin"
	made.bones = { Torn = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.Thigh"] = "Torn" }

	local dust = SceneTools.motes({ 0, Y, Z }, "core", 8, { 0, 0.2 }, 180, "Top")
	dust.falls = 5
	dust.lasts = { 1.1, 1.5 }
	dust.size = { 0.45, 0.15 }
	local sparks = SceneTools.motes({ 0, Y, Z }, "warm", 5, { 0, 0.2 }, 180, "Top")
	sparks.falls = 4
	sparks.lasts = { 0.8, 1.2 }
	sparks.size = { 0.35, 0.12 }
	made.air = { SceneTools.halo({ 0, Y, Z - 0.6 }, "core", 9.5, 0.72), dust, sparks }

	made.lamps = { { at = { 0, Y + 1, 9 }, color = "core", reach = 12, bright = 1.8, beats = true } }

	table.insert(scenes, made)
end

-- Fossil Fuel, the Extinction skate leg: the amber in the chambers of its ammonite wheel and in the fuel column breathes, its
-- shin armor floats slowly up and down, and a few sparks rise off the fuel.
do
	local made = SceneTools.scene(
		"ExtinctionSkateLeg",
		{ hot = { 255, 214, 140 }, warm = { 255, 156, 40 }, core = { 240, 110, 12 } },
		function(_, now)
			-- 0.3 studs each way, every 6 seconds.
			return 0, 0.3 * SceneTools.wave(now, 20), 0, 0, 0, 0
		end,
		function(now)
			return 0.9 + 0.1 * SceneTools.wave(now, 30)
		end
	)
	made.hangs = "Shin"
	made.bones = { Guard = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Accent.Shin"] = "Guard" }
	made.air = {
		SceneTools.halo({ -4.6, -18.25, 0 }, "core", 8, 0.78),
		SceneTools.halo({ 4.6, -18.25, 0 }, "core", 8, 0.78),
		SceneTools.halo({ 0, -5, -3.6 }, "core", 6, 0.75),
		SceneTools.motes({ 0, -1, -3.5 }, "warm", 2, { 0.6, 1.4 }, 40, "Top"),
	}
	made.lamps = { { at = { 0, -16, -6 }, color = "warm", reach = 12, bright = 1.6, beats = true } }

	table.insert(scenes, made)
end

-- The scene of the god skate leg, "Winged Sandal" (models/parts/GodSkateLeg.py). Its wings beat slowly from the ankle, the
-- captured bolt in the thigh's temple glows, and small sparks of lightning run along the laces of the greave.
do
	local made = SceneTools.scene(
		"GodSkateLeg",
		{ hot = { 255, 244, 170 }, warm = { 255, 196, 40 }, core = { 255, 140, 0 } },
		function(_, now)
			-- One beat of the wings every 5 seconds.
			return 0, 0, 0, 0.09 * SceneTools.wave(now, 24), 0, 0
		end,
		function(now)
			return 0.92 + 0.07 * SceneTools.wave(now, 37) + 0.05 * SceneTools.wave(now, 113)
		end
	)
	made.hangs = "Thigh"
	made.bones = { Wings = { at = { 0, -13, 0.6 } } }
	made.meshes = { ["Body_Primary.Foot"] = "Wings" }
	made.air = {
		SceneTools.halo({ 0, 12, -5 }, "core", 5, 0.76, nil),
		SceneTools.motes({ 0, -5, -5 }, "warm", 2, { 0.6, 1.6 }, 180, "Back"),
	}

	-- Thin arcs of lightning inside the temple and over the laces. They take turns.
	local function arc(from: { number }, to: { number }, out: { number }, turn: number): ShowpieceKit.Band
		return {
			name = "Bolt",
			color = "hot",
			from = from,
			to = to,
			out = out,
			into = { -out[1], out[2], out[3] },
			wide = { 0.22, 0.12 },
			clear = { 0.05, 0.3 },
			dots = 1,
			runs = 0,
			solid = true,
			bright = 1.2,
			shines = 1,
			isOut = function(now: number): boolean
				return math.floor(now * 3) % 4 == turn
			end,
		}
	end

	made.bands = {
		arc({ -2.6, 15, -4.6 }, { 0.6, 9, -4.8 }, { 2.4, -1, 0 }, 0),
		arc({ 2.6, 14, -4.6 }, { -0.6, 8.6, -4.8 }, { -2.4, 0, 0 }, 2),
	}
	made.lamps = { { at = { 0, 12, -7 }, color = "warm", reach = 11, bright = 1, beats = true } }
	table.insert(scenes, made)
end

-- Forbidden Speed, the Forbidden skate leg: it runs so fast that it runs beside itself. The see-through copies of its shin
-- slide back and forth, streaks of both colors trail behind its wheel and calf, and the city in its thigh window shines.
do
	local made = SceneTools.scene(
		"ForbiddenSkateLeg",
		{ magenta = { 255, 70, 230 }, cyan = { 120, 255, 230 }, hot = { 255, 214, 248 } },
		function(_, now)
			-- 0.35 studs forward and back, every 6 seconds.
			return 0, 0, 0.35 * SceneTools.wave(now, 20), 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.08 * SceneTools.wave(now, 40)
		end
	)
	made.hangs = "Foot"
	made.bones = { Echo = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Hardware.Shin"] = "Echo" }

	--- A thin streak of light that trails behind the leg, from a spot on it. In studs as x, height and how far back.
	local function trail(color: string, x: number, y: number, z: number, long: number, wide: number): ShowpieceKit.Band
		return {
			name = "Trail",
			color = color,
			from = { x, y, z },
			to = { x, y, z + long },
			out = { 0, 0, long / 3 },
			into = { 0, 0, -long / 3 },
			wide = { wide, 0.04 },
			clear = { 0.05, 1 },
			dots = 2,
			runs = 0,
			solid = true,
			bright = 1.1,
			shines = 0.9,
		}
	end

	made.bands = {
		-- Behind the wheel.
		trail("magenta", -4.4, -16.5, 5, 11, 0.48),
		trail("magenta", -5, -20.5, 6, 13, 0.36),
		trail("magenta", -3.4, -23.4, 6, 9, 0.31),
		trail("cyan", 4.4, -18.2, 5, 12, 0.48),
		trail("cyan", 5, -22, 6, 10, 0.36),
		-- Behind the calf.
		trail("magenta", -2, -4.2, 6, 9, 0.34),
		trail("cyan", 2, -7, 6, 8, 0.34),
	}
	made.air = {
		SceneTools.halo({ -2.6, -18.8, 0 }, "magenta", 5, 0.75),
		SceneTools.halo({ 2.6, -18.8, 0 }, "cyan", 5, 0.75),
		SceneTools.halo({ -4.2, 12, -1.2 }, "magenta", 4, 0.8),
		SceneTools.halo({ 4.2, 12, -1.2 }, "cyan", 4, 0.8),
		SceneTools.motes({ 0, -20, 6 }, "hot", 2, { 3, 5 }, 14, "Back"),
	}
	made.lamps = { { at = { 0, -17, 5 }, color = "magenta", reach = 12, bright = 1.3, beats = true } }

	table.insert(scenes, made)
end

return SceneTools.clean(scenes)
