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

return scenes
