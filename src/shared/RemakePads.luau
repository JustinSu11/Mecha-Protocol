--!strict
-- The effects of the hover pads that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's
-- choices, taken from the approved previews. Every fan is a mesh marked Fan, which `src/client/Walk.luau` spins.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- A soft jet or cone of light from a mouth to where it ends. The picture of the puff is thickest in its middle, and only the first
-- half of it is on the line, so it fades out toward the far end.
local function jet(
	mouth: { number },
	finish: { number },
	color: string,
	near: number,
	far: number,
	clear: number,
	bright: number
): ShowpieceKit.Line
	return {
		from = finish,
		to = mouth,
		color = color,
		wide = far,
		spreads = near,
		bright = bright,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
	}
end

-- Downwash: the rotor throws a wide curtain of air that flares to the ground, a thin searchlight looks down beside it, the red
-- and the blue beacons take turns, and the two exhaust pipes glow.
local LAMP = { 0, -4, -9 }
local function reds(now: number): boolean
	return math.sin(turns(now, 72)) > 0
end
local function blues(now: number): boolean
	return not reds(now)
end
local riot = scene(
	"RiotHoverPad",
	{
		hot = { 220, 236, 255 },
		warm = { 255, 150, 70 },
		core = { 127, 196, 255 },
		air = { 150, 166, 186 },
		red = { 255, 40, 30 },
		blue = { 40, 110, 255 },
		dust = { 130, 112, 92 },
	},
	still,
	function(now)
		return 0.94 + 0.06 * wave(now, 38)
	end
)
riot.air = {
	halo(LAMP, "core", 2.2, 0.35),
	halo({ 6, 1.6, 6.9 }, "warm", 3.4, 0.45),
	halo({ -6, 1.6, 6.9 }, "warm", 3.4, 0.45),
}
for _, x in { -10, 10 } do
	table.insert(riot.air, puffs("Wash", { x, -13, 0 }, "dust", 1.6, { 2.4, 6 }, 0.6, { 3.5, 5.5 }, 40, "Bottom"))
	table.insert(riot.air, puffs("Wash", { 0, -13, x }, "dust", 1.6, { 2.4, 6 }, 0.6, { 3.5, 5.5 }, 40, "Bottom"))
end
local downwash: { ShowpieceKit.Line } = { jet(LAMP, { 0, -20, -9 }, "core", 0.9, 2.6, 0.45, 1.5) }
riot.lines = downwash
for i = 0, 9 do
	local a = 2 * math.pi * (i + 0.5) / 10
	local x, z = math.cos(a), math.sin(a)
	table.insert(downwash, jet({ x * 8.8, -3.6, z * 8.8 }, { x * 14, -20, z * 14 }, "air", 2.4, 5.5, 0.72, 1))
end
local blades: { ShowpieceKit.Band } = {}
riot.bands = blades
-- Where the four beacons stand, and which color each one has.
for i, beacon in { { 0, -8.9 }, { -8.9, 0 }, { 0, 8.9 }, { 8.9, 0 } } do
	local x, z = beacon[1], beacon[2]
	local color, on = if i % 2 == 1 then "red" else "blue", if i % 2 == 1 then reds else blues
	local light = halo({ x, 1.35, z }, color, 4.6, 0.3)
	light.isOut = on
	table.insert(riot.air, light)
	-- A short blade of light that points outward while its beacon is lit.
	table.insert(blades, {
		name = "Blade",
		color = color,
		from = { x, 1.3, z },
		to = { x * 1.55, 1.3, z * 1.55 },
		out = { x * 0.18, 0, z * 0.18 },
		into = { x * 0.18, 0, z * 0.18 },
		wide = { 0.6, 2.4 },
		clear = { 0.25, 1 },
		dots = 1,
		runs = 0,
		bright = 2,
		shines = 1,
		isOut = on,
		light = true,
	})
end
-- Streaks of air that run down the curtain.
for i = 0, 11 do
	local a = 2 * math.pi * i / 12
	local x, z = math.cos(a), math.sin(a)
	table.insert(blades, {
		name = "Gust",
		color = "hot",
		from = { x * 9, -3.6, z * 9 },
		to = { x * 13.5, -17, z * 13.5 },
		out = { 0, -5, 0 },
		into = { x * 2.5, -3, z * 2.5 },
		wide = { 0.25, 0.9 },
		clear = { 0.62, 1 },
		dots = 2,
		runs = 1.4,
		bright = 1,
		shines = 0.5,
	})
end
riot.lamps = { { at = { 0, -5.8, 0 }, color = "hot", reach = 14, bright = 2.5, beats = true, to = "Bottom" } }

-- Storm Fan: thin arcs jump from the coil in the mouth to the brass lip, one after another, and a soft storm cloud with a little
-- rain sinks out of it.
local CORE = { 0, -3.5, 0 }
local siege = scene(
	"SiegeHoverPad",
	{
		hot = { 210, 255, 244 },
		warm = { 70, 190, 165 },
		core = { 70, 245, 196 },
		cloud = { 34, 84, 90 },
	},
	still,
	function(now)
		return 0.9 + 0.08 * wave(now, 97) + 0.05 * wave(now, 211, 1)
	end
)
siege.air = {
	halo(CORE, "core", 6, 0.45),
	halo({ 0, -5, 0 }, "warm", 11, 0.66),
	puffs("Cloud", { 0, -5, 0 }, "cloud", 4.6, { 8, 13 }, 0.25, { 3, 4.6 }, 24, "Bottom"),
	puffs("Mist", { 0, -5, 0 }, "warm", 2.6, { 4, 8 }, 0.5, { 3.5, 5.5 }, 28, "Bottom"),
	motes(CORE, "hot", 3.4, { 3.5, 5.5 }, 32, "Bottom"),
}
local arcs: { ShowpieceKit.Band } = {}
siege.bands = arcs
for i = 1, 6 do
	local a = 2 * math.pi * (i * 2.4 / 6 + 0.04)
	local x, z = math.cos(a) * 7, math.sin(a) * 7
	-- Two bends against each other make it jagged.
	local side = if i % 2 == 0 then 4.2 else -4.2
	local function on(now: number): boolean
		return math.floor(now * 2.5 + i) % 6 < 3
	end
	for layer, wide in { 0.16, 0.6 } do
		table.insert(arcs, {
			name = "Arc",
			color = if layer == 1 then "hot" else "core",
			from = CORE,
			to = { x, -3.4, z },
			out = { -math.sin(a) * side, -2.4, math.cos(a) * side },
			into = { -math.sin(a) * side, 2.4, math.cos(a) * side },
			wide = { wide, wide },
			clear = { if layer == 1 then 0 else 0.4, if layer == 1 then 0.1 else 0.5 },
			dots = 3,
			runs = 0.6,
			bright = if layer == 1 then 2 else 1.2,
			shines = 0.6,
			isOut = on,
			light = layer == 1,
		})
	end
end
siege.lamps = { { at = { 0, -5.8, 0 }, color = "core", reach = 14, bright = 3, beats = true } }

-- Hurricane Pad: the storm spins (Fan), the torn deck plates circle it on their tipped ring (HaloA), water drips off the arms,
-- cloud rolls out under them and the still eye shines.
local hurricane = scene("CataclysmHoverPad", {
	hot = { 205, 240, 255 },
	core = { 95, 200, 255 },
	deep = { 30, 120, 210 },
	cloud = { 190, 214, 232 },
}, function(_, now)
	return 0, 0.2 * wave(now, 29), 0, 0, turns(now, 4), 0
end, function(now)
	return 0.94 + 0.06 * wave(now, 25)
end)
hurricane.bones = { HaloA = { at = { 0, 1.2, 0 } } }
hurricane.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
hurricane.air = {
	halo({ 0, -1.2, 0 }, "core", 6, 0.45),
	halo({ 0, -2.4, 0 }, "deep", 10, 0.72),
}
local swirls: { ShowpieceKit.Band } = {}
hurricane.bands = swirls
for i = 0, 4 do
	local a = 2 * math.pi * i / 5
	-- A point of the circle of spray under the arms, and the way along it.
	local function at(turn: number, r: number): { number }
		return { math.cos(turn) * r, -2.6, math.sin(turn) * r }
	end
	for _, ring in { { 8.4, 0.55 }, { 6, 0.4 } } do
		local r, wide = ring[1], ring[2]
		local function along(turn: number): { number }
			return { -math.sin(turn) * r * 0.45, 0, math.cos(turn) * r * 0.45 }
		end
		table.insert(swirls, {
			name = "Swirl",
			color = if r > 7 then "core" else "hot",
			from = at(a, r),
			to = at(a + 1.25, r),
			out = along(a),
			into = along(a + 1.25),
			wide = { wide, 0.1 },
			clear = { 0.2, 1 },
			dots = 2,
			runs = 0.9,
			bright = 1.8,
			shines = 0.8,
			light = r > 7,
		})
	end
	local x, z = math.cos(a) * 7.4, math.sin(a) * 7.4
	table.insert(
		hurricane.air,
		puffs("Cloud", { x, -2.6, z }, "cloud", 1, { 1.6, 4 }, 0.62, { 0.8, 1.8 }, 40, "Bottom")
	)
	table.insert(hurricane.air, motes({ x, -2.4, z }, "core", 1.2, { 3, 5 }, 14, "Bottom"))
end
hurricane.lamps = { { at = { 0, -5, 0 }, color = "core", reach = 16, bright = 3, beats = true, to = "Bottom" } }

-- Ascension: blue flame pours from the eight burner cups around the rim and leaves the turbine and the rose window in the middle
-- open to see. Faint gold rays stand out between the arches, gold sparks fall, and the gold halo (HaloA) turns slowly and bobs.
local god = scene("GodHoverPad", {
	hot = { 208, 238, 255 },
	warm = { 255, 196, 70 },
	core = { 56, 150, 255 },
	deep = { 30, 84, 255 },
}, function(_, now)
	return 0, 0.12 * wave(now, 27), 0, 0, -turns(now, 4), 0
end, function(now)
	return 0.92 + 0.08 * wave(now, 42)
end)
god.bones = { HaloA = { at = { 0, 0, 0 } } }
god.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
god.air = {
	halo({ 0, -3.6, 0 }, "core", 8, 0.6),
	puffs("Veil", { 0, -5, 0 }, "deep", 3, { 11, 17 }, 0.8, { 3.5, 5 }, 8, "Bottom"),
	motes({ 0, -4, 0 }, "warm", 6, { 3, 6 }, 70, "Bottom"),
}
local beams: { ShowpieceKit.Line } = {}
god.lines = beams
for i = 0, 7 do
	local a = 2 * math.pi * i / 8
	local x, z = math.cos(a) * 6.25, math.sin(a) * 6.25
	-- Each jet leans a little outward.
	table.insert(beams, jet({ x, -2.9, z }, { x * 1.22, -17, z * 1.22 }, "deep", 3.2, 2.2, 0.2, 1.8))
	table.insert(beams, jet({ x, -2.9, z }, { x * 1.08, -10.5, z * 1.08 }, "hot", 1.3, 0.5, 0.05, 2.2))
	-- The bright mouth of the cup.
	table.insert(beams, jet({ x, -2.4, z }, { x, -5.6, z }, "hot", 2.2, 2.2, 0.2, 2))
end
for i = 1, 16 do
	local a = 2 * math.pi * i / 16
	local x, z = math.cos(a), math.sin(a)
	local long = i % 2 == 1
	local near, far = if long then 9.4 else 8.4, if long then 15.5 else 11.8
	local height, rise = if long then 0.9 else -0.7, if long then 1.2 else 0.1
	table.insert(
		beams,
		jet(
			{ x * near, height, z * near },
			{ x * far, height + rise, z * far },
			"warm",
			if long then 1.8 else 1.2,
			0.1,
			if long then 0.7 else 0.82,
			1.2
		)
	)
end
god.lamps = {
	{ at = { 0, -5.8, 0 }, color = "core", reach = 18, bright = 4, beats = true, to = "Bottom" },
}

-- Shop Fan: the work lamp throws a warm cone down, and the fan's draft blows dust and chaff off in slow spirals.
local WORK_LAMP = { 7.3, -1.3, 7 }
local salvage = scene(
	"SalvageHoverPad",
	{
		hot = { 255, 236, 200 },
		warm = { 255, 168, 74 },
		air = { 214, 224, 232 },
		dust = { 140, 118, 90 },
		chaff = { 222, 182, 80 },
	},
	still,
	function(now)
		return 0.94 + 0.06 * wave(now, 143)
	end
)
salvage.air = {
	halo(WORK_LAMP, "warm", 4.6, 0.3),
	halo(WORK_LAMP, "hot", 1.8, 0.1),
	puffs("Dust", { 0, -10, 0 }, "dust", 5, { 2.4, 6 }, 0.62, { 2.5, 4.5 }, 75, "Bottom"),
	motes({ 0, -4.4, 0 }, "chaff", 6, { 4, 8 }, 55, "Bottom"),
}
salvage.lines = {
	jet(WORK_LAMP, { 9.6, -10, 9.3 }, "warm", 1.6, 5.2, 0.6, 1.5),
	jet({ 0, -3, 0 }, { 0, -15, 0 }, "air", 11, 14, 0.86, 0.8),
}
local draft: { ShowpieceKit.Band } = {}
salvage.bands = draft
for i = 0, 3 do
	local a = math.pi / 2 * i + 0.5
	local x, z = math.cos(a), math.sin(a)
	table.insert(draft, {
		name = "Draft",
		color = "air",
		from = { x * 4.6, -4.4, z * 4.6 },
		to = { -z * 7.4, -13, x * 7.4 },
		out = { -z * 5, -2, x * 5 },
		into = { -x * 5, -2.5, -z * 5 },
		wide = { 0.15, 0.6 },
		clear = { 0.45, 0.85 },
		dots = 1,
		runs = 0.8,
		bright = 1,
		shines = 0.5,
	})
end
salvage.lamps = { { at = { 8, -3, 7.6 }, color = "warm", reach = 14, bright = 3, beats = true } }

return { riot, siege, god, salvage, hurricane }
