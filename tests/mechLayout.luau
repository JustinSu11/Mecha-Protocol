--!strict
local BuildRules = require("../src/shared/BuildRules")
local Grades = require("../src/shared/Grades")
local LegSkin = require("../src/shared/LegSkin")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local function isAt(spot: MechLayout.Spot, x: number, y: number, z: number): boolean
	return near(spot.position.x, x) and near(spot.position.y, y) and near(spot.position.z, z)
end

-- The starter mech on the 10-stud grid: frames left, right and on top of another, in front of it and behind it, a leg under
-- the outer half of each side frame and a cannon high on the right of the top frame, centered on it (Justin, 2026-12-24).
local build = StarterKit.build
local spots = MechLayout.place(build)
assert(isAt(spots[2], 20, 0, 0) and isAt(spots[3], -20, 0, 0), "The side frames fill the cells beside the middle one")
assert(isAt(spots[4], 0, 20, 0), "The top frame sits on the middle one")
assert(isAt(spots[5], 0, 0, -20) and isAt(spots[6], 0, 0, 20), "Frames cover the front and the back")
assert(isAt(spots[7], 25, -35, 0) and isAt(spots[8], -25, -35, 0), "The legs hang under the side frames")
assert(isAt(spots[9], 16, 25, 0) and spots[9].back.z == 1, "The cannon points forward, centered on its frame")
local low, high = MechLayout.bounds(build, spots)
assert(near(high.y - low.y, 91) and near(low.y, -60), "The starter mech is 91 studs tall")
assert(#MechLayout.problems(build) == 0)

local function expect(words: string, wrong: BuildRules.Build)
	local found = table.concat(MechLayout.problems(wrong), "\n")
	assert(string.find(found, words, 1, true), `Expected "{words}", got "{found}"`)
end

expect("No movement part reaches the ground", {
	{ id = "JunkFrame" },
	{ id = "JunkFrame", parent = 1, snap = 1 },
	{ id = "JunkLeg", parent = 2, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
})
-- Hover pads float on air, so they count for the movement check wherever they sit (Justin, 2026-12-21), even on top
-- of the mech, far above its lowest point. Legs there still don't.
local hovering: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "JunkFrame", parent = 1, snap = 6 },
	{ id = "JunkFrame", parent = 1, snap = 1 },
	{ id = "JunkHoverPad", parent = 3, snap = 1 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
}
local hoverSpots = MechLayout.place(hovering)
local hoverLow = MechLayout.bounds(hovering, hoverSpots)
local padLow = MechLayout.bounds({ hovering[4] }, { hoverSpots[4] })
assert(padLow.y > hoverLow.y + 10, "The pad sits high above the mech's lowest point")
assert(#MechLayout.problems(hovering) == 0, "A hover pad up high still counts as a way to move")
local legUp = table.clone(hovering)
legUp[4] = { id = "JunkLeg", parent = 3, snap = 1 }
expect("No movement part reaches the ground", legUp)

-- A mech may be 33 cubes of 10 studs in every direction, as in Robocraft (Justin, 2026-12-24).
local tower: BuildRules.Build = { { id = "JunkFrame" }, { id = "JunkLeg", parent = 1, snap = 6 } }
local function tall(): number
	local bottom, top = MechLayout.bounds(tower, MechLayout.place(tower))
	return top.y - bottom.y
end
while tall() <= 330 do
	assert(
		not string.find(table.concat(MechLayout.problems(tower), "\n"), "Too big", 1, true),
		`A mech {tall()} studs tall doesn't fit`
	)
	table.insert(tower, { id = "JunkFrame", parent = if #tower == 2 then 1 else #tower, snap = 1 })
end
expect("the height is", tower)

-- Random builds: every part touches its parent, and its axes stay a proper right-handed set.
local ids: { string } = {}
for id in Parts.list do
	table.insert(ids, id)
end
table.sort(ids)
for _ = 1, 2000 do
	local random: BuildRules.Build = { { id = "JunkFrame" } }
	for _ = 1, math.random(1, 20) do
		local parent = math.random(1, #random)
		local snaps = #Parts.list[random[parent].id].snaps
		if snaps > 0 then
			table.insert(random, { id = ids[math.random(#ids)], parent = parent, snap = math.random(snaps) })
		end
	end
	local places = MechLayout.place(random)
	for index, spot in places do
		local r, u, b = spot.right, spot.up, spot.back
		assert(
			r.y * u.z - r.z * u.y == b.x and r.z * u.x - r.x * u.z == b.y and r.x * u.y - r.y * u.x == b.z,
			"A part got mirrored"
		)
		assert(math.abs(r.x) + math.abs(r.y) + math.abs(r.z) == 1, "A part is not lined up")
		local parent = random[index].parent
		if parent then
			local gap = 0
			local one, other = { random[index] }, { random[parent] }
			local lowA, highA = MechLayout.bounds(one, { spot })
			local lowB, highB = MechLayout.bounds(other, { places[parent] })
			gap = math.max(gap, lowA.x - highB.x, lowB.x - highA.x)
			gap = math.max(gap, lowA.y - highB.y, lowB.y - highA.y)
			gap = math.max(gap, lowA.z - highB.z, lowB.z - highA.z)
			-- Only a drone floats, and exactly as far as it says.
			local floats = Parts.list[random[index].id].gap or 0
			assert(
				math.abs(gap - floats) < 1e-6 or (floats == 0 and gap < 1e-6),
				`{random[index].id} floats {gap} studs away from {random[parent].id}`
			)
		end
	end
end
-- Turning a part spins it around its snap: the cannon on the right points forward, up, backward, then down.
local function cannonAt(turn: number?): MechLayout.Spot
	return MechLayout.place({ { id = "JunkFrame" }, { id = "JunkCannon", parent = 1, snap = 3, turn = turn } })[2]
end
local barrels = { [0] = { 0, 0, 1 }, { 0, -1, 0 }, { 0, 0, -1 }, { 0, 1, 0 } }
for turn = 0, 3 do
	local spot, barrel = cannonAt(turn), barrels[turn]
	assert(isAt(spot, 16, 0, 0), "A turned part stays on its snap")
	assert(near(spot.back.x, barrel[1]) and near(spot.back.y, barrel[2]) and near(spot.back.z, barrel[3]))
	assert(near(spot.right.x, 1), "The mount keeps facing the snap")
	-- Right, up and back stay a proper set of axes, so the part is never mirrored.
	local r, u, b = spot.right, spot.up, spot.back
	assert(near(r.y * u.z - r.z * u.y, b.x) and near(r.z * u.x - r.x * u.z, b.y) and near(r.x * u.y - r.y * u.x, b.z))
end
assert(cannonAt(nil).back.z == 1, "A part without a turn sits as it always did")
local lifted = MechLayout.place({ { id = "JunkFrame" }, { id = "JunkThruster", parent = 1, snap = 5, turn = 1 } })
assert(isAt(lifted[2], 0, 0, 20), "A part on the back snap stays there when turned")

-- A part shown before it is added sits exactly where it ends up.
local shown = MechLayout.gridSpot("JunkFrame", { x = -1, y = 3, z = -1 }, 1, 3)
local added = table.clone(build)
table.insert(added, { id = "JunkFrame", cell = { x = -1, y = 3, z = -1 }, face = 1, turn = 3 })
local landed = MechLayout.place(added)[#added]
assert(isAt(shown, landed.position.x, landed.position.y, landed.position.z) and isAt(shown, 0, 40, 0))
assert(shown.back.x == landed.back.x and shown.up.z == landed.up.z)

-- Each cell holds one part: the cells the starter mech fills are taken, the one above its top frame is free.
local _, taken = MechLayout.cells(build)
assert(taken["1,0,0"] == 2 and taken["0,1,0"] == 4 and taken["0,0,0"] == 1, "The frames fill their cells")
assert(taken["0,2,0"] == 4 and taken["0,3,0"] == nil, "The cell above the top frame is free")
local _, cannonCells = MechLayout.gridSpot("JunkCannon", { x = 1, y = 1, z = 0 }, 4)
assert(#cannonCells == 4, "A 36-stud cannon takes four 10-stud cells")

-- A cannon reaches forward past the side it is on, so a frame in front of that side runs into it. One behind it doesn't.
local gunned: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "JunkCannon", cell = { x = 1, y = 0, z = 0 }, face = 4 },
}
local gunSpots = MechLayout.place(gunned)
assert(
	MechLayout.overlaps(gunned, gunSpots, "JunkFrame", (MechLayout.gridSpot("JunkFrame", { x = 1, y = 0, z = -2 }, 4)))
)
assert(
	not MechLayout.overlaps(
		gunned,
		gunSpots,
		"JunkFrame",
		(MechLayout.gridSpot("JunkFrame", { x = 1, y = 0, z = 3 }, 4))
	)
)
-- A spider leg next to a plain one on the same mech hangs in the air. Hover pads may, and equal legs never do.
assert(MechLayout.hanging(build, spots) == nil)
local mixed = table.clone(build)
mixed[8] = table.clone(build[8])
mixed[8].id = "JunkWheel"
local hangs = MechLayout.hanging(mixed, MechLayout.place(mixed))
assert(hangs and hangs > 5, "A wheel next to a long leg hangs in the air")
mixed[8].id = "JunkHoverPad"
assert(MechLayout.hanging(mixed, MechLayout.place(mixed)) == nil)
assert(MechLayout.grounded(build, spots) and not MechLayout.grounded(gunned, gunSpots))

-- A spider leg goes on any side of a mech and reaches out from there, with its tip on the ground.
local spider: BuildRules.Build = { { id = "JunkFrame" }, { id = "JunkFrame", parent = 1, snap = 1 } }
for snap = 2, 5 do
	table.insert(spider, { id = "JunkSpiderLeg", parent = 1, snap = snap })
end
local spiderSpots = MechLayout.place(spider)
assert(isAt(spiderSpots[3], -25, 0, 0) and isAt(spiderSpots[4], 25, 0, 0))
assert(isAt(spiderSpots[5], 0, 0, -25) and isAt(spiderSpots[6], 0, 0, 25))
local legSize = Parts.list.JunkSpiderLeg.size
local arch = LegSkin.SHAPES.SpiderLeg
for _, job in { "SpiderLeg", "ArchSpiderLeg" } do
	local shape = LegSkin.SHAPES[job]
	assert(shape.hip.x == -legSize[1] / 2 and shape.hip.y == 0, "The hip is where the leg is mounted")
	assert(shape.tip.x < legSize[1] / 2 and shape.tip.y == -legSize[2] / 2, "The tip is at the bottom of the block")
	assert(shape.knee.y > 5 and shape.knee.y < legSize[2] / 2, "The knee is above the hip")
	assert(shape.knee.x > shape.hip.x and shape.tip.x > shape.knee.x + 10, "The tip is far outside the knee")
end
-- The design doc has the knee of the arched leg 13.6 studs above its hip, and 6.6 on the hooked one.
assert(near(LegSkin.SHAPES.ArchSpiderLeg.knee.y, 13.6) and near(arch.knee.y, 6.6))
for index = 3, 6 do
	local spot = spiderSpots[index]
	assert(spot.up.y == 1, "A spider leg stands upright on every side")
	local tip = spot.position.x * spot.right.x + spot.position.z * spot.right.z + arch.tip.x
	assert(near(tip, 39), "A spider leg should reach away from the mech")
end
assert(#MechLayout.problems(spider) == 0 and near(MechLayout.bounds(spider, spiderSpots).y, -20))
for id in Parts.list do
	if Parts.jobs[id] == "SpiderLeg" or Parts.jobs[id] == "ArchSpiderLeg" then
		assert(Parts.list[id].mount == "Left" and Parts.list[id].size[1] == legSize[1], `{id} has another shape`)
	end
end
-- Justin picked "Both shapes in every rarity" on 2026-12-22, where only the looks differ: all but the names are the same.
for _, grade in Grades.names do
	local hooked, arched = Parts.list[`{grade}SpiderLeg`], Parts.list[`{grade}ArchSpiderLeg`]
	for _, one in { { hooked, arched }, { arched, hooked } } do
		for stat, value in one[1] do
			local other = one[2][stat]
			local same = value == other
			if typeof(value) == "table" then
				same = table.concat(value, " ") == table.concat(other, " ")
			end
			assert(same or stat == "name", `The {stat} of the two {grade} spider legs differs`)
		end
	end
end
-- The upper half bends with the thigh, the outer half with the shin.
local function pieces(job: string, expected: string, points: { { number } })
	for _, at in points do
		local found = LegSkin.pieceAt(LegSkin.SHAPES[job], at[1], at[2], at[3])
		assert(found == expected, `{table.concat(at, ", ")} is part of the {found} of a {job}, not the {expected}`)
	end
end
pieces("SpiderLeg", "Thigh", { { -15, 0, 0 }, { -8, 3, 0 } })
pieces("SpiderLeg", "Shin", { { 4, 6, 0 }, { 9, -8, 0 } })
pieces("SpiderLeg", "Foot", { { 13, -18, 0 } })
-- The caps of a knee and an ankle sit right on the joint, and turn with what hangs below it.
pieces("SpiderLeg", "Shin", { { -1, 6.6, 0 } })
pieces("ArchSpiderLeg", "Foot", { { 11.2, -6.499, 0 } })
pieces("ArchSpiderLeg", "Thigh", { { -15, 0, 0 }, { -6, 9, 0 }, { -4, 13, 0 } })
pieces("ArchSpiderLeg", "Shin", { { 6, 7, 0 }, { 11, -4, 0 } })
pieces("ArchSpiderLeg", "Foot", { { 12, -9, 0 }, { 14, -19, 0 } })
-- A plain leg stands with its knee bent forward. The front is -Z.
pieces("Leg", "Thigh", { { 0, 24, 0 }, { 0, 14, -3 }, { 0, 10, 3 } })
pieces("Leg", "Shin", { { 0, -1, -5 }, { 0, -8, 4 }, { 0, -16, 1 } })
pieces("Leg", "Foot", { { 0, -22, -6 }, { 0, -23, 6 } })
-- The guard over a knee moves with the shin, also when its middle is above the joint. The name of the mesh says so.
assert(LegSkin.pieceOf("Body_Accent.Shin") == "Shin" and LegSkin.pieceOf("Body_Hardware.Thigh") == "Thigh")
assert(LegSkin.pieceOf("Body_Primary.Foot") == "Foot")
assert(
	LegSkin.pieceOf("Body_Primary") == nil and LegSkin.pieceOf("Shin") == nil,
	"Only our own models have names like that"
)
assert(LegSkin.SHAPES.Leg.knee.z < -2, "A plain leg should stand with its knee bent forward")
pieces("ReverseLeg", "Thigh", { { 0, 24, 0 }, { 3, 12, 5 } })
pieces("ReverseLeg", "Shin", { { 0, -5, 3 }, { 0, -15, -3 } })
pieces("ReverseLeg", "Foot", { { 0, -22, -8 }, { 0, -22, 6 } })
pieces("QuadLeg", "Thigh", { { -20, 0, 0 }, { -11, 6, 4 } })
pieces("QuadLeg", "Shin", { { 6, 3, 0 }, { 11, -9, 4 } })
pieces("QuadLeg", "Foot", { { 14, -19, 5 } })

-- A quadruped leg joins the side of the mech at its hip, halfway up its block. The block is 40 out and 43 high,
-- so the hip is 21.5 studs over the ground.
local quad: BuildRules.Build = { { id = "JunkFrame" } }
for snap = 2, 5 do
	table.insert(quad, { id = "JunkQuadLeg", parent = 1, snap = snap })
end
local quadSpots = MechLayout.place(quad)
assert(isAt(quadSpots[2], -30, 0, 0) and isAt(quadSpots[3], 30, 0, 0))
assert(isAt(quadSpots[4], 0, 0, -30) and isAt(quadSpots[5], 0, 0, 30))
assert(#MechLayout.problems(quad) == 0 and near(MechLayout.bounds(quad, quadSpots).y, -21.5))
-- The joints of every bent leg fit its block: the hip is where it is mounted and the sole is at the bottom.
for job, shape in LegSkin.SHAPES do
	local part = Parts.list[`Junk{job}`]
	local half = { part.size[1] / 2, part.size[2] / 2, part.size[3] / 2 }
	if part.mount == "Left" then
		assert(near(shape.hip.x, -half[1]) and near(shape.hip.y, (part.mountHeight or 0) * half[2]), `{job}'s hip`)
	else
		assert(part.mount == "Top" and near(shape.hip.y, half[2]) and near(shape.hip.x, 0), `{job}'s hip`)
	end
	assert(
		near(shape.tip.y, -half[2])
			and shape.tip.x + (if shape.ankle and not shape.point then shape.width / 2 else 0) <= half[1]
	)
	for _, joint in { shape.hip, shape.knee, shape.ankle or shape.tip, shape.tip } do
		assert(math.abs(joint.x) <= half[1] and math.abs(joint.y) <= half[2] and math.abs(joint.z) <= half[3])
	end
end
-- A part that this version doesn't have, such as one from a newer version that was taken back, is left out, and the
-- player gets the rest of the mech. A build of nothing else, as a cheater can send one, isn't a build. Neither errors.
for at = 1, #StarterKit.build + 1 do
	local saved = table.clone(StarterKit.build)
	table.insert(saved, at, { id = "FutureCannon", cell = { x = 9, y = 9, z = 9 }, face = 1 })
	if at == 1 then
		saved[1].grid, saved[2] = saved[2].grid, table.clone(saved[2])
		saved[2].grid = nil
	end
	local loaded = assert(MechLayout.read(saved), "One unknown part keeps the player out")
	local whole = assert(MechLayout.read(StarterKit.build))
	assert(#loaded == #whole, `{#whole - #loaded} more parts are gone with the unknown one`)
end
assert(MechLayout.read({ { id = "x" } }) == nil)
assert(MechLayout.read({ { id = "x", cell = { x = 0, y = 0, z = 0 }, face = 1 } }) == nil)

-- A hollow ring an odd number of cells across can only sit half a cell off the middle, to one side or the other. A
-- mech saved on either side stays there, and one that was built far off comes to the middle once and stays.
local function ring(x0: number, z0: number): BuildRules.Build
	local made: BuildRules.Build = { { id = "JunkCube", cell = { x = x0, y = 0, z = z0 }, face = 1, grid = 10 } }
	for x = 0, 4 do
		for z = 0, 4 do
			if (x == 0 or x == 4 or z == 0 or z == 4) and x + z > 0 then
				table.insert(made, { id = "JunkCube", cell = { x = x0 + x, y = 0, z = z0 + z }, face = 1 })
			end
		end
	end
	return made
end
local function sitsAt(mech: BuildRules.Build): string
	local from, to = MechLayout.bounds(mech, MechLayout.place(mech))
	return `{from.x} {from.y} {from.z} to {to.x} {to.y} {to.z}`
end
for _, x in { -3, -2 } do
	for _, z in { -3, -2 } do
		local saved = ring(x, z)
		local loaded = assert(MechLayout.read(saved))
		assert(sitsAt(loaded) == sitsAt(saved), `a saved ring jumps from {sitsAt(saved)} to {sitsAt(loaded)}`)
	end
end
local once = assert(MechLayout.read(ring(7, -12)))
local from, to = MechLayout.bounds(once, MechLayout.place(once))
assert(
	math.abs(from.x + to.x) <= 10 and math.abs(from.z + to.z) <= 10,
	`the ring stayed off the middle, {sitsAt(once)}`
)
local twice = assert(MechLayout.read(once))
assert(sitsAt(twice) == sitsAt(once), `the ring moves again, from {sitsAt(once)} to {sitsAt(twice)}`)
print(
	"ok: bent legs, the starter mech's shape, size limit, reaching the ground, turns, overlaps and 2000 random builds"
)
