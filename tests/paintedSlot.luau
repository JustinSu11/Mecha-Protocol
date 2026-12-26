--!strict
-- D213. An offline version 18 save from 29b1174e, just before free body blocks.
-- Slot one is the old starter. Slot two has five different frame grades and paint on every part.
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local BuildRules = require("../src/shared/BuildRules")
local ColorLocks = require("../src/shared/ColorLocks")
local Levels = require("../src/shared/Levels")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")
local StarterKit = require("../src/shared/StarterKit")

-- Centers in studs recorded from the original builds before migration.
local centers = {
	{ 0, 0, 0 },
	{ 20, 0, 0 },
	{ -20, 0, 0 },
	{ 0, 20, 0 },
	{ 0, 0, -20 },
	{ 0, 0, 20 },
	{ 25, -35, 0 },
	{ -25, -35, 0 },
	{ 16, 25, -10 },
}
local raw: unknown = serde.decode("json", fs.readFile("tests/fixtures/painted-v18.json"))
for visit = 1, 2 do
	local status, record = SaveRecord.open(raw, "test", visit * 1000)
	assert(status == "ok" and record, "Could not load the painted mech")
	local save = record.save
	-- Every player has two free mechs, and bought slots come on top. This save is from before that, so it gets one starter
	-- mech more after its own two, and only once.
	assert(save.selected == 2 and #save.builds == 3, "Lost a slot, got a wrong number or switched the selected mech")
	local gift = table.remove(save.builds) :: BuildRules.Build
	assert(serde.encode("json", gift) == serde.encode("json", StarterKit.build), "The free mech isn't the starter")
	for slot, build in save.builds do
		assert(#build == 9)
		local spots = MechLayout.place(build)
		for i, placed in build do
			local p = spots[i].position
			local c = centers[i]
			assert(p.x == c[1] and p.y == c[2] and p.z == c[3], `Slot {slot} part {i} moved`)
			if i <= 6 then
				assert(placed.id == "JunkFrame" and Parts.block[placed.id] == "Medium")
			else
				assert(placed.id == (if i == 9 then "JunkCannon" else "JunkLeg"))
			end
			local paint = placed.paint
			if slot == 2 then
				assert(
					paint and paint[1] == i + 1 and paint[2] == 2 and paint[3] == 7 and placed.finish == 2,
					`Part {i} lost its paint or finish`
				)
			else
				assert(not paint and not placed.finish, "Paint leaked into the starter")
			end
		end
		local read = assert(MechLayout.read(build))
		assert(#BuildRules.problems(read, save.owned) == 0)
		assert(#MechLayout.problems(read) == 0)
		assert(
			#ColorLocks.problems(read, { level = Levels.at(save.xp), feats = save.feats, extras = save.extras }) == 0
		)
		save.builds[slot] = read
	end
	table.insert(save.builds, gift)
	raw = serde.decode("json", serde.encode("json", { save = save }))
end
print("ok: both version 18 slots keep their shape and paint on load and rejoin")
