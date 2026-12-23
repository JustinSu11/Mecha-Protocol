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

-- Barricade Jumper: a light walks along the visor slot under its knee, to one side and back.
do
	local barricade = require("./SceneTools")
	-- The slot's five spots, in studs from left to right, and the order in which the light passes them.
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
		local light = barricade.halo({ x, 1.4, 1.2 }, "warm", 3.2, 0.3)
		light.rate, light.lasts = 5, { 0.6, 0.6 }
		light.isOut = function(now: number): boolean
			return ORDER[math.floor(now / STEP) % #ORDER + 1] ~= spot
		end
		table.insert(jumper.air, light)
	end
	jumper.lamps = { { at = { 0, 1.4, 0 }, color = "warm", reach = 9, bright = 1.2, beats = true } }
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

-- Inline Skate: the heel brake runs hot and throws short orange sparks.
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
	skate.hangs = "Foot"
	-- Behind the brake block, which models/parts/SalvageSkateLeg.py puts under the heel.
	local sparks = SceneTools.motes({ 0, -23.6, 8 }, "warm", 14, { 4, 8 }, 30, "Back", { 0, -9, 0 })
	sparks.name, sparks.lasts, sparks.size, sparks.clear = "Sparks", { 0.4, 0.8 }, { 0.8, 0.2 }, 0
	skate.air = { SceneTools.halo({ 0, -23.6, 8.6 }, "core", 5, 0.4), sparks }
	skate.lamps = { { at = { 0, -23, 9 }, color = "warm", reach = 9, bright = 1.1, beats = true } }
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

return scenes
