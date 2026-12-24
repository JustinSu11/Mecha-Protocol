-- The one part a player works toward. A Junk-Grade cannon costs 320 Scrap and a Riot (grade 3) one 1,600, and a good
-- fight pays 1,600: the decent fight in the design's pay table.
local PartGoal = require("../src/shared/PartGoal")
local Parts = require("../src/shared/Parts")

local half = assert(PartGoal.progress(160, "JunkCannon"))
assert(half.share == 0.5 and half.missing == 160, `Half way shows {half.share} and {half.missing}`)
local none = assert(PartGoal.progress(0, "JunkCannon"))
assert(none.share == 0 and none.missing == 320)
for _, scrap in { 320, 5000 } do
	local full = assert(PartGoal.progress(scrap, "JunkCannon"))
	assert(full.share == 1 and full.missing == 0, `With {scrap} Scrap: {full.share} and {full.missing}`)
end

-- No goal, or a part Scrap doesn't buy: nothing to show.
for _, id in { "", "Banana", "JunkCube" } do
	assert(PartGoal.progress(100, id) == nil and not PartGoal.canPick(id), `{id} can be a goal`)
end
for id, part in Parts.list do
	assert(part.grade <= 6 or not PartGoal.canPick(id), `{id} of grade {part.grade} can be a goal`)
end

for missing, words in
	{
		[0] = "Ready to buy",
		[1] = "1 Scrap to go, about 1 good fight",
		[1600] = "1,600 Scrap to go, about 1 good fight",
		[1601] = "1,601 Scrap to go, about 2 good fights",
		[3600] = "3,600 Scrap to go, about 3 good fights",
	}
do
	assert(PartGoal.words(missing) == words, `{missing} missing says "{PartGoal.words(missing)}"`)
end

-- Picking keeps how many they have, and only more of them end the goal.
local save: PartGoal.Wish = { owned = { JunkLeg = 2 } }
assert(not PartGoal.pick(save, "Banana") and save.goal == nil)
assert(PartGoal.pick(save, "JunkLeg") and save.goal == "JunkLeg")
PartGoal.settle(save)
assert(save.goal == "JunkLeg", "A goal ended without a new part")
save.owned.JunkCannon = 1
PartGoal.settle(save)
assert(save.goal == "JunkLeg", "Another part ended the goal")
save.owned.JunkLeg = 3
PartGoal.settle(save)
assert(save.goal == nil and save.goalHad == nil, "A new copy didn't end the goal")
assert(PartGoal.pick(save, "JunkLeg") and PartGoal.pick(save, "") and save.goal == nil)
-- What a part's page offers, picked by Claude: SAVE FOR THIS until it is the goal, then how far they are.
local offer = assert(PartGoal.button("JunkCannon", nil, 100), "A part Scrap buys has no goal button")
assert(not offer.isMine and offer.words == "SAVE FOR THIS")
assert(assert(PartGoal.button("JunkCannon", "JunkLeg", 100)).words == "SAVE FOR THIS", "Another part is the goal")
local saving = assert(PartGoal.button("JunkCannon", "JunkCannon", 160))
assert(saving.isMine and saving.share == 0.5 and saving.words == "160 Scrap to go, about 1 good fight")
local ready = assert(PartGoal.button("JunkCannon", "JunkCannon", 320))
assert(ready.isMine and ready.share == 1 and ready.words == "Ready to buy")
for _, id in { "JunkCube", "ForbiddenCannon", "Banana" } do
	assert(PartGoal.button(id, id, 100) == nil, `{id} has a goal button`)
end
print("ok: the part to work toward, its Scrap and when it ends")
