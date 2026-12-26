--!strict
-- The crate openings that are a film: one for a part of the highest grade from a certain crate. Every other opening is
-- the short scene in the dock. src/client/KingpinFilm.luau builds the film.
local Crates = require("./Crates")

local CrateFilms = {}

-- `isUploaded` turns true once its models and pictures are on Roblox. `sound` is an ID, and 0 while there is none.
-- `length` is in seconds.
export type Film = { isUploaded: boolean, sound: number, volume: number, length: number }

-- Seconds a player waits for a film to load at the most. After that the short scene plays instead.
CrateFilms.LONGEST_WAIT = 4

-- By crate, and then by the best part inside.
CrateFilms.list = {
	Kingpin = {
		-- Everything of it is uploaded. It is off since 2026-12-26, because Justin stopped the work on it before its test in the game.
		ForbiddenRailgun = { isUploaded = false, sound = 0, volume = 0.6, length = 27.65 },
	},
} :: { [string]: { [string]: Film } }

-- The film of a crate with this part as its best one. Nil if it has none, or none that is uploaded.
function CrateFilms.find(crate: string, best: string): Film?
	local films = CrateFilms.list[crate]
	local film = films and films[best]
	return if film and film.isUploaded then film else nil
end

-- Whether a film can start while pictures still load. `turns` has for each of them the second of the film it is needed at, in
-- the order they come, and `pace` is how many seconds one has taken so far.
function CrateFilms.comesInTime(turns: { number }, pace: number): boolean
	for i, second in turns do
		if i * pace > second then
			return false
		end
	end
	return true
end

-- Seconds until an opening is over for sure. Server alerts wait for it, so they never spoil the result.
function CrateFilms.openingTime(crate: string, best: string): number
	local film = CrateFilms.find(crate, best)
	return if film then CrateFilms.LONGEST_WAIT + film.length else Crates.OPENING_TIME
end

return CrateFilms
