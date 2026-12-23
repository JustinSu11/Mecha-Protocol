--!strict
-- The effects of the skate legs and reverse-joint legs that were remade from the parts guide, in the format of `RemakeScenes`.
local ShowpieceKit = require("./ShowpieceKit")

local scenes: { ShowpieceKit.Scene } = {}

-- Shopping Cart leg: the lit price sign on its shin flickers calmly and lights the frame around it.
do
	local shop = require("./SceneTools")
	local sign = shop.scene(
		"JunkSkateLeg",
		{ hot = { 255, 232, 170 }, warm = { 255, 184, 56 }, core = { 255, 150, 30 } },
		shop.still,
		function(now)
			return 0.86 + 0.09 * shop.wave(now, 108) + 0.05 * shop.wave(now, 276, 1)
		end
	)
	sign.hangs = "Shin"
	-- In front of the sign, which models/parts/JunkSkateLeg.py hangs 4.8 studs ahead of the middle.
	sign.air = { shop.halo({ 0, -6.5, -6.4 }, "core", 8, 0.72, nil) }
	sign.lamps = { { at = { 0, -6.5, -7.5 }, color = "warm", reach = 11, bright = 1.1, beats = true } }
	table.insert(scenes, sign)
end

-- Pogo Stick: the great spring of the shin breathes, and a bike lamp glows on the thigh.
do
	local SceneTools = require("./SceneTools")
	local pogo = SceneTools.scene(
		"JunkReverseLeg",
		{ hot = { 255, 236, 196 }, warm = { 255, 208, 130 }, core = { 246, 200, 120 } },
		function(_, now)
			-- Along the shin, 0.3 studs each way every 3 seconds. Both ends of the spring stay inside their cups.
			local slid = 0.3 * SceneTools.wave(now, 40)
			return 0, -0.857 * slid, -0.514 * slid, 0, 0, 0
		end,
		function(now)
			return 0.94 + 0.06 * SceneTools.wave(now, 23)
		end
	)
	pogo.hangs = "Thigh"
	pogo.bones = { Spring = { at = { 0, 0, 0 } } }
	pogo.meshes = { ["Body_Secondary.Shin"] = "Spring" }
	pogo.air = { SceneTools.halo({ 0, 14.2, -8 }, "core", 5.5, 0.45) }
	pogo.lamps = { { at = { 0, 14.2, -8 }, color = "warm", reach = 9, bright = 1.2, beats = true } }
	table.insert(scenes, pogo)
end

-- Longboard: the four urethane wheels under its foot are lit from inside and breathe calmly.
do
	local board = require("./SceneTools")
	local skate = board.scene(
		"StreetSkateLeg",
		{ hot = { 232, 255, 190 }, warm = { 160, 255, 80 }, core = { 100, 225, 30 } },
		board.still,
		function(now)
			return 0.9 + 0.1 * board.wave(now, 40)
		end
	)
	skate.hangs = "Foot"
	-- Outside each wheel of models/parts/StreetSkateLeg.py.
	skate.air = {
		board.halo({ -6.2, -22.2, -4.5 }, "core", 6.5, 0.5),
		board.halo({ -6.2, -22.2, 4.5 }, "core", 6.5, 0.5),
		board.halo({ 6.2, -22.2, -4.5 }, "core", 6.5, 0.5),
		board.halo({ 6.2, -22.2, 4.5 }, "core", 6.5, 0.5),
	}
	skate.lamps = { { at = { 0, -21, 0 }, color = "warm", reach = 11, bright = 1.2, beats = true } }
	table.insert(scenes, skate)
end

-- Curb Hopper: neon glows beside and under the shin, and the two hydraulic rams slide slowly in their cylinders.
do
	local hydro = require("./SceneTools")
	local hopper = hydro.scene(
		"StreetReverseLeg",
		{ hot = { 210, 248, 255 }, warm = { 70, 215, 255 }, core = { 20, 150, 235 } },
		function(_, now)
			-- Along the shin, 0.45 studs each way every 4 seconds. Both ends of a ram stay hidden.
			local slid = 0.45 * hydro.wave(now, 30)
			return 0, -0.857 * slid, -0.514 * slid, 0, 0, 0
		end,
		function(now)
			return 0.9 + 0.1 * hydro.wave(now, 30, 1)
		end
	)
	hopper.hangs = "Shin"
	hopper.bones = { Ram = { at = { 0, 0, 0 } } }
	hopper.meshes = { ["Body_Accent.Shin"] = "Ram" }
	hopper.air = {
		hydro.halo({ 0, -8, 6.5 }, "core", 9, 0.6),
		hydro.halo({ -5.4, -8, 2 }, "core", 6, 0.6),
		hydro.halo({ 5.4, -8, 2 }, "core", 6, 0.6),
	}
	hopper.lamps = { { at = { 0, -10, 7 }, color = "warm", reach = 11, bright = 1.2, beats = true } }
	table.insert(scenes, hopper)
end

-- Pursuit Skate: the light bar on its fairing swaps from red to blue and back, the headlamp shines and the brake discs glow.
do
	local pursuit = require("./SceneTools")
	--- Each color is on for a second.
	local function redTurn(now: number): boolean
		return now % 2 < 1
	end
	local skate = pursuit.scene(
		"RiotSkateLeg",
		{ red = { 255, 40, 30 }, blue = { 40, 100, 255 }, white = { 255, 240, 208 }, disc = { 255, 120, 40 } },
		pursuit.still,
		function(now)
			return 0.95 + 0.05 * pursuit.wave(now, 61)
		end
	)
	skate.hangs = "Shin"
	-- Both colors of the lenses are in one mesh. The tint leaves one lit and the other dark.
	skate.tint = function(now)
		return if redTurn(now) then { 1, 0.12, 0.08 } else { 0.1, 0.35, 1 }
	end
	local function flash(x: number, color: string, red: boolean)
		local light = pursuit.halo({ x, 3, -6 }, color, 4.6, 0.45)
		light.rate, light.lasts = 5, { 0.6, 0.6 }
		light.isOut = function(now: number): boolean
			return redTurn(now) == red
		end
		return light
	end
	skate.air = {
		flash(3.4, "red", true),
		flash(-3.4, "blue", false),
		pursuit.halo({ 0, -2.8, -8 }, "white", 3.6, 0.6),
		pursuit.halo({ 4.4, -17.4, -0.4 }, "disc", 4.5, 0.7),
		pursuit.halo({ -4.4, -17.4, -0.4 }, "disc", 4.5, 0.7),
	}
	skate.lamps = { { at = { 0, 3, -7 }, color = "white", reach = 11, bright = 1.4, beats = true } }
	table.insert(scenes, skate)
end

-- Barricade Jumper: a light walks across the window in its riot shield, to one side and back.
do
	local barricade = require("./SceneTools")
	-- The window's five spots, in studs from left to right, and the order in which the light passes them.
	local SPOTS = { -3, -1.5, 0, 1.5, 3 }
	local ORDER = { 1, 2, 3, 4, 5, 4, 3, 2 }
	local STEP = 0.75
	local jumper = barricade.scene(
		"RiotReverseLeg",
		{ hot = { 214, 248, 255 }, warm = { 143, 232, 255 } },
		barricade.still,
		function(now)
			return 0.95 + 0.05 * barricade.wave(now, 31)
		end
	)
	jumper.hangs = "Shin"
	for spot, x in SPOTS do
		local light = barricade.halo({ x, 0.3, -0.6 }, "warm", 3.2, 0.45)
		light.rate, light.lasts = 5, { 0.6, 0.6 }
		light.isOut = function(now: number): boolean
			return ORDER[math.floor(now / STEP) % #ORDER + 1] ~= spot
		end
		table.insert(jumper.air, light)
	end
	jumper.lamps = { { at = { 0, 0.3, -1.5 }, color = "warm", reach = 10, bright = 2, beats = true } }
	table.insert(scenes, jumper)
end

-- Rapid Response: the landing light on the shin of the gear shines forward in a soft blue beam, and the yellow yoke with the
-- torque links rides up and down on the piston of the oleo strut.
do
	local SceneTools = require("./SceneTools")
	local gear = SceneTools.scene(
		"MilitarySkateLeg",
		{ hot = { 214, 240, 255 }, warm = { 92, 190, 255 }, core = { 40, 140, 255 } },
		function(_, now)
			return 0, 0.5 * SceneTools.wave(now, 24), 0, 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.08 * SceneTools.wave(now, 36)
		end
	)
	gear.hangs = "Shin"
	gear.bones = { Yoke = { at = { 0, 0, 0 } } }
	gear.meshes = { ["Body_Accent.Shin"] = "Yoke" }
	gear.air = { SceneTools.halo({ 0, -3.7, -6.6 }, "core", 8.5, 0.5) }
	gear.lines = { SceneTools.ray({ 0, -3.7, -6 }, { 0, -8, -17 }, "warm", 2.6, 0.82) }
	gear.lamps = { { at = { 0, -3.7, -7.5 }, color = "warm", reach = 11, bright = 1.1, beats = true } }
	table.insert(scenes, gear)
end

-- Recon Strider: the sensor ball on the thigh looks calmly left and right, and its lens glints green.
do
	local SceneTools = require("./SceneTools")
	local scout = SceneTools.scene(
		"MilitaryReverseLeg",
		{ hot = { 205, 255, 220 }, warm = { 64, 255, 130 }, core = { 20, 225, 100 } },
		function(_, now)
			return 0, 0, 0, 0, 0.28 * SceneTools.wave(now, 10), 0
		end,
		function(now)
			return 0.92 + 0.08 * SceneTools.wave(now, 33)
		end
	)
	scout.hangs = "Thigh"
	scout.bones = { Pod = { at = { 0, 13.2, -3.16 } } }
	scout.meshes = { ["Body_Secondary.Thigh"] = "Pod", ["Body_Glow.Thigh"] = "Pod" }
	scout.air = { SceneTools.halo({ 0, 13.75, -7.6 }, "core", 5.8, 0.45, "Pod") }
	scout.lamps = { { at = { 0, 13.7, -8.5 }, color = "warm", reach = 9, bright = 1, beats = true } }
	table.insert(scenes, scout)
end

-- Inline Skate: the brake shoe behind the shin glows and throws short orange sparks, and the core behind the spring breathes.
do
	local SceneTools = require("./SceneTools")
	local skate = SceneTools.scene(
		"SalvageSkateLeg",
		{ hot = { 255, 200, 90 }, warm = { 255, 140, 40 }, core = { 255, 122, 20 } },
		SceneTools.still,
		function(now)
			return 0.85 + 0.1 * SceneTools.wave(now, 84) + 0.05 * SceneTools.wave(now, 216, 1)
		end
	)
	skate.hangs = "Shin"
	-- Behind the brake shoe, which models/parts/SalvageSkateLeg.py hangs behind the spring.
	local sparks = SceneTools.motes({ 0, -5, 6.4 }, "warm", 14, { 4, 8 }, 30, "Back", { 0, -9, 0 })
	sparks.name, sparks.lasts, sparks.size, sparks.clear = "Sparks", { 0.4, 0.8 }, { 0.8, 0.2 }, 0
	skate.air = {
		SceneTools.halo({ 0, -4.4, 6.6 }, "core", 4.5, 0.4),
		SceneTools.halo({ 0, -5, 0 }, "core", 7.5, 0.65),
		sparks,
	}
	skate.lamps = { { at = { 0, -5, -5 }, color = "warm", reach = 10, bright = 2, beats = true } }
	table.insert(scenes, skate)
end

-- Car Jack: the caged warning lamp under the hip swells and sinks, and lights the blue arms and the greased screws.
do
	local SceneTools = require("./SceneTools")
	local jack = SceneTools.scene(
		"SalvageReverseLeg",
		{ hot = { 255, 190, 70 }, warm = { 255, 150, 20 }, core = { 255, 130, 0 } },
		SceneTools.still,
		function(now)
			return 0.75 + 0.3 * SceneTools.wave(now, 72)
		end
	)
	jack.hangs = "Thigh"
	jack.air = { SceneTools.halo({ 0, 17.8, -8 }, "core", 9, 0.35) }
	jack.lamps = { { at = { 0, 17.5, -8 }, color = "warm", reach = 12, bright = 1.3, beats = true } }
	table.insert(scenes, jack)
end

-- Boulder Runner: the frozen heart on the thigh breathes, frost fog rolls off the boulder and a little snow falls.
do
	local SceneTools = require("./SceneTools")
	local ice = SceneTools.scene(
		"ColossusSkateLeg",
		{ hot = { 228, 250, 255 }, warm = { 110, 220, 255 }, core = { 40, 160, 235 }, fog = { 150, 195, 225 } },
		SceneTools.still,
		function(now)
			return 0.9 + 0.1 * SceneTools.wave(now, 30)
		end
	)
	ice.hangs = "Thigh"
	ice.air = {
		SceneTools.halo({ 7, 14, 1.2 }, "core", 8, 0.66),
		SceneTools.halo({ 0, -2, -5.8 }, "core", 5, 0.72),
		SceneTools.motes({ 6, 14, 1.2 }, "hot", 4, { 3, 4 }, 180, "Right", { 0, -1.6, 0 }),
		SceneTools.puffs("Frost", { 0, -23, 0 }, "fog", 4, { 2, 5 }, 0.7, { 1.2, 2 }, 100, "Bottom"),
	}
	ice.lamps = { { at = { 8, 14, 1.2 }, color = "warm", reach = 12, bright = 2.4, beats = true } }
	table.insert(scenes, ice)
end

-- Breach Runner: the headlamp over the buffer beam shines, the safety valves let off steam and the wheels throw sparks.
do
	local SceneTools = require("./SceneTools")
	local runner = SceneTools.scene(
		"SiegeSkateLeg",
		{ hot = { 255, 226, 160 }, warm = { 255, 160, 48 }, core = { 255, 130, 20 }, steam = { 190, 196, 205 } },
		SceneTools.still,
		function(now)
			return 0.9 + 0.1 * SceneTools.wave(now, 36)
		end
	)
	runner.hangs = "Shin"
	runner.air = { SceneTools.halo({ 0, -2.6, -5.8 }, "core", 6.5, 0.5) }
	for _, x in { -2.2, 2.2 } do
		table.insert(
			runner.air,
			SceneTools.puffs(
				"Steam",
				{ x, 22, 5.6 },
				"steam",
				1.2,
				{ 1.5, 5 },
				0.6,
				{ 1.5, 2.5 },
				15,
				"Top",
				{ 0, 0.5, 1 }
			)
		)
	end
	for _, x in { -3.9, 3.9 } do
		local sparks = SceneTools.motes({ x, -23.8, 5 }, "warm", 7, { 4, 8 }, 35, "Back", { 0, -9, 0 })
		sparks.name, sparks.lasts, sparks.size, sparks.clear = "Sparks", { 0.4, 0.7 }, { 0.7, 0.2 }, 0
		table.insert(runner.air, sparks)
	end
	runner.lamps = { { at = { 0, -2.6, -7 }, color = "warm", reach = 11, bright = 2, beats = true } }
	table.insert(scenes, runner)
end

-- Blitz Skate: the edge of the saber under the boot glows indigo, slow indigo flames leave it and amber sparks blink in them.
do
	local SceneTools = require("./SceneTools")
	local blitz = SceneTools.scene(
		"WarlordSkateLeg",
		{ hot = { 206, 200, 255 }, warm = { 90, 92, 255 }, spark = { 255, 192, 64 } },
		SceneTools.still,
		function(now)
			return 0.9 + 0.1 * SceneTools.wave(now, 36)
		end
	)
	blitz.hangs = "Foot"
	blitz.air = {
		SceneTools.halo({ 0, -24.3, 3 }, "warm", 5, 0.6),
		SceneTools.halo({ 0, -24.6, -1 }, "warm", 5, 0.6),
		SceneTools.halo({ 0, -23.6, -4.8 }, "warm", 5, 0.55),
		SceneTools.halo({ 0, -20, -7.4 }, "warm", 4, 0.55),
	}
	for _, z in { -3, 3 } do
		local flame = SceneTools.puffs(
			"Flame",
			{ 0, -24, z },
			"warm",
			2.5,
			{ 2.6, 0.8 },
			0.45,
			{ 1.5, 2.5 },
			25,
			"Back",
			{ 0, 3, 0 }
		)
		flame.lasts, flame.shines = { 1.2, 1.5 }, true
		table.insert(blitz.air, flame)
	end
	local bits = SceneTools.motes({ 0, -23.5, 2 }, "spark", 5, { 1.5, 3 }, 50, "Back", { 0, 2, 0 })
	bits.name, bits.lasts, bits.size, bits.clear = "Sparks", { 0.5, 0.8 }, { 0.8, 0.1 }, 0
	table.insert(blitz.air, bits)
	blitz.lamps = { { at = { 0, -23, 0 }, color = "warm", reach = 11, bright = 2, beats = true } }
	table.insert(scenes, blitz)
end

-- Trench Hopper: the steam hammer in the shin rises and sinks on its billet, the firedoors glow and the chimney smokes.
do
	local SceneTools = require("./SceneTools")
	local hammer = SceneTools.scene(
		"SiegeReverseLeg",
		{ hot = { 255, 214, 150 }, warm = { 255, 138, 36 }, core = { 255, 100, 10 }, smoke = { 150, 140, 130 } },
		function(_, now)
			-- Along the shin, every 8 seconds. The tup never reaches the billet or the cylinder.
			local slid = 0.85 * SceneTools.wave(now, 15) - 0.05
			return 0, -0.857 * slid, -0.514 * slid, 0, 0, 0
		end,
		function(now)
			return 0.9 + 0.1 * SceneTools.wave(now, 90)
		end
	)
	hammer.hangs = "Shin"
	hammer.bones = { Tup = { at = { 0, 0, 0 } } }
	hammer.meshes = { ["Body_Accent.Shin"] = "Tup" }
	hammer.air = {
		SceneTools.halo({ -5.8, 11.6, 3.2 }, "core", 6, 0.55),
		SceneTools.halo({ 5.8, 11.6, 3.2 }, "core", 6, 0.55),
		SceneTools.halo({ 0, -12.8, -3.4 }, "core", 5, 0.45),
		SceneTools.puffs("Smoke", { 0, 23.6, 4.9 }, "smoke", 2, { 1.6, 4.5 }, 0.65, { 1, 2 }, 12, "Top"),
	}
	hammer.lamps = { { at = { 0, 10, -5 }, color = "warm", reach = 12, bright = 1.2, beats = true } }
	table.insert(scenes, hammer)
end

-- Raider's Haul: the stolen strongbox swings on its chain, amber light lies on the coins and indigo smoke drifts off the heel.
do
	local SceneTools = require("./SceneTools")
	local haul = SceneTools.scene(
		"WarlordReverseLeg",
		{ hot = { 255, 230, 160 }, warm = { 255, 192, 64 }, core = { 255, 160, 20 }, smoke = { 90, 92, 255 } },
		function(_, now)
			return 0, 0, 0, 0.16 * SceneTools.wave(now, 20), 0, 0
		end,
		function(now)
			return 0.9 + 0.1 * SceneTools.wave(now, 52)
		end
	)
	haul.hangs = "Thigh"
	haul.bones = { Loot = { at = { 0, 0.2, 6 } } }
	haul.meshes = { ["Body_Secondary.Shin"] = "Loot", ["Body_Accent.Shin"] = "Loot" }
	haul.air = {
		SceneTools.halo({ 0, 14.2, -3.8 }, "core", 8, 0.55),
		SceneTools.halo({ 0, -4.6, 6 }, "core", 5, 0.5, "Loot"),
		SceneTools.motes({ 0, 15, -3.4 }, "hot", 3, { 0.6, 1.4 }, 40, "Top"),
		SceneTools.puffs("Smoke", { 0, -15, 4 }, "smoke", 2, { 2.5, 6 }, 0.7, { 0.6, 1.4 }, 30, "Top"),
	}
	haul.lamps = { { at = { 0, 13, -5.5 }, color = "warm", reach = 11, bright = 1.2, beats = true } }
	table.insert(scenes, haul)
end

return scenes
