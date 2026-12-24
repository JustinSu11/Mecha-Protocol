--!strict
-- The match results need the whole screen. Every button on foot hides while they are up, so none of them covers MATCH OVER.
-- The LEADERBOARD button didn't, and a playtest at 684 × 559 found it on top of the title. The LEAVE MECH button is
-- left out: it only shows in a mech.
local fs = require("@lune/fs")

local wrong: { string } = {}
local found = 0
for _, name in fs.readDir("src/client") do
	local path = `src/client/{name}`
	if fs.isFile(path) and name ~= "Pilot.luau" then
		local code = fs.readFile(path)
		local defines = string.find(code, "function HangarMenu.edgeButton", 1, true) ~= nil
		local makes = string.find(code, "edgeButton(", 1, true) ~= nil and not defines
		local isMenu = string.find(code, "function HangarMenu.create", 1, true) ~= nil
		if makes or isMenu then
			found += 1
			if not string.find(code, "showsResults()", 1, true) then
				table.insert(wrong, `{path} shows a button on foot that doesn't hide while the results are up`)
			end
		end
	end
end
-- On 2026-12-24 the menu stood over the players' names for a moment, because the results leave after the phase has ended.
local hud = fs.readFile("src/client/Hud.luau")
assert(string.find(hud, "HangarMenu.setResults(hasCard)", 1, true), "the HUD doesn't say when the results are gone")
assert(found >= 2, "The scan found too few buttons, so it is reading the code wrong")
assert(#wrong == 0, table.concat(wrong, "\n"))
