--!strict
-- The textures. Justin decided on 2026-12-22: 14 of them, they work like palettes, they are free, and players can put one
-- on whatever piece they want. They change no numbers, and a part still shows its accent and its glow.
local fs = require("@lune/fs")

local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local ColorLocks = require("../src/shared/ColorLocks")
local MechStats = require("../src/shared/MechStats")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")
local Textures = require("../src/shared/Textures")

-- The names Justin approved, in the order that saves count on.
-- stylua: ignore
local approved = {
	"Splinter Camo", "Worn Paint", "Rust", "Armor Panels", "Folded Steel", "Ember Cracks", "Digital Camo", "Field Camo",
	"Ice", "Old Bronze", "Power Lines", "Forged Carbon", "Gold Cracks", "Welded Scrap",
}
assert(#Textures.list == #approved, `There are {#Textures.list} textures`)
local nobody = { level = 1, feats = {}, extras = {} }
for place, name in approved do
	local number = 100 + place
	local texture = assert(Textures.get(number), `{name} has no number`)
	assert(texture.name == name, `{number} is {texture.name} and not {name}, so saved mechs would change`)
	assert(not Paint.FINISHES[number], `{number} is a finish too`)
	assert(Paint.readFinish(number) == number, `A save with {name} doesn't load`)
	assert(ColorLocks.hasFinish(number, nobody), `{name} isn't free`)
end
for _, wrong in { 100, 115, 101.5, -1, "101" } :: { unknown } do
	assert(Paint.readFinish(wrong) == nil, `{wrong} counts as a texture`)
end

-- One part, whatever it is, or the whole mech. The paint stays.
local plain = BuildEdit.paintAll(StarterKit.build, 1, 4)
local jobs: { [string]: boolean } = {}
for index, placed in plain do
	jobs[Parts.jobs[placed.id]] = true
	local one = BuildEdit.finish(plain, index, 103)
	for at, part in one do
		assert((part.finish == 103) == (at == index), `A texture on {placed.id} went elsewhere`)
		assert(part.paint and part.paint[1] == 4, `{part.id} lost its paint`)
	end
end
assert(jobs.Leg and jobs.Cannon, "Tried no leg and no gun")
local all = BuildEdit.finishAll(plain, 114)
for _, part in all do
	assert(part.finish == 114, `{part.id} got no texture`)
end
local saved = assert(BuildRules.read(all), "A mech with textures can't be saved")
assert(saved[1].finish == 114 and #ColorLocks.problems(saved, nobody) == #ColorLocks.problems(plain, nobody))
local before, after = MechStats.of(plain) :: any, MechStats.of(all) :: any
for name, value in before do
	if type(value) == "number" then
		assert(after[name] == value, `Textures change {name}`)
	end
end
for _, part in BuildEdit.finishAll(all, 0) do
	assert((part.finish or 0) == 0, "A texture doesn't come off")
end

-- The design doc names them all.
local doc = fs.readFile("docs/DESIGN.md")
for _, name in approved do
	assert(string.find(doc, name, 1, true), `The design doc doesn't name {name}`)
end
print(`ok: {#approved} free textures, for any part or the whole mech`)
