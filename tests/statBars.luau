--!strict
local Parts = require("../src/shared/Parts")
local StatBars = require("../src/shared/StatBars")

local function bar(id: string, name: string): StatBars.Bar?
	for _, found in StatBars.of(id) do
		if found.name == name then
			return found
		end
	end
	return nil
end

-- Every part has Power and Health, and no bar is empty or longer than full.
local full: { [string]: boolean } = {}
for id in Parts.list do
	local bars = StatBars.of(id)
	assert(#bars >= 2 and #bars <= StatBars.MOST, `{id} has {#bars} bars`)
	assert(bars[1].name == "Power" and bars[2].name == "Health", `{id} starts with Power and Health`)
	for _, found in bars do
		assert(found.value > 0 and found.share > 0 and found.share <= 1, `{id} {found.name} is {found.share}`)
		full[found.name] = full[found.name] or found.share == 1
	end
end
-- The best part in the game fills its bar.
for _, name in { "Power", "Health", "Damage", "Range", "Speed", "Carries" } do
	assert(full[name], `No part fills the {name} bar`)
end

-- A gun has Damage and Range and no Speed, a leg the other way round.
local junk, top = bar("JunkCannon", "Damage"), bar("ForbiddenCannon", "Damage")
assert(junk and top and junk.value == 120 and top.share > junk.share, "A better gun has a longer Damage bar")
assert(bar("JunkCannon", "Range") and not bar("JunkCannon", "Speed"))
assert(bar("JunkLeg", "Speed") and bar("JunkLeg", "Carries") and not bar("JunkLeg", "Damage"))
assert(#StatBars.of("Nonsense") == 0, "A part that doesn't exist has no bars")
print("ok: stat bars for the shop")
