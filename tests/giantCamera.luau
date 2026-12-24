--!nocheck
-- What the pilot of a mech sees on the way out of its bay, with the real camera in the real bay. A mech can be 330 studs tall
-- since 2026-12-24, and the beams of the roof are at 394. In Studio its pilot barely saw the mech, and after a minute the
-- screen was black. Then the back of the bay's number covered most of it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CameraFrame = require("../src/shared/CameraFrame")
local DockPlan = require("../src/shared/DockPlan")
local GiantBayKit = require("../.lune/giantBayKit")
local MechSize = require("../src/shared/MechSize")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local FRAME = 1 / 20
-- In studs per second.
local SPEED = 45
-- Distances from the middle of the arena, in studs.
local ARENA = GiantBayKit.plan.ARENA
local DOOR, DOCK, PLATFORM = ARENA + 373, ARENA + 968, ARENA + 184
local HALF_VIEW = math.tan(math.rad(70 / 2))

local turn, ring, dock, lock = GiantBayKit.build(1)
-- Straight ahead, so the bay's axes are the world's.
for _, part in ring:GetDescendants() do
	if part:IsA("BasePart") then
		part.CFrame = turn:Inverse() * part.CFrame
	end
end
turn = CFrame.new()
local solids = GiantBayKit.solids(turn, ring, dock, false)
local tagged = {}
for _, part in ring:GetDescendants() do
	if part:HasTag("Overhead") then
		table.insert(tagged, part)
	end
end
assert(#tagged > 15, `Only {#tagged} parts hang over the bay`)
-- What stands behind the mech in its dock, with the number of the bay, which isn't solid.
local behind, backdrop = {}, {}
for _, part in dock:GetDescendants() do
	if part:HasTag("BehindMech") then
		table.insert(behind, part)
		table.insert(backdrop, GiantBayKit.boxOf(turn, part))
	end
end
assert(#behind > 2, "The spine of the dock isn't marked")

-- How far a ball gets along `line` before it touches the box, or nothing. One that starts inside doesn't touch it, as in
-- Roblox.
local function cast(box, from, radius: number, line): number?
	local enter, leave = -math.huge, math.huge
	for _, axis in { "X", "Y", "Z" } do
		local low, high = box.low[axis] - radius, box.high[axis] + radius
		if math.abs(line[axis]) < 1e-9 then
			if from[axis] <= low or from[axis] >= high then
				return nil
			end
		else
			local a, b = (low - from[axis]) / line[axis], (high - from[axis]) / line[axis]
			enter, leave = math.max(enter, math.min(a, b)), math.min(leave, math.max(a, b))
		end
	end
	return if enter < leave and enter >= 0 and enter <= 1 then enter * line.Magnitude else nil
end
-- What `sees` lets through, the ball does too.
local function nearest(from, radius: number, line, sees: (any) -> boolean, boxes): (number?, any)
	local best, hit = nil, nil
	for _, box in boxes or solids do
		if sees(box.part) then
			local distance = cast(box, from, radius, line)
			if distance and (not best or distance < best) then
				best, hit = distance, box.part
			end
		end
	end
	return best, hit
end

local hidden: { [any]: number } = {}
local function isVisible(part): boolean
	return (hidden[part] or 0) < 1
end

local clock = 0
local camera = { CameraType = "Custom" }
local step: (number) -> ()
local world
world = {
	CurrentCamera = camera,
	FindFirstChild = function() end,
	Spherecast = function(_, from, radius, line, params)
		local ignored = {}
		for _, item in params.FilterDescendantsInstances do
			ignored[item.real or item] = true
		end
		local distance = nearest(from, radius, line, function(part)
			return not ignored[part]
		end)
		return distance and { Distance = distance }
	end,
	Raycast = function(_, from, line, params)
		local wanted = {}
		for _, item in params.FilterDescendantsInstances do
			wanted[item.real] = true
		end
		return nearest(from, 0, line, function(part)
			return wanted[part]
		end)
	end,
}
-- Lune's parts don't have the transparency that a device gives them.
local function standsFor(parts)
	local stands = {}
	for _, part in parts do
		table.insert(
			stands,
			setmetatable({ real = part }, {
				__index = function(_, key)
					if key == "IsA" then
						return function()
							return true
						end
					end
					return if key == "Position" then part.CFrame.Position else part[key]
				end,
				__newindex = function(_, key, value)
					assert(key == "LocalTransparencyModifier")
					hidden[part] = value
				end,
			})
		)
	end
	return stands
end
local stands = { Overhead = standsFor(tagged), BehindMech = standsFor(behind) }
local services = {
	CollectionService = {
		GetTagged = function(_, tag)
			return stands[tag] or {}
		end,
	},
	Players = {
		LocalPlayer = {},
		GetPlayers = function()
			return {}
		end,
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return {
				WaitForChild = function(_, name)
					return name
				end,
			}
		end,
	},
	RunService = {
		BindToRenderStep = function(_, _, _, action)
			step = action
		end,
	},
	StarterPlayer = {},
	UserInputService = {},
}
local modules = {
	CameraBoom = require("../src/shared/CameraBoom"),
	CameraFrame = CameraFrame,
	LiftView = { ground = {} },
	MechSize = MechSize,
	MouseAim = {},
	MouseLock = {
		isHeld = function()
			return false
		end,
	},
}
local environment = {
	game = {
		GetService = function(_, name)
			return services[name]
		end,
	},
	workspace = world,
	script = {
		Parent = {
			WaitForChild = function(_, name)
				return name
			end,
		},
	},
	require = function(name)
		return modules[name]
	end,
	Enum = {
		CameraType = { Custom = "Custom", Scriptable = "Scriptable" },
		RenderPriority = { Camera = { Value = 200 } },
		RaycastFilterType = { Exclude = "Exclude", Include = "Include" },
	},
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	CFrame = CFrame,
	Vector2 = roblox.Vector2,
	Vector3 = Vector3,
	os = {
		clock = function()
			return clock
		end,
	},
	task = { delay = function() end, spawn = function() end },
}
local function run(file: string)
	return luau.load(luau.compile(fs.readFile(file)), { debugName = file, environment = environment })()
end
modules.Overhead = run("src/client/Overhead.luau")
local MechCamera = run("src/client/MechCamera.luau")

-- The leaves of the door, where they hang and where they are now.
local leaves = {}
for _, box in solids do
	local index = box.part:GetAttribute("Leaf")
	if index then
		table.insert(leaves, { box = box, index = index, home = box.part.CFrame, low = box.low, high = box.high })
	end
end
local function moveDoor(shut: number)
	for _, leaf in leaves do
		local drop = Vector3.new(0, DockPlan.leafDrop(leaf.index, #leaves, leaf.box.part.Size.Y, shut), 0)
		leaf.box.part.CFrame = leaf.home - drop
		leaf.box.low, leaf.box.high = leaf.low - drop, leaf.high - drop
	end
end

for _, size in
	{
		Vector3.new(80, 110, 58),
		Vector3.new(120, 120, 120),
		Vector3.new(200, 200, 200),
		Vector3.new(328, 202, 320),
		Vector3.new(304, 330, 80),
		Vector3.new(330, 330, 330),
	}
do
	local name = `{size.X} x {size.Y} x {size.Z}`
	local at = Vector3.new(0, 2 + size.Y / 2, DOCK)
	local mech = {
		IsA = function()
			return true
		end,
		GetAttribute = function()
			return math.max(size.X, size.Y, size.Z)
		end,
	}
	local root = {
		Parent = mech,
		IsDescendantOf = function()
			return true
		end,
	}
	mech.GetBoundingBox = function()
		return CFrame.new(root.Position), size
	end
	local near, far = CameraFrame.range(MechSize.beyond(mech))
	local start = CameraFrame.start(size.Y, near, far)
	local look = Vector3.new(0, -math.sin(CameraFrame.TILT), -math.cos(CameraFrame.TILT))

	-- One frame of the game: Roblox's camera stands behind the mech, in front of the first thing in its way, and then ours
	-- moves it. Returns where the camera is, how far down the screen the top of the mech is, and what covers it.
	local function draw(speed: number)
		clock += FRAME
		at -= Vector3.new(0, 0, speed * FRAME)
		root.Position, root.AssemblyLinearVelocity = at, Vector3.new(0, 0, -speed)
		local clear = nearest(at, 1, look * -start, isVisible)
		camera.CFrame = CFrame.lookAlong(at - look * (clear or start), look)
		step(FRAME)
		local eye = camera.CFrame.Position
		local top = at + Vector3.new(0, size.Y / 2, 0)
		local seen = camera.CFrame:PointToObjectSpace(top)
		local down = if seen.Z < 0 then 0.5 - seen.Y / -seen.Z / HALF_VIEW / 2 else math.huge
		local _, cover = nearest(eye, 0, (top - eye) * 0.99, isVisible)
		return eye, down, cover
	end
	local function check(eye, down: number, cover, where: string)
		for _, x in { -0.4, 0, 0.4 } do
			for _, y in { -0.4, 0, 0.4 } do
				local line = at + Vector3.new(x * size.X, y * size.Y, size.Z / 2) - eye
				local _, back = nearest(eye, 0, line, isVisible, backdrop)
				assert(not back, `{back and back.Name} covers a mech of {name} {where}`)
			end
		end
		assert(not cover, `{cover and cover:GetFullName()} covers a mech of {name} {where}`)
		assert(down > 0.5 and down < 0.9, `The top of a mech of {name} is {down} down the screen {where}`)
		for _, box in solids do
			local isInside = eye.X > box.low.X
				and eye.X < box.high.X
				and eye.Y > box.low.Y
				and eye.Y < box.high.Y
				and eye.Z > box.low.Z
				and eye.Z < box.high.Z
			assert(not (isInside and isVisible(box.part)), `The camera is in {box.part.Name} {where}, with {name}`)
		end
	end

	moveDoor(0)
	camera.CameraSubject = root
	root.Position = at
	MechCamera.follow(mech, root)
	for _ = 1, 30 do
		draw(0)
	end
	local waiting, waitingDown, waitingCover = draw(0)
	check(waiting, waitingDown, waitingCover, "in its dock")
	while at.Z > PLATFORM do
		local eye, down, cover = draw(SPEED)
		check(eye, down, cover, `{math.floor(DOCK - at.Z)} studs from its dock`)
	end
	local isOpen = false
	for _, part in tagged do
		isOpen = isOpen or not isVisible(part)
	end
	assert(isOpen == (size.Y >= 200), `The roof over a mech of {name} is {if isOpen then "away" else "there"}`)

	-- The door closes behind it in 2 seconds. Then the camera is in the airlock too.
	for frame = 1, 60 do
		moveDoor(frame / 60)
		draw(0)
	end
	for _ = 1, 60 do
		draw(0)
	end
	local eye, down, cover = draw(0)
	check(eye, down, cover, "in the airlock")
	assert(eye.Z < DOOR or eye.Y > 350, `The door is between a mech of {name} and its camera`)
	assert(eye.Z < DOOR + 60, `The camera stays {eye.Z - DOOR} studs behind the closed door, with {name}`)

	-- Without a mech to follow, the roof is back.
	camera.CameraSubject = {}
	step(FRAME)
	for _, parts in { tagged, behind } do
		for _, part in parts do
			assert(isVisible(part), `{part.Name} stays away after the pilot left`)
		end
	end
end
print("ok: the pilot of a mech of any size sees it from above and behind, all the way from its dock to the lift")
