--!strict
-- Pilot ranks, against the table in docs/DESIGN.md under "Pilot ranks".
local HudText = require("../src/shared/HudText")
local PilotRanks = require("../src/shared/PilotRanks")
local Titles = require("../src/shared/Titles")

local WANTED = {
	{ 3, "Fresh Clone", 400 },
	{ 7, "Deckhand", 800 },
	{ 14, "Rig Pilot", 1200 },
	{ 30, "Veteran", 1600 },
	{ 60, "Old Hand", 2400 },
	{ 100, "Iron Pilot", 3200 },
	{ 200, "Living Legend", 4800 },
} :: { { any } }

-- 200 days with a day off after each: days off cost nothing, and a second match on a day counts for nothing.
local save: PilotRanks.Progress = { scrap = 0, extras = {} }
local reached, scrap = 0, 0
for played = 1, 200 do
	local day = 20000 + played * 2
	local rank = PilotRanks.count(save, day)
	local wanted = WANTED[reached + 1]
	if wanted and wanted[1] == played then
		reached += 1
		scrap += wanted[3]
		local title = assert(rank and Titles.byId[rank.title], `Day {played} gives no title`)
		assert(title.name == wanted[2], `Day {played} gives {title.name}`)
		assert(Titles.owns(save.extras, title.id, false), `{title.name} wasn't given`)
		assert(Titles.source(title.id) == `Play on {played} days`)
	else
		assert(rank == nil, `Day {played} gives a rank`)
	end
	assert(save.scrap == scrap, `Day {played} pays {save.scrap} Scrap instead of {scrap}`)
	assert(PilotRanks.count(save, day) == nil and save.scrap == scrap, "The same day counted twice")
	assert(PilotRanks.count(save, day - 1) == nil, "A clock that went back counted a day")
end
assert(reached == #WANTED)

-- The menu says how far a player is.
assert(Titles.source("Veteran", 12) == "Play on 30 days (12 so far)")
assert(Titles.source("Veteran", 45) == "Play on 30 days")
-- The match results name a new rank.
assert(HudText.rank("Veteran") == "New pilot rank: Veteran. You got 1,600 Scrap" and HudText.rank("") == nil)
print("ok: ranks for days played, once a day, and days off cost nothing")
