--!strict
-- The time of a film. One frame that comes late would make everything leap in the next one, and that looks like a cut. So the film
-- goes on by as much as a frame usually takes, and makes up for the late one bit by bit.
local FilmClock = {}

-- This share of what it is behind, in each frame.
local CATCHES_UP = 0.1
-- So many frames say how long one usually takes.
local LOOKS_BACK = 15
-- Farther behind than this, in seconds, it leaps after all: the player was away, or the sound would run off.
local LOST = 0.2

-- `began` is the moment the film starts. Call the result once in each frame, with the time now.
function FilmClock.new(began: number): (now: number) -> number
	local gaps: { number } = {}
	local last, film = began, 0
	return function(now)
		table.insert(gaps, now - last)
		last = now
		if #gaps > LOOKS_BACK then
			table.remove(gaps, 1)
		end
		local sorted = table.clone(gaps)
		table.sort(sorted)
		film += sorted[#sorted // 2 + 1]
		film += (now - began - film) * CATCHES_UP
		if now - began - film > LOST then
			film = now - began
		end
		return film
	end
end

return FilmClock
