--!nocheck
-- The two service arms of a hangar bay, with the real code of a player's device. By docs/maps/hangar-look.md they drive up to
-- the mech in the dock and stop 12 studs from it, never touch it, and stand clear of the biggest mech, which is 330 studs
-- wide, when it leaves.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- From models/map/bay.py: the welding head reaches this far ahead of the middle of the cart, and nothing on an arm is wider
-- to its sides than this.
local HEAD, WIDE = 42, 17
local FRAME = 1 / 30

-- A dock somewhere on the ring, so no axis of the world helps.
local dock = CFrame.new(1200, 40, -3900) * CFrame.Angles(0, 2.1, 0)
local function arm(side)
	local at = { Side = side, Dock = dock }
	return {
		CFrame = dock * CFrame.new(side * 292, 40, 0),
		IsA = function()
			return true
		end,
		GetAttribute = function(_, name)
			return at[name]
		end,
		SetAttribute = function(_, name, value)
			at[name] = value
		end,
	}
end
local arms = { arm(1), arm(-1) }

local mechs = {}
local signal = { Connect = function() end }
local step: (number) -> ()
local around: thread
local services = {
	CollectionService = {
		GetInstanceAddedSignal = function()
			return signal
		end,
		GetInstanceRemovedSignal = function()
			return signal
		end,
		GetTagged = function()
			return arms
		end,
	},
	ReplicatedStorage = { Shared = { DockPlan = "DockPlan" } },
	RunService = {
		PreRender = {
			Connect = function(_, action)
				step = action
			end,
		},
	},
}
local ServiceArms = luau.load(luau.compile(fs.readFile("src/client/ServiceArms.luau")), {
	debugName = "ServiceArms",
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = {
			FindFirstChild = function()
				return {
					GetChildren = function()
						return mechs
					end,
				}
			end,
		},
		require = function()
			return DockPlan
		end,
		-- Lune's math on Roblox's types.
		typeof = roblox.typeof or typeof,
		CFrame = CFrame,
		Vector3 = Vector3,
		task = {
			wait = function()
				coroutine.yield()
			end,
		},
	},
})()
around = coroutine.create(ServiceArms.start)
assert(coroutine.resume(around))

local function wait(seconds)
	for frame = 1, seconds / FRAME do
		if frame % 15 == 1 then
			assert(coroutine.resume(around))
		end
		step(FRAME)
	end
end
-- How far from the middle of the dock an arm is, on its own side.
local function far(index)
	local at = dock:PointToObjectSpace(arms[index].CFrame.Position)
	assert(math.abs(at.Z) < 0.01 and math.abs(at.Y - 40) < 0.01, "an arm left its lane")
	return at.X * if index == 1 then 1 else -1
end

-- A mech in the dock, made of blocks: the middle and the size of each one, turned by a quarter if `turned`.
local function newMech(blocks, turned)
	local place = if turned then dock * CFrame.Angles(0, math.pi / 2, 0) else dock
	local mech = { PrimaryPart = { Anchored = true, Position = dock * Vector3.new(0, 60, 0) } }
	function mech.IsA()
		return true
	end
	function mech.GetAttribute()
		return 330
	end
	local parts = {}
	for index, block in blocks do
		parts[index] = {
			CFrame = place * CFrame.new(block[1]),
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

for name, case in
	{
		["80 wide"] = { { { Vector3.new(0, 50, 0), Vector3.new(80, 100, 60) } }, right = 40, left = 40 },
		["330 wide"] = { { { Vector3.new(0, 165, 0), Vector3.new(330, 330, 330) } }, right = 165, left = 165 },
		["farther to the right"] = { { { Vector3.new(30, 50, 0), Vector3.new(100, 60, 40) } }, right = 80, left = 20 },
		["with a wide top that is out of reach"] = {
			{
				{ Vector3.new(0, 50, 0), Vector3.new(60, 100, 60) },
				{ Vector3.new(0, 130, 0), Vector3.new(300, 20, 60) },
			},
			right = 30,
			left = 30,
		},
		["turned by a quarter"] = {
			{ { Vector3.new(0, 50, 0), Vector3.new(60, 100, 200) } },
			turned = true,
			right = 100,
			left = 100,
		},
	}
do
	mechs = { newMech(case[1], case.turned) }
	wait(10)
	for index, edge in { case.right, case.left } do
		local gap = far(index) - HEAD - edge
		assert(math.abs(gap - 12) < 0.1, `{name}: arm {index} stands {gap} studs from the mech, not 12`)
		assert(arms[index]:GetAttribute("Works") == true, `{name}: arm {index} doesn't weld at the mech`)
	end
	-- It drives off: the way for the biggest mech is free again, and quickly.
	mechs[1].PrimaryPart.Anchored = false
	wait(8)
	for index = 1, 2 do
		assert(far(index) - HEAD - WIDE > 165, `{name}: arm {index} stands in the way out`)
		assert(not arms[index]:GetAttribute("Works"), `{name}: arm {index} welds without a mech`)
	end
end

-- Without a part in its reach an arm stays where it is.
mechs = { newMech({ { Vector3.new(0, 200, 0), Vector3.new(300, 40, 60) } }) }
wait(10)
assert(math.abs(far(1) - 292) < 0.01, "an arm drove under a mech that it can't reach")
assert(not arms[1]:GetAttribute("Works"), "an arm welds in the air, far from a mech that it can't reach")
-- A parked mech in the next dock is none of its business.
local other = newMech({ { Vector3.new(0, 50, 0), Vector3.new(80, 100, 60) } })
other.PrimaryPart.Position = dock * Vector3.new(870, 60, 80)
mechs = { other }
wait(10)
assert(math.abs(far(1) - 292) < 0.01 and math.abs(far(2) - 292) < 0.01, "an arm drove up to the mech of another dock")

print("service arms: they stop 12 studs from every mech and leave the way free")
