--!strict
-- The punching arms, against docs/DESIGN.md: how a punch moves, how arms take turns, and where they go on a mech.
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local BuildSummary = require("../src/shared/BuildSummary")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local Punch = require("../src/shared/Punch")
local Reload = require("../src/shared/Reload")
local StarterKit = require("../src/shared/StarterKit")

local function near(a: number, b: number, room: number?): boolean
	return math.abs(a - b) < (room or 1e-6)
end

-- Where the front of the fist is, measured from the shoulder: up and to the front.
local function fist(pose: Punch.Pose): (number, number)
	local angle, up, front = 0, 0, 0
	for _, bone in
		{
			{ pose.shoulder, Punch.UPPER },
			{ pose.elbow, Punch.FORE },
			{ pose.wrist, Punch.HAND + pose.out },
		}
	do
		angle += math.rad(bone[1])
		up -= math.cos(angle) * bone[2]
		front += math.sin(angle) * bone[2]
	end
	return up, front
end

-- A punch lands 0.3 seconds after it started, right on its target, however far away that is within its reach.
for _, distance in { 45, 60, 63, 70, 100 } do
	local up, front = fist(Punch.pose(0.3, 1, distance))
	assert(near(front, distance, 0.01) and near(up, 0, 0.01), `At {distance} studs the fist is at {front}, {up}`)
end
-- However close the target is, the elbow never bends past 100 degrees, where the forearm would go through the upper arm. The
-- fist then goes into the target, straight ahead of the shoulder.
for distance = 1, 100 do
	for step = 0, 100 do
		local pose = Punch.pose(step / 100, 1, distance)
		assert(pose.elbow <= 100, `At {distance} studs the elbow bends {pose.elbow} degrees`)
	end
	local up, front = fist(Punch.pose(0.3, 1, distance))
	assert(near(up, 0, 0.01) and front >= distance - 0.01, `At {distance} studs the fist is at {front}, {up}`)
end
-- It pulls back first, so the other player sees it coming.
local _, resting = fist(Punch.REST)
local _, wound = fist(Punch.pose(0.17, 1, 60))
local elbowBack = math.sin(math.rad(Punch.pose(0.17, 1, 60).shoulder))
assert(elbowBack < math.sin(math.rad(Punch.REST.shoulder)) and wound < 60 / 2, `{resting}, {wound}`)
-- It never jumps: no joint turns more than 25 degrees in a hundredth of a second, and it starts and ends at rest. A Jab
-- punches every 0.6 seconds, so it has to be back by then.
for _, cooldown in { 1, 0.6, 1.8 } do
	local before = Punch.pose(0, cooldown, 60)
	for step = 1, 200 do
		local pose = Punch.pose(step / 100, cooldown, 60)
		for _, joint in { "shoulder", "elbow", "wrist" } do
			local was, is = (before :: any)[joint], (pose :: any)[joint]
			assert(math.abs(is - was) <= 25, `The {joint} jumps from {was} to {is} at {step / 100} seconds`)
		end
		before = pose
	end
	assert(Punch.pose(cooldown, cooldown, 60).shoulder == Punch.REST.shoulder, "It isn't back for its next punch")
end
-- A device that hears of it 0.1 seconds late still shows it land on time.
assert(near(Punch.clock(0.2, 0.2), 0.3) and near(Punch.clock(0.1, 0.2), 0.15) and near(Punch.clock(0.5, 0.2), 0.6))

-- Arms take turns, and more than four add no damage: an arm punches once a second, so two throw 2 punches a second, four
-- throw 4, and eight still throw 4.
local fist = assert(Parts.list.JunkFist.gun)
local function punches(arms: number): number
	local readyAt: { number } = {}
	for arm = 1, arms do
		readyAt[arm] = 0
	end
	local nextPunch, count, last, closest = 0, 0, -math.huge, math.huge
	for step = 0, 599 do
		local now = 100 + step / 10
		for arm = 1, arms do
			if now >= readyAt[arm] and now >= nextPunch then
				local length = Reload.time(1, nil, 1 / Reload.crowd(arms, fist), false)
				readyAt[arm] = Reload.next(readyAt[arm], now, length)
				nextPunch = Reload.next(nextPunch, now, Reload.turn(2, arms, length))
				closest = math.min(closest, now - last)
				last = now
				count += 1
			end
		end
	end
	assert(arms == 1 or closest > 0.05, `Two of {arms} arms punch at once`)
	return count / 60
end
for arms, wanted in { [1] = 1, [2] = 2, [3] = 3, [4] = 4, [6] = 4, [8] = 4 } do
	assert(near(punches(arms), wanted, 0.15), `{arms} arms throw {punches(arms)} punches a second`)
end

-- On the side of a block an arm hangs down and faces forward, however it is turned, with its shoulder at the cell it was
-- put on. The left one is the mirror image of the right one.
local block: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = 5, z = 0 }, face = 1, grid = 10 } }
for turns = 0, 3 do
	local right, cells = MechLayout.gridSpot("JunkFist", { x = 1, y = 5, z = 0 }, 4, turns)
	local left = MechLayout.gridSpot("JunkFist", { x = -2, y = 5, z = 0 }, 3, turns)
	assert(right.back.z == 1 and right.up.y == 1 and right.right.x == 1, "The right arm doesn't hang straight")
	-- Upside down, and its own model turns it back up.
	assert(left.back.z == 1 and left.up.y == -1 and left.right.x == -1, "The left arm doesn't hang straight")
	assert(left.position.x == -right.position.x and left.position.y == right.position.y)
	assert(left.position.z == right.position.z)
	-- 24 studs wide, 76 high and 30 deep.
	assert(#cells == 2 * 8 * 3, `{#cells} cells`)
	-- The cell is 50 to 60 studs up and 0 to 10 back.
	local shoulder = Punch.JOINTS.shoulder
	assert(near(right.position.y + shoulder.y, 55, 5) and near(right.position.z + shoulder.z, 5, 5))
	assert(right.position.y - 76 / 2 < 55 - 60, "It doesn't hang down")
end

local owned = { JunkFist = 8, JunkFrame = 20 }
local spots = MechLayout.place(block)
local plan = BuildEdit.plan(block, spots, "JunkFist", { cell = { x = 1, y = 5, z = 0 }, face = 4 }, 0, true, owned)
assert(#plan == 2 and not plan[1].blocked and not plan[2].blocked, "With the mirror on, both arms go on at once")
assert(plan[2].spot.position.x == -plan[1].spot.position.x and plan[2].spot.position.y == plan[1].spot.position.y)
for _, face in { 1, 2, 5, 6 } do
	local out = MechLayout.faceOut(face)
	local cell = { x = 0, y = if out.y > 0 then 7 else 5 + out.y, z = if out.z < 0 then -2 else out.z }
	local step = BuildEdit.plan(block, spots, "JunkFist", { cell = cell, face = face }, 0, false, owned)[1]
	assert(step.blocked == "Fists go on the left or right side of a mech", `Side {face}: {step.blocked}`)
end

-- A mech saved with the small fists still loads. One in front of the mech has no place any more, so it goes to the side
-- nearest to where it was, and everything else stays where it was.
local saved = table.clone(StarterKit.build)
table.insert(saved, { id = "JunkFist", parent = 5, cell = { x = -1, y = -1, z = -4 }, face = 5 })
local loaded = assert(MechLayout.read(saved), "A mech with an old fist doesn't load")
assert(#loaded == #StarterKit.build + 1 and #MechLayout.problems(loaded) == 0, "The fist or a part of the mech is gone")
local function place(placed: BuildRules.Placed): string
	local at = placed.cell :: BuildRules.Cell
	return `{placed.id} {at.x} {at.y} {at.z}`
end
local there: { [string]: boolean } = {}
for _, placed in loaded do
	there[place(placed)] = true
	if placed.id == "JunkFist" then
		assert(placed.face == 3 or placed.face == 4, "The arm isn't on a side")
		assert((placed.cell :: BuildRules.Cell).z < 0, "The arm went to the back")
	end
end
for _, placed in StarterKit.build do
	assert(there[place(placed)], `The {placed.id} moved`)
end

-- The build screen counts four arms at full and any more at nothing: 150 damage a second each.
local tower: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = 0, z = 0 }, face = 1, grid = 10 } }
for level = 1, 26 do
	tower = BuildEdit.add(tower, "JunkFrame", { cell = { x = -1, y = level * 2, z = 0 }, face = 1 })
end
local last = 0
for arms = 1, 6 do
	local isRight = arms % 2 == 1
	local y = 8 * math.ceil(arms / 2) + 4
	tower = BuildEdit.add(
		tower,
		"JunkFist",
		{ cell = { x = if isRight then 1 else -2, y = y, z = 0 }, face = if isRight then 4 else 3 }
	)
	local summary = BuildSummary.of(tower, owned)
	last = summary.firepower
	assert(near(last, 150 * math.min(arms, 4), 0.01), `{arms} arms deal {last} damage a second`)
end
assert(Parts.list.JunkFist.gun and (Parts.list.JunkFist.gun :: Parts.Gun).range == 70, "A Junk arm reaches 70 studs")
print("ok: punches wind up, land on their target, take turns, and arms hang from the sides of a mech")
