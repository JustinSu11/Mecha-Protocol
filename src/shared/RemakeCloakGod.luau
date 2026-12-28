--!strict
-- The effect of the God cloak (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the preview that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes

-- Total Eclipse: a black disc stands in front of the sun. White-gold streamers of the corona leave its rim, red flames stand on it,
-- one bright bead of sun wanders around it, and the small moons run on their rails.
local function totalEclipse(): ShowpieceKit.Scene
	-- The middle of the disc, and how far its rim is from there.
	local y, rim = 0.65, 2.95
	local middle = { 0, y, 0 }
	local made = scene(
		"GodCloak",
		{ hot = { 255, 250, 232 }, warm = { 255, 196, 82 }, core = { 255, 224, 150 }, flame = { 255, 64, 74 } },
		function(name, now)
			if name == "Bead" then
				return 0, 0, 0, 0, 0, -turns(now, 4)
			end
			return 0, 0, 0, turns(now, 2), 0, 0
		end,
		function(now)
			return 0.92 + 0.12 * wave(now, 15)
		end
	)
	made.bones = { HaloA = { at = middle }, Bead = { at = middle } }
	made.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
	-- A spot around the disc, `r` from its middle, at the angle `a`. `z` is how far behind the disc it is.
	local function around(a: number, r: number, z: number): { number }
		return { math.cos(a) * r, y + math.sin(a) * r, z }
	end
	local bead = around(2.2, rim + 0.05, -0.8)
	made.air = {
		halo(bead, "warm", 4.6, 0.45, "Bead"),
		halo(bead, "hot", 2.3, 0, "Bead"),
		-- The same bead as seen from behind.
		halo(around(2.2, rim + 0.05, 0.8), "hot", 1.8, 0.05, "Bead"),
		motes({ 0, y + rim, 0 }, "core", 2, { 0.5, 1.2 }, 70, "Top"),
		motes({ 0, y - rim, 0 }, "core", 1, { 0.3, 0.8 }, 70, "Bottom"),
	}
	-- Stars of the two star charts that glint one after the other.
	local stars = {
		{ 5.75, 2.6, -2.9 },
		{ 6, 4.1, 0.9 },
		{ 5.75, -1.4, 3 },
		{ -5.75, 2.6, -2.9 },
		{ -6, -2.6, -0.9 },
		{ -5.75, 3.4, 2.9 },
	}
	for i, at in stars do
		local glint = halo(at, "hot", 0.7, 0.2)
		glint.isOut = function(now: number)
			return (now * 0.35 + i * 0.37) % 1 < 0.45
		end
		table.insert(made.air, glint)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- The corona: streamers that bend a little and narrow to a point. Each is wide soft light with a bright thread in it.
	local streamers = {
		{ at = 0.55, long = 3.9, bend = 0.45 },
		{ at = 2.45, long = 3.6, bend = -0.4 },
		{ at = -0.7, long = 2.9, bend = -0.3 },
		{ at = -2.5, long = 3, bend = 0.4 },
		{ at = 1.62, long = 3.7, bend = 0.15 },
		{ at = -1.45, long = 1.7, bend = -0.2 },
		{ at = 1.1, long = 2.6, bend = -0.35 },
		{ at = 2.0, long = 2.4, bend = 0.4 },
		{ at = -0.15, long = 2.3, bend = 0.35 },
		{ at = 3.1, long = 2.1, bend = -0.4 },
	}
	for i, s in streamers do
		local a, z = s.at, if i % 2 == 0 then 0.25 else 0.45
		local from, to = around(a, rim + 0.05, z), around(a + s.bend, rim + s.long, z)
		local out = { math.cos(a) * s.long / 2.4, math.sin(a) * s.long / 2.4, 0 }
		local into = { math.cos(a + s.bend) * s.long / 3, math.sin(a + s.bend) * s.long / 3, 0 }
		for layer, wide in { if i <= 6 then 2.1 else 1.4, 0.24 } do
			table.insert(bands, {
				name = "Corona",
				color = if layer == 1 then "warm" else "hot",
				from = from,
				to = to,
				out = out,
				into = into,
				wide = { wide, 0.08 },
				clear = { if layer == 1 then 0.5 else 0.6, 1 },
				dots = 1,
				runs = 0,
				bright = if layer == 1 then 1.4 else 1.6,
				shines = 0.85,
				light = i <= 6,
			})
		end
	end
	-- The soft silk of the poles, which fills the gaps between the streamers.
	for i, s in { { 1.35, 3 }, { 1.8, 2.6 }, { 0.85, 2.2 }, { 2.25, 2 }, { -1.2, 1.4 }, { -1.9, 1.4 } } do
		local a, long = s[1], s[2]
		local third = { math.cos(a) * long / 3, math.sin(a) * long / 3, 0 }
		table.insert(bands, {
			name = "Plume",
			color = "core",
			from = around(a, rim, 0.1),
			to = around(a, rim + long, 0.1),
			out = third,
			into = third,
			wide = { 1.2, 2.2 },
			clear = { 0.55, 1 },
			dots = 1,
			runs = 0,
			bright = 1.3,
			shines = 0.9,
			light = i <= 2,
		})
	end
	-- Long silk that leaves the case through the two notches, to the front and the back.
	for i, s in { { 1.15, 4, 1.8 }, { 1.9, 4.2, -2 }, { 1.55, 3.3, 3.4 }, { 1.62, 3.2, -3.6 } } do
		local a, long, deep = s[1], s[2], s[3]
		local from, to = around(a, rim + 0.1, 0), around(a, rim + 0.1 + long, deep)
		local third = { math.cos(a) * long / 3, math.sin(a) * long / 3 }
		table.insert(bands, {
			name = "Silk",
			color = "core",
			from = from,
			to = to,
			out = { third[1], third[2], 0 },
			into = { third[1], third[2], deep * 2 / 3 },
			wide = { 0.6, 0.05 },
			clear = { 0.3, 0.95 },
			dots = 1,
			runs = 0,
			bright = 1.8,
			shines = 0.9,
			light = i <= 2,
		})
	end
	-- The red flames that stand on the rim.
	for i, s in { { 0.95, 0.75 }, { 3.65, 0.55 }, { 5.3, 0.5 } } do
		local a, high = s[1], s[2]
		for _, z in { -0.45, 0.45 } do
			local from, to = around(a - 0.19, rim, z), around(a + 0.19, rim, z)
			local lift = { math.cos(a) * high * 1.35, math.sin(a) * high * 1.35, 0 }
			table.insert(bands, {
				name = "Flame",
				color = "flame",
				from = from,
				to = to,
				out = lift,
				into = { -lift[1], -lift[2], 0 },
				wide = { 0.22, 0.22 },
				clear = { 0.1, 0.1 },
				dots = 9,
				runs = 0.2,
				bright = 2.2,
				shines = 0.5,
				light = i == 1,
			})
		end
	end
	-- The rays of the diamond ring, which go with the bead.
	for _, way in { { 2.2, 1.9 }, { 2.2 + math.pi, 0.7 }, { 2.2 + math.pi / 2, 1.2 }, { 2.2 - math.pi / 2, 1.2 } } do
		local a, long = way[1], way[2]
		local step = { math.cos(a) * long / 3, math.sin(a) * long / 3, 0 }
		table.insert(bands, {
			name = "Ray",
			color = "hot",
			from = bead,
			to = { bead[1] + step[1] * 3, bead[2] + step[2] * 3, bead[3] },
			out = step,
			into = step,
			wide = { 0.42, 0.02 },
			clear = { 0, 0.8 },
			dots = 1,
			runs = 0,
			bright = 2.5,
			shines = 1,
			on = "Bead",
			light = true,
		})
	end
	made.rings = {
		-- The bright inner corona, right around the black.
		{
			at = middle,
			lean = { math.pi / 2, 0 },
			color = "core",
			radius = rim + 0.3,
			wide = 0.7,
			streaks = 9,
			turns = -0.04,
			bright = 1.4,
			clear = 0.2,
			flat = true,
			light = true,
		},
		{
			at = middle,
			lean = { math.pi / 2, 0 },
			color = "warm",
			radius = rim + 0.95,
			wide = 1.2,
			streaks = 14,
			turns = 0.03,
			bright = 1.2,
			clear = 0.6,
			flat = true,
		},
	}
	-- Beside the disc and not in front of it, so that no light falls on its black faces.
	made.lamps = {
		{ at = { -4, y + 0.6, 0 }, color = "core", reach = 8, bright = 1.6, beats = true },
		{ at = { 4, y + 0.6, 0 }, color = "core", reach = 8, bright = 1.6, beats = true },
	}
	return made
end

return SceneTools.clean({ totalEclipse() })
