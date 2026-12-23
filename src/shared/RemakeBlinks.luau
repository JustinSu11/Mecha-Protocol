--!strict
-- The effects of the remade blink parts (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Ambush: something breathes in the pit under the pan. Its indigo smoke lies in the jaws and creeps round, violet current licks over
-- the pit and the teeth catch amber light one after the other.
local function ambush(): ShowpieceKit.Scene
	local made = scene(
		"WarlordBlink",
		{ hot = { 255, 205, 110 }, warm = { 150, 100, 255 }, core = { 90, 50, 235 }, smoke = { 104, 66, 235 } },
		function(_, now)
			return 0, 0, 0, 0, turns(now, 2), 0
		end,
		function(now)
			return 0.88 + 0.26 * wave(now, 24)
		end
	)
	made.bones = { LampA = { at = { 0, -1.5, 0 } } }
	made.air = {
		halo({ 0, -0.8, 0 }, "core", 11, 0.6),
		halo({ 0, 0.1, 0 }, "hot", 2.4, 0.55),
		motes({ 0, -1.4, 0 }, "warm", 2, { 0.8, 1.6 }, 50, "Top"),
	}
	for i = 0, 3 do
		local a = math.pi / 2 * i
		local coil = puffs(
			"Coil",
			{ math.cos(a) * 3.2, -1.5, math.sin(a) * 3 },
			"smoke",
			1.7,
			{ 1.6, 3.6 },
			0.35,
			{ 0.2, 0.7 },
			70,
			"Top"
		)
		coil.on = "LampA"
		coil.covers = true
		coil.shines = true
		table.insert(made.air, coil)
	end
	local tips = { { 4.9, 3, -2.9 }, { -0.5, 6.3, -4.5 }, { -4.3, 4.6, -3.4 }, { 0.5, 6.3, 4.5 } }
	for i, tip in tips do
		local glint = halo(tip, "hot", 1.1, 0.3)
		glint.isOut = function(now: number)
			return math.floor(now * 2.5) % 6 == i
		end
		table.insert(made.air, glint)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	for i = 0, 3 do
		local a = math.pi / 2 * i + 0.5
		table.insert(bands, {
			name = "Arc",
			color = "warm",
			from = { math.cos(a) * 1.8, -0.4, math.sin(a) * 1.8 },
			to = { math.cos(a + 0.7) * 3.3, -1.8, math.sin(a + 0.7) * 3.1 },
			out = { 0, 1.4, 0 },
			into = { 0, -1, 0 },
			wide = { 0.28, 0.14 },
			clear = { 0.05, 0.3 },
			dots = 7,
			runs = 1.5,
			bright = 2,
			shines = 0.7,
			isOut = function(now: number)
				return math.floor(now * 2.5) % 4 == i
			end,
			light = i == 0,
		})
	end
	-- The coil of smoke around the pan: four soft bows that creep round, lower and higher in turn.
	for i = 0, 3 do
		local a = math.pi / 2 * i
		local b = a + math.pi / 2
		local y, z = if i % 2 == 0 then -1.3 else -0.6, if i % 2 == 0 then -0.6 else -1.3
		table.insert(bands, {
			name = "Coil",
			color = "core",
			from = { math.cos(a) * 3.3, y, math.sin(a) * 3.1 },
			to = { math.cos(b) * 3.3, z, math.sin(b) * 3.1 },
			out = { -math.sin(a) * 1.8, 0.3, math.cos(a) * 1.7 },
			into = { -math.sin(b) * 1.8, -0.3, math.cos(b) * 1.7 },
			wide = { 2.2, 2.2 },
			clear = { 0.45, 0.45 },
			dots = 9,
			runs = 0.15,
			bright = 1.4,
			shines = 0.35,
			on = "LampA",
			light = i % 2 == 0,
		})
	end
	made.lamps = { { at = { 0, 0.6, 0 }, color = "core", reach = 13, bright = 2, beats = true } }
	return made
end

-- Seven-League Boot: the spur and the stones of the buckles glow warm and the spur throws embers, chips of ice circle the foot,
-- cold mist sinks off the thin shell of ice and spills over the foot plate.
local function boot(): ShowpieceKit.Scene
	local made = scene(
		"ColossusBlink",
		{ hot = { 255, 236, 200 }, warm = { 255, 150, 40 }, core = { 36, 130, 255 }, air = { 168, 204, 244 } },
		function(_, now)
			return 0, 0.3 * wave(now, 13), 0, 0, turns(now, 2), 0
		end,
		function(now)
			return 0.9 + 0.15 * wave(now, 22)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	local spur = { -5.4, -2.55, 2.5 }
	made.air = {
		halo(spur, "warm", 3.6, 0.45),
		halo({ 0.8, -1.9, 3 }, "warm", 1.8, 0.55),
		halo({ -1.8, -1.9, -2.5 }, "warm", 1.8, 0.55),
		motes(spur, "warm", 3, { 0.8, 1.5 }, 60, "Top", { 0, -2, 0 }),
		motes({ 0, -3, 0 }, "hot", 3, { 2.6, 4.4 }, 180, "Top", { 0, -0.5, 0 }),
	}
	for i, at in { { 4.4, -4.8, 2 }, { -4.4, -4.8, -1.5 }, { 2, -5, -4 }, { -2.5, -4.8, 4 } } do
		table.insert(
			made.air,
			puffs("Frost" .. i, at, "air", 1.2, { 1.4, 3.4 }, 0.72, { 0.5, 1 }, 50, "Bottom", { 0, -0.4, 0 })
		)
	end
	-- Cold light that creeps around the foot of the ice.
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	for i = 0, 3 do
		local a, b = i * math.pi / 2 + 0.2, i * math.pi / 2 + 1.5
		local pull = 5.8 * 4 / 3 * math.tan((b - a) / 4)
		table.insert(bands, {
			name = "Rime",
			color = "core",
			from = { math.cos(a) * 5.8, -5.4, math.sin(a) * 5.8 },
			to = { math.cos(b) * 5.8, -5.4, math.sin(b) * 5.8 },
			out = { -math.sin(a) * pull, 0.6, math.cos(a) * pull },
			into = { -math.sin(b) * pull, -0.6, math.cos(b) * pull },
			wide = { 1.2, 1.2 },
			clear = { 0.85, 0.85 },
			dots = 6,
			runs = 0.15,
			bright = 1.3,
			shines = 0.6,
		})
	end
	made.lamps = {
		{ at = { 0, 2, -8 }, color = "hot", reach = 14, bright = 2.5 },
		{ at = { -6.5, -2.5, 3 }, color = "warm", reach = 8, bright = 3, beats = true },
	}
	return made
end

-- Rift Jumper: scraps circle the torn slit and the broken ends of the ring bob above it. Wind curls into it from behind and leaves
-- at the front, its edges flicker with tears of light, and sparks come out of it.
local function riftJumper(): ShowpieceKit.Scene
	local made = scene(
		"CataclysmBlink",
		{ hot = { 220, 255, 246 }, warm = { 90, 244, 214 }, core = { 0, 200, 176 }, lamp = { 255, 160, 60 } },
		function(name, now)
			if name == "HaloB" then
				return 0, 0.3 + 0.25 * wave(now, 17), 0, 0, 0, 0.04 * wave(now, 11)
			end
			return 0, 0.25 * wave(now, 13), 0, 0, turns(now, 2), 0
		end,
		function(now)
			return 0.92 + 0.1 * wave(now, 25) + 0.04 * wave(now, 83)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }
	made.air = {
		halo({ 0, 0.35, -1 }, "core", 8, 0.65),
		halo({ 0, 0.35, 1 }, "core", 8, 0.65),
		motes({ 0, 0.35, -0.8 }, "hot", 3.5, { 2.5, 4.5 }, 35, "Front"),
		motes({ 0, 0.35, 0.8 }, "warm", 2, { 1.5, 3 }, 35, "Back"),
		puffs("Gust", { 0, 0.35, -2 }, "warm", 4.5, { 1.2, 4.2 }, 0.82, { 3, 4.5 }, 18, "Front"),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- Wind: a few wide, faint crescents that wrap close round the ring, from its back to its front.
	for i = 0, 3 do
		local a = i * math.pi / 2 + 0.6
		local sweep = 1.1 -- each half of a streak
		local r = 6.9 + 0.3 * (i % 2)
		local pull = 4 / 3 * math.tan(sweep / 4) * r
		local deep = if i % 2 == 0 then 2.4 else 1.5
		for half = 0, 1 do
			local from, to = a + half * sweep, a + (half + 1) * sweep
			local z0, z1 = deep * (1 - half), -deep * half
			table.insert(bands, {
				name = "Wind",
				color = if i % 2 == 0 then "hot" else "warm",
				from = { math.cos(from) * r, 0.35 + math.sin(from) * r, z0 },
				to = { math.cos(to) * r, 0.35 + math.sin(to) * r, z1 },
				out = { -math.sin(from) * pull, math.cos(from) * pull, -deep / 3 },
				into = { math.sin(to) * pull, -math.cos(to) * pull, -deep / 3 },
				wide = if half == 0 then { 0.08, 0.75 } else { 0.75, 0.08 },
				clear = if half == 0 then { 0.86, 0.72 } else { 0.72, 0.9 },
				dots = 7,
				runs = 0.45,
				bright = 1.2,
				shines = 0.7,
				light = i % 2 == 0,
			})
		end
	end
	-- Tears of light that jump off the edges of the slit.
	for k = 0, 5 do
		local s = if k < 3 then 1 else -1
		local v = if k < 3 then 0.7 - 0.65 * k else 0.55 - 0.6 * (k - 3)
		local x = s * 2.3 * (1 - v * v) ^ 0.8
		local y = 0.35 + v * 5
		table.insert(bands, {
			name = "Tear",
			color = "hot",
			from = { x, y, -0.3 },
			to = { x + s * 1.9, y + 0.7 - (k % 2) * 1.4, -0.9 },
			out = { s * 0.3, 1, -0.4 },
			into = { s * 1, -0.8, 0 },
			wide = { 0.18, 0.05 },
			clear = { 0.1, 0.5 },
			dots = 5,
			runs = 0,
			bright = 2,
			shines = 0.6,
			isOut = function(now: number)
				return (now * 0.9 + k * 0.37) % 1 < 0.3
			end,
		})
	end
	made.lamps = {
		{ at = { 0, 0.4, -7 }, color = "core", reach = 14, bright = 3.5, beats = true },
		{ at = { 0, 0.4, 7 }, color = "core", reach = 8, bright = 2, beats = true },
	}
	return made
end

-- Vanishing Point: the outer frames of both mouths turn around the endless corridor, a light walks out of its white point through
-- rings of cold light, and mist sinks from its foot.
local function vanishingPoint(): ShowpieceKit.Scene
	local made = scene(
		"ExtinctionBlink",
		{ hot = { 232, 248, 255 }, warm = { 134, 206, 255 }, core = { 40, 140, 255 }, air = { 180, 206, 236 } },
		function(_, now)
			return 0, 0, 0, 0, 0, turns(now, 2)
		end,
		function(now)
			return 0.9 + 0.12 * wave(now, 32)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Accent.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
	made.air = {
		halo({ 0, 0, -0.8 }, "hot", 2.2, 0.15),
		halo({ 0, 0, -1 }, "warm", 4, 0.72),
		halo({ 0, 0, 0.8 }, "hot", 2.2, 0.15),
		motes({ 0, 0, -1 }, "hot", 3, { 3, 5 }, 25, "Front"),
		motes({ 0, 0, 0 }, "warm", 4, { 2.6, 4 }, 180, "Top"),
	}
	for i, at in { { 4, -5.6, 2.5 }, { -4, -5.6, -2.5 } } do
		table.insert(
			made.air,
			puffs("Mist" .. i, at, "air", 1.6, { 1.2, 3.8 }, 0.7, { 0.6, 1.1 }, 40, "Bottom", { 0, -0.5, 0 })
		)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- Octagons of light, one behind the other, that light up from the inside out.
	for ring, stand in { { 3.1, 1.9 }, { 4.9, 6.2 } } do
		local r, z = stand[1], stand[2]
		for _, side in { -1, 1 } do
			for i = 0, 7 do
				local a, b = (i + 0.5) * math.pi / 4, (i + 1.5) * math.pi / 4
				local from = { math.cos(a) * r, math.sin(a) * r, side * z }
				local to = { math.cos(b) * r, math.sin(b) * r, side * z }
				local way = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, 0 }
				table.insert(bands, {
					name = "Walk",
					color = "warm",
					from = from,
					to = to,
					out = way,
					into = way,
					wide = { 0.3, 0.3 },
					clear = { 0.35, 0.35 },
					dots = 5,
					runs = 0,
					bright = 1.6,
					shines = 0.7,
					isOut = function(now: number)
						return (now * 0.55 - ring / 3) % 1 < 0.3
					end,
					light = i % 2 == 0,
				})
			end
		end
	end
	made.lamps = {
		{ at = { 0, 0, -7.5 }, color = "warm", reach = 15, bright = 3, beats = true },
		{ at = { 0, 0, 7.5 }, color = "core", reach = 10, bright = 2.5, beats = true },
	}
	return made
end

-- Pillar of Light: the split column stands open as a door of light, one soft tall glow. Motes drift out of it to the front and
-- the back, the gold rings circle it and the keystone floats over it.
local function pillarOfLight(): ShowpieceKit.Scene
	local made = scene(
		"GodBlink",
		{ hot = { 255, 232, 200 }, warm = { 255, 156, 70 }, core = { 255, 122, 38 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0.18 * wave(now, 17), 0, 0, turns(now, 1), 0
			end
			return 0, 0.3 * wave(now, 18), 0, 0, turns(now, 4), 0
		end,
		function(now)
			return 0.92 + 0.08 * wave(now, 31) + 0.03 * wave(now, 97)
		end
	)
	made.bones = { HaloA = { at = { 0, 0, 0 } }, LampA = { at = { 0, 6.35, 0 } } }
	made.meshes = { ["Body_Accent.HaloA"] = "HaloA", ["Body_Accent.LampA"] = "LampA" }
	made.air = {
		halo({ 0, -0.4, 1 }, "warm", 5, 0.84),
		halo({ 0, -0.4, -1 }, "warm", 5, 0.84),
		halo({ 0, 6.35, 0 }, "warm", 2.4, 0.5),
		motes({ 0, -1, 1.5 }, "hot", 2.5, { 1.2, 2.4 }, 40, "Front"),
		motes({ 0, -1, -1.5 }, "warm", 2.5, { 1.2, 2.4 }, 40, "Back"),
		motes({ 0, 5.5, 0 }, "warm", 3, { 1, 2 }, 30, "Top"),
	}
	made.lamps = {
		{ at = { 0, 0, 5 }, color = "hot", reach = 14, bright = 2.5, beats = true },
		{ at = { 0, 0, -5 }, color = "warm", reach = 14, bright = 2.5, beats = true },
	}
	return made
end

-- Elsewhere: the shell hangs in pieces around a small night sea with its lighthouse and sways, the broken ring and the splinters circle it, thin orbits
-- of cyan, magenta and gold go around, and the beam of the lighthouse sweeps out of the shell.
local function elsewhere(): ShowpieceKit.Scene
	local made = scene(
		"ForbiddenBlink",
		{ hot = { 230, 246, 255 }, warm = { 255, 56, 200 }, core = { 24, 200, 255 }, lamp = { 255, 176, 70 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0.2 * wave(now, 16), 0, 0, 0.085 * wave(now, 17), 0
			elseif name == "HaloB" then
				return 0, 0, 0, 0.04 * wave(now, 3), turns(now, 1), 0
			elseif name == "Beam" then
				return 0, 0, 0, 0, turns(now, 4), 0
			elseif name == "OrbitC" then
				return 0, 0, 0, 0, turns(now, 3), 0
			end
			return 0, 0, 0, 0, if name == "OrbitA" then turns(now, 4) else -turns(now, 4), 0
		end,
		function(now)
			return 0.95 + 0.06 * wave(now, 26)
		end
	)
	made.bones = {
		HaloA = { at = { 0, 0, 0 } },
		HaloB = { at = { 0, -3.25, 0 } },
		Beam = { at = { 0, 2, 0 } },
		OrbitA = { at = { 0, 0, 0 } },
		OrbitB = { at = { 0, 0, 0 } },
		OrbitC = { at = { 0, 0, 0 } },
	}
	made.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }
	made.air = {
		halo({ 0, 4, 0 }, "warm", 13, 0.86),
		halo({ 0, 2, 0 }, "lamp", 2.4, 0.5),
		motes({ 0, -1.7, 0 }, "hot", 3, { 0.6, 1.6 }, 180, "Top"),
		motes({ 0, 0, 0 }, "warm", 3, { 3, 4.5 }, 180, "Bottom"),
		motes({ 0, -3, 0 }, "core", 3, { 2, 3.5 }, 90, "Bottom", { 0, -3, 0 }),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- Three thin orbits, each two arcs with a gap.
	for k, orbit in
		{ { 8.1, 0.45, "core", "OrbitA" }, { 8.6, -0.4, "warm", "OrbitB" }, { 7.7, 0.95, "lamp", "OrbitC" } }
	do
		local r, lean = orbit[1] :: number, orbit[2] :: number
		local function point(a: number): ({ number }, { number })
			local x, z = math.cos(a), math.sin(a)
			local pull = r * 4 / 3 * math.tan(2.3 / 4)
			return { x * r, x * r * math.sin(lean), z * r }, { -z * pull, -z * pull * math.sin(lean), x * pull }
		end
		for half = 0, 1 do
			local a = half * math.pi + k
			local from, out = point(a)
			local to, into = point(a + 2.3)
			table.insert(bands, {
				name = "Orbit",
				color = orbit[3] :: string,
				from = from,
				to = to,
				out = out,
				into = into,
				wide = { 0.05, 0.28 },
				clear = { 0.8, 0.05 },
				dots = 7,
				runs = 0,
				bright = 1.8,
				shines = 0.6,
				on = orbit[4] :: string,
				light = half == 0,
			})
		end
	end
	for _, side in { -1, 1 } do
		table.insert(bands, {
			name = "Lighthouse",
			color = "lamp",
			from = { side * 0.6, 2, 0 },
			to = { side * 10, 2.2, 0 },
			out = { side * 3, 0, 0 },
			into = { side * 3, 0, 0 },
			wide = { 0.3, 1.3 },
			clear = { 0.68, 0.98 },
			dots = 14,
			runs = 0,
			bright = 1.6,
			shines = 0.7,
			on = "Beam",
			light = true,
		})
	end
	made.lamps = {
		{ at = { 0, 0, -8 }, color = "core", reach = 12, bright = 2.5, beats = true },
		{ at = { 0, 3, 8 }, color = "warm", reach = 12, bright = 2.5, beats = true },
	}
	return made
end

return SceneTools.clean({
	ambush(),
	boot(),
	riftJumper(),
	vanishingPoint(),
	pillarOfLight(),
	elsewhere(),
})
