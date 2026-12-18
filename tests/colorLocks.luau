--!strict
local Achievements = require("../src/shared/Achievements")
local BuildEdit = require("../src/shared/BuildEdit")
local ColorLocks = require("../src/shared/ColorLocks")
local Levels = require("../src/shared/Levels")
local Paint = require("../src/shared/Paint")
local StarterKit = require("../src/shared/StarterKit")

local new: ColorLocks.Progress = { level = 1, feats = {} }
local everything: ColorLocks.Progress = { level = Levels.HIGHEST, feats = {} }
for _, item in Achievements.list do
	everything.feats[item.feat] = math.max(everything.feats[item.feat] or 0, item.goal)
end

-- A new player has the 16 starter colors. Every other one can be earned, and says how.
local byLevel: number?, byFeat: number? = nil, nil
for color, entry in Paint.palette do
	local starter = color <= 16
	assert(ColorLocks.isOpen(color, new) == starter and ColorLocks.isOpen(color, everything), entry.name)
	assert((ColorLocks.describe(color) == nil) == starter, `{entry.name} doesn't say how to get it`)
	assert(not entry.level or entry.level <= Levels.HIGHEST)
	assert(not entry.achievement or Achievements.get(entry.achievement), `{entry.name} needs a missing achievement`)
	if entry.level then
		byLevel = color
	elseif entry.achievement then
		byFeat = color
	end
end
assert(byLevel and byFeat)
assert(ColorLocks.isOpen(0, new) and not ColorLocks.isOpen(99, everything))

local level = assert(Paint.palette[byLevel].level)
assert(not ColorLocks.isOpen(byLevel, { level = level - 1, feats = {} }))
assert(ColorLocks.isOpen(byLevel, { level = level, feats = {} }))

-- A build with a color the player doesn't have can't be saved, and copying one leaves only that color off.
local copied = BuildEdit.coat(BuildEdit.coat(StarterKit.build, 3, { 4, byLevel, 0 }), 4, { byLevel, 1, 2 })
assert(#ColorLocks.problems(copied, new) == 1 and #ColorLocks.problems(copied, everything) == 0)
assert(#ColorLocks.problems(StarterKit.build, new) == 0)
local stripped = ColorLocks.strip(copied, new)
local coat = stripped[3].paint
assert(coat and table.concat(coat, " ") == "4 0 0" and #ColorLocks.problems(stripped, new) == 0)
assert(#stripped == #copied and #ColorLocks.problems(copied, new) == 1, "Copying changed the original")
assert(not ColorLocks.allOpen({ 1, 2, byFeat }, new) and ColorLocks.allOpen({ 1, 2, 0 }, new))
print("ok: starter colors, colors from levels and achievements, refusing and leaving off locked ones")
