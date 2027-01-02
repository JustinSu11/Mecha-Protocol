-- Constants that both the server and the client read.
-- The modes. `placeId` is the Roblox place with the hangar for it. Both have the same one: players pick the mode beside
-- FIGHT. `squadSize` is how many go into a match together by choice.
type Level = { squadSize: number, hasTeams: boolean, minReadySquads: number, placeId: number? }

local HANGAR = 125952188173765

local levels: { [string]: Level } = {
	Solo = { squadSize = 1, hasTeams = false, minReadySquads = 4, placeId = HANGAR },
	-- Two big teams. Justin put it in place of Duo and Trio on 2027-01-02.
	Teams = { squadSize = 3, hasTeams = true, minReadySquads = 4, placeId = HANGAR },
}

return {
	GameName = "Mecha Protocol",
	MaxSquadSize = 3,
	-- Each mode's rules, and the fewest mechs that can start a match, bots included.
	Levels = levels,
}
