-- Constants that both the server and the client read.
-- `placeId` is the Roblox place that runs the level. The elevator only goes to levels that have one.
type Level = { squadSize: number, minReadySquads: number, placeId: number? }

local levels: { [string]: Level } = {
	Solo = { squadSize = 1, minReadySquads = 8 },
	Duo = { squadSize = 2, minReadySquads = 4 },
	Trio = { squadSize = 3, minReadySquads = 3 },
}

return {
	GameName = "Mecha Protocol",
	MaxSquadSize = 3,
	-- Each level's squad size, and the fewest ready squads that can start a match there.
	Levels = levels,
}
