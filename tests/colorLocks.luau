--!strict
local Achievements = require("../src/shared/Achievements")
local BuildEdit = require("../src/shared/BuildEdit")
local ColorLocks = require("../src/shared/ColorLocks")
local Paint = require("../src/shared/Paint")
local StarterKit = require("../src/shared/StarterKit")

local new: ColorLocks.Progress = { level = 1, feats = {} }
local extras: { [string]: number } = {}
for _, pack in Paint.packs do
	extras[`Palette{pack.id}`] = 1
end
local everything: ColorLocks.Progress = { level = 20, feats = {}, extras = extras }
for _, item in Achievements.list do
	everything.feats[item.feat] = math.max(everything.feats[item.feat] or 0, item.goal)
end

-- A new player has the 16 starter colors. Every other one can be earned, and says how.
local byLevel: number?, byFeat: number? = nil, nil
for color, entry in Paint.palette do
	local starter = color <= 16
	assert(ColorLocks.isOpen(color, new) == starter and ColorLocks.isOpen(color, everything), entry.name)
	assert((ColorLocks.describe(color) == nil) == starter, `{entry.name} doesn't say how to get it`)
	-- Levels 5, 12 and 20 unlock colors, as docs/DESIGN.md says.
	assert(not entry.level or entry.level == 5 or entry.level == 12 or entry.level == 20, entry.name)
	assert(not entry.achievement or Achievements.get(entry.achievement), `{entry.name} needs a missing achievement`)
	if entry.level then
		byLevel = color
	elseif entry.achievement then
		byFeat = color
	end
end
assert(byLevel and byFeat)
assert(ColorLocks.isOpen(0, new) and not ColorLocks.isOpen(999, everything))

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

-- The shop has 12 palettes of 12 colors, and the limited ones have 12 colors each too. One opens its own 12 and nothing else, and the builder only lists those.
local sold = 0
for _, pack in Paint.packs do
	local owner: ColorLocks.Progress = { level = 1, feats = {}, extras = { [`Palette{pack.id}`] = 1 } }
	local opened = 0
	for color, entry in Paint.palette do
		local isOpen = ColorLocks.isOpen(color, owner)
		assert(isOpen == (color <= 16 or entry.pack == pack.id), `{pack.name} and {entry.name}`)
		opened += if isOpen then 1 else 0
		assert(ColorLocks.isListed(color, new) == (entry.pack == nil), `{entry.name} clutters the builder`)
		assert(entry.pack ~= pack.id or ColorLocks.isListed(color, owner))
	end
	if not pack.season then
		sold += if pack.limited then 0 else 1
		assert(opened == 16 + 12, `{pack.name} doesn't have 12 colors`)
	end
end
assert(sold == 12, "The design doc says the shop has 12 palettes")

-- Matte, Metal and Glow are free. The others have to be bought before a build can use them.
for finish, name in { "Matte", "Metal", "Glow", "Rust", "Tread", "Foil", "Concrete" } do
	assert(Paint.FINISHES[finish] == name and ColorLocks.hasFinish(finish, new) == (finish <= 3), name)
end
assert(ColorLocks.hasFinish(0, new))
local rusty = BuildEdit.finishAll(BuildEdit.coat(StarterKit.build, 3, { 4, byLevel, 0 }), 4)
assert(#ColorLocks.problems(rusty, new) == 2, "A build used a finish that wasn't bought")
assert(#ColorLocks.problems(rusty, { level = 1, feats = {}, extras = { FinishRust = 1 } }) == 1)
local bare = ColorLocks.strip(rusty, new)
assert(#ColorLocks.problems(bare, new) == 0 and bare[3].finish == nil and bare[4].finish == nil)
assert(bare[3].paint and bare[3].paint[1] == 4 and rusty[3].finish == 4)
print("ok: starter colors, colors from levels and achievements, bought palettes and finishes, refusing locked ones")
