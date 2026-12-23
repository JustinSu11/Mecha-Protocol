--!strict
-- Stormchaser: a dark funnel cloud turns slowly around the missile in its launch tube. Forks of blue lightning turn inside it
-- a bit faster, and now and then more of them flash.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local AXIS = 0.38

local scene = SceneTools.scene(
	"ColossusMissile",
	{ hot = { 196, 222, 255 }, warm = { 110, 160, 255 }, core = { 40, 100, 255 }, cloud = { 62, 76, 108 } },
	function(name, now)
		return 0, 0, 0, 0, 0, turns(now, if name == "HaloA" then 3 else 4)
	end,
	function(now)
		return 0.85 + 0.15 * wave(now, 57) + 0.12 * wave(now, 131, 1)
	end
)
scene.bones = { HaloA = { at = { AXIS, 0, 0 } }, LawA = { at = { AXIS, 0, 0 } } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Glow.LawA"] = "LawA" }
local dust = SceneTools.motes({ AXIS, 0, 4 }, "hot", 3, { 0.4, 1.6 }, 180, "Top")
dust.size = { 0.3, 0.15 }
dust.lasts = { 1, 1.8 }
scene.air = {
	SceneTools.halo({ AXIS, 0, 6 }, "core", 6.5, 0.72),
	SceneTools.halo({ AXIS, 0, 2 }, "core", 7.5, 0.7),
	SceneTools.halo({ AXIS, 0, -2 }, "core", 8, 0.72),
	dust,
}
-- Dark puffs that hang in the funnel, small behind and large toward the muzzle.
for _, stand in { { 7.5, 1.6 }, { 4, 2.2 }, { 0.5, 2.8 } } do
	local cloud = SceneTools.puffs(
		"Cloud",
		{ AXIS, 0, stand[1] },
		"cloud",
		2,
		{ stand[2], stand[2] + 1.4 },
		0.5,
		{ 0.5, 1 },
		180,
		"Top"
	)
	cloud.lasts = { 1.4, 2 }
	table.insert(scene.air, cloud)
end
-- Lightning: forks inside the funnel that flash, each in its own rhythm.
local bolts: { ShowpieceKit.Band } = {}
scene.bands = bolts
local function bolt(points: { { number } }, every: number, late: number)
	for i = 1, #points - 1 do
		local a, b = points[i], points[i + 1]
		local along = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, (b[3] - a[3]) / 3 }
		table.insert(bolts, {
			name = "Bolt",
			color = "warm",
			from = a,
			to = b,
			out = along,
			into = along,
			wide = { 0.4, 0.4 },
			clear = { 0, 0 },
			dots = 1,
			runs = 0,
			bright = 2,
			shines = 0.6,
			light = true,
			isOut = function(now: number): boolean
				return (now + late) % every < 0.3
			end,
		})
	end
end
bolt({ { 4.1, 0.7, 1.6 }, { 4.1, 2.3, 0.8 }, { 3.3, 2.7, 0.3 }, { 2.3, 4.2, -0.7 } }, 2.4, 0.4)
bolt({ { 0.3, -3.1, 5.3 }, { 1.5, -3.5, 4.5 }, { 2.0, -2.8, 3.9 }, { 3.4, -2.3, 3.0 } }, 3, 1.2)
bolt({ { 2.2, 2.2, 7.3 }, { 1.5, 3.2, 6.5 }, { 0.7, 2.9, 6.0 }, { -0.6, 3.3, 5.0 } }, 2, 1.6)
scene.lamps = { { at = { 7.5, 3, 1 }, color = "core", reach = 14, bright = 2, beats = true } }
return scene
