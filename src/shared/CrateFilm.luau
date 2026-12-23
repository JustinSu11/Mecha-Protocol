--!strict
-- The timing of a crate opening, without any Roblox objects. An opening is a film of up to four shots: the crate arrives,
-- it opens, the outline of the best part shows, and then the part itself. The rarer the part, the longer the film.
--
-- Justin on 2026-12-23: nothing that was shown may be hidden or revealed again. So the outline only ever comes before the
-- part, and the part stays until the film ends. The lengths are Claude's choice.
local CrateFilm = {}

export type Name = "Arrive" | "Open" | "Outline" | "Reveal"
export type Shot = { name: Name, at: number, lasts: number }

-- Junk to Street, Riot to Siege, Warlord to Cataclysm, Extinction to Forbidden. In seconds: arrive, open, outline, reveal.
local LENGTHS = {
	{ 1.1, 0.9, 0, 2 },
	{ 1.4, 1.1, 0.7, 2.3 },
	{ 1.7, 1.4, 0.9, 3 },
	{ 2.1, 1.9, 1.2, 3.8 },
}
-- How long the crate opens, for each strength.
CrateFilm.OPEN = { LENGTHS[1][2], LENGTHS[2][2], LENGTHS[3][2], LENGTHS[4][2] }
local ORDER: { Name } = { "Arrive", "Open", "Outline", "Reveal" }
-- The light starts white and turns to the color of the grade once, this far into the first shot. It takes this many seconds.
local TURNS, TURN_TAKES = 0.55, 0.12

-- Which of the four strengths a grade gets.
function CrateFilm.strength(grade: number): number
	return math.ceil(grade / 3)
end

-- The shots of a film, in order. The lowest strength has no outline.
function CrateFilm.shots(grade: number): { Shot }
	local shots: { Shot } = {}
	local at = 0
	for index, lasts in LENGTHS[CrateFilm.strength(grade)] do
		if lasts > 0 then
			table.insert(shots, { name = ORDER[index], at = at, lasts = lasts })
			at += lasts
		end
	end
	return shots
end

-- How long the whole film takes, in seconds.
function CrateFilm.length(grade: number): number
	local shots = CrateFilm.shots(grade)
	local last = shots[#shots]
	return last.at + last.lasts
end

-- The shot that shows at `now`, and how many seconds of it have passed. After the end it stays on the last one.
function CrateFilm.at(shots: { Shot }, now: number): (Shot, number)
	local current = shots[1]
	for _, shot in shots do
		if now >= shot.at then
			current = shot
		end
	end
	return current, now - current.at
end

-- When a shot of this name starts, or nothing if the film doesn't have it.
function CrateFilm.starts(shots: { Shot }, name: Name): number?
	for _, shot in shots do
		if shot.name == name then
			return shot.at
		end
	end
	return nil
end

-- How much of the light has the color of the grade, from 0 to 1. It only ever rises, so it never hints at another grade.
function CrateFilm.colored(shots: { Shot }, now: number): number
	return math.clamp((now - shots[1].lasts * TURNS) / TURN_TAKES, 0, 1)
end

-- From 0 to 1 between two times. `smooth` starts and ends slowly, `late` starts slowly, `early` ends slowly, and `over`
-- goes a little too far and settles.
function CrateFilm.share(from: number, to: number, now: number): number
	return math.clamp((now - from) / (to - from), 0, 1)
end
function CrateFilm.smooth(share: number): number
	return share * share * (3 - 2 * share)
end
function CrateFilm.early(share: number): number
	return 1 - (1 - share) ^ 3
end
function CrateFilm.late(share: number): number
	return share ^ 3
end
function CrateFilm.over(share: number): number
	local left = share - 1
	return 1 + 2.7 * left ^ 3 + 1.7 * left ^ 2
end

return CrateFilm
