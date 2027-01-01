--!strict
-- A part says what it does in three short lines at most (Justin, 2026-12-31: "descriptions of the parts are way too
-- long"), and the starter pack shows in the hangar after the second fight where there is room for it.
local PartInfo = require("../src/shared/PartInfo")
local Parts = require("../src/shared/Parts")
local StarterTiming = require("../src/shared/StarterTiming")

local long: { string } = {}
for id in Parts.list do
	local does, good, bad = PartInfo.brief(id)
	assert(does ~= "", `{id} doesn't say what it does`)
	for _, line in { does, good or "", bad or "" } do
		local count = 0
		for _ in string.gmatch(line, "%S+") do
			count += 1
		end
		if count > PartInfo.MOST_WORDS then
			table.insert(long, `{id}: "{line}" has {count} words`)
		end
	end
end
assert(#long == 0, table.concat(long, "\n"))

assert(not StarterTiming.isDue(1, false), "The starter pack shows before the second fight is over")
assert(StarterTiming.isDue(2, false), "The starter pack never shows")
assert(not StarterTiming.isDue(9, true), "Who has the starter pack still sees it")
assert(StarterTiming.fits(1280, 720, 496, 190), "No starter pack on a PC")
assert(not StarterTiming.fits(390, 844, 300, 190), "The starter pack covers an upright phone")
assert(not StarterTiming.fits(844, 390, 200, 120), "The starter pack lies on a phone's jump button")
print("ok: every part's words are short, and the starter pack waits for the second fight")
