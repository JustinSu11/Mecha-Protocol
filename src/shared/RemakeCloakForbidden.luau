--!strict
-- The effect of the Forbidden cloak (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the preview that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes

-- The way the erasing comes from, the same as TAKEN in the part's script.
local TAKEN = { 0.887, 0.424, -0.198 }

-- Never Was: a small world sways between a shell of black glass and one that is only drawn in light. What is taken from it lifts off
-- in small cyan and magenta cubes that shrink and are gone, two thin veils rise from it, and one thread of light circles it.
local function neverWas(): ShowpieceKit.Scene
	local middle = { 0, 0.69, 0 }
	local made = scene("ForbiddenCloak", {
		hot = { 255, 238, 255 },
		warm = { 255, 190, 90 },
		core = { 122, 40, 220 },
		cyan = { 50, 220, 255 },
		magenta = { 255, 46, 220 },
		land = { 70, 200, 120 },
		sea = { 46, 110, 230 },
		snow = { 232, 226, 244 },
	}, function(_, now)
		return 0, 0, 0, 0, 0.28 * wave(now, 3), 0
	end, function(now)
		return 0.92 + 0.08 * wave(now, 15) + 0.05 * wave(now, 47)
	end)
	made.bones = { HaloA = { at = middle } }
	made.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
	-- A spot `far` from the middle of the world toward where it is taken, and then moved by `x`, `y` and `z`.
	local function off(far: number, x: number, y: number, z: number): { number }
		return {
			middle[1] + TAKEN[1] * far + x,
			middle[2] + TAKEN[2] * far + y,
			middle[3] + TAKEN[3] * far + z,
		}
	end
	made.air = {
		halo(middle, "core", 10, 0.86),
		motes(off(3.4, 0, 0, 0), "cyan", 2.5, { 0.5, 1.2 }, 75, "Top", { 0.25, 0.3, 0 }),
		motes(off(3.4, 0, -1.5, 0), "magenta", 2.5, { 0.5, 1.2 }, 75, "Top", { 0.25, 0.3, 0 }),
		motes({ -1, 0.69, 0 }, "hot", 1, { 1.2, 2 }, 180, "Top"),
	}
	-- Glints where the cut burns, which sway with the world. `over` and `down` are the two ways across the cut.
	local over, down = { 0.215, 0, 0.945 }, { 0.397, -0.891, -0.091 }
	for i, a in { 3.6, 4.2, 4.75, 5.4, 0.3 } do
		local c, s = math.cos(a) * 3.8, math.sin(a) * 3.8
		local glint = halo(
			off(0.45, over[1] * c + down[1] * s, over[2] * c + down[2] * s, over[3] * c + down[3] * s),
			"hot",
			0.9,
			0.15,
			"HaloA"
		)
		glint.isOut = function(now: number)
			return (now * 0.45 + i * 0.41) % 1 < 0.55
		end
		table.insert(made.air, glint)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- A cube is a band as long as it is wide. Each one steps up from the cut in four places, smaller in each, and is gone.
	local paths = {
		{ 0, 2.6, -1.6 },
		{ 0.4, 1, 2.6 },
		{ 0.6, -0.6, -2.9 },
		{ 0.2, 3.2, 0.9 },
		{ 0.5, -2.2, 1.6 },
		{ 0.9, 0.4, -0.6 },
		{ 0.3, 2.1, 2.2 },
		{ 0.7, -1.3, -1.2 },
		{ 0.2, 1.6, -3.1 },
		{ 0.8, -2.6, -0.4 },
	}
	for i, path in paths do
		for step = 0, 3 do
			local size = 0.55 - 0.11 * step
			local at = off(
				2.3 + path[1] * 0.8 + 0.5 * step,
				0.12 * step * step,
				path[2] * 0.7 + 1 + 0.4 * step + 0.1 * step * step,
				path[3] * 0.85 + 0.1 * step * path[3]
			)
			table.insert(bands, {
				name = "Cube",
				-- Some are still pieces of land, sea and snow when they leave.
				color = if step == 0 and i % 3 == 0
					then ({ "land", "sea", "snow" })[i / 3]
					else if (i + step) % 2 == 0 then "cyan" else "magenta",
				from = { at[1] - size / 2, at[2], at[3] },
				to = { at[1] + size / 2, at[2], at[3] },
				out = { 0, 0, 0 },
				into = { 0, 0, 0 },
				wide = { size, size },
				clear = { 0.1 + 0.18 * step, 0.1 + 0.18 * step },
				dots = 1,
				runs = 0,
				solid = true,
				bright = 1.6,
				shines = 0.35,
				isOut = function(now: number)
					return math.floor(now * 1.5 + i * 2.7) % 6 == step
				end,
				light = true,
			})
		end
	end
	-- What is taken rises in thin veils.
	for i, color in { "cyan", "magenta" } do
		local from = off(2.4, i - 1.5, -1.6, (i - 1.5) * 2.6)
		table.insert(bands, {
			name = "Veil",
			color = color,
			from = from,
			to = { from[1] + 1.6, from[2] + 6, from[3] + (i - 1.5) },
			out = { -0.6, 2, (i - 1.5) * 2 },
			into = { 1.2, 1.8, (1.5 - i) * 2 },
			wide = { 1.3, 0.2 },
			clear = { 0.75, 1 },
			dots = 1,
			runs = 0,
			bright = 1.3,
			shines = 0.8,
		})
	end
	-- One thread of light around the world.
	made.rings = {
		{
			at = middle,
			lean = { 0.42, 0.25 },
			color = "cyan",
			radius = 4.75,
			wide = 0.16,
			streaks = 2,
			turns = 0.08,
			bright = 1.8,
			clear = 0.25,
			light = true,
		},
	}
	made.lamps = {
		-- The daylight of the little world, from up and ahead of the side that is left.
		{ at = { -2.2, 4.1, 5.6 }, color = "warm", reach = 9, bright = 1.6 },
		{ at = { -3.5, 3.2, -4.6 }, color = "hot", reach = 9, bright = 1.4 },
		{ at = { 6.5, -1.3, 3 }, color = "magenta", reach = 12, bright = 1.9, beats = true },
	}
	return made
end

return SceneTools.clean({ neverWas() })
