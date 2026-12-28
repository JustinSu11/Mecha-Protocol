--!nocheck
-- Rides the lift of a real dock with the real code of the server and of a player's device: it takes a pilot to the head of
-- their mech and back, carries them along, never leaves a drop open, and is out of the way before a mech leaves.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local GiantBayKit = require("../.lune/giantBayKit")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local FRAME = 1 / 30
-- How high the middle of a pilot is above their feet.
local PILOT = 3

local silent = {
	Connect = function()
		return { Disconnect = function() end }
	end,
	Once = function() end,
}
for _, name in { "DescendantAdded", "DescendantRemoving", "ChildAdded", "Destroying" } do
	roblox.implementProperty("Instance", name, function()
		return silent
	end)
end
-- What happens on a press, by the name of the button's post.
local presses = {}
roblox.implementProperty("ProximityPrompt", "Triggered", function(prompt)
	return {
		Connect = function(_, action)
			presses[prompt.Parent.Name] = action
		end,
	}
end)

local clock = 1000
local root = { Anchored = false, CFrame = CFrame.new(), Position = Vector3.zero }
local character = {
	PrimaryPart = root,
	FindFirstChildOfClass = function()
		return { Health = 100 }
	end,
}
local player = { Character = character }
local mechs = {}
local workspaceNow = {
	FindFirstChild = function(_, name)
		return if name == "Mechs"
			then {
				GetChildren = function()
					return mechs
				end,
			}
			else nil
	end,
	GetServerTimeNow = function()
		return clock
	end,
}
local step: (number) -> ()
-- The server's look around, every quarter of a second.
local around: thread
local services = {
	Players = {
		LocalPlayer = player,
		GetPlayers = function()
			return { player }
		end,
	},
	ReplicatedStorage = { Shared = { DockPlan = "DockPlan" } },
	RunService = {
		PreSimulation = {
			Connect = function(_, action)
				step = action
			end,
		},
	},
}
local function run(file: string)
	return luau.load(luau.compile(fs.readFile(file)), {
		debugName = file,
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			workspace = workspaceNow,
			require = function()
				return DockPlan
			end,
			CFrame = CFrame,
			Vector3 = Vector3,
			Instance = roblox.Instance,
			Enum = roblox.Enum,
			os = {
				clock = function()
					return clock
				end,
			},
			task = {
				spawn = function(action)
					around = coroutine.create(action)
					assert(coroutine.resume(around))
				end,
				wait = function()
					coroutine.yield()
				end,
			},
		},
	})()
end

local turn, ring, dock = GiantBayKit.build(22)
local yard = ring.Parent
workspaceNow.WaitForChild = function()
	return {
		WaitForChild = function()
			return {
				WaitForChild = function()
					return ring.Docks
				end,
			}
		end,
	}
end
run("src/server/DockAccess.luau").start(yard)
run("src/client/DockAccess.luau").start()
assert(around and step, "The lift doesn't run")

local ground = dock.MechSpot.CFrame
local tower = ground * CFrame.lookAt(Vector3.new(DockPlan.LIFT_X, 0, DockPlan.LIFT_Z), Vector3.zero)
local platform = dock.LiftPlatform.Floor
local low, top = dock.LiftPosts.Ground.LiftPrompt, dock.LiftPosts.Platform.LiftPrompt

local function put(at)
	root.CFrame = CFrame.new(at)
	root.Position = at
end
local function areShut(): boolean
	return dock.LiftGate.Solid.CanCollide and dock.GroundGate.Solid.CanCollide
end
local frames = 0
local function wait(seconds: number, check: (() -> ())?)
	for _ = 1, seconds / FRAME do
		clock += FRAME
		frames += 1
		step(FRAME)
		root.Position = root.CFrame.Position
		if frames % 8 == 0 then
			assert(coroutine.resume(around))
		end
		if check then
			check()
		end
	end
end
-- How high the platform's floor is above the floor of the hangar.
local function floor(): number
	return ground:PointToObjectSpace(platform.CFrame.Position).Y + platform.Size.Y / 2
end
local function isOnPlatform(): boolean
	local at = platform.CFrame:PointToObjectSpace(root.Position)
	return math.abs(at.X) < 9 and math.abs(at.Z) < 9 and math.abs(at.Y - PILOT - 0.5) < 0.3
end

-- A mech in the dock, made of blocks: the middle and the size of each one.
local function newMech(blocks: { { any } })
	local mech = { PrimaryPart = { Anchored = true, Position = ground * Vector3.new(0, 60, 0) } }
	function mech.IsA()
		return true
	end
	function mech.GetAttribute()
		return 330
	end
	local parts = {}
	for index, block in blocks do
		parts[index] = {
			CFrame = ground * CFrame.new(block[1]),
			Size = block[2],
			IsA = mech.IsA,
			GetAttribute = function()
				return index
			end,
		}
	end
	function mech.GetChildren()
		return parts
	end
	return mech
end

for name, blocks in
	{
		["80 x 110 x 58"] = { { Vector3.new(0, 55, 0), Vector3.new(80, 110, 58) } },
		["304 x 330 x 80"] = { { Vector3.new(0, 165, 0), Vector3.new(304, 330, 80) } },
		-- The last one is the highest.
		["a table with a gun on a mast"] = {
			{ Vector3.new(0, 90, 0), Vector3.new(328, 30, 320) },
			{ Vector3.new(20, 150, 0), Vector3.new(20, 104, 20) },
		},
	}
do
	local mech = newMech(blocks)
	mechs = { mech }
	local middle, size = blocks[#blocks][1], blocks[#blocks][2]
	local tall = middle.Y + size.Y / 2
	wait(1)
	assert(
		math.abs(floor() - DockPlan.LIFT_FLOOR) < 0.01 and not areShut(),
		"The lift doesn't wait on the ground, open"
	)
	assert(low.Enabled and not top.Enabled, "The wrong button works on the ground")

	-- Up with a pilot who stands near a corner of the platform.
	put(tower * Vector3.new(6, DockPlan.LIFT_FLOOR + PILOT, 6))
	presses.Ground()
	assert(not low.Enabled, "The button works while the lift moves")
	wait(8, function()
		assert(isOnPlatform(), `The platform leaves the pilot behind, with a mech of {name}`)
		assert(areShut() or floor() < DockPlan.LIFT_FLOOR + 0.01, "A gate is open while the lift is up")
	end)
	local up = floor()
	assert(math.abs(up - math.min(tall - 15, 320)) < 1, `It stops at {up}, at a mech of {name}`)
	local beside = ground:PointToObjectSpace(root.Position)
	local away = math.max(math.abs(beside.X - middle.X) - size.X / 2, math.abs(beside.Z - middle.Z) - size.Z / 2)
	assert(away > 5 and away < 45, `The pilot is {away} studs from a mech of {name}`)
	assert((dock.LiftPosts.Platform.CFrame.Position - root.Position).Magnitude < 18, "The button is out of reach")
	assert(top.Enabled, "There is no way down")

	-- It waits there as long as the pilot does, and takes them down again.
	wait(10)
	assert(math.abs(floor() - up) < 0.01, "It leaves while a pilot is on it")
	presses.Platform()
	wait(8, function()
		assert(isOnPlatform(), `The platform leaves the pilot behind on the way down, with a mech of {name}`)
	end)
	assert(math.abs(floor() - DockPlan.LIFT_FLOOR) < 0.01 and not areShut(), "It doesn't come back down")

	-- With nobody on it, it comes down by itself, and it can be called.
	put(ground * Vector3.new(203, 3, -211))
	presses.Ground()
	wait(7.5)
	assert(floor() > 20, "It comes down before anybody can get on")
	wait(12)
	assert(math.abs(floor() - DockPlan.LIFT_FLOOR) < 0.01, "It stays up with nobody on it")

	-- A pilot plugs in while someone else is up there: it brings them down, and then stays there.
	put(tower * Vector3.new(0, DockPlan.LIFT_FLOOR + PILOT, 0))
	presses.Ground()
	wait(8)
	mech.PrimaryPart.Anchored = false
	wait(8)
	assert(
		math.abs(floor() - DockPlan.LIFT_FLOOR) < 0.01 and isOnPlatform(),
		"It stands in the way of a mech that leaves"
	)
	presses.Ground()
	wait(3)
	assert(floor() < 2, "It goes up in front of a mech that leaves")

	-- The mech is rebuilt while a pilot is up there. The lift brings them down, away from the new one.
	mechs = { newMech(blocks) }
	wait(1)
	presses.Ground()
	wait(8)
	assert(floor() > 20, "It doesn't go up for the next mech")
	mechs = { newMech({ { Vector3.new(0, 165, 0), Vector3.new(330, 330, 330) } }) }
	wait(9)
	assert(floor() < 2 and isOnPlatform(), "It stays up beside a mech that was rebuilt")
	put(ground * Vector3.new(203, 3, -211))
end
print("ok: the lift takes a pilot to the head of their mech and back, and is out of the way when a mech leaves")
