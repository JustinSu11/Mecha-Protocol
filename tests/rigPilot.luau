-- Plugs a player into the rig and out again with the real code. A wide, low mech stood on its pilot's head in the rig
-- while it turned, and jumped. Mechs go through a plugged in pilot, and a pilot on foot is as solid to them as ever.
-- A pilot whose mech falls out of the world wakes up in the hangar, like one whose mech was destroyed.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function part(name: string): any
	return {
		Name = name,
		CollisionGroup = "Default",
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
	}
end
local body = { part("HumanoidRootPart"), part("Head"), part("UpperTorso") }
-- A pilot stands in the rig by its height.
body[1].Size = roblox.Vector3.new(2, 2, 1)
local humanoid = { Health = 100, HipHeight = 2 }
local character = {
	PivotTo = function() end,
	GetDescendants = function()
		return body
	end,
	FindFirstChild = function()
		return body[1]
	end,
	FindFirstChildOfClass = function()
		return humanoid
	end,
}
-- What runs when the player gets a new body.
local wake: (any) -> () = function() end
local player: any = {
	UserId = 1,
	DisplayName = "Rusty Otter",
	Character = nil,
	GetAttribute = function()
		return nil
	end,
	CharacterAdded = {
		Connect = function(_, run)
			wake = run
		end,
	},
	SetAttribute = function() end,
}
-- Where Roblox was asked to load the world for the player.
local loads: { any } = {}
player.RequestStreamAroundAsync = function(_, place: any)
	table.insert(loads, place)
end

-- A thing that takes any call and gives nothing back.
local function quiet(given: { [string]: any }): any
	return setmetatable(given, {
		__index = function()
			return function() end
		end,
	})
end
local event = { Connect = function() end }
local WRECK = roblox.Vector3.new(16200, 40, 90)
local root = {
	CFrame = roblox.CFrame.new(),
	Position = WRECK,
	FindFirstChild = function()
		return {
			IsA = function()
				return true
			end,
		}
	end,
	SetNetworkOwner = function() end,
}
-- What Roblox tells when a mech's blocks leave the world.
local world: any = {}
local isInWorld = true
local left: { () -> () } = {}
root.IsDescendantOf = function(_, other: any)
	return isInWorld and other == world
end
root.AncestryChanged = {
	Connect = function(_, run: () -> ())
		table.insert(left, run)
	end,
}
local function loseMech()
	isInWorld = false
	for _, run in left do
		run()
	end
	isInWorld = true
end
-- How many places were made to keep the world loading around a wreck.
local spots = 0
local modules: { [string]: any } = {
	DockPlan = require("../src/shared/DockPlan"),
	-- The group that mechs don't collide with, as MechAssembly sets it up.
	MechAssembly = {
		DOCKS = "Docks",
		create = function()
			return quiet({ PrimaryPart = root, Parent = "Mechs" })
		end,
	},
	WreckSpot = luau.load(fs.readFile("src/server/WreckSpot.luau"), {
		environment = {
			game = {
				GetService = function()
					return { AddItem = function() end }
				end,
			},
			Instance = {
				new = function()
					spots += 1
					return {}
				end,
			},
			workspace = world,
		},
	})(),
	PlayerData = quiet({
		get = function()
			return { builds = { {} }, selected = 1, extras = {} }
		end,
	}),
}
local reach = setmetatable({}, {
	__index = function(_, name: string)
		return name
	end,
})
local join: (any) -> () = function() end
local leave: (any) -> () = function() end
local function holds(children: { [string]: any }, all: { any }?): any
	return {
		FindFirstChild = function(_, name: string)
			return children[name]
		end,
		GetChildren = function()
			return all or {}
		end,
		GetDescendants = function()
			return {}
		end,
	}
end
local Docks = luau.load(fs.readFile("src/server/Docks.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string): any
				if name == "ReplicatedStorage" then
					return { Shared = reach }
				elseif name == "Players" then
					return {
						PlayerAdded = {
							Connect = function(_, run)
								join = run
							end,
						},
						PlayerRemoving = {
							Connect = function(_, run)
								leave = run
							end,
						},
						GetPlayers = function()
							return {}
						end,
					}
				end
				return {}
			end,
		},
		script = { Parent = reach },
		require = function(module: string)
			return modules[module] or quiet({})
		end,
		Instance = {
			new = function()
				return {
					SetAttribute = function() end,
					AddTag = function() end,
					Destroy = function() end,
					GetChildren = function()
						return {}
					end,
				}
			end,
		},
		Enum = { KeyCode = {}, ProximityPromptExclusivity = {}, ProximityPromptStyle = {}, ModelStreamingMode = {} },
		CFrame = roblox.CFrame,
		Vector3 = roblox.Vector3,
		workspace = world,
		task = {
			spawn = function(run, ...)
				run(...)
			end,
		},
	},
})()

local spot = part("MechSpot")
spot.CFrame, spot.Size = roblox.CFrame.new(), roblox.Vector3.new(40, 1, 40)
local rig = part("Rig")
rig.CFrame, rig.Position = roblox.CFrame.new(), roblox.Vector3.zero
local dock = holds({ Rig = rig, MechSpot = spot, BuilderControls = holds({ BuildHere = {} }) })
Docks.start(holds({ HangarRing = holds({ Docks = holds({}, { dock }) }) }))
join(player)
player.Character = character
Docks.dock(player)

local function solid(): boolean
	for _, item in body do
		if item.CollisionGroup ~= "Default" then
			return false
		end
	end
	return true
end
local function passed(): boolean
	for _, item in body do
		if item.CollisionGroup ~= "Docks" then
			return false
		end
	end
	return true
end
assert(solid(), "A pilot on foot changed")
assert(Docks.board(player), "The player didn't get into the rig")
assert(passed(), "A mech can stand on the head of a pilot in the rig")
Docks.unplug(player)
assert(solid(), "A pilot who left the rig stayed a ghost to mechs")

-- A mech that goes back to the dock gets new blocks, and nobody is in it.
loseMech()
assert(humanoid.Health == 100, "A pilot on foot died with the mech in their dock")
assert(player.ReplicationFocus == nil and #loads == 0, "The world loads around a mech that nobody lost")
assert(Docks.board(player), "The player didn't get into the rig again")
loseMech()
assert(humanoid.Health == 0, "A pilot whose mech fell out of the world stays plugged in to nothing")
-- They look at the wreck until they wake up. Without a place to load around, Roblox took the pilot in the hangar, which isn't
-- loaded that far from an arena. It stopped the player's device and put a box over the wreck, on 2026-12-25 in Studio.
local wreck = player.ReplicationFocus
assert(wreck and wreck.Position == WRECK, "The world doesn't load around the wreck that the player looks at")
assert(wreck.Parent == world, "Roblox can't load around a place that isn't in the world")
assert(wreck.Anchored and not wreck.CanCollide and not wreck.CanQuery, "The place of the wreck is in the way")
assert(loads[1] == rig.Position, "The hangar doesn't load before they wake up there")
-- An exploding mech tells it twice, once for the mech and once for its block.
local once = spots
loseMech()
assert(spots == once, "One wreck moves the player's world twice")

-- A match that starts during a test drive swaps their mech and seats them in the new one at once. Roblox tells that the old
-- one is gone only after that, and the world then loaded around the hangar while the mech was in the arena. Danny hung over an
-- empty lift shaft like that on 2026-12-28.
humanoid.Health = 100
Docks.dock(player)
assert(Docks.board(player), "The player didn't get into the mech for the test drive")
local tellOldIsGone = left[#left]
Docks.dock(player)
assert(Docks.board(player), "The player didn't get into the mech for the match")
isInWorld = false
tellOldIsGone()
isInWorld = true
assert(
	player.ReplicationFocus == root,
	"The world loads around the mech of the test drive, not around the one in the match"
)
assert(humanoid.Health == 100, "The pilot died with the mech of the test drive")
-- The start of the fight hands them their mech once more, which puts the world around it whatever happened before.
player.ReplicationFocus = nil
Docks.handOver(player, Docks.piloted(player))
assert(player.ReplicationFocus == root, "The fight starts with the world loading around another place")

-- Someone who quits takes their mech along. That is no death.
humanoid.Health = 100
wake({
	WaitForChild = function()
		assert(player.ReplicationFocus == nil, "The new clone falls through a floor that isn't loaded")
		return nil
	end,
})
assert(player.ReplicationFocus == nil, "The world still loads around the wreck once they are awake")
Docks.dock(player)
assert(Docks.board(player), "The player didn't get into the rig after waking up")
leave(player)
loseMech()
assert(humanoid.Health == 100, "A pilot who quit died on the way out")
print("ok: mechs go through a pilot who is plugged into a rig, and a mech that is lost takes its pilot along")
