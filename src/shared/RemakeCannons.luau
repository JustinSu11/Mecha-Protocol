-- The effects of the cannons that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave = SceneTools.scene, SceneTools.still, SceneTools.wave
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- A tongue of flame that shrinks while it flies.
local function flame(
	at: { number },
	color: string,
	rate: number,
	lasts: number,
	size: { number },
	clear: number,
	speed: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	return {
		name = "Flame",
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = { lasts * 0.8, lasts * 1.2 },
		size = size,
		speed = { speed * 0.8, speed },
		spread = 8,
		pull = pull,
		to = to,
		shines = true,
		covers = true,
		light = true,
	}
end

-- Warcry: the throat of the beast is full of red light, it breathes out red, and red drips from its jaws.
local beast = scene("WarlordCannon", {
	hot = { 255, 150, 110 },
	warm = { 255, 66, 36 },
	core = { 255, 20, 22 },
	blood = { 185, 0, 10 },
	smoke = { 46, 26, 30 },
}, function(_, now)
	return -0.012 - 0.018 * wave(now, 22), 0, 0, 0, 0, 0
end, function(now)
	return 0.95 + 0.25 * wave(now, 22)
end)
beast.bones = { HaloA = { at = { 0, 0, -8.4 } } }
beast.meshes = { ["Body_Primary.HaloA"] = "HaloA" }
beast.air = {
	puffs("Breath", { 0, -0.2, -13 }, "core", 2.2, { 1.2, 3.6 }, 0.6, { 1.6, 2.6 }, 18, "Front", { 0, 0.3, 0 }),
	motes({ 0, -0.4, -13 }, "warm", 2, { 2, 3.4 }, 16, "Front", { 0, 0.5, 0 }),
}
-- Both flanks of the mouth are open between the teeth, so light stands on both.
for _, side in { -1, 1 } do
	table.insert(beast.air, halo({ side * 2.5, -0.1, -9.6 }, "core", 4.6, 0.42))
	table.insert(beast.air, halo({ side * 2.4, 0, -12 }, "core", 4, 0.45))
	table.insert(beast.air, halo({ side * 2.2, 0, -14.2 }, "warm", 2.8, 0.45))
	table.insert(beast.air, halo({ side * 4.3, 3.8, -9.8 }, "warm", 1.5, 0.2))
	table.insert(
		beast.air,
		puffs("Smoke", { side * 1.6, 4.3, -16.7 }, "smoke", 0.8, { 0.5, 2 }, 0.55, { 0.7, 1.1 }, 20, "Top")
	)
	-- A drop swells under a fang and falls.
	table.insert(beast.air, {
		name = "Drip",
		picture = "Dot",
		color = "blood",
		clear = 0,
		at = { side * 1.7, -4.3, -15 },
		rate = 1.4,
		lasts = { 1, 1.2 },
		size = { 0.9, 0.65 },
		speed = { 0.1, 0.3 },
		spread = 0,
		pull = { 0, -7, 0 },
		to = "Bottom",
		covers = true,
	})
end
table.insert(beast.air, halo({ 5.9, 0, 12.4 }, "core", 3.8, 0.45))
local throat: { ShowpieceKit.Line } = {}
beast.lines = throat
for _, side in { -1, 1 } do
	-- A broad red glow along the whole gullet, and shafts of it that stand between the teeth.
	table.insert(throat, ray({ side * 2.3, 0, -8 }, { side * 2.2, 0, -16 }, "core", 3.2, 0.45, 1.2))
	for _, z in { -10.3, -13 } do
		table.insert(throat, ray({ side * 2.3, -2.3, z }, { side * 2.6, 2.3, z - 0.3 }, "warm", 1.3, 0.35, 1.2))
	end
end
beast.lamps = {
	{ at = { 4.2, 0, -11.5 }, color = "core", reach = 9, bright = 4, beats = true },
	{ at = { -4.2, 0, -11.5 }, color = "core", reach = 9, bright = 4, beats = true },
}

-- Block Party: every header pipe spits a small flame, and a bright fire burns behind the window of the blower.
local hotrod = scene(
	"StreetCannon",
	{ hot = { 255, 232, 130 }, warm = { 255, 150, 20 }, core = { 255, 80, 6 }, blue = { 70, 150, 255 } },
	still,
	function(now)
		return 0.95 + 0.12 * wave(now, 41) + 0.06 * wave(now, 97, 1)
	end
)
hotrod.air = {
	halo({ 5.9, 0, 6.6 }, "core", 3.8, 0.35),
	halo({ 5.9, 0, 10.6 }, "core", 3.8, 0.35),
	halo({ 5.8, 0, 8.6 }, "warm", 4.4, 0.35),
	motes({ 5.6, 0.6, 8.6 }, "hot", 1.5, { 1, 2 }, 40, "Top"),
}
local headers: { ShowpieceKit.Line } = {}
hotrod.lines = headers
for _, side in { -1, 1 } do
	-- Where each of the four pipes of a bank ends: its angle around the barrel and how far forward (models/parts/StreetCannon.py).
	for _, pipe in { { 132, 2 }, { 108, 5 }, { 84, 8 }, { 60, 11 } } do
		local a = math.rad(pipe[1]) * side
		local out, up = math.cos(a), math.sin(a)
		local tip = { out * 5.4, up * 5.4, -pipe[2] - 0.2 }
		-- The flame leaves the flared end, outwards, as in the preview.
		local function lick(far: number, back: number): { number }
			return { out * (5.3 + far), up * (5.3 + far), -pipe[2] - 0.2 + back }
		end
		table.insert(headers, ray(tip, lick(2.7, 0.2), "warm", 1.4, 0, 1.5))
		table.insert(headers, ray(tip, lick(1.6, -0.1), "hot", 1.1, 0, 1.5))
		table.insert(headers, ray(tip, lick(0.6, -0.2), "blue", 0.7, 0.1, 1.2))
		local to = if side > 0 then "Top" else "Bottom"
		table.insert(hotrod.air, flame(tip, "warm", 8, 0.34, { 1.3, 0.35 }, 0.1, 5.5, to, { out * 14, 0, 0 }))
	end
end
hotrod.lamps = { { at = { 7, 0, 8.6 }, color = "warm", reach = 11, bright = 4, beats = true } }

-- Scrapshot: the gas burns in the open cage, jets of it leak at the flanged joint, and a blue pilot burns at the back.
local scrap = scene(
	"JunkCannon",
	{
		hot = { 255, 212, 130 },
		warm = { 255, 120, 26 },
		core = { 40, 130, 255 },
		pale = { 190, 225, 255 },
		smoke = { 185, 178, 170 },
	},
	still,
	function(now)
		return 0.9 + 0.14 * wave(now, 53) + 0.08 * wave(now, 131, 1)
	end
)
scrap.air = {
	halo({ 4, 0, 12 }, "warm", 4.6, 0.62),
	halo({ 0, 0, 18 }, "core", 3.4, 0.25),
	-- Gas burns blue where it comes in, low in the cage.
	halo({ 3.2, -2, 14 }, "core", 2.6, 0.3),
	flame({ 0, 0, 17.3 }, "core", 9, 0.3, { 1.6, 0.4 }, 0.1, 4.5, "Back"),
	flame({ 0, 0, 17.2 }, "pale", 7, 0.22, { 0.8, 0.3 }, 0.1, 3, "Back"),
	motes({ 3, 1, 12 }, "hot", 2, { 1, 2.2 }, 70, "Top"),
	puffs("Smoke", { 0, 0.5, -17 }, "smoke", 2.2, { 1.1, 3.8 }, 0.55, { 0.8, 1.4 }, 14, "Top", { 0, 0.2, -0.3 }),
}
local jets: { ShowpieceKit.Line } = {}
scrap.lines = jets
-- The three leaks of the joint in the middle of the barrel. Each one points away from the barrel.
for _, leak in { { 2.9, 1.9 }, { -1, -3.3 }, { 1.4, 3.2 } } do
	local x, y = leak[1], leak[2]
	local long = math.sqrt(x * x + y * y)
	local function out(far: number): { number }
		return { x / long * (long + far), y / long * (long + far) + far * 0.2, -6.6 }
	end
	table.insert(jets, ray(out(-0.3), out(2.8), "warm", 1.5, 0.05, 1.3))
	table.insert(jets, ray(out(-0.3), out(1.6), "hot", 1, 0.05, 1.3))
	table.insert(jets, ray(out(-0.3), out(0.3), "core", 0.8, 0.1, 1.2))
	table.insert(scrap.air, flame(out(0.3), "warm", 7, 0.4, { 1.4, 0.4 }, 0.2, 4.5, "Top"))
end
-- Tongues that lick out between the long studs of the chamber, on the outer side.
for _, tongue in { { -50, 10.4 }, { -5, 13.6 }, { 40, 11.6 }, { 85, 13 } } do
	local a = math.rad(tongue[1])
	local function at(far: number, lift: number): { number }
		return { math.cos(a) * far, math.sin(a) * far + lift, tongue[2] }
	end
	table.insert(jets, ray(at(3.2, 0), at(5.2, 1.2), "warm", 1.6, 0.05, 1.4))
	table.insert(jets, ray(at(3.2, 0), at(4.3, 0.6), "hot", 0.9, 0.05, 1.4))
	table.insert(scrap.air, flame(at(3.4, 0.2), "warm", 4, 0.4, { 1.5, 0.4 }, 0.2, 2.6, "Top"))
end
scrap.lamps = {
	{ at = { 5.5, 0, 11.5 }, color = "warm", reach = 10, bright = 3, beats = true },
	{ at = { 0, 0, 19 }, color = "core", reach = 6, bright = 3, beats = true },
}

-- Second Shot: the spent chamber below is still hot, and it steams. The muzzle smokes from the last shot.
local second = scene(
	"SalvageCannon",
	{
		hot = { 255, 206, 120 },
		warm = { 255, 130, 26 },
		core = { 255, 80, 10 },
		ready = { 90, 255, 130 },
		steam = { 206, 204, 208 },
	},
	still,
	function(now)
		return 0.9 + 0.2 * wave(now, 20) + 0.06 * wave(now, 83)
	end
)
second.air = {
	halo({ 5.4, -4.9, 10 }, "core", 5.4, 0.62),
	halo({ 5.2, -4.6, 12.4 }, "warm", 2.6, 0.55),
	halo({ 5.2, -4.6, 7.6 }, "warm", 2.6, 0.55),
	halo({ 3.45, -3.45, 16 }, "core", 3.8, 0.35),
	halo({ 0, 3.6, 13.8 }, "ready", 1.1, 0.2),
	puffs("Steam", { 3.6, -3, 16 }, "steam", 3.2, { 1, 3.8 }, 0.45, { 1, 1.8 }, 18, "Top", { 0.2, 0.4, 0.5 }),
	puffs("Port", { 5.3, -3.6, 9 }, "steam", 1.2, { 0.6, 2.2 }, 0.65, { 0.7, 1.2 }, 30, "Top"),
	motes({ 3.45, -3.2, 16.2 }, "hot", 2.5, { 1, 2.2 }, 35, "Back", { 0, 0.8, 0 }),
	puffs("Smoke", { 0, 0.2, -18 }, "steam", 2, { 0.9, 3 }, 0.62, { 0.6, 1.2 }, 14, "Top", { 0, 0.2, -0.2 }),
}
second.lamps = { { at = { 6, -5, 10 }, color = "core", reach = 10, bright = 4, beats = true } }

-- Wallbreaker: firelight flickers out of the firebox, its two chimneys smoke and spit a few sparks.
local breaker = scene(
	"SiegeCannon",
	{ hot = { 255, 210, 120 }, warm = { 255, 134, 26 }, core = { 255, 88, 6 }, smoke = { 112, 100, 94 } },
	still,
	function(now)
		return 0.95 + 0.16 * wave(now, 23) + 0.1 * wave(now, 101, 2)
	end
)
breaker.air = {
	halo({ 4.9, 0, 8.5 }, "core", 7.4, 0.35),
	halo({ 4.6, -0.6, 8.5 }, "warm", 4.2, 0.4),
	halo({ 4.8, -0.4, 9 }, "hot", 2, 0.35),
	halo({ 0, 0, 15.4 }, "warm", 3, 0.55),
	flame({ 4.1, -1.4, 8.5 }, "warm", 7, 0.6, { 1.6, 0.5 }, 0.45, 2.4, "Top"),
	motes({ 4.2, 0, 8.5 }, "hot", 3, { 1.4, 3 }, 55, "Top", { 0, -1, 0 }),
}
for _, side in { -1, 1 } do
	table.insert(
		breaker.air,
		puffs("Smoke", { -0.2, side * 6.2, 11 }, "smoke", 2.2, { 0.9, 3.4 }, 0.4, { 0.8, 1.4 }, 14, "Back", {
			0,
			0.9,
			0,
		})
	)
end
breaker.lamps = { { at = { 6.8, 0, 8.5 }, color = "core", reach = 12, bright = 5, beats = true } }

-- Riot Act: bubbles rise in the sight glass, the blue beacon at the back flares, and the relief valves steam.
local riot = scene(
	"RiotCannon",
	{ hot = { 214, 246, 255 }, warm = { 70, 196, 255 }, core = { 24, 110, 255 }, steam = { 212, 222, 236 } },
	still,
	function(now)
		return 0.95 + 0.2 * wave(now, 42)
	end
)
riot.air = {
	halo({ 5.6, 0, 6 }, "core", 5, 0.82),
	halo({ 5.2, 0, 14.9 }, "core", 4.2, 0.25),
	halo({ 5.5, 0, 14.9 }, "hot", 1.4, 0.25),
	puffs("Mist", { 0, -0.6, -18 }, "steam", 1.6, { 0.8, 2.4 }, 0.7, { 0.6, 1.1 }, 16, "Front", { 0, -0.4, 0 }),
}
for _, z in { 3, 5.6, 8.6 } do
	table.insert(riot.air, {
		name = "Bubbles",
		picture = "Dot",
		color = "hot",
		clear = 0,
		at = { 5.3, -1.3, z },
		rate = 3,
		lasts = { 1.4, 2 },
		size = { 0.24, 0.45 },
		speed = { 1, 1.6 },
		spread = 14,
		to = "Top",
		shines = true,
		covers = true,
	})
end
for _, side in { -1, 1 } do
	local to = if side > 0 then "Top" else "Bottom"
	table.insert(
		riot.air,
		puffs("Steam", { 0, side * 6, 5.7 }, "steam", 1.7, { 0.5, 2.3 }, 0.45, { 0.9, 1.5 }, 14, to, {
			0,
			side * 0.3,
			0.4,
		})
	)
end
riot.lines = {
	-- The flare of the beacon reaches up and down, and a little back.
	ray({ 5.2, 0, 14.9 }, { 5.8, 4.2, 15.8 }, "warm", 1.3, 0.3, 1.2),
	ray({ 5.2, 0, 14.9 }, { 5.8, -4.2, 14 }, "warm", 1.3, 0.3, 1.2),
}
riot.lamps = { { at = { 6.8, 0, 14.9 }, color = "core", reach = 11, bright = 4, beats = true } }

return { beast, hotrod, scrap, second, breaker, riot }
