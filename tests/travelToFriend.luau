--!strict
-- A friend who joins gets a dock near their friend's, and the Travel menu takes a pilot there, with the real server
-- code. The ring is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Visits = require("../src/shared/Visits")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- The menu lists friends first, then the nearest docks first, and no more than 6.
local people = { { id = 1, at = Vector3.new(10, 0, 0), isFriend = false } }
for id = 2, 9 do
	table.insert(people, { id = id, at = Vector3.new(id * 100, 0, 0), isFriend = true })
end
assert(table.concat(Visits.list(Vector3.zero, people), ",") == "2,3,4,5,6,7", "Friends come first, the 6 nearest")
assert(table.concat(Visits.list(Vector3.zero, { people[1], people[2] }), ",") == "2,1", "A friend beats a nearer mate")

local function signal(list: { (any) -> () }): any
	return {
		Connect = function(_, run)
			table.insert(list, run)
		end,
	}
end
local joining: { (any) -> () }, here = {}, {} :: { any }
local Players = {
	PlayerAdded = signal(joining),
	PlayerRemoving = signal({}),
	GetPlayers = function()
		return table.clone(here)
	end,
	GetPlayerByUserId = function(_, id: number)
		for _, player in here do
			if player.UserId == id then
				return player
			end
		end
		return nil
	end,
}
local standing: { any } = {}
local mechs = {
	GetChildren = function()
		return standing
	end,
}
local workspace = {
	FindFirstChild = function()
		return mechs
	end,
}
local friends: { [string]: boolean }, mates: { [string]: boolean } = {}, {}
local function pair(a: any, b: any): string
	return `{math.min(a.UserId, b.UserId)}-{math.max(a.UserId, b.UserId)}`
end
local modules: { [string]: any } = {
	DockPlan = require("../src/shared/DockPlan"),
	Visits = Visits,
	-- The bigger hangar's docks ask how far a mech reaches past the usual size.
	MechSize = {
		beyond = function()
			return 0
		end,
	},
	FriendsHere = {
		are = function(a, b)
			return friends[pair(a, b)] == true
		end,
	},
	Squads = {
		together = function(a, b)
			return mates[pair(a, b)] == true
		end,
	},
}
local names = setmetatable({}, {
	__index = function(_, name: string)
		return name
	end,
})
local function load(path: string): any
	return luau.load(fs.readFile(path), {
		environment = {
			game = {
				GetService = function(_, service: string): any
					return if service == "Players"
						then Players
						elseif service == "ReplicatedStorage" then { Shared = names }
						else {}
				end,
			},
			script = { Parent = names },
			require = function(name: string): any
				return modules[name] or {}
			end,
			Instance = {
				new = function(class: string): any
					return if class == "Folder"
						then mechs
						else {
							SetAttribute = function() end,
							AddTag = function() end,
							Destroy = function() end,
						}
				end,
			},
			Enum = setmetatable({}, {
				__index = function()
					return names
				end,
			}),
			workspace = workspace,
			CFrame = CFrame,
			Vector3 = Vector3,
			warn = function() end,
		},
	})()
end

-- 32 docks around a ring, each facing the middle, with the rig beside its mech.
local function part(frame: CFrame): any
	return {
		CFrame = frame,
		Position = frame.Position,
		Size = Vector3.new(4, 0, 4),
		IsA = function()
			return true
		end,
	}
end
local docks = {}
for slot = 0, 31 do
	local angle = math.rad(360 / 32 * slot)
	local middle = Vector3.new(3500 * math.sin(angle), 0, 3500 * math.cos(angle))
	local spot = CFrame.lookAt(middle, Vector3.zero)
	local rig = CFrame.lookAt(spot:PointToWorldSpace(Vector3.new(95, 4, -91)), middle + Vector3.new(0, 4, 0))
	local children = {
		Rig = part(rig * CFrame.Angles(0, math.pi, 0)),
		MechSpot = part(spot),
		BuilderControls = {
			FindFirstChild = function()
				return {}
			end,
		},
	}
	table.insert(docks, {
		Name = `Dock{slot}`,
		FindFirstChild = function(_, name: string)
			return children[name]
		end,
		GetDescendants = function()
			return {}
		end,
	})
end
local function folder(children: { [string]: any }, all: { any }?): any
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

local Docks = load("src/server/Docks.luau")
modules.Docks = Docks
Docks.start(folder({ HangarRing = folder({ Docks = folder({}, docks) }) }))
local HangarStops = load("src/server/HangarStops.luau")

local function join(id: number): any
	local player: any = { UserId = id, CharacterAdded = signal({}), pivots = 0 }
	player.Character = nil
	function player.GetAttribute()
		return nil
	end
	function player.RequestStreamAroundAsync() end
	table.insert(here, player)
	joining[1](player)
	-- A body to move, once they stand in the hangar.
	player.Character = {
		FindFirstChildOfClass = function()
			return { Health = 100 }
		end,
		PivotTo = function(_, frame)
			player.at = frame
			player.pivots += 1
		end,
	}
	return player
end
local function apart(a: any, b: any): number
	return (Docks.homeOf(a) - Docks.homeOf(b)).Magnitude
end
-- The next dock of a ring with 32 of them.
local NEIGHBOUR = 2 * 3500 * math.sin(math.pi / 32) + 1

local host = join(1)
local stranger = join(2)
friends["1-3"] = true
local friend = join(3)
assert(apart(friend, host) < NEIGHBOUR, "A friend who joins docks beside their friend")
mates["2-4"] = true
local mate = join(4)
assert(apart(mate, stranger) < NEIGHBOUR, "A squadmate docks beside their squad")
-- A mech that stands in the nearest free dock sends the next friend one further.
local best = Docks.homeOf(host)
friends["1-5"] = true
local blocked: { Vector3 } = {}
for _, dock in docks do
	local at = (dock :: any):FindFirstChild("MechSpot").Position
	if (at - best).Magnitude < NEIGHBOUR and at ~= best and at ~= Docks.homeOf(friend) then
		table.insert(blocked, at)
		table.insert(standing, {
			IsA = function()
				return true
			end,
			GetPivot = function()
				return CFrame.new(at)
			end,
			GetBoundingBox = function()
				return CFrame.new(at), Vector3.new(120, 120, 120)
			end,
		})
	end
end
local fifth = join(5)
assert(#blocked > 0 and Docks.homeOf(fifth) ~= blocked[1], "Nobody gets a dock that a mech stands in")
assert(apart(fifth, host) < 2 * NEIGHBOUR, "They get the nearest dock that is left")
table.clear(standing)

-- The menu lists friends and squadmates only.
assert(table.concat(HangarStops.company(host), ",") == "3,5", "Both friends, nearest first")
assert(table.concat(HangarStops.company(stranger), ",") == "4", "The squadmate")

-- Going there lands a few steps from the friend's rig, and nowhere for a stranger.
HangarStops.visit(host, 2)
assert(host.pivots == 0, "A stranger's dock is not a place to go")
HangarStops.visit(host, 3)
local rig = Docks.rigFrame(friend)
assert(host.pivots == 1, "A friend's dock is")
local away = (host.at.Position - rig.Position).Magnitude
assert(away > 4 and away < 20, "A few steps from their rig")
assert(rig:PointToObjectSpace(host.at.Position).Z < 0, "In front of it, where the pilot looks")
assert(host.at.Position.Y == rig.Position.Y, "On the floor, like the pilot there")
HangarStops.visit(host, 99)
assert(host.pivots == 1, "Nobody who left can be visited")

-- A mech over the whole spot keeps the pilot where they are.
table.insert(standing, {
	IsA = function()
		return true
	end,
	GetBoundingBox = function()
		return CFrame.new(rig.Position), Vector3.new(120, 120, 120)
	end,
})
HangarStops.visit(host, 3)
assert(host.pivots == 1, "Nobody lands in a mech")

print("ok: friends dock together, and the Travel menu takes pilots to each other")
