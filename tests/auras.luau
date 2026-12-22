-- Checks the auras of rare parts against the look that Justin approved on 2026-12-22 (docs/references/mech-look), the
-- eight layers of AGENTS.md and what a phone can take, and which parts show theirs when there are too many.
local Auras = require("../src/shared/Auras")
local Parts = require("../src/shared/Parts")

local GRADES = { "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" }
local OUTLINES = { friendly = { 70, 150, 255 }, hostile = { 255, 60, 50 } }

local function brightness(color: { number }): number
	return 0.2126 * color[1] + 0.7152 * color[2] + 0.0722 * color[3]
end
local function apart(a: { number }, b: { number }): number
	return math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
end

local weakest, strongest = math.huge, 0
local bodies: { [string]: { number } } = {}
for _, grade in GRADES do
	for _, kind in { "QuadLeg", "Railgun" } do
		local id = `{grade}{kind}`
		local aura = assert(Auras.list[id], `{id} has no aura`)
		bodies[id] = aura.streams[1].color
	end
end
for id, aura in Auras.list do
	local part = assert(Parts.list[id], `{id} is no part`)
	assert(part.grade >= 7, `{id}: grades 1 to 6 have no aura`)
	local layers: { [number]: Auras.Stream } = {}
	for _, stream in aura.streams do
		layers[stream.layer] = stream
	end
	for _, number in { 2, 3, 4, 6, 7 } do
		assert(layers[number], `{id}: layer {number} is missing`)
	end
	assert(brightness(layers[3].color) < brightness(layers[2].color) / 2, `{id}: its dark copy isn't dark`)
	assert(layers[2].light, `{id}: nothing is left on a phone`)
	-- The full aura with a ring on the ground starts at grade 10. A gun never touches the ground, so it has none.
	local isLeg = string.find(id, "Leg$") ~= nil
	assert((aura.ring ~= nil) == (part.grade >= 10 and isLeg), `{id}: only legs of grades 10 to 12 have a ring`)
	assert((#aura.shards > 0) == (part.grade >= 10), `{id}: only grades 10 to 12 have floating shards`)
	if aura.ring then
		for side, color in OUTLINES do
			assert(apart(aura.ring.color, color) > 100, `{id}: its ring looks like a {side} mark`)
		end
	end
	assert(aura.glow.reach <= 60, `{id}: Roblox lights reach 60 studs`)
	local puffs = Auras.puffs(aura, false)
	assert(puffs <= Auras.MOST_PUFFS, `{id}: {puffs} particles are too many`)
	local few = Auras.puffs(aura, true)
	assert(few <= Auras.MOST_LIGHT_PUFFS, `{id}: {few} particles are too many for a phone`)
	if part.grade >= 10 then
		weakest = math.min(weakest, puffs)
	else
		strongest = math.max(strongest, puffs)
	end
end
assert(weakest > strongest, "Every full aura is stronger than every light one")
-- No two parts share an effect.
for id, color in bodies do
	for other, second in bodies do
		assert(id == other or apart(color, second) > 30, `{id} and {other} burn in the same color`)
	end
end

local function candidate(id: string, mech: string, block: number, distance: number, isLight: boolean, shown: boolean)
	return { id = id, mech = mech, block = block, distance = distance, isLight = isLight, shown = shown }
end
-- The rarest parts of a mech come first, and only so many.
local many = {}
for i = 1, 10 do
	table.insert(many, candidate(if i > 8 then "GodQuadLeg" else "WarlordQuadLeg", "one", i, 100, false, false))
end
local picked = Auras.pick(many)
assert(#picked == Auras.MOST_ON_MECH and picked[1].id == "GodQuadLeg" and picked[2].id == "GodQuadLeg")
assert(picked[3].id == "WarlordQuadLeg")
-- Four equal legs all burn, as in the approved row.
local four = {}
for i = 1, 4 do
	table.insert(four, candidate("GodQuadLeg", "one", i, 100, false, false))
end
assert(#Auras.pick(four) == 4)
-- 32 mechs close together stay within the limit, and what already shows keeps showing.
local crowd = {}
for mech = 1, 32 do
	for i = 1, 8 do
		table.insert(crowd, candidate("GodQuadLeg", `mech{mech}`, mech * 100 + i, mech * 10, false, i > 2))
	end
end
local close = Auras.pick(crowd)
assert(#close == Auras.MOST)
for _, each in close do
	assert(each.shown, "A new part pushed out one that already showed")
end
for _, each in crowd do
	each.isLight = true
end
assert(#Auras.pick(crowd) == Auras.MOST_LIGHT)
print("ok: the auras of six legs and six railguns, their layers, limits, colors and which parts show one")
