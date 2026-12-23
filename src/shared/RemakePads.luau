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
		dust = { 196, 174, 146 },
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
	table.insert(
		riot.air,
		puffs("Wash", { x, -15, 0 }, "dust", 1.2, { 4.5, 12 }, 0.2, { 2, 3.5 }, 80, "Bottom", { x * 0.3, 0.6, 0 })
	)
	table.insert(
		riot.air,
		puffs("Wash", { 0, -15, x }, "dust", 1.2, { 4.5, 12 }, 0.2, { 2, 3.5 }, 80, "Bottom", { 0, 0.6, x * 0.3 })
	)
end
local downwash: { ShowpieceKit.Line } = { jet(LAMP, { 0, -20, -9 }, "core", 0.9, 2.6, 0.45, 1.5) }
riot.lines = downwash
for i = 0, 9 do
	local a = 2 * math.pi * (i + 0.5) / 10
	local x, z = math.cos(a), math.sin(a)
	table.insert(downwash, jet({ x * 8, -3.6, z * 8 }, { x * 13, -20, z * 13 }, "air", 3.5, 8, 0.8, 1))
end
-- Where the four beacons stand, and which color each one has.
for i, beacon in { { 0, -8.9 }, { -8.9, 0 }, { 0, 8.9 }, { 8.9, 0 } } do
	local x, z = beacon[1], beacon[2]
	local color, on = if i % 2 == 1 then "red" else "blue", if i % 2 == 1 then reds else blues
	local light = halo({ x, 1.35, z }, color, 4.6, 0.3)
	light.isOut = on
	table.insert(riot.air, light)
	-- A beam of soft puffs that leaves the beacon and fades to nothing while it is lit.
	local way = if x > 0 then "Right" elseif x < 0 then "Left" elseif z > 0 then "Back" else "Front"
	table.insert(riot.air, {
		name = "Blade",
		picture = "Puff",
		color = color,
		clear = 0.45,
		at = { x * 1.08, 1.35, z * 1.08 },
		rate = 4,
		lasts = { 0.45, 0.55 },
		size = { 2, 4 },
		speed = { 9, 11 },
		spread = 2,
		to = way,
		shines = true,
		covers = true,
		isOut = on,
		light = true,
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
	puffs("Mist", { 0, -5, 0 }, "warm", 2, { 9, 15 }, 0.6, { 3.5, 5.5 }, 20, "Bottom"),
	motes(CORE, "hot", 2, { 3.5, 5.5 }, 32, "Bottom"),
}
-- The column: cloud from all around under the ring, as wide as the ring.
for i = 0, 3 do
	local a = math.pi / 2 * i
	local at = { math.cos(a) * 6, -6, math.sin(a) * 6 }
	table.insert(siege.air, puffs("Cloud", at, "warm", 1.8, { 9, 13 }, 0.35, { 3.5, 5 }, 8, "Bottom"))
end
local arcs: { ShowpieceKit.Band } = {}
siege.bands = arcs
for i = 1, 5 do
	local a = 2 * math.pi * (i * 2 / 5 + 0.04)
	local function on(now: number): boolean
		return math.floor(now * 2.5 + i * 2) % 5 < 2
	end
	-- Three short straight strokes from the coil to the lip, each one bent against the last.
	local points = { CORE }
	for step, bend in { 1.7, -1.5, 0 } do
		local r, turn = 2.7 * step, a + bend / (2.7 * step)
		table.insert(
			points,
			{ math.cos(turn) * r, if step == 3 then -4.2 else -5.2 - 1.2 * (step % 2), math.sin(turn) * r }
		)
	end
	for stroke = 1, 3 do
		local from, to = points[stroke], points[stroke + 1]
		local along = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
		table.insert(arcs, {
			name = "Arc",
			color = "hot",
			from = from,
			to = to,
			out = along,
			into = along,
			wide = { 0.45, 0.45 },
			clear = { 0, 0.05 },
			dots = 1,
			runs = 0,
			bright = 3,
			shines = 0.8,
			isOut = on,
			light = true,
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
hurricane.bones = { HaloA = { at = { 0, 1.75, 0 } } }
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
	for _, ring in { { 5.4, 0.35 } } do
		local r, wide = ring[1], ring[2]
		local function along(turn: number): { number }
			return { -math.sin(turn) * r * 0.45, 0, math.cos(turn) * r * 0.45 }
		end
		table.insert(swirls, {
			name = "Swirl",
			color = "core",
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
			light = true,
		})
	end
	local x, z = math.cos(a) * 7.8, math.sin(a) * 7.8
	table.insert(
		hurricane.air,
		puffs("Cloud", { x, -2.8, z }, "cloud", 1, { 2, 4.5 }, 0.62, { 0.8, 1.8 }, 40, "Bottom")
	)
	table.insert(hurricane.air, motes({ x, -3.4, z }, "core", 1.2, { 3, 5 }, 14, "Bottom"))
end
hurricane.lamps = { { at = { 0, -5, 0 }, color = "core", reach = 16, bright = 3, beats = true, to = "Bottom" } }

-- Ascension: blue flame pours from the eight burner cups around the rim and leaves the turbine and the rose window in the middle
-- open to see. Faint gold rays stand out between the arches, gold sparks fall, and the gold halo (HaloA) turns slowly and bobs.
local god = scene("GodHoverPad", {
	hot = { 208, 238, 255 },
	-- Deep, because Roblox shows sparks much paler by day.
	warm = { 255, 140, 20 },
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

-- Leaf Blower: the nozzle blows down, dead leaves circle under the rim (HaloA), the engine puffs blue smoke and the intake
-- shines amber from under the fan.
local junk = scene("JunkHoverPad", {
	hot = { 255, 214, 150 },
	core = { 255, 150, 40 },
	air = { 226, 228, 232 },
	dust = { 164, 132, 94 },
	smoke = { 128, 146, 180 },
	leaf = { 196, 112, 36 },
}, function(_, now)
	return 0, 0.25 * wave(now, 25), 0, 0, turns(now, 4), 0
end, function(now)
	return 0.92 + 0.08 * wave(now, 151)
end)
junk.bones = { HaloA = { at = { 0, 0, 0 } } }
junk.meshes = { ["Body_Copper.HaloA"] = "HaloA" }
junk.air = {
	halo({ 1, -3.5, -2 }, "core", 4.5, 0.6),
	puffs("Blast", { 7.3, -4.4, 8.1 }, "air", 2.7, { 2.4, 6 }, 0.5, { 4, 6 }, 8, "Bottom"),
	puffs("Dust", { 0, -13, 0 }, "dust", 2, { 4, 9 }, 0.45, { 1.5, 3 }, 80, "Bottom"),
	puffs("Smoke", { -5, -0.9, 10 }, "smoke", 1.4, { 1, 3 }, 0.6, { 1.5, 2.5 }, 20, "Back"),
	motes({ 1, -4.4, -2 }, "leaf", 1.6, { 3, 6 }, 65, "Bottom"),
}
junk.lines = { jet({ 7.3, -3.9, 8.1 }, { 7.3, -18, 8.1 }, "air", 2.6, 5.5, 0.6, 0.9) }
junk.lamps = { { at = { 1, -5, -2 }, color = "core", reach = 13, bright = 2, beats = true, to = "Bottom" } }

-- Lift Fan: the upper fan (LawA) turns against the spinning lower one, spray boils out from under the skirt on all four sides and
-- the green deck lights shine.
local military = scene("MilitaryHoverPad", {
	hot = { 214, 255, 232 },
	core = { 40, 230, 130 },
	spray = { 206, 232, 244 },
}, function(_, now)
	return 0, 0, 0, 0, -turns(now, 4), 0
end, function(now)
	return 0.9 + 0.08 * wave(now, 46)
end)
military.bones = { LawA = { at = { 0, 0, 0 } } }
military.meshes = { ["Body_Accent.LawA"] = "LawA" }
military.air = { halo({ 0, -2, 0 }, "core", 6, 0.7) }
for _, side in { { 1, 0, "Right" }, { -1, 0, "Left" }, { 0, 1, "Back" }, { 0, -1, "Front" } } do
	local x, z, way = side[1] :: number, side[2] :: number, side[3] :: string
	table.insert(
		military.air,
		puffs("Spray", { x * 9, -4, z * 9 }, "spray", 1.2, { 4, 9 }, 0.44, { 2.5, 4 }, 55, way, { 0, -1, 0 })
	)
	table.insert(military.air, halo({ (x + z) * 6.9, -0.2, (z - x) * 6.9 }, "core", 2.4, 0.45))
end
military.lines = { jet({ 0, -3, 0 }, { 0, -15, 0 }, "spray", 9, 14, 0.86, 0.8) }
military.lamps = { { at = { 0, -5, 0 }, color = "core", reach = 14, bright = 2, beats = true, to = "Bottom" } }

-- Banner Wind: the four hanging banners (HaloA, their burning hems HaloB) sway a little around the turning lance rotor (Fan), fire
-- creeps down from every hem, and a rose draft with a few embers is pushed out underneath.
local function sway(_: string, now: number): (number, number, number, number, number, number)
	return 0, 0, 0, 0, 0.05 * wave(now, 18), 0
end
local banner = scene(
	"WarlordHoverPad",
	{
		hot = { 255, 170, 205 },
		core = { 255, 58, 140 },
		deep = { 190, 6, 62 },
		air = { 236, 128, 164 },
	},
	sway,
	function(now)
		return 0.95 + 0.1 * wave(now, 97) + 0.05 * wave(now, 211, 1)
	end
)
banner.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
banner.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }
banner.air = {
	halo({ 0, -2.7, 0 }, "core", 4.6, 0.5),
	puffs("Draft", { 0, -3.6, 0 }, "air", 2.2, { 4.5, 10 }, 0.6, { 3, 4.5 }, 30, "Bottom"),
	motes({ 0, -3.2, 0 }, "hot", 1.8, { 3, 6 }, 75, "Bottom"),
}
for _, corner in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
	table.insert(banner.air, {
		name = "Hem",
		picture = "Puff",
		color = "core",
		clear = 0.45,
		at = { corner[1] * 7.4, -3.1, corner[2] * 7.4 },
		rate = 2.5,
		lasts = { 0.9, 1.2 },
		size = { 2.8, 0.8 },
		speed = { 1.5, 2.5 },
		spread = 25,
		to = "Bottom",
		shines = true,
		covers = true,
		light = true,
	})
end
banner.lines = { jet({ 0, -3, 0 }, { 0, -15, 0 }, "deep", 8, 13, 0.82, 1) }
banner.lamps = { { at = { 0, -5.8, 0 }, color = "core", reach = 15, bright = 2.5, beats = true, to = "Bottom" } }

-- Cyclone Pad: the thundercloud (HaloA) turns over the spinning turbine (Fan), short lightning jumps from its lit heart down to the
-- copper ring, and rain and a grey-blue draft fall out underneath.
local cyclone = scene("ColossusHoverPad", {
	hot = { 228, 242, 255 },
	core = { 74, 141, 255 },
	cloud = { 82, 100, 150 },
	air = { 150, 176, 224 },
}, function(_, now)
	return 0, 0, 0, 0, turns(now, 4), 0
end, function(now)
	return 0.95 + 0.15 * wave(now, 173) * wave(now, 67, 1) + 0.08 * wave(now, 331)
end)
cyclone.bones = { HaloA = { at = { 0, 0, 0 } } }
cyclone.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }
cyclone.air = {
	halo({ 0, 0.8, 0 }, "core", 7, 0.7),
	halo({ 0, -3.7, 0 }, "core", 2.8, 0.45),
	puffs("Draft", { 0, -4, 0 }, "air", 2, { 4, 9 }, 0.62, { 3.5, 5 }, 28, "Bottom"),
	{
		name = "Rain",
		picture = "Dot",
		color = "hot",
		clear = 0.3,
		at = { 0, -3.6, 0 },
		rate = 8,
		lasts = { 0.7, 0.9 },
		size = { 0.45, 0.2 },
		speed = { 9, 13 },
		spread = 40,
		to = "Bottom",
		shines = true,
	},
}
for _, side in { { 1, 0 }, { 0, 1 }, { -1, 0 }, { 0, -1 } } do
	local at = { side[1] * 7, 0.4, side[2] * 7 }
	table.insert(cyclone.air, puffs("Cloud", at, "cloud", 0.55, { 3, 4.6 }, 0.6, { 0.2, 0.6 }, 180, "Top"))
end
local strikes: { ShowpieceKit.Band } = {}
cyclone.bands = strikes
for i = 1, 4 do
	local a = 2 * math.pi * (i - 0.5) / 4 + 0.4
	local function on(now: number): boolean
		return math.floor(now * 4 + i * 3) % 7 < 3
	end
	-- Three straight strokes from the heart down to the ring, each one bent against the last.
	local points = { { math.cos(a) * 3.2, 0.6, math.sin(a) * 3.2 } }
	for step, bend in { 0.9, -0.9, 0 } do
		local r, turn = 3.2 + 1.55 * step, a + bend / (3.2 + 1.55 * step)
		local y = ({ -0.9, -0.3, -2 })[step]
		table.insert(points, { math.cos(turn) * r, y, math.sin(turn) * r })
	end
	for stroke = 1, 3 do
		local from, to = points[stroke], points[stroke + 1]
		local along = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
		table.insert(strikes, {
			name = "Arc",
			color = "hot",
			from = from,
			to = to,
			out = along,
			into = along,
			wide = { 0.75, 0.75 },
			clear = { 0, 0.05 },
			dots = 1,
			runs = 0,
			bright = 3,
			shines = 0.8,
			isOut = on,
			light = true,
		})
	end
end
cyclone.lamps = { { at = { 0, -5.8, 0 }, color = "core", reach = 15, bright = 2.5, beats = true, to = "Bottom" } }

return { riot, siege, god, salvage, hurricane, junk, military, banner, cyclone }
