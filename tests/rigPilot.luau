-- Plugs a player into the rig and out again with the real code. A wide, low mech stood on its pilot's head in the rig
-- while it turned, and jumped. Mechs go through a plugged in pilot, and a pilot on foot is as solid to them as ever.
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
local player: any = {
	UserId = 1,
	DisplayName = "Rusty Otter",
	Character = nil,
	GetAttribute = function()
		return nil
	end,
	CharacterAdded = { Connect = function() end },
	SetAttribute = function() end,
}

-- A thing that takes any call and gives nothing back.
local function quiet(given: { [string]: any }): any
	return setmetatable(given, {
		__index = function()
			return function() end
		end,
	})
end
local event = { Connect = function() end }
local root = {
	CFrame = roblox.CFrame.new(),
	FindFirstChild = function()
		return {
			IsA = function()
				return true
			end,
		}
	end,
	SetNetworkOwner = function() end,
}
local modules: { [string]: any } = {
	DockPlan = require("../src/shared/DockPlan"),
	-- The group that mechs don't collide with, as MechAssembly sets it up.
	MechAssembly = {
		DOCKS = "Docks",
		create = function()
			return quiet({ PrimaryPart = root, Parent = "Mechs" })
		end,
	},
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
						PlayerRemoving = event,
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
					GetChildren = function()
						return {}
					end,
				}
			end,
		},
		Enum = { KeyCode = {}, ProximityPromptExclusivity = {}, ProximityPromptStyle = {}, ModelStreamingMode = {} },
		CFrame = roblox.CFrame,
		Vector3 = roblox.Vector3,
		workspace = {},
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
print("ok: mechs go through a pilot who is plugged into a rig")
