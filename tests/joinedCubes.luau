-- Runs the real MechAssembly and MechHealth on a mech whose cubes share blocks. Only the physics and the clock are
-- stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3
local function nothing() end

-- Lune has no physics, so blocks never move here.
roblox.implementMethod("BasePart", "SetNetworkOwner", nothing)
roblox.implementMethod("BasePart", "GetVelocityAtPosition", function()
	return Vector3.zero
end)
roblox.implementMethod("BasePart", "CanSetNetworkOwnership", function()
	return true
end)
roblox.implementMethod("Model", "PivotTo", function(model, to)
	local from = model.PrimaryPart.CFrame
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CFrame = to * from:ToObjectSpace(item.CFrame)
		end
	end
end)
roblox.implementMethod("Model", "GetPivot", function(model)
	return model.PrimaryPart.CFrame
end)
-- Lune doesn't say when something is destroyed, so `remove` does.
local leaving: { [any]: { () -> () } } = {}
roblox.implementProperty("Instance", "Destroying", function(item)
	return {
		Once = function(_, run: () -> ())
			leaving[item] = leaving[item] or {}
			table.insert(leaving[item], run)
		end,
	}
end, nothing)
local function remove(mech: any)
	for _, run in leaving[mech] do
		run()
	end
	mech:Destroy()
end

-- What waits for the end of the moment, as task.defer does.
local deferred: { () -> () } = {}
local function finishMoment()
	local now = deferred
	deferred = {}
	for _, run in now do
		run()
	end
end

-- What runs beside the game all the time, as task.spawn starts it. `pass` lets time go by in steps of 0.05 seconds.
local clock = 1000
local loops: { { run: thread, since: number, wakes: number } } = {}
local function resume(loop: any, passed: number?)
	local ok, wait = coroutine.resume(loop.run, passed)
	assert(ok, wait)
	loop.since, loop.wakes = clock, clock + (wait or math.huge)
end
local function pass(seconds: number)
	for _ = 1, math.round(seconds / 0.05) do
		clock += 0.05
		for _, loop in loops do
			if clock >= loop.wakes - 1e-6 then
				resume(loop, clock - loop.since)
			end
		end
	end
end

local world = Instance.new("Model")
-- Where a shot lands, and the blocks near it. A test says what they are.
local shot: any = nil
-- Where a ray really ends, for the tests that need more than one shot at one spot.
local aims = false
roblox.implementMethod("Model", "Raycast", function(_, from, way, params)
	if not aims then
		return shot
	end
	local best, first = 1, nil
	for _, mech in world:GetChildren() do
		for _, block in if mech:IsA("Model") then mech:GetChildren() else {} do
			if
				not block:IsA("BasePart")
				or not block:GetAttribute("Index")
				or table.find(params.FilterDescendantsInstances, mech)
				or table.find(params.FilterDescendantsInstances, block)
			then
				continue
			end
			local start = block.CFrame:PointToObjectSpace(from)
			local line, half = block.CFrame:VectorToObjectSpace(way), block.Size / 2
			local enter, leave = 0, best
			for _, axis in { "X", "Y", "Z" } do
				local at, step, wide = (start :: any)[axis], (line :: any)[axis], (half :: any)[axis]
				if math.abs(step) > 1e-9 then
					local one, two = (-wide - at) / step, (wide - at) / step
					enter, leave = math.max(enter, math.min(one, two)), math.min(leave, math.max(one, two))
				elseif math.abs(at) > wide then
					leave = -1
				end
			end
			if enter <= leave and enter < best then
				best, first = enter, block
			end
		end
	end
	return if first then { Position = from + way * best, Instance = first, Distance = way.Magnitude * best } else nil
end)
roblox.implementMethod("Model", "GetPartBoundsInRadius", function(_, at, radius)
	local found = {}
	for _, mech in world:GetChildren() do
		for _, block in if mech:IsA("Model") then mech:GetChildren() else {} do
			if block:IsA("BasePart") and block:GetAttribute("Index") then
				local spot = block.CFrame:PointToObjectSpace(at)
				local over = spot:Max(-block.Size / 2):Min(block.Size / 2) - spot
				if over.Magnitude <= radius then
					table.insert(found, block)
				end
			end
		end
	end
	return found
end)
-- A mortar or flak asks how big the other mechs are.
roblox.implementMethod("Model", "GetBoundingBox", function(model)
	return model.PrimaryPart.CFrame, Vector3.one * 100
end)
roblox.implementMethod("Model", "GetServerTimeNow", function()
	return 0
end)
local loaded: { [string]: any } = {}
local load: (path: string) -> any
local function folder(path: string)
	return setmetatable({
		FindFirstChild = function()
			return nil
		end,
	}, {
		__index = function(_, name: string)
			return { path = `{path}/{name}` }
		end,
	})
end
local services: { [string]: any } = {
	ReplicatedStorage = {
		Shared = folder("src/shared"),
		FindFirstChild = function()
			return nil
		end,
	},
	PhysicsService = { RegisterCollisionGroup = nothing, CollisionGroupSetCollidable = nothing },
	Debris = { AddItem = nothing },
	Players = { GetPlayerByUserId = nothing },
	RunService = {},
}
function load(path: string): any
	if loaded[path] == nil then
		local environment = {
			game = {
				GetService = function(_, name: string)
					return services[name]
				end,
			},
			script = { Parent = folder("src/server") },
			workspace = world,
			OverlapParams = {
				new = function()
					return {}
				end,
			},
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			os = {
				clock = function()
					return clock
				end,
			},
			task = {
				spawn = function(run: () -> ())
					local loop = { run = coroutine.create(run), since = clock, wakes = 0 }
					table.insert(loops, loop)
					resume(loop)
				end,
				delay = nothing,
				wait = coroutine.yield,
				defer = function(run: () -> ())
					table.insert(deferred, run)
				end,
			},
			require = function(module: any)
				return load(if type(module) == "string" then `src/shared/{string.sub(module, 3)}` else module.path)
			end,
			Random = {
				new = function()
					return {
						NextNumber = function()
							return 0.5
						end,
						NextUnitVector = function()
							return Vector3.yAxis
						end,
					}
				end,
			},
		}
		for _, name in { "CFrame", "Vector3", "Vector2", "Color3", "Enum", "Instance", "PhysicalProperties" } do
			environment[name] = roblox[name]
		end
		environment.Instance = {
			new = function(class: string)
				if class == "RemoteEvent" then
					return { FireClient = nothing }
				end
				local item = Instance.new(class)
				if class == "Part" then
					-- Lune doesn't keep these up to date. Only throws and pushes use them, and nothing moves here.
					item.Position = Vector3.zero
					item.AssemblyLinearVelocity, item.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
				end
				return item
			end,
		}
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end
loaded["src/server/Fights"] = { record = nothing }
loaded["src/shared/MechDrive"] = { tip = nothing }
loaded["src/server/Practice"] = {
	limit = function(_: any, _: any, path: any)
		return path
	end,
}

local MechAssembly, MechHealth = load("src/server/MechAssembly"), load("src/server/MechHealth")
local build = load("src/shared/LoadTestBuild")()
local Parts = load("src/shared/Parts")

local function spawnMech(): any
	local mech = MechAssembly.create(build, CFrame.new(300, 0, -200) * CFrame.Angles(0, math.rad(30), 0))
	mech:SetAttribute("Armed", true)
	mech.Parent = world
	MechHealth.add(mech, build, nothing)
	return mech
end
local function blocksOf(mech: any): { any }
	local blocks = {}
	for _, item in mech:GetChildren() do
		if item:IsA("BasePart") and item:GetAttribute("Index") then
			table.insert(blocks, item)
		end
	end
	return blocks
end
-- Every part that is still on the mech is in exactly one block, and each cube is inside its block.
local function covered(mech: any): { [number]: any }
	local found: { [number]: any } = {}
	for _, block in blocksOf(mech) do
		for _, box in MechHealth.boxes(block) do
			assert(not found[box.index], `Part {box.index} is in two blocks`)
			found[box.index] = block
			local at = block.CFrame:PointToObjectSpace(box.frame.Position)
			local room = (block.Size - box.size) / 2 + Vector3.one * 0.01
			assert(
				math.abs(at.X) <= room.X and math.abs(at.Y) <= room.Y and math.abs(at.Z) <= room.Z,
				`Part {box.index} is outside its block`
			)
		end
	end
	return found
end
local function count(list: { [number]: any }): number
	local total = 0
	for _ in list do
		total += 1
	end
	return total
end

local shooter = spawnMech()
local mech = spawnMech()
local whole = covered(mech)
assert(count(whole) == #build, "A part of the build is missing")
-- The benchmark held 60 frames per second with about a sixth of the blocks. A fifth leaves some room.
assert(#blocksOf(mech) <= #build / 5, `{#build} parts became {#blocksOf(mech)} blocks`)

-- The whole body takes every step as one piece: whatever shows of it hangs on the part that Walk moves, and only legs, wheels and
-- tracks don't. Also after a repair, below. A part with a model of its own moves by that model.
local function oneBody(mech: any): number
	local onBody = 0
	for _, block in blocksOf(mech) do
		local joint = block:FindFirstChild("SkinJoint")
		local on = (joint or block:FindFirstChildOfClass("WeldConstraint")).Part0
		if on.Name == "Mount" then
			on = on:FindFirstChildOfClass("WeldConstraint").Part0
		end
		local isGround = string.find(block.Name, "Leg")
			or string.find(block.Name, "Wheel")
			or string.find(block.Name, "Track")
		assert((on.Name == "Body") == not isGround, `{block.Name} hangs on {on.Name}`)
		onBody += if isGround then 0 else 1
	end
	return onBody
end
assert(oneBody(mech) > 10)
-- Hover pads float with the body, alone or next to legs. When they stayed behind, they came loose from the cubes over them.
for _, other in { "JunkHoverPad", "JunkLeg", "JunkWheel", "JunkTrack" } do
	local hovering = MechAssembly.create({
		{ id = "JunkFrame" },
		{ id = "JunkHoverPad", parent = 1, snap = 6 },
		{ id = other, parent = 1, snap = 2 },
		{ id = "JunkCannon", parent = 1, snap = 1 },
	}, CFrame.new(0, 100, 0))
	assert(oneBody(hovering) == if other == "JunkHoverPad" then 4 else 3, `A pad next to a {other}`)
	hovering:Destroy()
end

-- A shot breaks the cube it lands on, and nothing else in that block. A shot at the same spot then finds what is behind.
local shared, target
for _, block in blocksOf(mech) do
	if #MechHealth.boxes(block) > 6 then
		shared = block
		break
	end
end
for _, box in MechHealth.boxes(shared) do
	target = box
end
local health = Parts.list.JunkCube.health
assert(MechHealth.hit(shared, target.frame.Position, health / 2, shooter, "Shot") == health / 2)
assert(covered(mech)[target.index] == shared, "Half its health is not enough to break it")
MechHealth.hit(shared, target.frame.Position, health / 2, shooter, "Shot")
assert(shared.Parent == nil, "The block opens at once, so the next shot in the same moment can go through the hole")
local left = covered(mech)
assert(not left[target.index], "The cube broke off")
for _, item in world:GetChildren() do
	if item:IsA("BasePart") then
		assert(item.Size == Vector3.new(10, 10, 10), "What falls off is one cube")
		assert((item.CFrame.Position - target.frame.Position).Magnitude < 0.01, "It falls from where it was")
		assert(item.CollisionGroup == "Wrecks" and item:GetAttribute("Index") == nil, "Wrecks can't be hit")
	end
end
assert(MechHealth.hitPart(mech, target.index, 5, shooter, "Shot") == 0, "A lost part takes no more damage")

-- The HUD fills the shield's bar next to what the shield can take when full. Without the stronger of two shields that is
-- what the weaker one takes. A Junk shield takes 300, and the Forbidden one 55% more for its grade and 20% less for its
-- style.
local BuildEdit = load("src/shared/BuildEdit")
local twice = load("src/shared/StarterKit").build
for id, at in
	{
		JunkShield = { cell = { x = 0, y = 3, z = 0 }, face = 1 },
		ForbiddenShield = { cell = { x = -4, y = 0, z = 0 }, face = 3 },
	}
do
	twice = BuildEdit.add(twice, id, at)
end
local double = MechAssembly.create(twice, CFrame.new())
double:SetAttribute("Armed", true)
double.Parent = world
MechHealth.add(double, twice, nothing)
assert(double:GetAttribute("Shield") == 372 and double:GetAttribute("ShieldFull") == 372)
MechHealth.hitPart(double, 1, 372, shooter, "Shot")
assert(double:GetAttribute("Shield") == 0 and double:GetAttribute("ShieldFull") == 372, "A broken shield is no smaller")
for index, placed in twice do
	if placed.id == "ForbiddenShield" then
		MechHealth.hitPart(double, index, 1000, shooter, "Shot")
	end
end
assert(
	double.Parent and double:GetAttribute("ShieldFull") == 300,
	"The bar still counts the shield part that broke off"
)
double.Parent = nil

-- A repaired cube shares a block again, so a repaired mech costs no more to move than a new one.
local fixed = spawnMech()
local fresh = #blocksOf(fixed)
local hurt = 0
for index, placed in build do
	if placed.id == "JunkCube" and index % 9 == 0 then
		MechHealth.hitPart(fixed, index, health, shooter, "Shot")
		hurt += 1
	end
end
assert(hurt > 20 and count(covered(fixed)) < #build, "Cubes all over the mech broke off")
local rounds = 0
while MechHealth.condition(fixed) < 1 and rounds < 5000 do
	rounds += 1
	MechHealth.repair(fixed, 1, math.huge)
	covered(fixed)
end
assert(count(covered(fixed)) == #build, "Every part is back")
assert(#blocksOf(fixed) <= fresh * 1.25, `{fresh} blocks became {#blocksOf(fixed)} after the repair`)
oneBody(fixed)
finishMoment()
remove(fixed)

-- One blast that breaks many cubes works out how the mech moves once, not once for each cube.
local MechStats = load("src/shared/MechStats")
local realStats, worked = MechStats.of, 0
MechStats.of = function(...)
	worked += 1
	return realStats(...)
end
local blasted = spawnMech()
worked = 0
local power = blasted:GetAttribute("PowerLeft")
for index, placed in build do
	if placed.id == "JunkCube" and index % 20 == 0 then
		MechHealth.hitPart(blasted, index, health, shooter, "Shot")
	end
end
finishMoment()
assert(blasted:GetAttribute("PowerLeft") < power, "The blast broke cubes off")
assert(worked == 1, `The blast worked out how the mech moves {worked} times`)
local kept = {}
for index in build do
	kept[index] = covered(blasted)[index] ~= nil
end
assert(math.abs(blasted:GetAttribute("Speed") - realStats(build, kept).speed) < 1e-3, "Its speed fits what is left")
MechStats.of = realStats
remove(blasted)

-- Shoot the whole mech to pieces, part by part. No part is ever in two blocks, and the mech explodes in the end.
local fought = 0
while mech.Parent and fought < 2000 do
	fought += 1
	local alive = covered(mech)
	local indices = {}
	for index in alive do
		table.insert(indices, index)
	end
	local index = indices[math.random(#indices)]
	for _, box in MechHealth.boxes(alive[index]) do
		if box.index == index then
			MechHealth.hit(alive[index], box.frame.Position, 60, shooter, "Shot")
			break
		end
	end
end
assert(not mech.Parent, "The mech explodes in the end")

-- One shell that bursts on a big mech splits each block it reaches once, not once for every cube it breaks, which held
-- up the server for a tenth of a second and more.
do
	local Weapons = load("src/server/Weapons")
	local struck = spawnMech()
	-- Away from the other mechs of this test.
	struck:PivotTo(CFrame.new(-2000, 0, 0))
	local gunner = spawnMech()
	gunner:PivotTo(CFrame.new(2000, 0, 0))
	-- A launcher over the gunner's mech.
	local launcher = Instance.new("Part")
	launcher.Name = "ForbiddenLauncher"
	launcher.CFrame = gunner:GetPivot() * CFrame.new(0, 100, 0)
	launcher.Position = launcher.CFrame.Position
	launcher.Size = Vector3.one * 10
	launcher:SetAttribute("Index", 1000)
	launcher:SetAttribute("Reach", 180)
	launcher.Parent = gunner
	gunner:SetAttribute("Weapon", Parts.jobs.ForbiddenLauncher)
	-- As if the gunner's mech was built with it.
	gunner:SetAttribute("Kinds", Parts.jobs.ForbiddenLauncher)
	local before: { [any]: boolean } = {}
	for _, block in blocksOf(struck) do
		before[block] = true
	end
	local realSplit, splits = MechAssembly.split, 0
	MechAssembly.split = function(mech, parts, block, out)
		if mech == struck then
			assert(before[block], "A block that this blast had already split was split again")
			before[block] = nil
			splits += 1
		end
		return realSplit(mech, parts, block, out)
	end
	-- On top of the mech, where there are only cubes.
	local top = blocksOf(struck)[1]
	for _, block in blocksOf(struck) do
		top = if block.CFrame.Position.Y > top.CFrame.Position.Y then block else top
	end
	local at = top.CFrame.Position
	shot = { Position = at, Instance = blocksOf(struck)[1], Distance = 100 }
	local standing = count(covered(struck))
	Weapons.fire(gunner, at, 1)
	MechAssembly.split = realSplit
	assert(splits > 0 and count(covered(struck)) <= standing - 5, "The shell broke many cubes")
	finishMoment()
	remove(struck)
	remove(gunner)
end

-- A mech of many cubes loses as much to a shot as the shot has damage: a cannon goes on into the next cube with what it has
-- left, and a burst takes no more than four times its damage. Before, a cannon broke one cube with a shot for four, and a
-- burst did its damage to every cube again. The numbers are what Justin was shown on 2026-12-24.
do
	local Weapons, parts = load("src/server/Weapons"), load("src/shared/Parts")
	local cube = parts.list.JunkCube.health
	local function loses(id: string): number
		local struck, gunner = spawnMech(), spawnMech()
		struck:PivotTo(CFrame.new(-2000, 0, 0))
		gunner:PivotTo(CFrame.new(-1500, 0, 0))
		local gun = Instance.new("Part")
		gun.Name = id
		-- Level with the cubes, beside its own mech.
		gun.Size = Vector3.one
		gun.CFrame = CFrame.new(-1600, 25, 5)
		gun:SetAttribute("Index", 1000)
		gun.Parent = gunner
		gunner:SetAttribute("Weapon", parts.jobs[id])
		gunner:SetAttribute("Kinds", parts.jobs[id])
		local before = count(covered(struck))
		aims = true
		Weapons.fire(gunner, Vector3.new(-2000, 25, 5), 1)
		aims = false
		finishMoment()
		local lost = before - count(covered(struck))
		remove(struck)
		remove(gunner)
		return lost
	end
	local cannon, launcher = parts.list.JunkCannon.gun, parts.list.JunkLauncher.gun
	assert(loses("JunkMachineGun") == 0, "One bullet breaks no cube")
	local byCannon = loses("JunkCannon")
	assert(byCannon == cannon.damage // cube, `A cannon shot breaks {byCannon} cubes`)
	local byRailgun = loses("JunkRailgun")
	assert(byRailgun >= 6 and byRailgun <= 9, `A railgun shot breaks {byRailgun} cubes`)
	local byBurst = loses("JunkLauncher")
	assert(byBurst >= 4 and byBurst <= 4 * launcher.damage // cube, `A burst breaks {byBurst} cubes`)
end

-- A blast is quicker than hitting part after part, but breaks, drops and shields the same.
do
	-- A starter mech with shields, one with every cube it can have, and one whose cubes hang from each other in strings,
	-- so much falls off when one breaks.
	local stringy = table.clone(load("src/shared/StarterKit").build)
	local BuildRules, MechLayout = load("src/shared/BuildRules"), load("src/shared/MechLayout")
	local _, taken = MechLayout.cells(stringy)
	math.randomseed(7)
	local cell = { x = 0, y = 3, z = 0 }
	for _ = 1, 4000 do
		local face = math.random(1, 6)
		local out = MechLayout.faceOut(face)
		local next = { x = cell.x + out.x, y = cell.y + out.y, z = cell.z + out.z }
		local key = MechLayout.cellKey(next)
		local isInside = math.abs(next.x) <= 5 and next.y >= 3 and next.y <= 9 and math.abs(next.z) <= 5
		if isInside and not taken[key] and #stringy < BuildRules.MAX_PARTS / 2 then
			table.insert(stringy, { id = "JunkCube", cell = next, face = face })
			taken[key] = #stringy
			cell = next
		elseif math.random(1, 4) == 1 then
			local placed = stringy[math.random(1, #stringy)]
			cell = placed.cell or cell
		end
	end

	local parts = load("src/shared/Parts")
	local function seen(mech: any): string
		local alive = covered(mech)
		local bits = {}
		for index = 1, 400 do
			bits[index] = if alive[index] then "1" else "0"
		end
		return `{table.concat(bits)} {mech:GetAttribute("Shield")} {mech:GetAttribute("Hits")} {mech:GetAttribute(
			"PowerLeft"
		)} {mech:GetAttribute("Rebuilding")}`
	end
	for round, design in { twice, build, stringy, stringy, stringy } do
		local one, all = MechAssembly.create(design, CFrame.new()), MechAssembly.create(design, CFrame.new())
		for _, mech in { one, all } do
			mech:SetAttribute("Armed", true)
			mech.Parent = world
			MechHealth.add(mech, design, nothing)
		end
		math.randomseed(round)
		for wave = 1, 40 do
			if not one.Parent then
				break
			end
			local blast = {}
			for _ = 1, 30 do
				local index = math.random(1, #design)
				local amount = math.random(1, 2 * parts.list.JunkCube.health)
				if not one.Parent then
					break
				end
				local dealt, soaked = MechHealth.hitPart(one, index, amount, shooter, "Shot")
				local together, held = MechHealth.hitPart(all, index, amount, shooter, "Shot", nil, blast)
				assert(
					dealt == together and soaked == held,
					`Round {round}, wave {wave}: part {index} took less or more`
				)
			end
			MechHealth.settle(blast)
			assert((one.Parent == nil) == (all.Parent == nil), `Round {round}, wave {wave}: only one mech exploded`)
			if one.Parent then
				assert(seen(one) == seen(all), `Round {round}, wave {wave}: {seen(one)} and {seen(all)}`)
			end
		end
		finishMoment()
		for _, mech in { one, all } do
			if mech.Parent then
				remove(mech)
			end
		end
	end
end

-- A mech stands in the middle of its spot, also when its builder added everything on one side. Until 2026-12-24 it stood
-- by the middle of the grid, so a mech of the biggest size could stand inside a catwalk 64 studs away.
do
	local cells = {}
	for x = -2, 8, 2 do
		for z = -2, 8, 2 do
			table.insert(cells, { id = "JunkFrame", cell = { x = x, y = 0, z = z }, face = 1 })
		end
	end
	table.insert(cells, { id = "JunkLeg", cell = { x = 0, y = -1, z = 0 }, face = 2 })
	local ground = CFrame.new(300, 5, -200) * CFrame.Angles(0, math.rad(90), 0)
	local lopsided = MechAssembly.create(cells, ground)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, block in blocksOf(lopsided) do
		local at, half = ground:ToObjectSpace(block.CFrame), block.Size / 2
		low, high = low:Min(at.Position - half), high:Max(at.Position + half)
	end
	assert(math.abs(high.X - low.X - 120) < 0.1 and math.abs(high.Z - low.Z - 120) < 0.1, "It is as wide as can be")
	assert(high.X < 64 and low.X > -64 and high.Z < 64, `It stands {high.X} right, {-low.X} left, {high.Z} behind`)
	assert(low.Y > 0 and low.Y < 5, `Its feet are {low.Y} studs over the ground`)
end

-- In a fight a shield refills 10 seconds after the last hit and is full 5 seconds later. Another hit starts the wait
-- again. The mech's Shield attribute, which every screen reads, follows.
local atop = { cell = { x = 0, y = 3, z = 0 }, face = 1 }
local covering = load("src/shared/BuildEdit").add(load("src/shared/StarterKit").build, "JunkShield", atop)
local guarded = MechAssembly.create(covering, CFrame.new())
guarded:SetAttribute("Armed", true)
guarded.Parent = world
MechHealth.add(guarded, covering, nothing)
local function shieldLeft(): number
	return guarded:GetAttribute("Shield")
end
assert(shieldLeft() == 300)
MechHealth.hitPart(guarded, 1, 300, shooter, "Shot")
assert(shieldLeft() == 0, "The shield broke")
pass(9)
MechHealth.hitPart(guarded, 1, 1, shooter, "Shot")
pass(9.8)
assert(shieldLeft() == 0, "A hit starts the 10 seconds again")
pass(2.7)
assert(shieldLeft() > 100 and shieldLeft() < 200, `Half full after 12.5 seconds, not {shieldLeft()} of 300`)
MechHealth.hitPart(guarded, 1, 50, shooter, "Shot")
local after = shieldLeft()
pass(9.8)
assert(shieldLeft() == after, "A hit stops the refill")
pass(5.5)
assert(shieldLeft() == 300, "The shield is full again")
remove(guarded)

-- An unpainted block shows its kind by its color and its pattern. Paint changes the color and keeps the pattern, as
-- Justin approved on 2026-12-22, and a finish the player picks goes over it.
local PartBlock = load("src/shared/PartBlock")
local function look(id: string, coat: { number }?, finish: number?): (string, string)
	local block = PartBlock.create(id, 1, CFrame.new(), coat, finish)
	local c = block.Color
	return `{c.R} {c.G} {c.B}`, block.MaterialVariant
end
local seen: { [string]: string } = {}
local coat = { 1, 1, 1 }
local red = look("JunkCube", coat)
for _, id in { "JunkCube", "HeavyJunkCube", "LightJunkCube", "CompactJunkCube" } do
	local color, surface = look(id)
	assert(not seen[color] and not seen[surface], `{id} looks like {seen[color] or seen[surface]}`)
	seen[color], seen[surface] = id, id
	local painted, kept = look(id, coat)
	assert(painted == red and kept == surface, `{id} loses its paint or its pattern`)
	local _, covered = look(id, nil, 1)
	assert(covered == "", `{id} shows its pattern through a finish`)
end

print(
	`ok: {#build} parts in {#blocksOf(shooter)} blocks, single cubes that break out of them, a fight to the end, and a shield that refills`
)
