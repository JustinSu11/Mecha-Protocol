--!strict
-- At its lowest graphics level Roblox draws nothing that is more than 500 studs from the camera. In Studio on 2026-12-26 a rival at
-- 1,220 studs was missing there, and a mech of 33 cubes was missing in its own pilot's view. Boxes stand in for them then. On better
-- devices both are drawn, so a box must never show outside of the blocks around it.
local roblox = require("@lune/roblox")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local BotBuilds = require("../src/server/BotBuilds")
local ChassisBoxes = require("../src/shared/ChassisBoxes")
local LegSkin = require("../src/shared/LegSkin")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local Vector3 = roblox.Vector3
local modules: { [string]: unknown } = {
	["./ChassisBoxes"] = ChassisBoxes,
	["./LegSkin"] = LegSkin,
	["./MechLayout"] = MechLayout,
	["./Parts"] = Parts,
}
local FarShape = luau.load(fs.readFile("src/shared/FarShape.luau"), {
	debugName = "FarShape",
	environment = {
		Vector3 = Vector3,
		require = function(path: string): unknown
			return modules[path]
		end,
	},
})() :: any

-- What Studio showed: complete with its middle at 401 studs and its far corner at 589, parts missing from 608, all gone at 691. The
-- pilot of a giant starts 760 studs behind it. A usual mech is complete in its own view, up to 355 studs away.
local GIANT, USUAL = 330, 100
assert(FarShape.isFar(608, GIANT, false), "A giant loses its first parts before its boxes are there")
assert(FarShape.isFar(760, GIANT, false), "The pilot of a giant looks at bare ground")
assert(FarShape.isFar(480, USUAL, false), "A rival vanishes at 500 studs")
assert(not FarShape.isFar(355, USUAL, false), "A usual mech gets boxes in its own pilot's view")
-- One that stays at the edge doesn't get and lose them again and again.
assert(FarShape.isFar(395, USUAL, true) and not FarShape.isFar(395, USUAL, false), "The boxes flicker at the edge")

-- Weapons reach 3,000 studs (docs/DESIGN.md), and a rival has to be in sight that far away. The camera has to be between the specks.
local function reaches(size: any): boolean
	return math.min(size.X, size.Y, size.Z) / FarShape.CUBE * FarShape.SPECK > 3000
end

-- Cells are 10 studs wide (docs/DESIGN.md).
local CELL = 10
type Cube = { cell: { x: number, y: number, z: number }, look: string }

-- How much of these cells the boxes fill, from 0 to 1. Fails if a box touches a cell that isn't there, or if one can look through a
-- slit between two boxes.
local function covers(cubes: { Cube }, boxes: { any }, name: string): number
	local filled: { [string]: boolean } = {}
	for _, cube in cubes do
		filled[`{cube.cell.x} {cube.cell.y} {cube.cell.z}`] = true
	end
	for _, box in boxes do
		assert(reaches(box.size), `A box of {box.size} in {name} vanishes too close`)
		local low, high = (box.middle - box.size / 2) / CELL, (box.middle + box.size / 2) / CELL
		for x = math.floor(low.X), math.ceil(high.X) - 1 do
			for y = math.floor(low.Y), math.ceil(high.Y) - 1 do
				for z = math.floor(low.Z), math.ceil(high.Z) - 1 do
					assert(filled[`{x} {y} {z}`], `A box in {name} shows outside of its blocks at {x} {y} {z}`)
				end
			end
		end
	end
	local function isIn(at: any): boolean
		for _, box in boxes do
			local away = at - box.middle
			local half = box.size / 2
			if math.abs(away.X) <= half.X and math.abs(away.Y) <= half.Y and math.abs(away.Z) <= half.Z then
				return true
			end
		end
		return false
	end
	local inside, seams, slits = 0, 0, 0
	for _, cube in cubes do
		local at = Vector3.new(cube.cell.x, cube.cell.y, cube.cell.z)
		local middle = (at + Vector3.one / 2) * CELL
		if not isIn(middle) then
			continue
		end
		inside += 1
		for _, way in { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis } do
			local next = at + way
			if filled[`{next.X} {next.Y} {next.Z}`] and isIn(middle + way * CELL) then
				seams += 1
				slits += if isIn(middle + way * CELL / 2) then 0 else 1
			end
		end
	end
	-- Two boxes that touch each other with only a part of both sides may keep one. That is 3 pixels from 500 studs away.
	assert(slits <= seams * 0.05, `One can look through {slits} of {seams} seams in {name}`)
	return inside / #cubes
end

-- A giant's body is hundreds of blocks of the same size. The biggest twenty of them showed as loose cubes in the air.
local giant: { Cube } = {}
for x = -8, 7 do
	for y = 0, 3 do
		for z = -3, 2 do
			table.insert(giant, { cell = { x = x, y = y, z = z }, look = if x == 0 then "ff0000" else "0000ff" })
		end
	end
end
for y = 4, 19 do
	for x = -2, 1 do
		for z = -2, 1 do
			table.insert(giant, { cell = { x = x, y = y, z = z }, look = "00ff00" })
		end
	end
end
local body = FarShape.body(giant)
assert(covers(giant, body, "a giant") > 0.9, "A giant shows as loose cubes")
assert(#body <= 4, `{#body} boxes for a body made of two`)
assert(body[1].look == "0000ff", "A stripe gives its color to the whole box")
-- In Studio on 2026-12-26 a giant with many limbs had only one of its two arms, because its boxes ran out between them.
local limbs: { Cube } = {}
for limb = 0, 9 do
	for _, side in { -1, 1 } do
		for x = 1, 8 do
			table.insert(limbs, { cell = { x = side * x, y = limb * 2, z = 0 }, look = "ffffff" })
		end
	end
end
assert(covers(limbs, FarShape.body(limbs), "a giant with twenty limbs") == 1, "A giant has only one of its two arms")
-- A round mech of 200 studs lost its upper half there.
local round: { Cube } = {}
for x = -5, 4 do
	for y = -5, 4 do
		for z = -5, 4 do
			if math.abs(x + 0.5) + math.abs(y + 0.5) + math.abs(z + 0.5) <= 10 then
				-- Its blocks are two cells wide.
				for _, by in
					{
						{ 0, 0, 0 },
						{ 1, 0, 0 },
						{ 0, 1, 0 },
						{ 1, 1, 0 },
						{ 0, 0, 1 },
						{ 1, 0, 1 },
						{ 0, 1, 1 },
						{ 1, 1, 1 },
					}
				do
					table.insert(round, {
						cell = { x = 2 * x + by[1], y = 2 * y + by[2], z = 2 * z + by[3] },
						look = "ffffff",
					})
				end
			end
		end
	end
end
assert(covers(round, FarShape.body(round), "a round mech") > 0.9, "A round mech loses its top")

-- Every bot shows its whole body, and has boxes left for its legs and guns.
for index, build in BotBuilds.list do
	local cubes: { Cube }, gear: { any } = {}, {}
	for place, spot in MechLayout.place(build :: any) do
		local id = build[place].id
		local part = Parts.list[id]
		local at, r, u, b = spot.position, spot.right, spot.up, spot.back
		local size = Vector3.new(
			math.abs(r.x * part.size[1] + u.x * part.size[2] + b.x * part.size[3]),
			math.abs(r.y * part.size[1] + u.y * part.size[2] + b.y * part.size[3]),
			math.abs(r.z * part.size[1] + u.z * part.size[2] + b.z * part.size[3])
		)
		if FarShape.isFull(id) then
			local cells = FarShape.cells(Vector3.new(at.x, at.y, at.z), size)
			assert(cells, `{id} of bot {index} isn't on the grid`)
			for _, cell in cells do
				table.insert(cubes, { cell = cell, look = "ffffff" })
			end
		elseif FarShape.isGear(id) and Parts.jobs[id] ~= "Blade" then
			-- Nobody can make out a blade from that far, it is 4 studs thin.
			if LegSkin.JOBS[Parts.jobs[id]] then
				for _, bone in FarShape.bones(Parts.jobs[id], Vector3.new(table.unpack(part.size)), 2, -14) do
					table.insert(gear, Vector3.new(bone.thick, bone.thick, (bone.to - bone.from).Magnitude))
				end
			else
				table.insert(gear, FarShape.inside(size))
			end
		end
	end
	local boxes = FarShape.body(cubes)
	assert(covers(cubes, boxes, `bot {index}`) > 0.9, `The body of bot {index} shows holes`)
	assert(#FarShape.gear(gear) == #gear, `Bot {index} stands there without some of its legs or guns`)
	-- A phone may have to draw 16 of them.
	assert((#gear + #boxes) * 16 <= 400, `Bot {index} has {#gear + #boxes} boxes, too many for a phone`)
end

-- In Studio on 2026-12-26 the legs of far mechs were dark cubes with gaps between them, so a mech seemed to float. Now each leg goes
-- from the mech to the ground without a gap, and stays inside of its block.
local legs = 0
for id, part in Parts.list do
	local job = Parts.jobs[id]
	if not LegSkin.JOBS[job] then
		continue
	end
	legs += 1
	local size = Vector3.new(table.unpack(part.size))
	local shape = LegSkin.SHAPES[job]
	local bones = FarShape.bones(job, size, 2, -14)
	assert((bones.Thigh.to - bones.Shin.from).Magnitude < 0.1, `{id} has a gap at its knee`)
	assert((bones.Shin.to - bones.Foot.from).Magnitude < 0.1, `{id} has a gap at its ankle`)
	-- Spider legs go on the side of a mech, the others under it.
	local start = bones.Thigh.from
	local onMech = if shape and shape.point then start.X + size.X / 2 else size.Y / 2 - start.Y
	assert(math.abs(onMech) < 0.1, `{id} starts {onMech} studs away from the mech`)
	local over = bones.Foot.to.Y + size.Y / 2
	assert(over > -0.1 and over < 3, `{id} ends {over} studs over the ground`)
	for name, bone in bones do
		assert(
			reaches(Vector3.new(bone.thick, bone.thick, (bone.to - bone.from).Magnitude)),
			`{id}: its {name} vanishes too close`
		)
		for _, at in { bone.from, bone.to } do
			for _, axis in { "X", "Y", "Z" } do
				assert(math.abs(at[axis]) <= size[axis] / 2 + 0.1, `{id}: its {name} leaves its block`)
			end
		end
		assert(bone.thick <= math.min(size.X, size.Z) * 0.6 + 0.01, `{id}: its {name} is wider than its model`)
	end
	-- Without a foot of its own the shin goes down to the ground.
	local footless = FarShape.bones(job, size, 2, nil)
	assert(footless.Foot == nil and footless.Shin.to.Y < 3 - size.Y / 2, `{id} without a foot hangs in the air`)
end
assert(legs > 60, `Only {legs} legs were looked at`)
assert(not FarShape.isFull("JunkSlope") and not FarShape.isGear("JunkSlope"), "A slope counts as a full block")
assert(
	FarShape.cells(Vector3.new(7, 5, 5), Vector3.one * CELL) == nil,
	"A block beside the grid gets a box that sticks out"
)

-- However many parts a mech has, it never gets hundreds of boxes, and the box in a model stays well inside of it.
local sizes: { any } = {}
for index = 1, 300 do
	sizes[index] = Vector3.one * (10 + index % 7)
end
sizes[123], sizes[222] = Vector3.new(90, 40, 70), Vector3.new(300, 300, 2)
local picked = FarShape.gear(sizes)
assert(picked[1] == 123, "The biggest gun of a mech has no box")
assert(#picked <= 40, `{#picked} boxes in the guns of one mech are too many for a phone`)
for _, index in picked do
	assert(reaches(sizes[index]), `The box of a gun of {sizes[index]} vanishes too close`)
end
local model = FarShape.inside(Vector3.new(40, 80, 40))
assert(model.X <= 20 and model.Y <= 40 and model.Z <= 20, "The box in a model sticks out of it")
assert(#FarShape.body({}) == 0 and #FarShape.gear({}) == 0, "A mech without parts gets boxes")
print("ok: a far mech stays in sight on weak phones, whole, and its boxes stay inside of its pieces")
