--!strict
-- A part's page compares it with the same kind of part on the player's mech, as in the approved picture
-- docs/screens/shop-robocraft/part-page.jpg: more damage and range are better, more Power is worse.
local PartCompare = require("../src/shared/PartCompare")
local Parts = require("../src/shared/Parts")

-- Only the best part of the same kind counts, and nothing if the mech has none.
local build = { { id = "JunkRailgun" }, { id = "MilitaryRailgun" }, { id = "JunkCannon" } }
assert(PartCompare.mine("WarlordRailgun", build) == "MilitaryRailgun", "Not the best railgun on the mech")
assert(PartCompare.mine("WarlordMachineGun", build) == nil, "A mech without a machine gun has none to compare")

local function railgun(damage: number, cooldown: number, range: number, power: number): Parts.Part
	local part = table.clone(Parts.list.JunkRailgun)
	part.power, part.health, part.weight = power, 100, 10
	part.gun = { damage = damage, cooldown = cooldown, charge = 1, range = range }
	return part
end
local function said(new: Parts.Part, old: Parts.Part): string
	local found = {}
	for _, change in PartCompare.changes(new, old) do
		table.insert(found, `{if change.isBetter then "better" else "worse"} {change.text}`)
	end
	return table.concat(found, "; ")
end

local mine = railgun(100, 1, 1500, 100)
local got = said(railgun(410, 0, 2600, 160), mine)
assert(got == "better +360 Damage a second; better +1,100 Range; worse +60 Power", got)
-- A shot that hits three times as hard but comes a fifth as often is worse, as it is in a fight.
got = said(railgun(300, 9, 1500, 100), mine)
assert(got == "worse -20 Damage a second", got)

local text = PartCompare.text("Lamp Post", PartCompare.changes(railgun(410, 0, 2600, 160), mine), "00ff00", "ff0000")
assert(text, "Nothing to show")
local plain = string.gsub(text, "<[^>]*>", "")
-- The words say which is which, not only the color.
assert(plain == "vs your Lamp Post:\nBetter: +360 Damage a second, +1,100 Range\nWorse: +60 Power", plain)
assert(PartCompare.text("Lamp Post", PartCompare.changes(mine, mine), "00ff00", "ff0000") == nil)
print("ok: a part is compared with the same kind on the player's mech")
