--!strict
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Aim = require("../src/shared/Aim")
local BuildRules = require("../src/shared/BuildRules")
local Drift = require("../src/shared/Drift")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")

local drone, rivet = Parts.list.JunkDrone, Parts.list.JunkMachineGun
assert(drone.gun and rivet.gun and drone.gap == 14, "A drone floats 14 studs off its snap")
-- A drone has no blind spot. It pays with two thirds of a machine gun's damage, less range and little health.
-- Damage is in whole numbers.
assert(drone.gun.cooldown == rivet.gun.cooldown, "A drone fires as often as a machine gun")
assert(drone.gun.damage == math.round(rivet.gun.damage * 2 / 3), `A drone deals {drone.gun.damage} damage`)
assert(drone.gun.range < rivet.gun.range and drone.health == 183)
-- Only drones float, in every grade and by the same distance, so one fits where another was.
for id, part in Parts.list do
	assert(
		part.grade > 1 or part.kind ~= "Weapon" or Parts.first[id] == "JunkDrone" or part.health > 183,
		`{id} has less health`
	)
	assert(part.gap == (if Parts.jobs[id] == "Drone" then 14 else nil), id)
end

-- It floats that far off its snap, straight out, and still counts as joined on.
local build: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "JunkLeg", parent = 1, snap = 6 },
	{ id = "JunkDrone", parent = 1, snap = 3 },
	{ id = "JunkMachineGun", parent = 1, snap = 2 },
}
local owned = { JunkLeg = 1, JunkDrone = 1, JunkMachineGun = 1 }
local onGrid: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "JunkLeg", cell = { x = 0, y = -2, z = 0 }, face = 2 },
	{ id = "JunkDrone", cell = { x = 1, y = 0, z = 0 }, face = 4 },
	{ id = "JunkMachineGun", cell = { x = -2, y = 0, z = 0 }, face = 3 },
}
assert(#BuildRules.problems(onGrid, owned) == 0 and #MechLayout.problems(onGrid) == 0)
local spots = MechLayout.place(build)
local frame = Parts.list.JunkFrame
assert(spots[3].position.x == frame.size[1] / 2 + 14 + drone.size[2] / 2, "The drone isn't 14 studs off the frame")
assert(spots[3].position.y == 0 and spots[3].position.z == 0 and spots[3].back.z == 1, "The drone doesn't face ahead")
-- It aims all the way around, like every gun.
assert(Aim.reach("JunkDrone") == 180)
-- A drone alone is a way to deal damage.
table.remove(onGrid, 4)
assert(#BuildRules.problems(onGrid, owned) == 0)

-- It drifts around its spot without ever reaching its mech, and two drones don't move in step.
assert(Drift.MOST == 2.5, "A drone drifts up to 2.5 studs around its spot")
local apart = 0
for step = 0, 2000 do
	local x, y, z = Drift.offset(step / 20, 3)
	assert(math.sqrt(x * x + y * y + z * z) <= Drift.MOST + 1e-9, "A drone drifted too far")
	local otherX, otherY, otherZ = Drift.offset(step / 20, 4)
	apart = math.max(apart, math.abs(x - otherX) + math.abs(y - otherY) + math.abs(z - otherZ))
end
assert(apart > 1, "Two drones move in step")

-- It stays upright on a snap that is turned on its side, and never flips while the pilot looks around.
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local modules: { [string]: any } = {
	["./Aim"] = Aim,
	["./Drift"] = Drift,
	["./Parts"] = Parts,
	["./Styles"] = require("../src/shared/Styles"),
}
local Barrel = luau.load(fs.readFile("src/shared/Barrel.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		setmetatable = setmetatable,
		require = function(module)
			return modules[module]
		end,
	},
})()
local stands = CFrame.new(44, 80, -15) * CFrame.Angles(0, 0.7, -math.pi / 2)
local hasModel = true
local shrunk: number? = nil
local joint: any = {
	IsA = function()
		return true
	end,
	GetAttribute = function(): number?
		return shrunk
	end,
}
local floating: any = {
	Name = "JunkDrone",
	CFrame = stands,
	Size = Vector3.new(12, 12, 12),
	GetAttribute = function(_, name: string): number?
		return if name == "Reach" then 180 elseif name == "Index" then 3 else nil
	end,
	FindFirstChild = function(): any
		return if hasModel then joint else nil
	end,
}
for _, elevation in { -60, -5, 0, 5, 60 } do
	local last: any = nil
	for step = 0, 3600 do
		local yaw, rise = math.rad(step / 10), math.rad(elevation)
		local ray = Vector3.new(math.sin(yaw) * math.cos(rise), math.sin(rise), -math.cos(yaw) * math.cos(rise))
		local target = stands.Position + ray * 700
		local shown = stands * Barrel.facing(floating, target)
		assert(shown.LookVector:Dot(ray) > 0.9999, "A drone looks past its target")
		assert(shown.RightVector.Y < 1e-3 and shown.RightVector.Y > -1e-3 and shown.UpVector.Y > 0, "A drone tips over")
		assert(last == nil or shown.UpVector:Dot(last) > 0.9999, "A drone flips")
		last = shown.UpVector
		-- Its line starts at the muzzle that the model shows, and only there.
		local clock = step / 7
		local tip = Barrel.tip(floating, target, stands.Position, clock)
		local middle = stands * Barrel.adrift(floating, clock, Barrel.facing(floating, target))
		assert((tip - middle - ray * 6).Magnitude < 1e-2, "The line doesn't start at the muzzle")
	end
end
-- The model rides on the mech's body, so on a walk the line starts where the body has carried the muzzle.
local ahead = stands * Vector3.new(0, 0, -700)
local rested = stands:PointToObjectSpace(Barrel.tip(floating, ahead, stands.Position, 1))
local carried = CFrame.new(0, 3, 1) * stands * CFrame.Angles(0.05, 0, 0.1)
joint.Part0 = { CFrame = carried }
local walked = Barrel.tip(floating, ahead, stands.Position, 1)
assert((walked - carried * rested).Magnitude < 1e-2, "The line leaves the muzzle when the mech walks")
joint.Part0 = nil
-- A drone that is half as big has its muzzle half as far out.
shrunk = 0.5
local small = stands:PointToObjectSpace(Barrel.tip(floating, ahead, stands.Position, 1))
assert((rested - small - Vector3.new(0, 0, -3)).Magnitude < 1e-2, "The line of a smaller drone misses its muzzle")
shrunk = nil
hasModel = false
assert(Barrel.tip(floating, Vector3.zero, stands.Position, 1) == stands.Position, "A plain block doesn't drift")
floating.Name = "JunkCannon"
hasModel = true
-- A shot that the gun bends toward an enemy leaves the turned barrel, not the line of the aim.
local from = stands.Position
for _, off in { 0, 6, 11 } do
	local way = stands.Rotation * CFrame.Angles(0, math.rad(off), 0) * Vector3.new(0, 0, -1)
	local tip = Barrel.tip(floating, from + way * 430, from, 1)
	assert((tip - from - way * 6).Magnitude < 1e-2, "The line doesn't start at the turned barrel")
	joint.C0 = Barrel.facing(floating, from + way * 430)
	assert((Barrel.live(floating) - tip).Magnitude < 1e-2, "The model's muzzle is somewhere else")
end
floating.Name = "JunkScattergun"
-- All pellets of a scattergun leave the muzzle its model marks, also when that isn't in the middle of the block, such as
-- the Riot one's, 2.7 studs above it. They fan out up to 6 degrees around the aim.
local mark = {
	Position = Vector3.new(0, 2.7, -6),
	IsA = function()
		return true
	end,
}
joint.PrimaryPart = {
	FindFirstChild = function()
		return mark
	end,
}
floating.Position = from
local volley = {}
for index = 1, 8 do
	local fan = CFrame.Angles(0, 0, index * math.pi / 4) * CFrame.Angles(math.rad(6), 0, 0) * Vector3.new(0, 0, -300)
	volley[index] = { gun = floating, from = from, to = stands * fan }
end
local aim = Barrel.aims(volley)[floating]
local seen = stands * mark.Position
assert(
	(Barrel.tip(floating, aim, from, 1) - seen).Magnitude < 0.02,
	"The pellets don't leave the barrel that players see"
)
joint.PrimaryPart = nil
floating.Name = "JunkCannon"
assert(Barrel.adrift(floating, 1, CFrame.identity) == Vector3.zero)

-- It holds its fire toward a part that its barrel touches, and fires past it. A mounted gun still fires straight ahead.
local crowded: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "JunkLeg", parent = 1, snap = 6 },
	{ id = "JunkDrone", parent = 1, snap = 3 },
	{ id = "JunkRodHub", parent = 1, snap = 4 },
	{ id = "JunkShortRod", parent = 4, snap = 3 },
	{ id = "JunkMortar", parent = 5, snap = 1, turn = 1 },
	{ id = "JunkMachineGun", parent = 1, snap = 2 },
}
local blocks: { any } = {}
for index, spot in MechLayout.place(crowded) do
	local id, p, r, u, b = crowded[index].id, spot.position, spot.right, spot.up, spot.back
	local size = Parts.list[id].size
	blocks[index] = {
		Name = id,
		Position = Vector3.new(p.x, p.y, p.z),
		CFrame = CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z),
		Size = Vector3.new(size[1], size[2], size[3]),
		GetAttribute = function()
			return Aim.reach(id)
		end,
		IsA = function()
			return true
		end,
	}
end
local mech: any = {
	GetChildren = function()
		return blocks
	end,
}
local pilotDrone = blocks[3]
local nose = pilotDrone.Position + Vector3.new(0, 0, -6)
local mortar = blocks[6]
local touched = mortar.CFrame:PointToObjectSpace(nose)
local mortarSize = Parts.list.JunkMortar.size
assert(
	Aim.crosses(touched, Vector3.zero, Vector3.new(mortarSize[1], mortarSize[2], mortarSize[3]), true),
	"The mortar isn't at the nose"
)
assert(Barrel.muzzle(mech, pilotDrone, nose + Vector3.new(0, 0, -250)) == nil, "A drone fires into the mortar")
for _, way in { Vector3.new(250, 0, 0), Vector3.new(0, 250, 0), Vector3.new(0, 0, 250) } do
	assert(Barrel.muzzle(mech, pilotDrone, pilotDrone.Position + way), "A drone should fire past the mortar")
end
local fixed = blocks[7]
assert(Barrel.muzzle(mech, fixed, fixed.Position + fixed.CFrame.LookVector * 250), "A mounted gun is held back")
-- It turns a full circle, but holds its fire while its barrel would end inside the mech's own frame.
for _, way in { Vector3.new(0, 0, 250), Vector3.new(0, 250, 0), Vector3.new(0, 250, 250) } do
	assert(Barrel.muzzle(mech, fixed, fixed.Position + way), "A mounted gun can't aim up or behind it")
end
local frameAt = blocks[1].Position
assert(Barrel.muzzle(mech, fixed, frameAt) == nil, "A gun fires through the frame it is mounted on")
-- A mortar's shells leave upward, so the parts next to it don't hold it back.
assert(Barrel.muzzle(mech, mortar, mortar.Position + (blocks[5].Position - mortar.Position).Unit * 250))
-- A cannon on a single cube is long enough for its barrel to come out on the other side. It still doesn't fire through it.
local thin: { any } = {
	{ Name = "JunkCube", CFrame = CFrame.new(-11, 0, 0), Size = Vector3.new(10, 10, 10) },
	{ Name = "JunkCannon", Position = Vector3.zero, CFrame = CFrame.identity, Size = Vector3.new(12, 12, 36) },
}
for _, block in thin do
	block.GetAttribute, block.IsA = fixed.GetAttribute, fixed.IsA
end
local small: any = {
	GetChildren = function()
		return thin
	end,
}
assert(
	Barrel.muzzle(small, thin[2], Vector3.new(-900, 0, 0)) == nil,
	"A cannon fires through the cube it is mounted on"
)
assert(Barrel.muzzle(small, thin[2], Vector3.new(900, 0, 0)) and Barrel.muzzle(small, thin[2], Vector3.new(0, 0, 900)))
table.remove(blocks, 6)
assert(Barrel.muzzle(mech, pilotDrone, nose + Vector3.new(0, 0, -250)), "Nothing is in the way anymore")

-- The model stays clear of the parts next to it, whichever way it faces, and never leaves its spot by more than MOST.
local crowd: { any } = {}
local yard: any = {
	GetChildren = function()
		return crowd
	end,
}
local showing: number? = nil
local shownSkin: any = {
	GetAttribute = function(): number?
		return showing
	end,
}
local function box(id: string, at: any): any
	local size = Parts.list[id].size
	return {
		Name = id,
		CFrame = stands * at,
		Size = Vector3.new(size[1], size[2], size[3]),
		Parent = yard,
		IsA = function()
			return true
		end,
		GetAttribute = function(_, name: string): number
			return if name == "Reach" then 180 else 5
		end,
		-- The model of a drone, with the size it shows on this device.
		FindFirstChild = function(_, name: string): any
			return if name == "Skin" and id == "JunkDrone" then shownSkin else nil
		end,
	}
end
local OUTLINE = { { -6, 1.28 }, { -5, 4.85 }, { -1.25, 8.18 }, { -0.22, 8.18 }, { 5.82, 5.95 }, { 6, 0.55 } }
-- How far the turning drone sticks out along `way`, in the space of its block, measured from points on its outline.
local function edge(facing: any, way: any): number
	local most = -math.huge
	for _, corner in OUTLINE do
		for turn = 0, 35 do
			local angle = math.rad(turn * 10)
			local point = facing * Vector3.new(math.cos(angle) * corner[2], corner[1], math.sin(angle) * corner[2])
			most = math.max(most, point:Dot(way))
		end
	end
	return most
end
local mortarHalf = Vector3.new(table.unpack(Parts.list.JunkMortar.size)) / 2
-- A part next to the drone. It is a mortar unless it has an `id`.
type Side = { way: any, half: number, id: string? }
local sides: { Side } = {
	{ way = Vector3.new(1, 0, 0), half = mortarHalf.X },
	{ way = Vector3.new(-1, 0, 0), half = mortarHalf.X },
	{ way = Vector3.new(0, 1, 0), half = mortarHalf.Y },
	{ way = Vector3.new(0, -1, 0), half = mortarHalf.Y },
	{ way = Vector3.new(0, 0, 1), half = mortarHalf.Z },
	{ way = Vector3.new(0, 0, -1), half = mortarHalf.Z },
}
local clock = 0
-- Runs `try` with the drone facing many ways, a few seconds apart.
local function everyWay(drone: any, try: (facing: any, clock: number) -> ())
	for pitch = -80, 80, 20 do
		for yaw = 0, 330, 30 do
			clock += 1.7
			local turned = CFrame.Angles(0, math.rad(yaw), 0) * CFrame.Angles(math.rad(pitch), 0, 0)
			local target = stands.Position + turned.LookVector * 700
			try(Barrel.facing(drone, target), clock)
		end
	end
end
local self = box("JunkDrone", CFrame.new())
for _, side in sides do
	crowd = { self, box("JunkMortar", CFrame.new(side.way * (6 + side.half))) }
	everyWay(self, function(facing, at)
		local drift = Barrel.adrift(self, at, facing)
		assert(drift.Magnitude <= Drift.MOST + 1e-3, "It left its spot")
		local sticks = edge(facing, side.way) * Barrel.size(self, at)
		assert(drift:Dot(side.way) + sticks < 6, `It touches the part at {side.way}`)
	end)
	-- Two drones side by side each keep to their half.
	local twin = box("SalvageDrone", CFrame.new(side.way * 12))
	crowd = { self, twin }
	everyWay(self, function(facing, at)
		local drift, other = Barrel.adrift(self, at, facing), Barrel.adrift(twin, at, facing)
		assert(drift:Dot(side.way) + edge(facing, side.way) < 6, "It touches the other drone")
		assert(-other:Dot(side.way) + edge(facing, -side.way) < 6, "The other drone touches it")
	end)
end
-- It also stays clear while it turns from one target to the next, and leaves a mortar a stud to turn in.
local upright, swings = math.huge, 0
for _, side in sides do
	crowd = { self, box("JunkMortar", CFrame.new(side.way * (6 + side.half))) }
	local wall = if math.abs(side.way.Y) > 0.5 then 6 else 5
	local at: any = nil
	everyWay(self, function(facing, moment)
		local goal = facing + Barrel.adrift(self, moment, facing)
		at = at or goal
		for _ = 1, 4 do
			local before = at:Lerp(goal, 0.31)
			at = Barrel.cleared(self, moment, before)
			swings += if (at.Position - before.Position).Magnitude > 1e-3 then 1 else 0
			upright = math.min(upright, (at - at.Position).LookVector:Dot((before - before.Position).LookVector))
			assert(at.Position.Magnitude <= Drift.MOST + 1e-3, "It left its spot while turning")
			local sticks = edge(at - at.Position, side.way)
			local out = at.Position:Dot(side.way) + sticks * Barrel.size(self, moment)
			assert(out < wall, `It touches the part at {side.way} while turning`)
			-- It leans away from a mortar as far as at its full size. Being smaller doesn't let it drift closer.
			local full = at.Position:Dot(side.way) + sticks
			assert(full < math.max(wall, sticks - Drift.MOST) + 1e-3, `It drifts too close to the part at {side.way}`)
		end
		-- Once it faces its target, it is where its shots start.
		local there = Barrel.cleared(self, moment, goal)
		assert((there.Position - goal.Position).Magnitude < 1e-3, "Its shot starts next to its muzzle")
	end)
end
assert(swings > 0, "No pose between two targets needed a correction, so this tests nothing")
assert(upright > 0.9999, "Moving a drone clear turned it")
-- Squeezed between two parts, its model shrinks until it clears both, also while it turns, and keeps that size.
-- Also gives the least room that was left to a part, in studs.
local function isSqueezed(pair: { Side }, gaps: { number }): (number, number)
	local spare = math.huge
	crowd = { self }
	for index, side in pair do
		table.insert(crowd, box(side.id or "JunkMortar", CFrame.new(side.way * (6 + gaps[index] + side.half))))
	end
	clock += 5
	local size, at = Barrel.size(self, clock), nil :: any
	everyWay(self, function(facing, moment)
		assert(Barrel.size(self, moment) == size, "A squeezed drone changes its size while it turns")
		local goal = facing + Barrel.adrift(self, moment, facing)
		at = at or goal
		for _ = 1, 4 do
			at = Barrel.cleared(self, moment, at:Lerp(goal, 0.31))
			assert(at.Position.Magnitude <= Drift.MOST + 1e-3, "It left its spot while it was squeezed")
			for index, side in pair do
				local wall = gaps[index] + (if side.id or math.abs(side.way.Y) > 0.5 then 6 else 5)
				local out = at.Position:Dot(side.way) + edge(at - at.Position, side.way) * size
				assert(out < wall, `A squeezed drone touches the part at {side.way}`)
				spare = math.min(spare, wall - out)
			end
		end
		at = Barrel.cleared(self, moment, goal)
		assert((at.Position - goal.Position).Magnitude < 1e-3, "The shot of a squeezed drone starts next to its muzzle")
	end)
	return size, spare
end
-- In studs. The poses tried above only come close to the tightest one.
local MOST_SPARE = 1.5
for index = 1, 5, 2 do
	local pair = { sides[index], sides[index + 1] }
	local tight, spare = isSqueezed(pair, { 0, 0 })
	local loose = isSqueezed(pair, { 0, 3 })
	-- It shrinks to about half where they stand against its block, and only as far as it has to.
	assert(tight > 0.45 and tight < 1, `A drone between two mortars is {tight} big`)
	assert(spare < MOST_SPARE, `A drone between two mortars could be bigger: {spare} studs are free`)
	assert(loose > tight and loose < 1, `A drone with a little more room is {loose} big`)
	assert(isSqueezed(pair, { 5, 5 }) == 1, "A drone with enough room is smaller")
end
assert(isSqueezed(sides, { 0, 0, 0, 0, 0, 0 }) > 0.47, "A drone that is boxed in is too small")
-- Parts can sit half a cell over, so two mortars can come a stud closer than its block is wide, see this build.
local close: BuildRules.Build = {
	{ id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1 },
	{ id = "JunkCube", cell = { x = 0, y = 0, z = -1 }, face = 1 },
	{ id = "JunkCube", cell = { x = 0, y = 0, z = 1 }, face = 1 },
	{ id = "JunkCube", cell = { x = 0, y = 0, z = -2 }, face = 1 },
	{ id = "JunkCube", cell = { x = 0, y = 0, z = 2 }, face = 1 },
	{ id = "JunkDrone", cell = { x = 0, y = 1, z = 0 }, face = 1 },
	{ id = "JunkMortar", cell = { x = -1, y = 1, z = -1 }, face = 1, half = 1 },
	{ id = "JunkMortar", cell = { x = -1, y = 1, z = 2 }, face = 1, half = 1 },
	{ id = "JunkLeg", cell = { x = 0, y = -1, z = 0 }, face = 2 },
}
assert(#MechLayout.problems(close) == 0, "The build with two mortars right next to a drone isn't valid any more")
local closeSpots = MechLayout.place(close)
local nearest = math.abs(closeSpots[7].position.z - closeSpots[6].position.z) - Parts.list.JunkMortar.size[3] / 2
assert(nearest == 5, `The mortars of this build are {nearest} studs from the middle of the drone, not 5`)
local least = isSqueezed({ sides[5], sides[6] }, { nearest - 6, nearest - 6 })
assert(least > 1 / 3 and least < 0.47, `A drone right between two mortars is {least} big`)
-- Between two mortars it stays in the middle, but only on that axis.
crowd = { self, box("JunkMortar", CFrame.new(0, 0, 16)), box("JunkMortar", CFrame.new(0, 0, -16)) }
clock += 5
local strays = 0
everyWay(self, function(facing, moment)
	local drift = Barrel.adrift(self, moment, facing)
	assert(math.abs(drift.Z) < 1e-3, "A drone between two mortars drifts toward one of them")
	strays = math.max(strays, math.abs(drift.X), math.abs(drift.Y))
end)
assert(strays > 1, "A drone between two mortars doesn't float any more")
-- When one of the two breaks off, the drone grows back and leans away from the other one step by step, without a jump.
-- The other mortar is at Z 16, so its armor turns up to 5 studs from the middle of the drone's block.
local kept = box("JunkMortar", CFrame.new(0, 0, 16))
crowd = { self, kept, box("JunkMortar", CFrame.new(0, 0, -16)) }
clock += 5
local small = Barrel.size(self, clock)
local facing = Barrel.facing(self, stands * Vector3.new(0, 0, -700))
local pose = Barrel.cleared(self, clock, facing + Barrel.adrift(self, clock, facing))
showing = small
crowd = { self, kept }
clock += 5
local grown = Barrel.size(self, clock)
assert(grown > small + 0.2, `A drone next to one mortar is {grown} big, between two {small}`)
local FRAME, MOST_STEP = 1 / 60, 0.6
local steps = 0
for _ = 1, 240 do
	clock += FRAME
	local shown = Barrel.grow(showing or 1, grown, FRAME)
	assert(shown >= (showing or 1) and shown - (showing or 1) < 0.05, "It grows back in one jump")
	showing = if shown < 1 then shown else nil
	local goal = facing + Barrel.adrift(self, clock, facing)
	local next = Barrel.cleared(self, clock, pose:Lerp(goal, 1 - math.exp(-12 * FRAME)))
	steps = math.max(steps, (next.Position - pose.Position).Magnitude)
	pose = next
	local out = pose.Position:Dot(Vector3.new(0, 0, 1)) + edge(pose - pose.Position, Vector3.new(0, 0, 1)) * shown
	assert(out < 5, `A drone that grows back touches the other mortar: {out}`)
end
assert(steps < MOST_STEP, `A drone jumped {steps} studs in one frame when a mortar beside it broke off`)
assert(showing == grown, `It didn't finish growing back: {showing}`)
showing = nil
-- It shrinks at once when a part comes back, so it never touches one.
assert(Barrel.grow(1, 0.5, FRAME) == 0.5)
-- Between a mortar and a part that doesn't turn.
local frame: Side = { way = Vector3.new(-1, 0, 0), half = 10, id = "JunkFrame" }
local mixed, mixedSpare = isSqueezed({ sides[1], frame }, { 0, 0 })
assert(mixed > 0.45 and mixed < 1, `A drone between a mortar and a frame is {mixed} big`)
assert(mixedSpare < MOST_SPARE, `A drone between a mortar and a frame could be bigger: {mixedSpare} studs are free`)
-- With a part on one side only, it leans away and keeps its size. Next to a mortar that turns that isn't enough.
assert(isSqueezed({ sides[3] }, { 0 }) == 1, "A drone with one neighbor is smaller")
for _, index in { 1, 2, 5, 6 } do
	local size, spare = isSqueezed({ sides[index] }, { 0 })
	assert(size > 0.45 and size < 1, `A drone right next to a mortar is {size} big`)
	assert(spare < MOST_SPARE, `A drone right next to a mortar could be bigger: {spare} studs are free`)
	assert(isSqueezed({ sides[index] }, { 2 }) == 1, "A drone with some room to a mortar is smaller")
end
-- In a corner it would have to lean out further than it may, so it leans out as far as it can.
crowd = { self }
table.insert(crowd, box("JunkMortar", CFrame.new(6 + mortarHalf.X, 0, 0)))
table.insert(crowd, box("JunkMortar", CFrame.new(0, 0, 6 + mortarHalf.Z)))
everyWay(self, function(facing, at)
	local drift = Barrel.adrift(self, at, facing)
	assert(drift.Magnitude <= Drift.MOST + 1e-3, "It left its spot")
	assert(drift.X + edge(facing, Vector3.new(1, 0, 0)) < 6.8 and drift.Z + edge(facing, Vector3.new(0, 0, 1)) < 6.8)
end)
-- A part that is far enough away changes nothing.
crowd = { self, box("JunkMortar", CFrame.new(20 + mortarHalf.X, 0, 0)) }
clock += 5
local freely = Vector3.new(Drift.offset(clock, 5))
assert((Barrel.adrift(self, clock, CFrame.new()) - freely).Magnitude < 1e-4, "A distant part held it back")
print("ok: drones float off their snap, aim all the way around and drift")
