--!strict
-- The effects of the remade blink parts (docs/models/remakes.md), played by `src/client/ShowpiecePlayer.luau`. The numbers are Claude's
-- choices, taken from the previews that passed the review. Everything is in studs from the middle of the part, in seconds and in
-- radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Fuse Box: the last good fuse glows and flickers, the half open switch spits sparks and arcs, the meter disk creeps round and a
-- faint second box, drawn in light, stands beside the first and can't hold still.
local function fuseBox(): ShowpieceKit.Scene
	local core = { -0.7, -0.05, -0.8 }
	local made = scene(
		"JunkBlink",
		{ hot = { 255, 232, 180 }, warm = { 255, 196, 80 }, core = { 255, 150, 30 } },
		function(name, now)
			if name == "HaloA" then
				return 0, 0, 0, 0, 0, turns(now, 4)
			end
			local x = 0.12 * wave(now, 40) + 0.06 * wave(now, 113)
			return x, 0.1 * wave(now, 29, 1), 0, 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.14 * wave(now, 67) * wave(now, 191, 1) + 0.08 * wave(now, 25)
		end
	)
	made.bones = { HaloA = { at = { -0.7, 0.75, 4.2 } }, LampA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
	made.air = {
		halo(core, "core", 6.5, 0.7),
		halo(core, "hot", 2.2, 0.55),
		motes(core, "warm", 2.5, { 0.6, 1.4 }, 60, "Front", { 0, 0.5, 0 }),
	}
	for k, jaw in { { -2.25, 4.2, -0.6 }, { 0.85, 4.2, -0.6 } } do
		table.insert(
			made.air,
			{
				name = "Sparks",
				picture = "Dot",
				color = if k == 1 then "hot" else "warm",
				clear = 0,
				at = jaw,
				rate = 9,
				lasts = { 0.4, 0.8 },
				size = { 0.6, 0.15 },
				speed = { 3, 7 },
				spread = 55,
				pull = { 0, -18, 0 },
				to = "Front",
				shines = true,
			} :: ShowpieceKit.Air
		)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	local function arc(from: { number }, to: { number }, bend: { number }, turn: number)
		for layer, wide in { 0.18, 0.7 } do
			table.insert(bands, {
				name = "Arc",
				color = if layer == 1 then "hot" else "core",
				from = from,
				to = to,
				out = bend,
				into = { -bend[1], bend[2] * 0.4, bend[3] },
				wide = { wide, wide },
				clear = if layer == 1 then { 0, 0 } else { 0.55, 0.55 },
				dots = 6,
				runs = 1.5,
				bright = 2,
				shines = 0.8,
				isOut = function(now: number)
					local step = math.floor(now * 8) % 960
					return (step * step + step * turn) % 8 < 3
				end,
				light = layer == 1,
			})
		end
	end
	arc({ -2.25, 4, -1.6 }, { -2.25, 4.3, -0.6 }, { 0.9, 0.7, -0.6 }, 3)
	arc({ 0.85, 4, -1.6 }, { 0.85, 4.3, -0.6 }, { -0.9, 0.6, -0.5 }, 5)
	arc({ -2.25, 4.1, -1.2 }, { 0.85, 4.1, -1.2 }, { 0.8, 1.2, -1 }, 6)
	-- The second box: the edges of the cabinet once more, a hand's width beside it.
	local function edge(from: { number }, to: { number })
		local along = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
		table.insert(bands, {
			name = "Beside",
			color = "warm",
			from = from,
			to = to,
			out = along,
			into = along,
			wide = { 0.3, 0.3 },
			clear = { 0.55, 0.55 },
			dots = 14,
			runs = 0.1,
			bright = 1.2,
			shines = 0.7,
			on = "LampA",
		})
	end
	local left, right, low, high = -3.3, 6.2, -5.4, 5.6
	for _, z in { -0.4, 3.4 } do
		edge({ left, low, z }, { right, low, z })
		edge({ left, high, z }, { right, high, z })
		edge({ left, low, z }, { left, high, z })
		edge({ right, low, z }, { right, high, z })
	end
	for _, x in { left, right } do
		edge({ x, low, -0.4 }, { x, low, 3.4 })
		edge({ x, high, -0.4 }, { x, high, 3.4 })
	end
	-- Its knife switch and the big fuse, so that it reads as a second box.
	edge({ 4.2, -0.6, -0.4 }, { 6.8, 3.9, -0.4 })
	edge({ -1.4, -0.1, -0.4 }, { 4.3, -0.1, -0.4 })
	edge({ -1.4, 1.5, -0.4 }, { 4.3, 1.5, -0.4 })
	made.lamps = { { at = { -0.7, 0, -4 }, color = "warm", reach = 14, bright = 3, beats = true, to = "Front" } }
	return made
end

-- Slingshot: the hub in the cradle churns green, the winch draws it down a little and lets it back up, current jumps to the straps
-- and streaks show the way it will go.
local function slingshot(): ShowpieceKit.Scene
	local heart = { 0, 0.1, 0 }
	local function drawn(now: number): number
		local b = 0.5 - 0.5 * math.cos(turns(now, 17))
		return b * b * (3 - 2 * b)
	end
	local made = scene(
		"SalvageBlink",
		{ hot = { 235, 255, 190 }, warm = { 170, 255, 70 }, core = { 90, 230, 30 } },
		function(_, now)
			return 0.02 * wave(now, 130), -(0.1 + 0.4 * drawn(now)) - 0.02 * wave(now, 157), 0, 0, 0, 0
		end,
		function(now)
			return 0.85 + 0.25 * drawn(now) + 0.05 * wave(now, 151)
		end
	)
	made.bones = { Slide = { at = { 0, -0.55, 0 } } }
	made.meshes = { ["Body_Accent.Slide"] = "Slide", ["Body_Glow.Slide"] = "Slide" }
	made.air = {
		halo(heart, "core", 8, 0.7, "Slide"),
		halo(heart, "warm", 4, 0.7, "Slide"),
		motes({ 0, 2.5, 0 }, "warm", 4, { 1.5, 3 }, 14, "Top", { 0, 1.6, 0 }),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- What will be shot: streaks that run up out of the ring.
	for i, spot in { { 1.6, 0.4 }, { -1.4, 1.1 }, { 0.3, -2.3 }, { -2.6, -1.2 } } do
		local tall = if i % 2 == 0 then 11 else 14
		table.insert(bands, {
			name = "Streak",
			color = if i % 2 == 0 then "warm" else "core",
			from = { spot[1], 3, spot[2] },
			to = { spot[1], tall, spot[2] },
			out = { 0, 3, 0 },
			into = { 0, 3, 0 },
			wide = { 0.55, 0.15 },
			clear = { 0.55, 0.95 },
			dots = 3,
			runs = 0.9 + 0.15 * i,
			bright = 1.8,
			shines = 0.6,
			light = i == 1,
		})
	end
	for i, hook in { { 2.04, 0.35, -1.17 }, { -2.04, 0.35, -1.17 }, { 0, 0.35, 2.35 } } do
		table.insert(bands, {
			name = "Zap",
			color = "hot",
			from = { hook[1] * 0.4, 1.8, hook[3] * 0.4 },
			to = hook,
			out = { hook[1] * 0.4, 1.4, hook[3] * 0.4 },
			into = { -hook[1] * 0.3, -0.4, hook[3] * 0.5 },
			wide = { 0.22, 0.14 },
			clear = { 0.05, 0.2 },
			dots = 7,
			runs = 2,
			bright = 2,
			shines = 0.7,
			isOut = function(now: number)
				local step = math.floor(now * 8) % 960
				return (step * step + step * (i + 2) + i) % 8 < 3
			end,
		})
	end
	made.lamps = { { at = { 0, 1, 0 }, color = "core", reach = 16, bright = 4, beats = true } }
	return made
end

-- Shortcut: the open manhole goes down far deeper than the part. Warm light and steam climb out of it, the arrow lamps light up one
-- after the other around the rim and the beacon turns over it.
local function shortcut(): ShowpieceKit.Scene
	local made = scene(
		"StreetBlink",
		{ hot = { 190, 255, 225 }, warm = { 255, 190, 80 }, core = { 255, 140, 30 }, steam = { 222, 214, 200 } },
		still,
		function(now)
			return 0.93 + 0.08 * wave(now, 33) + 0.04 * wave(now, 101)
		end
	)
	local mouth = { 0, 1.3, -1.5 }
	made.air = {
		halo(mouth, "core", 9, 0.7),
		halo({ 0, 0.4, -0.5 }, "hot", 2.6, 0.55),
		puffs("Steam", { 0, 1.6, -1.6 }, "steam", 2.6, { 1.4, 4.4 }, 0.5, { 1, 1.8 }, 22, "Top", { 0, 0.3, -0.3 }),
		motes(mouth, "warm", 3.5, { 1.2, 2.4 }, 24, "Top", { 0, 0.4, -0.6 }),
		halo({ 4.7, 5.2, 0.55 }, "core", 3.4, 0.35),
		halo({ 4.7, 5.2, 0.55 }, "warm", 1.6, 0.3),
	}
	-- A light runs around the rim from arrow to arrow.
	for i = 0, 4 do
		local a = 2 * math.pi * i * 2 / 10 + 0.31
		local x, down, out = math.cos(a) * 5.95, math.sin(a) * 5.95, 0.9
		local at = {
			x,
			0.9 - down * 0.766 + out * 0.643,
			-(1 + down * 0.643 + out * 0.766),
		}
		local lit = halo(at, "warm", 2.8, 0.3)
		lit.isOut = function(now: number)
			return math.floor(now * 3) % 5 == i
		end
		table.insert(made.air, lit)
	end
	made.lamps = { { at = { 0, 3, -4.5 }, color = "core", reach = 14, bright = 3, beats = true, to = "Front" } }
	return made
end

-- Breach Step: the crack between the jaws is a window into a blue elsewhere. Its torn edge burns, current jumps from it to the
-- teeth, specks are drawn in and pieces of broken wall hang around it.
local function breachStep(): ShowpieceKit.Scene
	local made = scene(
		"RiotBlink",
		{ hot = { 225, 242, 255 }, warm = { 90, 170, 255 }, core = { 30, 100, 255 } },
		function(_, now)
			return 0.1 * wave(now, 11, 1), 0.25 * wave(now, 17), 0, 0, 0, 0
		end,
		function(now)
			return 0.93 + 0.1 * wave(now, 25) + 0.05 * wave(now, 149)
		end
	)
	made.bones = { LampA = { at = { 0, 4, 0 } } }
	made.meshes = { ["Body_Detail.LampA"] = "LampA" }
	made.air = {
		halo({ 0, 3.3, -0.8 }, "core", 9, 0.7),
		halo({ 0, 3.3, 0.8 }, "core", 9, 0.7),
		halo({ 0, 3.3, 0 }, "hot", 2.6, 0.65),
	}
	for _, side in { -1, 1 } do
		local specks = motes({ 0, 3.2, side * 0.6 }, "hot", 3.5, { 0, 0.2 }, 180, "Top")
		specks.falls = 5
		specks.lasts = { 0.9, 1.3 }
		specks.size = { 0.2, 0.55 }
		table.insert(made.air, specks)
	end
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	local edge = { { -0.6, 0.6 }, { 0.8, 2.6 }, { 2.6, 3.6 }, { 4.4, 3.3 }, { 6, 2.5 }, { 7.7, 0.2 } }
	for _, side in { -1, 1 } do
		for i = 1, #edge - 1 do
			local low, high = edge[i], edge[i + 1]
			local from, to = { side * low[2], low[1], 0 }, { side * high[2], high[1], 0 }
			local jag = if i % 2 == 0 then 0.5 else -0.5
			local out = { side * ((high[2] - low[2]) / 3 + jag), (high[1] - low[1]) / 3, 0 }
			local into = { side * ((high[2] - low[2]) / 3 - jag), (high[1] - low[1]) / 3, 0 }
			for layer, wide in { 0.22, 1.1 } do
				table.insert(bands, {
					name = "Edge",
					color = if layer == 1 then "hot" else "core",
					from = from,
					to = to,
					out = out,
					into = into,
					wide = { wide, wide },
					clear = if layer == 1 then { 0.1, 0.1 } else { 0.65, 0.65 },
					dots = 8,
					runs = 0.5 * side,
					bright = 2,
					shines = 0.6,
					light = layer == 1,
				})
			end
		end
	end
	local jumps = {
		{ -3.4, 4.6, -4.8, 5.6 },
		{ 3.5, 3.4, 5, 2.6 },
		{ -2.6, 1, -4.4, 1.4 },
		{ 2.7, 5.8, 4.2, 7 },
		{ -1.6, 6.6, -3, 7.6 },
	}
	for i, jump in jumps do
		table.insert(bands, {
			name = "Arc",
			color = "hot",
			from = { jump[1], jump[2], 0 },
			to = { jump[3], jump[4], if i % 2 == 0 then 0.8 else -0.8 },
			out = { 0, 1.2, -0.5 },
			into = { 0, -1.2, 0.5 },
			wide = { 0.25, 0.12 },
			clear = { 0, 0.2 },
			dots = 7,
			runs = 2,
			bright = 2,
			shines = 0.7,
			isOut = function(now: number)
				local step = math.floor(now * 8) % 960
				return (step * step + step * (i + 2) + i * 3) % 8 < 3
			end,
		})
	end
	made.lamps = {
		{ at = { 0, 3.2, -3.5 }, color = "core", reach = 16, bright = 4, beats = true, to = "Front" },
		{ at = { 0, 3.2, 3.5 }, color = "core", reach = 12, bright = 2, beats = true, to = "Back" },
	}
	return made
end

-- Quickstep: the two tubes slide out and back in two stages, the motor is lit and held back, and a hot gas jet with shock
-- diamonds stands out of the big nozzle in front and behind, with smoke rolling off and sparks.
local function quickstep(): ShowpieceKit.Scene
	-- How far out the tubes are, from -1 to 1. Slow enough that the fastest stage stays under 0.7 studs a second.
	local function out(now: number): number
		return wave(now, 14)
	end
	local made = scene(
		"MilitaryBlink",
		{ hot = { 255, 228, 170 }, warm = { 255, 154, 46 }, core = { 255, 100, 16 }, gas = { 214, 208, 206 } },
		function(name, now)
			return 0, (if name == "Slide" then 0.9 else 0.45) * out(now), 0, 0, 0, 0
		end,
		function(now)
			return 0.9 + 0.1 * wave(now, 27) + 0.07 * wave(now, 119) * wave(now, 43, 1)
		end
	)
	made.bones = { Slide = { at = { 0, 4, 0 } }, LampA = { at = { 0, 0, 0 } } }
	made.meshes = { ["Body_Accent.Slide"] = "Slide", ["Body_Detail.LampA"] = "LampA" }
	made.air = {
		halo({ 0, -3, 0 }, "core", 4.5, 0.7),
		motes({ 0, -3.5, 0 }, "warm", 3, { 1, 2 }, 70, "Top", { 0, 0.6, 0 }),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	for _, front in { -1, 1 } do
		-- The nozzle leaves the motor at this spot and points out and down.
		local function at(far: number): { number }
			return { 0, -3.1 - 0.6 * far, front * (0.7 + 0.8 * far) }
		end
		for layer, wide in { { 2.7, 1.2 }, { 1.3, 0.6 } } do
			table.insert(bands, {
				name = "Flame",
				color = if layer == 1 then "core" else "hot",
				from = at(3.6),
				to = at(if layer == 1 then 8.6 else 7),
				out = { 0, -0.8, front * 1.1 },
				into = { 0, -0.8, front * 1.1 },
				wide = wide,
				clear = if layer == 1 then { 0.2, 0.9 } else { 0.05, 0.6 },
				dots = 6,
				runs = 3,
				bright = 2.5,
				shines = 0.8,
				light = layer == 1,
			})
		end
		for k = 0, 2 do
			table.insert(made.air, halo(at(4.3 + k * 1.1), "hot", 1.3 - 0.3 * k, 0.35 + 0.1 * k))
		end
		table.insert(made.air, puffs("Gas", at(6.8), "gas", 1.6, { 0.8, 3 }, 0.66, { 0.8, 1.6 }, 25, "Top"))
	end
	made.lamps = {
		{ at = { 0, -3.5, -7 }, color = "core", reach = 14, bright = 3, beats = true },
		{ at = { 0, -3.5, 7 }, color = "warm", reach = 9, bright = 3, beats = true },
	}
	return made
end

-- Sally Port: behind each mouth a vaulted passage runs down in torchlight. The braziers burn and smoke, dust is drawn into the
-- gate and the half raised portcullis hangs and creeps on its chains.
local function sallyPort(): ShowpieceKit.Scene
	local made = scene(
		"SiegeBlink",
		{ hot = { 255, 220, 140 }, warm = { 255, 146, 36 }, core = { 255, 92, 14 }, smoke = { 46, 40, 40 } },
		function(_, now)
			return 0, 0.1 + 0.1 * wave(now, 17), 0, 0, 0, 0
		end,
		function(now)
			return 0.92 + 0.09 * wave(now, 31) * wave(now, 7, 1) + 0.06 * wave(now, 127)
		end
	)
	made.bones = { Slide = { at = { 0, 0, -4.2 } } }
	made.meshes = { ["Body_Hardware.Slide"] = "Slide" }
	made.air = {
		halo({ 0, -0.6, -3 }, "core", 7, 0.7),
		halo({ 0, -0.6, 3 }, "core", 7, 0.7),
	}
	for _, side in { -1, 1 } do
		local torch = { side * 5.45, 1.5, -4.55 }
		local flame: ShowpieceKit.Air = {
			name = "Flame",
			picture = "Puff",
			color = "warm",
			clear = 0,
			at = torch,
			rate = 10,
			lasts = { 0.4, 0.65 },
			size = { 2.5, 0.6 },
			speed = { 2.6, 3.8 },
			spread = 8,
			to = "Top",
			shines = true,
			covers = true,
			light = true,
		}
		table.insert(made.air, flame)
		table.insert(made.air, halo({ side * 5.45, 1.8, -4.55 }, "core", 5, 0.45))
		local embers = motes({ side * 5.45, 2.2, -4.55 }, "hot", 1.5, { 1.4, 2.6 }, 22, "Top")
		embers.size = { 0.35, 0.1 }
		table.insert(made.air, embers)
		table.insert(
			made.air,
			puffs("Smoke", { side * 5.45, 3.2, -4.55 }, "smoke", 0.8, { 0.8, 2.6 }, 0.6, { 0.8, 1.4 }, 12, "Top")
		)
	end
	-- Dust is drawn into the front mouth.
	local dust = motes({ 0, -0.6, -4.4 }, "warm", 2, { 0, 0.2 }, 180, "Top")
	dust.falls = 3.2
	dust.lasts = { 1.4, 2 }
	dust.size = { 0.15, 0.35 }
	table.insert(made.air, dust)
	made.lamps = {
		{ at = { 0, -0.6, -6 }, color = "core", reach = 14, bright = 3, beats = true, to = "Front" },
		{ at = { 0, -0.6, 5 }, color = "core", reach = 10, bright = 2, beats = true, to = "Back" },
	}
	return made
end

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
	made.lamps = { { at = { 0, 0.6, 0 }, color = "core", reach = 16, bright = 4, beats = true } }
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
	-- Streaks of wind: five curl in from behind, five leave in front.
	for i = 0, 9 do
		local front = i >= 5
		local side = if front then -1 else 1
		local a = (i % 5) / 5 * 2 * math.pi + 0.5
		local b = a + 1.5 * side
		local far = { math.cos(a) * 6.8, 0.35 + math.sin(a) * 6.8, side * 8.5 }
		local near = { math.cos(b) * 0.8, 0.35 + math.sin(b) * 1.6, side * 0.6 }
		local swirl = { -math.sin(a) * 5 * side, math.cos(a) * 5 * side, -side * 3 }
		table.insert(bands, {
			name = "Wind",
			color = if i % 2 == 0 then "hot" else "warm",
			from = if front then near else far,
			to = if front then far else near,
			out = if front then { 0, 0, -5 } else swirl,
			into = if front then { -swirl[1], -swirl[2], -5 } else { 0, 0, -5 },
			wide = if front then { 0.08, 0.6 } else { 0.6, 0.08 },
			clear = { 0.72, 0.8 },
			dots = 4,
			runs = 0.7,
			bright = 1.4,
			shines = 0.7,
			light = i % 2 == 0,
		})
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
-- rings of cold light, ice needles hang still around it and glint, and mist sinks from its foot.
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
	-- Needles of ice that hang still around it, pointing inward.
	for i = 0, 11 do
		local a = i * 2.4
		local r, z = 7.6 + (i * 7 % 5) * 0.4, (i * 5 % 11 - 5) * 1.5
		local x, y = math.cos(a) * r, math.max(-5, math.sin(a) * r * 0.85)
		local much = 0.9 - 0.05 * (i % 6)
		table.insert(bands, {
			name = "Needle",
			color = "hot",
			from = { x, y, z },
			to = { x * much, y * much, z * much },
			out = { -x * 0.03, -y * 0.03, -z * 0.03 },
			into = { -x * 0.03, -y * 0.03, -z * 0.03 },
			wide = { 0.22, 0.03 },
			clear = { 0.1, 0.45 },
			dots = 4,
			runs = 0,
			bright = 1.6,
			shines = 0.5,
		})
	end
	made.lamps = {
		{ at = { 0, 0, -7.5 }, color = "warm", reach = 15, bright = 3, beats = true },
		{ at = { 0, 0, 7.5 }, color = "core", reach = 10, bright = 2.5, beats = true },
	}
	return made
end

-- Pillar of Light: the split column stands open as a door of light. Frames of light leave the doorway to the front and the back,
-- motes drift out of it, the gold rings circle it and the keystone floats over it.
local function pillarOfLight(): ShowpieceKit.Scene
	local made = scene(
		"GodBlink",
		{ hot = { 255, 238, 196 }, warm = { 255, 184, 70 }, core = { 255, 150, 30 }, sky = { 70, 170, 255 } },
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
		halo({ 0, -0.4, 1 }, "sky", 4, 0.82),
		halo({ 0, -0.4, -1 }, "sky", 4, 0.82),
		halo({ 0, 6.35, 0 }, "warm", 2.4, 0.5),
		motes({ 0, -1, 1.5 }, "hot", 2.5, { 1.2, 2.4 }, 40, "Front"),
		motes({ 0, -1, -1.5 }, "sky", 2.5, { 1.2, 2.4 }, 40, "Back"),
		motes({ 0, 5.5, 0 }, "warm", 3, { 1, 2 }, 30, "Top"),
	}
	local bands: { ShowpieceKit.Band } = {}
	made.bands = bands
	-- A frame in the shape of the doorway steps out of it, to the front and to the back by turns.
	local step = 0
	for _, side in { 1, -1 } do
		for _, far in { { 0.7, 1.02, 0.25 }, { 1.7, 1.1, 0.55 }, { 2.7, 1.18, 0.75 } } do
			local out, k, see = far[1] * side, far[2], far[3]
			local turn = step % 3
			local function spot(x: number, h: number): { number }
				return { x * k, -6.2 + (h + 6.2) * k, out }
			end
			local pieces = {
				{ spot(-3, -6), spot(-3, 2.4), { 0, 2.8, 0 }, { 0, 2.8, 0 } },
				{ spot(-3, 2.4), spot(0, 5.9), { 0, 2.2 * k, 0 }, { 1.6 * k, -0.6 * k, 0 } },
				{ spot(0, 5.9), spot(3, 2.4), { 1.6 * k, -0.6 * k, 0 }, { 0, -2.2 * k, 0 } },
				{ spot(3, 2.4), spot(3, -6), { 0, -2.8, 0 }, { 0, -2.8, 0 } },
			}
			for _, piece in pieces do
				table.insert(bands, {
					name = "Frame",
					color = "hot",
					from = piece[1],
					to = piece[2],
					out = piece[3],
					into = piece[4],
					wide = { 0.22, 0.22 },
					clear = { see, see },
					dots = 5,
					runs = 0,
					bright = 1.8,
					shines = 0.6,
					isOut = function(now: number): boolean
						return math.floor(now / 0.6) % 3 == turn
					end,
					light = side == 1,
				})
			end
			step += 1
		end
	end
	made.lamps = {
		{ at = { 0, 0, 5 }, color = "sky", reach = 14, bright = 2.5, beats = true },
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

return {
	fuseBox(),
	slingshot(),
	shortcut(),
	breachStep(),
	quickstep(),
	sallyPort(),
	ambush(),
	boot(),
	riftJumper(),
	vanishingPoint(),
	pillarOfLight(),
	elsewhere(),
}
