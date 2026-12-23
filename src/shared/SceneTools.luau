--!strict
-- What the scenes of parts that were made together with their effects share (`CalmScenes`, `RemakeScenes`). A scene has no bones: it
-- turns or slides whole meshes, hangs another model on the part, or only adds light and dust. Everything is in studs from the
-- middle of the part, in seconds and in radians. The front of a part is -Z.
local ShowpieceKit = require("./ShowpieceKit")

local SceneTools = {}

export type Move = (string, number) -> (number, number, number, number, number, number)

-- Every scene starts over after this long, and everything in it comes out even.
local SECONDS = 120

function SceneTools.turns(now: number, count: number): number
	return 2 * math.pi * count * now / SECONDS
end

function SceneTools.wave(now: number, count: number, late: number?): number
	return math.sin(SceneTools.turns(now, count) - (late or 0))
end

function SceneTools.still(): (number, number, number, number, number, number)
	return 0, 0, 0, 0, 0, 0
end

function SceneTools.scene(
	id: string,
	colors: ShowpieceKit.Colors,
	move: Move,
	glow: (number) -> number
): ShowpieceKit.Scene
	return {
		ID = id,
		SECONDS = SECONDS,
		colors = ShowpieceKit.colors(colors),
		bones = {},
		move = function(name, now)
			return move(name, now)
		end,
		glow = function(now)
			return glow(now)
		end,
		air = {},
		lamps = {},
		plain = true,
	}
end

-- A soft ball of light. Each dot fades in while another fades out, so it stays the same.
function SceneTools.halo(at: { number }, color: string, size: number, clear: number, on: string?): ShowpieceKit.Air
	return {
		name = "Halo",
		picture = "Dot",
		color = color,
		clear = clear,
		at = at,
		on = on,
		rate = 2,
		lasts = { 1, 1 },
		size = { size, size },
		speed = { 0, 0 },
		spread = 0,
		shines = true,
		covers = true,
		light = true,
	}
end

-- Small lights that drift out of a spot.
function SceneTools.motes(
	at: { number },
	color: string,
	rate: number,
	speed: { number },
	spread: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	return {
		name = "Motes",
		picture = "Dot",
		color = color,
		clear = 0.1,
		at = at,
		rate = rate,
		lasts = { 2.6, 4 },
		size = { 0.7, 0.3 },
		speed = speed,
		spread = spread,
		pull = pull,
		to = to,
		shines = true,
	}
end

-- A soft cloud that grows while it fades.
function SceneTools.puffs(
	name: string,
	at: { number },
	color: string,
	rate: number,
	size: { number },
	clear: number,
	speed: { number },
	spread: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = { 2.4, 3.4 },
		size = size,
		speed = speed,
		spread = spread,
		pull = pull,
		to = to,
	}
end

-- A soft ray that gets wider and fades out. It runs from its far end back to the light, because the picture of the puff is thickest
-- in its middle, and only the first half of it is on the ray.
function SceneTools.ray(
	from: { number },
	to: { number },
	color: string,
	wide: number,
	clear: number,
	bright: number?
): ShowpieceKit.Line
	return {
		from = to,
		to = from,
		color = color,
		wide = wide * 1.6,
		spreads = wide * 0.6,
		bright = bright or 1,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
	}
end

-- Turns thin bands of light into clean lines. In Roblox the dots of a band this thin don't touch, so lightning and outlines looked
-- like strings of beads. A thin band with a few dots that run along it keeps them.
function SceneTools.clean(scenes: { ShowpieceKit.Scene }): { ShowpieceKit.Scene }
	for _, each in scenes do
		for _, band in each.bands or {} do
			local isThin = math.max(band.wide[1], band.wide[2]) <= 0.35
			band.solid = isThin and (band.isOut ~= nil or band.runs == 0 or band.dots >= 8)
		end
	end
	return scenes
end

return SceneTools
