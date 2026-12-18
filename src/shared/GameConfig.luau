-- Constants that both the server and the client read.
return {
	GameName = "Mecha Protocol",
	MaxSquadSize = 3,
	-- Each level's squad size, and the fewest ready squads that can start a match there.
	Levels = {
		Solo = { squadSize = 1, minReadySquads = 8 },
		Duo = { squadSize = 2, minReadySquads = 4 },
		Trio = { squadSize = 3, minReadySquads = 3 },
	},
}
