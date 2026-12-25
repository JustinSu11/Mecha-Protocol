--!strict
-- The effect of the remade Colossus cloak (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are
-- Claude's choices, taken from the preview that passed the review. Everything is in studs from the middle of the part, in seconds and
-- in radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo = SceneTools.halo

-- A bank of snow that drifts from the front slit to the back one. It has its own light, and it covers what is behind it.
local function drift(
	name: string,
	at: { number },
	color: string,
	rate: number,
	size: { number },
	clear: number,
	speed: { number }
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = { 4.5, 5.5 },
		size = size,
		speed = speed,
		spread = 7,
		pull = { 0, -0.08, 0 },
		to = "Back",
		shines = true,
		covers = true,
		light = true,
	}
end

-- Whiteout: its own blizzard drives through the gun, from one slit to the other, white flakes and banks of snow in front of the dark
-- of the storm, around a marker pole that rocks in the wind. Cold light stands in the cracks of the ice.
local function whiteout(): ShowpieceKit.Scene
	local made = scene("ColossusCloak", {
		hot = { 240, 248, 255 },
		warm = { 168, 204, 255 },
		core = { 60, 148, 255 },
		deep = { 16, 40, 92 },
	}, function(_, now)
		return 0, 0, 0, 0.022 * wave(now, 23), 0, 0.05 * wave(now, 31) + 0.012 * wave(now, 97)
	end, function(now)
		return 0.95 + 0.12 * wave(now, 19)
	end)
	made.bones = { LampA = { at = { 0, -3.2, 0 } } }
	made.meshes = { ["Body_Detail.LampA"] = "LampA" }
	made.air = {
		-- The dark of the storm, deep in the chamber.
		drift("Night", { 0, -0.6, -0.6 }, "deep", 0.5, { 4.6, 5.4 }, 0, { 0.2, 0.4 }),
		drift("Night", { 0, 2.6, -0.2 }, "deep", 0.5, { 4.2, 5 }, 0.05, { 0.2, 0.4 }),
		-- Banks of snow that roll through, thick enough to swallow the pole now and then.
		drift("Haze", { -0.9, -1.4, -3 }, "warm", 1.15, { 3, 4.4 }, 0.05, { 0.6, 1.2 }),
		drift("Haze", { 0.9, 1, -3.2 }, "hot", 1.1, { 2.6, 4.2 }, 0.1, { 0.7, 1.3 }),
		drift("Haze", { -0.3, 3.4, -2.6 }, "warm", 0.9, { 2.2, 3.8 }, 0.2, { 0.6, 1.2 }),
		-- What blows out of the back.
		drift("Out", { 0, -0.5, 3.8 }, "hot", 0.6, { 2, 3.8 }, 0.3, { 0.6, 1 }),
		-- The floodlight under the chamber, the beacon and the light in the cracks.
		halo({ 0, -2.8, 0 }, "core", 4.5, 0.65),
	}
	for _, at in { { -1.6, -0.8, -5 }, { 1.4, 1.8, -5 }, { -0.4, 4.2, -4.4 } } do
		table.insert(made.air, {
			name = "Snow",
			picture = "Dot",
			color = "hot",
			clear = 0.05,
			at = at,
			rate = 1.1,
			lasts = { 2.6, 3.6 },
			size = { 0.8, 0.55 },
			speed = { 2, 3.6 },
			spread = 22,
			pull = { 0, -0.3, 0 },
			to = "Back",
			shines = true,
			light = true,
		})
	end
	local bands: { ShowpieceKit.Band } = {}
	-- The driving snow: thin streaks that run through the slits. Each one bends its own way, so that they don't read as lines.
	for i = 0, 8 do
		local x = -2.8 + 5.6 * (i * 0.618 % 1)
		local y = -2.1 + 7 * (i * 0.377 % 1)
		local bend = if i % 2 == 0 then 1 else -1
		local wide = 0.14 + 0.04 * (i % 3)
		table.insert(bands, {
			name = "Flakes",
			color = if i % 3 == 0 then "warm" else "hot",
			from = { x * 0.6, y + 0.5, -6 + 0.25 * (i % 3) },
			to = { x * 0.7 + bend * 0.5, y - 0.9, 5.8 - 0.3 * (i % 4) },
			out = { x * 0.5 + bend, 0.4, 3.6 },
			into = { x * 0.2 - bend, -0.5, 3.6 },
			wide = { wide, wide },
			clear = { 0.5, 0.7 },
			dots = 4 + i % 3,
			runs = 0.34 + 0.03 * (i % 5),
			bright = 1,
			shines = 0.45,
			light = i % 2 == 0,
		})
	end
	made.bands = bands
	-- The thick of the snow: soft lines with the picture of a cloud that runs along them, so they cost no soft pictures. Behind them
	-- runs the dark of the storm.
	local lines: { ShowpieceKit.Line } = {}
	local function bank(color: string, x: number, y: number, to: number, wide: number, clear: number, speed: number)
		table.insert(lines, {
			from = { x, y + 0.5, -5 },
			to = { to, y - 0.5, 4.8 },
			color = color,
			wide = wide,
			spreads = wide * 1.15,
			bright = 1,
			clear = { clear, clear + 0.1 },
			streaks = 4,
			speed = speed,
			picture = "Puff",
			light = color ~= "warm",
		})
	end
	bank("deep", 0.3, -0.2, -0.3, 5.5, 0, 0.6)
	bank("deep", -0.3, 2.8, 0.3, 4.5, 0.05, 0.7)
	bank("hot", -1, -1.6, 0.4, 4.2, 0, 1.5)
	bank("warm", 1.1, -0.4, -0.6, 4, 0, 1.9)
	bank("hot", 0.4, 1, -0.8, 3.8, 0.05, 1.7)
	bank("hot", -0.6, 2.2, 0.6, 3.4, 0.1, 1.3)
	bank("warm", -0.8, 3.6, 0.8, 2.8, 0.25, 2.1)
	made.lines = lines
	made.lamps = {
		{ at = { 0, -1.6, 0 }, color = "core", reach = 10, bright = 1.8, beats = true },
		{ at = { 0, 2.6, -5.6 }, color = "warm", reach = 7, bright = 1.2, beats = true },
	}
	return made
end

return SceneTools.clean({ whiteout() })
