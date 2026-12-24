--!strict
local BuildRules = require("../src/shared/BuildRules")
local Levels = require("../src/shared/Levels")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

assert(Levels.xpFor(1) == 0 and Levels.xpFor(2) == 200 and Levels.xpFor(3) == 450 and Levels.xpFor(4) == 750)
assert(Levels.at(0) == 1 and Levels.at(199) == 1 and Levels.at(200) == 2 and Levels.at(449) == 2)
assert(Levels.at(1e8) == Levels.HIGHEST, "XP past the last level")
for level = 2, Levels.HIGHEST do
	assert(Levels.at(Levels.xpFor(level)) == level and Levels.at(Levels.xpFor(level) - 1) == level - 1)
end

-- Playing alone unlocks every kind of part. Free parts need no level.
local all: Levels.Progress = { xp = Levels.xpFor(Levels.HIGHEST), level = 1, owned = table.clone(StarterKit.owned) }
Levels.claim(all)
for id, part in Parts.list do
	-- Further designs of a part come from crates, the shop and fusing.
	local isLater = Parts.first[id] ~= id
	assert(isLater or part.grade > 1 or BuildRules.FREE[id] or (all.owned[id] or 0) > 0, `No level gives {id}`)
end
for level = 2, Levels.HIGHEST do
	local reward = Levels.reward(level)
	assert(reward and Parts.list[reward.id] and reward.count > 0, `Level {level} gives nothing`)
	assert(Parts.list[reward.id].grade <= 9, "Robux grades are never on the level track")
end

-- Each reward is given once, whether the levels come one at a time or all at once.
local slow: Levels.Progress = { xp = 0, level = 1, owned = {} }
Levels.claim(slow)
assert(slow.level == 1 and next(slow.owned) == nil, "Nothing to claim yet")
slow.xp = 200
Levels.claim(slow)
Levels.claim(slow)
assert(slow.level == 2 and slow.owned.JunkMachineGun == 1, "Claiming twice gave the reward twice")
assert(slow.owned.JunkWheel == nil, "Level 2 gives more than the machine gun")
slow.xp = 750
Levels.claim(slow)
assert(slow.level == 4 and slow.owned.JunkMachineGun == 1 and slow.owned.JunkWheel == 4)

-- The first match always reaches level 2, also one that pays 50 XP or nothing. A good one keeps all it earned, and later
-- matches pay what they pay.
for _, earned in { 0, 50, 200, 300 } do
	local xp = Levels.matchXp(0, earned)
	assert(Levels.at(xp) == 2 and xp == math.max(earned, 200), `A first match of {earned} XP gave {xp}`)
end
assert(Levels.matchXp(200, 50) == 50 and Levels.matchXp(200, 0) == 0 and Levels.matchXp(5000, 120) == 120)

assert(Levels.describe(2) == "Rivet Gun" and Levels.describe(3) == "2 x Bald Tire")
assert(Levels.describe(1) == "" and Levels.describe(Levels.HIGHEST + 1) == "")
print("ok: XP for each level, every part unlocked, rewards given once and their names")
