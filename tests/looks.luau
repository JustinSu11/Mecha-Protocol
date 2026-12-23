--!strict
-- Mech looks: a player wears one they have, over their own colors, and takes it off again at any time.
-- The plants of the Overgrown look: they only grow on the free outside of body cubes, never into another part.
local Looks = require("../src/shared/Looks")
local MechLayout = require("../src/shared/MechLayout")
local Paint = require("../src/shared/Paint")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")

type Cell = MechLayout.Cell

local function key(x: number, y: number, z: number): string
	return MechLayout.cellKey({ x = x, y = y, z = z })
end

-- A body of 4 x 3 x 6 cubes with a row of slopes at its front that fall forward, a gun on top of two of them and a leg against one side.
local cubes: { Cell } = {}
local taken: { [string]: boolean } = {}
for x = -2, 1 do
	for y = 0, 2 do
		for z = -3, 2 do
			table.insert(cubes, { x = x, y = y, z = z })
			taken[key(x, y, z)] = true
		end
	end
end
local slopes: { Looks.Slope } = {}
for x = -2, 1 do
	table.insert(slopes, { cell = { x = x, y = 2, z = -4 }, face = 5 })
	taken[key(x, 2, -4)] = true
	for y = 0, 1 do
		table.insert(cubes, { x = x, y = y, z = -4 })
		taken[key(x, y, -4)] = true
	end
end
local gun = { key(0, 3, -1), key(0, 3, 0) }
local leg = { key(2, 2, 0), key(2, 1, 0) }
for _, part in { gun, leg } do
	for _, cell in part do
		taken[cell] = true
	end
end

local plants = Looks.plants(cubes, slopes, taken, math.huge)
assert(#plants >= 20, `only {#plants} plants on a body of 80 cubes`)
local above: { [string]: boolean } = {}
for _, plant in plants do
	local out = MechLayout.faceOut(plant.face)
	local cell = plant.cell
	assert(taken[MechLayout.cellKey(cell)], "a plant grows on nothing")
	assert(not taken[key(cell.x + out.x, cell.y + out.y, cell.z + out.z)], "a plant grows into a part")
	if plant.onSlope then
		assert(plant.piece == "Top1" or plant.piece == "Top2", "only moss lies on a slope")
	elseif plant.piece == "Top1" or plant.piece == "Top2" then
		assert(plant.face == 1, "moss on a side")
	else
		assert(plant.face >= 3, "a hanging plant that doesn't hang down a side")
	end
	if plant.piece == "Vine" then
		assert(above[`{plant.face} {key(cell.x, cell.y + 1, cell.z)}`], "a vine hangs from nothing")
	end
	above[`{plant.face} {MechLayout.cellKey(cell)}`] = true
end

-- The same build looks the same to every player, in whatever order its cubes come.
local turned = {}
for at = #cubes, 1, -1 do
	table.insert(turned, cubes[at])
end
local again = Looks.plants(turned, slopes, taken, math.huge)
assert(#again == #plants, "the order of the cubes changes the plants")
for at, plant in again do
	local first = plants[at]
	assert(
		plant.piece == first.piece and MechLayout.cellKey(plant.cell) == MechLayout.cellKey(first.cell),
		"not the same"
	)
end

-- Fewer on phones, and those are the first ones of the full list.
local light = Looks.plants(cubes, slopes, taken, Looks.MOST_LIGHT)
assert(#light == Looks.MOST_LIGHT and Looks.MOST_LIGHT < Looks.MOST, "the light version isn't lighter")
for at, plant in light do
	assert(
		MechLayout.cellKey(plant.cell) == MechLayout.cellKey(plants[at].cell),
		"the light version isn't a part of the full one"
	)
end
-- Danny's agent asked on 2026-12-23 for flowers at the end of the front trail from far away: the nose was bare. This tower
-- stands behind a long, low nose, and the thick of the drift is on the tower.
local nose: { Cell }, noseTaken: { [string]: boolean } = {}, {}
for x = -1, 0 do
	for y = 0, 2 do
		for z = if y == 2 then 1 else -4, 3 do
			table.insert(nose, { x = x, y = y, z = z })
			noseTaken[key(x, y, z)] = true
		end
	end
end
local grown, farthest = Looks.plants(nose, {}, noseTaken, math.huge), math.huge
for _, plant in grown do
	if plant.piece == "Edge" and plant.face == 5 then
		farthest = math.min(farthest, plant.cell.z)
	end
end
assert(farthest < 1, "this body doesn't test the nose")
local first = Looks.plants(nose, {}, noseTaken, 4)
local hasNose = false
for _, plant in first do
	hasNose = hasNose or (plant.piece == "Edge" and plant.face == 5 and plant.cell.z == farthest)
end
assert(hasNose, "no flowers at the front from far away")
assert(#Looks.plants({}, {}, {}, Looks.MOST) == 0, "plants on a mech without cubes")
local onSlopes = 0
for _, plant in plants do
	if plant.onSlope then
		assert(plant.cell.z == -4 and plant.face == 5, "slope moss that doesn't lie on the slope")
		onSlopes += 1
	end
end
assert(onSlopes >= 1, "the slopes stay bare")

-- One heavy drift with open steel beside it: on a wide, flat body, half the plants grow on less than a third of the cubes,
-- both long sides have something, and the light version is the thick part of the same drift.
local wide: { Cell } = {}
local wideTaken: { [string]: boolean } = {}
for x = -4, 3 do
	for z = -4, 3 do
		table.insert(wide, { x = x, y = 0, z = z })
		wideTaken[key(x, 0, z)] = true
	end
end
local perCube: { [string]: number } = {}
local sides: { [number]: boolean } = {}
local drift = Looks.plants(wide, {}, wideTaken, math.huge)
for _, plant in drift do
	local cell = MechLayout.cellKey(plant.cell)
	perCube[cell] = (perCube[cell] or 0) + 1
	sides[plant.face] = true
end
local counts: { number } = {}
for _, count in perCube do
	table.insert(counts, count)
end
table.sort(counts, function(a: number, b: number)
	return a > b
end)
local inThickest = 0
for at = 1, math.min(#counts, #wide // 3) do
	inThickest += counts[at]
end
assert(inThickest >= #drift / 2, "the plants are spread evenly")
assert(#counts <= #wide * 0.75, `{#counts} of {#wide} cubes have plants, so hardly any steel is open`)
for face = 3, 6 do
	assert(sides[face], `side {face} stays bare`)
end

-- A box of 20 x 10 x 10 studs fills two cells, and one that is turned or a bit off doesn't reach into the next.
assert(#Looks.cellsIn({ x = 0, y = 5, z = 5 }, { x = 10, y = 5, z = 5 }) == 2)
assert(#Looks.cellsIn({ x = 0.4, y = 5.2, z = 4.7 }, { x = 10, y = 5, z = 5 }) == 2)

-- Wearing: only a look they have, and "" takes it off.
local _, record = SaveRecord.open(nil, "looks", 0)
local save = assert(record).save
assert(Looks.worn(save.extras) == nil, "a new player wears a look")
assert(not Looks.wear(save.extras, "Overgrown"), "a look without owning it")
assert(not Looks.wear(save.extras, "Nothing"), "a look that doesn't exist")
local product = { kind = "Look" :: "Look", id = "Overgrown", count = 1 }
assert(Purchases.isAllowed(save, product, 0), "a look can't be bought")
Purchases.add(save, "look", product, 0)
assert(not Purchases.isAllowed(save, product, 0), "a look is sold twice")
assert(Looks.wear(save.extras, "Overgrown"))
local look = assert(Looks.worn(save.extras), "the look isn't worn")
-- The number of the worn look and the look itself never share a name in the save.
local names: { [string]: boolean } = { [Looks.WORN] = true }
for _, each in Looks.list do
	assert(not names[Looks.key(each.id)], `{each.id} isn't unique`)
	names[Looks.key(each.id)] = true
	assert(#each.coat == #Paint.CHANNELS, `{each.id} leaves an area without a color`)
end

-- The look only paints a copy: the player's own colors stay as they were, and no part is swapped.
local own = { { id = "JunkCube", paint = { 5, 0, 0, 0 }, finish = 2 }, { id = "JunkCannon", paint = { 5, 5, 5, 5 } } }
local painted = Looks.painted(own, look)
assert(own[1].paint[1] == 5 and own[1].finish == 2 and own[2].paint[1] == 5, "the player's own colors changed")
assert(#painted == 2 and painted[1].id == "JunkCube" and painted[2].id == "JunkCannon", "the look swaps parts")
for _, placed in painted do
	assert(Paint.read(placed.paint), "a look has a color that isn't in the palette")
end
assert(Looks.wear(save.extras, "") and Looks.worn(save.extras) == nil, "a look can't be taken off")
print(`ok: {#plants} plants on 80 cubes, none inside another part`)
