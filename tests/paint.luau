--!strict
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local Paint = require("../src/shared/Paint")
local StarterKit = require("../src/shared/StarterKit")

local names: { [string]: boolean } = {}
for _, color in Paint.palette do
	assert(not names[color.name], `Two colors are called {color.name}`)
	names[color.name] = true
	for channel = 1, 3 do
		assert(color.rgb[channel] >= 0 and color.rgb[channel] <= 255, `{color.name} isn't a color`)
	end
end

-- Justin, 2026-12-22: players color their parts "including the vfx", like in Warframe. So the effects are an area too.
assert(table.concat(Paint.CHANNELS, " ") == "Primary Secondary Accent Effects")
local coat = Paint.read({ 0, 16, 3, 20 })
assert(coat and table.concat(coat, " ") == "0 16 3 20")
-- Mechs saved before that have three colors. Their effects stay in the default color.
local old = Paint.read({ 0, 16, 3 })
assert(old and table.concat(old, " ") == "0 16 3 0", "An old mech lost its paint")
local wrong: { unknown } =
	{ 5, {}, { 1, 2 }, { 1, 2, 999 }, { 1, 2, -1 }, { 1, 2, 1.5 }, { 1, 2, "3" }, { 1, 2, 3, 999 }, { 1, 2, 3, 4, 5 } }
for _, bad in wrong do
	assert(Paint.read(bad) == nil, "Read a bad coat")
	assert(BuildRules.read({ { id = "JunkFrame", paint = bad } }) == nil, "Read a build with a bad coat")
end

-- One part, one channel. Everything else stays as it was.
local painted = BuildEdit.paint(StarterKit.build, 3, 2, 7)
local leg = painted[3].paint
assert(leg and table.concat(leg, " ") == "0 7 0 0" and painted[4].paint == nil)
assert(StarterKit.build[3].paint == nil, "Painting changed the old build")
local twice = BuildEdit.paint(painted, 3, 1, 4)
assert(twice[3].paint and table.concat(twice[3].paint, " ") == "4 7 0 0" and table.concat(leg, " ") == "0 7 0 0")

local all = BuildEdit.paintAll(painted, 3, 5)
for index, placed in all do
	assert(placed.paint and placed.paint[3] == 5, `Part {index} wasn't painted`)
end
assert(all[3].paint and all[3].paint[2] == 7, "Painting everything kept the other channels")

-- A coat sets all the colors of one part or of all of them, and parts never share it.
local rust = { 4, 7, 0, 12 }
local matched = BuildEdit.coat(twice, 4, rust)
assert(matched[4].paint and table.concat(matched[4].paint, " ") == "4 7 0 12" and matched[4].id == twice[4].id)
assert(twice[4].paint == nil, "Painting changed the old build")
local again = BuildEdit.paint(matched, 4, 1, 9)
assert(again[4].paint and again[4].paint[1] == 9 and rust[1] == 4, "Painting a part changed the scheme")
for index, placed in BuildEdit.coatAll(twice, rust) do
	assert(placed.paint and table.concat(placed.paint, " ") == "4 7 0 12", `Part {index} wasn't painted`)
end

-- Saved schemes. One bad coat, a gap or too many refuses them all.
local schemes = Paint.readSchemes({ { 1, 2, 3 }, { 0, 0, 16 } })
assert(schemes and #schemes == 2 and schemes[2][3] == 16)
local none = Paint.readSchemes({})
assert(none and #none == 0)
assert(Paint.readSchemes(table.create(8, { 1, 2, 3 })))
local wrongSchemes: { unknown } =
	{ 5, { { 1, 2, 999 } }, { { 1, 2, 3 }, 5 }, { [2] = { 1, 2, 3 } }, table.create(9, { 1, 2, 3 }) }
for _, bad in wrongSchemes do
	assert(Paint.readSchemes(bad) == nil, "Read bad schemes")
end

-- Paint follows a part when others are removed, and survives being read back.
local fewer = BuildEdit.remove(painted, 4)
assert(#fewer < #painted and fewer[3].id == "JunkFrame" and fewer[3].paint and fewer[3].paint[2] == 7)
-- When parts move up the list, their paint moves with them.
local CANNON = 9
assert(StarterKit.build[CANNON].id == "JunkCannon")
local moved = BuildEdit.joined(BuildEdit.remove(BuildEdit.paint(StarterKit.build, CANNON, 1, 9), 2))
local cannon = moved[#moved]
assert(#moved < CANNON and cannon.id == "JunkCannon" and cannon.paint and cannon.paint[1] == 9)
local read = BuildRules.read(all)
assert(read and read[3].paint and table.concat(read[3].paint, " ") == "0 7 5 0")
assert(#BuildRules.problems(all, StarterKit.owned) == 0, "Paint never makes a mech invalid")
-- Justin, 2026-12-22: "users can change the colors but can reset it at any time". One area, one part or the whole mech.
local colored = BuildEdit.finish(BuildEdit.coat(twice, 4, rust), 4, 2)
assert(table.concat(BuildEdit.paint(colored, 4, 4, 0)[4].paint or {}, " ") == "4 7 0 0", "Resetting one area did more")
local reset = BuildEdit.reset(colored, 4)
assert(reset[4].paint == nil and reset[4].finish == nil and reset[4].id == colored[4].id, "A reset part kept its paint")
assert(reset[3].paint and reset[3].paint[2] == 7, "Resetting one part changed another")
assert(colored[4].finish == 2, "Resetting changed the old build, so undo can't bring it back")
for index, placed in BuildEdit.resetAll(colored) do
	assert(placed.paint == nil and placed.finish == nil, `Part {index} kept its paint`)
end
-- Finishes. They stay apart from the colors and survive removing other parts and being read back.
local glowing = BuildEdit.finish(painted, 3, 3)
assert(glowing[3].finish == 3 and glowing[4].finish == nil and painted[3].finish == nil)
assert(glowing[3].paint and glowing[3].paint[2] == 7, "A finish changed the colors")
assert(BuildEdit.paint(glowing, 3, 1, 2)[3].finish == 3 and BuildEdit.coat(glowing, 3, rust)[3].finish == 3)
assert(BuildEdit.remove(glowing, 4)[3].finish == 3)
for index, placed in BuildEdit.finishAll(glowing, 1) do
	assert(placed.finish == 1, `Part {index} didn't get the finish`)
end
local readBack = BuildRules.read(glowing)
assert(readBack and readBack[3].finish == 3 and readBack[4].finish == nil)
local badFinishes: { unknown } = { -1, 8, 1.5, "1", {}, true }
for _, bad in badFinishes do
	assert(BuildRules.read({ { id = "JunkFrame", finish = bad } }) == nil, "Read a build with a bad finish")
end
assert(BuildRules.read({ { id = "JunkFrame", finish = 0 } }))

print("ok: the palette, bad coats, painting one part or all, coats, saved schemes, finishes and keeping paint")
