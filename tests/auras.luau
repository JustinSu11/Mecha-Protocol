-- Checks the auras of rare parts against the look that Justin approved on 2026-12-22 (docs/references/mech-look), the
-- eight layers of AGENTS.md and what a phone can take, and which parts show theirs when there are too many.
local Auras = require("../src/shared/Auras")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local Sets = require("../src/shared/Sets")

local GRADES = { "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" }
local OUTLINES = { friendly = { 70, 150, 255 }, hostile = { 255, 60, 50 } }

local function brightness(color: { number }): number
	return 0.2126 * color[1] + 0.7152 * color[2] + 0.0722 * color[3]
end
local function apart(a: { number }, b: { number }): number
	return math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
end

local weakest, strongest = math.huge, 0
for _, grade in GRADES do
	for _, kind in { "Leg", "QuadLeg", "SpiderLeg", "ArchSpiderLeg", "Railgun", "Scattergun" } do
		local id = `{grade}{kind}`
		assert(Auras.list[id], `{id} has no aura`)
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
	-- In the approved row the flames stand well over the leg, which is 43 studs tall. The first ones were small puffs that
	-- nobody saw in Studio, and a body of smoke was a pale mist there. Later that day Justin found them a little too much,
	-- and still wanted them calmer when they reached just over half the leg. So they stay between a quarter and half of it.
	assert(layers[2].puff == "Fire", `{id}: its body is mist, not flames`)
	local job = Parts.jobs[id]
	if job == "QuadLeg" or job == "SpiderLeg" or job == "ArchSpiderLeg" then
		assert(layers[2].to >= part.size[2] / 4, `{id}: its flames are only {layers[2].to} studs tall`)
		assert(layers[2].to <= part.size[2] / 2, `{id}: its flames hide the leg`)
	end
	-- In the approved picture the flames of a gun rise from its upper half. In Studio they once hung below it. A gun is
	-- 10 studs high.
	if string.find(Parts.jobs[id], "gun$") then
		local root = aura.middle[2] - layers[2].from * Auras.ROOT
		assert(root >= 0 and root <= 5, `{id}: its flames start {root} studs above the middle of the gun`)
	end
	-- A flame stretched to more than twice its height is a thin needle in Studio, not a flame.
	assert((layers[2].tall or 0) <= 1, `{id}: its flames are needles`)
	-- The full aura with a ring on the ground starts at grade 10. A gun never touches the ground, so it has none.
	local isLeg = string.find(Parts.jobs[id], "Leg$") ~= nil
	assert((aura.ring ~= nil) == (part.grade >= 10 and isLeg), `{id}: only legs of grades 10 to 12 have a ring`)
	assert((#aura.shards > 0) == (part.grade >= 10), `{id}: only grades 10 to 12 have floating shards`)
	-- Three separate splinters in the approved row. In Studio they once touched and looked like one jagged spike. Each drifts
	-- by up to 0.8 studs, at its own speed.
	for index = 2, #aura.shards do
		local one, two = aura.shards[index - 1], aura.shards[index]
		local x, y, z = two.middle[1] - one.middle[1], two.middle[2] - one.middle[2], two.middle[3] - one.middle[3]
		local air = math.sqrt(x * x + y * y + z * z) - (one.size[2] + two.size[2]) / 2
		assert(air >= 0.8, `{id}: only {air} studs of air between two shards`)
	end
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
-- Justin, 2026-12-22: "Parts that are part of the same set should have the same effects while different sets have different
-- effects". Only the size may differ between a leg and a gun.
local function movement(aura: Auras.Aura): string
	local words = { tostring(aura.beat) }
	for _, each in aura.streams do
		-- The tiny bit extra keeps a slope such as 0.9375 from rounding up on one part and down on another.
		local slope = if each.rise == 0 then 0 else each.rise / each.from + 1e-6
		table.insert(
			words,
			string.format(
				"%s %.3f %.3f %.3f %s %s",
				each.puff,
				each.rate,
				each.lasts,
				slope,
				tostring(each.tall),
				tostring(each.spin)
			)
		)
	end
	return table.concat(words, "|")
end
local function colorsOf(aura: Auras.Aura): string
	local words = {}
	for _, each in aura.streams do
		table.insert(words, table.concat(each.color, ","))
	end
	return table.concat(words, "|")
end
local shared = 0
for id, aura in Auras.list do
	for other, second in Auras.list do
		if id >= other then
			continue
		end
		local isSameSet = Sets.of[id] == Sets.of[other]
		shared += if isSameSet then 1 else 0
		assert(
			(colorsOf(aura) == colorsOf(second)) == isSameSet,
			`{id} and {other}: the colors don't follow their sets`
		)
		assert(
			(movement(aura) == movement(second)) == isSameSet,
			`{id} and {other}: the movement doesn't follow their sets`
		)
	end
end
-- Justin, 2026-12-22: players color the effects like in Warframe, and can go back to the default. Whatever color they pick,
-- the movement still shows the set, the flames stay readable, and the ring is no friend or enemy mark.
for _, id in { "WarlordQuadLeg", "GodQuadLeg", "ForbiddenLeg", "ExtinctionSpiderLeg", "GodRailgun" } do
	local usual = Auras.list[id]
	assert(Auras.of(id, nil) == usual and Auras.of(id, 0) == usual, `{id}: its default isn't the one of its set`)
	for paint, color in Paint.palette do
		local aura = assert(Auras.of(id, paint), `{id} lost its aura in {color.name}`)
		assert(movement(aura) == movement(usual), `{id} in {color.name} doesn't move like its set`)
		assert(
			#aura.shards == #usual.shards and (aura.ring ~= nil) == (usual.ring ~= nil),
			`{id} in {color.name} lost a piece`
		)
		assert(Auras.puffs(aura, false) == Auras.puffs(usual, false), `{id} in {color.name} costs more`)
		local body, dark = aura.streams[1].color, aura.streams[2].color
		assert(brightness(dark) < brightness(body) / 2, `{id} in {color.name}: its dark copy isn't dark`)
		assert(math.max(body[1], body[2], body[3]) >= 160, `{id} in {color.name}: nobody sees its flames`)
		for side, mark in OUTLINES do
			local isApart = aura.ring == nil or apart(aura.ring.color, mark) > 100
			assert(isApart, `{id} in {color.name}: its ring looks like a {side} mark`)
		end
	end
end
assert(shared > 0, "No set has two parts with an aura, so nothing checked that they match")
for _, set in Sets.list do
	for _, other in Sets.list do
		assert(set == other or apart(set.color, other.color) > 30, `{set.name} and {other.name} have the same color`)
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
-- Together they burn like three parts at most, because more hid the mech, and one or two still burn whole.
assert(Auras.share(1) == 1 and Auras.share(2) == 1)
for count = 1, Auras.MOST_ON_MECH do
	assert(Auras.share(count) * count <= 3 + 1e-6, `{count} auras add up to too much on one mech`)
	assert(Auras.share(count) * count >= Auras.share(math.max(count - 1, 1)) * (count - 1), "more rare parts show less")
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
print(
	"ok: the auras of four kinds of legs, railguns and shotguns, their layers, limits and sets, and which parts show one"
)
