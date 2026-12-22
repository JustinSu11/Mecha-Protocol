--!strict
-- Weapon switching, from "Weapon switching" in docs/DESIGN.md.
local Parts = require("../src/shared/Parts")
local WeaponPick = require("../src/shared/WeaponPick")

local build = { "JunkFrame", "JunkFrame", "JunkMachineGun", "JunkLeg", "JunkCannon", "JunkMachineGun", "JunkFlak" }
local kinds = WeaponPick.kinds(build)
assert(#kinds == 3, "Three kinds of weapon: machine guns, cannons and flak")
assert(kinds[1] == "MachineGun" and kinds[2] == "Cannon" and kinds[3] == "Flak", "In the order they were built")

assert(WeaponPick.firing(kinds, nil) == "MachineGun", "A mech that hasn't picked fires its first kind")
assert(WeaponPick.firing(kinds, "Cannon") == "Cannon", "The picked kind fires")
assert(WeaponPick.firing(kinds, "Railgun") == "MachineGun", "A kind the mech lost falls back to the first")
assert(WeaponPick.firing({}, "Cannon") == nil, "No weapon left, nothing fires")

assert(WeaponPick.step(kinds, "Flak", 1) == "MachineGun", "The D-pad goes round to the first")
assert(WeaponPick.step(kinds, "MachineGun", -1) == "Flak", "and back to the last")
assert(WeaponPick.step(kinds, "MachineGun", 1) == "Cannon", "one step at a time")

-- Bots pick a kind that reaches: a cannon reaches 2,000 studs, a machine gun 1,200 and flak 2,500.
assert(WeaponPick.reaching(build, 500) == "MachineGun", "Close up, the first kind reaches")
assert(WeaponPick.reaching(build, 1500) == "Cannon", "At 1,500 studs, the cannon")
assert(WeaponPick.reaching(build, 2400) == "Flak", "At 2,400, only flak")
assert(WeaponPick.reaching(build, 9000) == "MachineGun", "Out of every reach, the first kind")

assert(WeaponPick.label("MachineGun") == "Machine gun", "Names read as words")
assert(WeaponPick.label("Cannon") == "Cannon")
assert(WeaponPick.kindOf("JunkFrame") == nil, "A frame is no weapon")

-- Danny's agent saw six kinds run off a 684 pixel wide window. A mech can carry every kind there is, so all of them
-- have to fit on a small window and on a phone, and each stay at least 44 pixels wide, so a thumb can hit it.
local all: { string } = {}
for id in Parts.list do
	table.insert(all, id)
end
local most = #WeaponPick.kinds(all)
assert(most >= 9, "Guns come in at least nine kinds")
for _, screen in { { room = 684 - 48, wide = 104 }, { room = 685 - 34, wide = 78 } } do
	for count = 2, most do
		local each = WeaponPick.width(count, screen.wide, screen.room)
		assert(each * count <= screen.room, `{count} kinds run off the screen`)
		assert(each >= 44, `{count} kinds are too narrow to tap`)
	end
	assert(WeaponPick.width(3, screen.wide, screen.room) == screen.wide, "Three kinds keep the size of the design")
end

-- On a PC the row is at the bottom, between the Power, 20 to 320 from the left, and the round dials, whose left edge is
-- 174 from the right, or 258 with an ability. Danny's agent saw it on both at 684 wide (HANDOFF D92).
for width = 600, 2560, 4 do
	for _, dials in { 174, 258 } do
		for count = 2, most do
			local left, each = WeaponPick.between(count, 104, 64, 328, width - dials - 8, width)
			local case = `{count} kinds at the bottom of a screen {width} wide`
			if left then
				assert(left > 320, `{case} cover the Power`)
				assert(left + count * each < width - dials, `{case} cover the dials`)
				assert(each >= 64, `{case} are smaller than the design`)
			end
		end
	end
end
assert(WeaponPick.between(most, 104, 64, 328, 684 - 182, 684) == nil, "No room at 684 wide, so the row goes up")
local start, each = WeaponPick.between(3, 104, 64, 328, 1920 - 182, 1920)
assert(start == 960 - 156 and each == 104, "Three kinds stay in the middle of a big screen, as in the design")
start = WeaponPick.between(5, 104, 64, 328, 1280 - 266, 1280)
assert(start == 640 - 260, "and five on a common one")

-- At the top, twelve kinds on a 684 wide window start 24 from the left, under the match lines, which end 72 down. The
-- first picture covered the Scrap there (HANDOFF D92). Three kinds stay at the right, at the height of the design.
assert(WeaponPick.below(62, 24, 130, 72) == 72, "The row starts below the lines it reaches under")
assert(WeaponPick.below(62, 440, 130, 72) == 62, "and keeps its height where it doesn't reach them")
assert(WeaponPick.below(62, 24, 130, 50) == 62, "or where they end above it")
print("ok: weapon switching")
