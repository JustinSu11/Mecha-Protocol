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
local leaving: { [any]: () -> () } = {}
roblox.implementProperty("Instance", "Destroying", function(item)
	return {
		Once = function(_, run: () -> ())
			leaving[item] = run
		end,
	}
end, nothing)
local function remove(mech: any)
	leaving[mech]()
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
