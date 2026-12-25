--!strict
-- The effect of the remade Cataclysm cloak, played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's choices, taken from
-- the preview that passed the review. Everything is in studs from the middle of the part, in seconds and in radians. The front of a
-- part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Fata Morgana: every other band of the mirage slides against the rest, so the air wavers, and loose hot foils float round the
-- stacks. The horizon burns in both slits and bent air creeps up over the sheets.
local function mirage(): ShowpieceKit.Scene
	local made = scene(
		"CataclysmCloak",
		{ hot = { 255, 226, 190 }, warm = { 255, 70, 130 }, core = { 255, 122, 96 }, haze = { 255, 108, 120 } },
		function(name, now)
			if name == "LawA" then
				-- 15 swings in 120 s
				return 0.26 * wave(now, 15), 0.03 * wave(now, 11, 1), 0, 0, 0, 0
			end
			return 0, 0.28 * wave(now, 11), 0, 0, 0.05 * wave(now, 5), 0
		end,
		function(now)
			return 0.98 + 0.06 * wave(now, 17)
		end
	)
	made.bones = { LawA = { at = { 0, 0, 0 } }, HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Glow.LawA"] = "LawA", ["Body_Glow.HaloA"] = "HaloA" }
	made.air = {
		halo({ -4.8, 0.9, 0 }, "core", 6.5, 0.82),
		halo({ 4.8, 0.9, 0 }, "core", 6.5, 0.82),
		motes({ 0, 5.5, 0 }, "warm", 1.6, { 0.7, 1.4 }, 70, "Top"),
		motes({ 0, 1, 0 }, "hot", 1.2, { 1.6, 2.6 }, 180, "Top", { 0, 0.3, 0 }),
	}
	-- Bent air over the two stacks.
	for _, x in { -3.6, 3.6 } do
		local air = puffs("Haze", { x, 6.8, 0 }, "haze", 1.1, { 1.2, 2.8 }, 0.78, { 0.8, 1.3 }, 16, "Top")
		air.shines = true
		table.insert(made.air, air)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- Thin streaks of bent light that stand over the sheets.
	for _, s in { -1, 1 } do
		for i, deg in { -22, 22 } do
			local a = math.rad(deg)
			local from = { s * math.cos(a) * 4.7, 6.2, -math.sin(a) * 4.7 }
			local to = { s * math.cos(a) * 5.2, 9, -math.sin(a) * 5.2 }
			table.insert(bands, {
				name = "Streak",
				color = "warm",
				from = from,
				to = to,
				out = { s * 0.8 * (if i == 1 then 1 else -1), 0.9, 0 },
				into = { s * 0.8 * (if i == 1 then 1 else -1), 0.9, 0 },
				wide = { 0.5, 1.3 },
				clear = { 0.83, 1 },
				dots = 1,
				runs = 0,
				solid = true,
				bright = 2,
				shines = 0.8,
				light = i == 1,
			})
		end
	end
	-- The horizon that burns in both slits.
	for _, z in { -2.05, 2.05 } do
		for _, half in { -1, 1 } do
			table.insert(bands, {
				name = "Horizon",
				color = "hot",
				from = { 0, 0.2, z },
				to = { half * 3.2, 0.2, z },
				out = { half, 0, 0 },
				into = { half, 0, 0 },
				wide = { 0.24, 0.04 },
				clear = { 0.05, 0.6 },
				dots = 1,
				runs = 0,
				solid = true,
				bright = 2.5,
				shines = 0.9,
				light = true,
			})
		end
	end
	made.lamps = { { at = { 0, 0.2, 0 }, color = "core", reach = 14, bright = 1.8, beats = true } }
	return made
end

return SceneTools.clean({ mirage() })
