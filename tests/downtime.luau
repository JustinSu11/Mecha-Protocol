--!strict
-- What a player can do while a match goes on without them, with the real server code. The map is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local WatchList = require("../src/server/WatchList")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local function load(name: string, modules: any, services: any, more: any): any
	local environment = {
		game = {
			GetService = function(_, service)
				return services[service]
			end,
		},
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		CFrame = CFrame,
		Vector3 = Vector3,
		typeof = function(value)
			return if type(value) == "table" and value.isPart then "Instance" else type(value)
		end,
	}
	for key, value in more do
		environment[key] = value
	end
	return luau.load(fs.readFile(`src/server/{name}.luau`), { environment = environment })()
end

-- Practice: the mech goes to the clear spot, as high above the ground as in its dock.
local waited, dockedAfter = 0, math.huge
local pat: any = { Parent = "Players" }
local canTravel, boards, handedOver, sat = true, 0, 0, 0
local mech = { frame = CFrame.new(10, 57, 20) }
function mech:GetPivot()
	return self.frame
end
function mech:PivotTo(to)
	self.frame = to
end
local Downtime = load("Downtime", {
	ClearSpot = {
		find = function(zone)
			assert(zone == "zone", "It looked for room in the wrong place")
			return Vector3.new(500, 3, 600)
		end,
	},
	Docks = {
		homeOf = function()
			return Vector3.new(10, 5, 20)
		end,
		board = function()
			boards += 1
			return true
		end,
		piloted = function()
			return if boards > 0 then mech else nil
		end,
		handOver = function()
			assert(mech.frame.Position.X == 500, "The mech has to be there before its pilot gets it")
			handedOver += 1
		end,
	},
	HangarStops = {
		canTravel = function()
			return canTravel
		end,
	},
	Practice = {
		nearest = function()
			return "zone", "Practice02"
		end,
	},
	Spectators = {
		sit = function()
			sat += 1
		end,
	},
}, {}, {
	task = {
		wait = function(seconds)
			waited += seconds
			if waited >= dockedAfter then
				canTravel = true
			end
			return seconds
		end,
	},
})
canTravel = false
Downtime.practice(pat)
Downtime.watch(pat)
assert(boards == 0 and sat == 0, "Someone in a match or a seat can't be moved")
-- The card can show a few seconds before the new clone is back at its dock, and that tap still has to work.
waited, dockedAfter = 0, 3
Downtime.watch(pat)
assert(sat == 1, "The first tap on Watch did nothing")
Downtime.practice(pat)
assert(sat == 1 and handedOver == 1)
assert(mech.frame.Position == Vector3.new(500, 55, 600), `The mech stands at {mech.frame.Position}`)

-- Watching: a free seat, back to the dock when the fight is over, and not for someone who walked to the seats.
local home: { any } = {}
local fighting: { any } = {}
local players: { [any]: any } = {}
local function newSeat(): any
	local changed: { () -> () } = {}
	local seat: any = { CFrame = CFrame.new(-1700, 10, 0), Size = Vector3.new(2, 1, 2) }
	function seat.IsA()
		return true
	end
	function seat.GetPropertyChangedSignal()
		return {
			Connect = function(_, run)
				table.insert(changed, run)
			end,
		}
	end
	local function set(humanoid: any)
		seat.Occupant = humanoid
		for _, run in changed do
			run()
		end
	end
	function seat.Sit(_, humanoid)
		set(humanoid)
	end
	function seat.FindFirstChild()
		return if seat.Occupant
			then {
				Destroy = function()
					set(nil)
				end,
			}
			else nil
	end
	return seat
end
local function newPlayer(): any
	local values: { [string]: any } = {}
	local body: any = { Position = Vector3.new(900, 0, 0), Anchored = false }
	function body.IsA()
		return true
	end
	local character: any = {
		IsA = function()
			return true
		end,
		FindFirstChild = function(_, name)
			return if name == "HumanoidRootPart" then body else nil
		end,
	}
	-- A body that is held still stays where it is.
	function character.PivotTo(_, frame)
		if not body.Anchored then
			body.Position = frame.Position
		end
	end
	local humanoid = { Parent = character, Sit = true }
	character.FindFirstChildOfClass = function()
		return humanoid
	end
	local player = {
		Parent = "Players",
		Character = character,
		body = body,
		humanoid = humanoid,
		SetAttribute = function(_, name, value)
			values[name] = value
		end,
		GetAttribute = function(_, name)
			return values[name]
		end,
	}
	players[character] = player
	return player
end
local seats = { newSeat(), newSeat() }
local folder = {
	GetChildren = function()
		return seats
	end,
}
local yard: any = {}
function yard.FindFirstChild(_, name)
	return if name == "HangarRing" then yard else folder
end
local loop: thread, goingHome: thread
local Spectators = load("Spectators", {
	Docks = {
		-- The pilot's own device undoes the first move, and every move while it is free to.
		bringHome = function(player)
			table.insert(home, player)
			if player.body.Anchored and #home > 1 then
				player.body.Position = Vector3.new(3, 0, 0)
			end
		end,
		rigPosition = function()
			return Vector3.zero
		end,
		piloted = function()
			return nil
		end,
	},
	WatchList = WatchList,
}, {
	Players = {
		PlayerRemoving = { Connect = function() end },
		GetPlayerFromCharacter = function(_, character)
			return players[character]
		end,
	},
	ReplicatedStorage = {
		FindFirstChild = function()
			return nil
		end,
	},
}, {
	workspace = {
		FindFirstChild = function()
			return {
				GetChildren = function()
					return fighting
				end,
			}
		end,
	},
	task = {
		wait = coroutine.yield,
		defer = function(run, ...)
			goingHome = coroutine.create(run)
			assert(coroutine.resume(goingHome, ...))
		end,
		spawn = function(run)
			loop = coroutine.create(run)
			coroutine.resume(loop)
		end,
	},
})
Spectators.start(yard)
local walker, sitter, late = newPlayer(), newPlayer(), newPlayer()
table.insert(fighting, {
	Name = "30",
	PrimaryPart = {},
	IsA = function()
		return true
	end,
	GetAttribute = function()
		return true
	end,
})
seats[1]:Sit(walker.humanoid)
Spectators.sit(sitter)
Spectators.sit(late)
assert(seats[2].Occupant == sitter.humanoid and sitter:GetAttribute("Watching") == "30", "The free seat stayed empty")
assert(late:GetAttribute("Watching") == nil, "There was no seat left")
-- On 2026-12-24 they watched from their rig, 2,600 studs from the seat, and E got them into their mech.
local apart = (sitter.body.Position - seats[2].CFrame.Position).Magnitude
assert(apart < 5, `Their pilot isn't in the seat, but {apart} studs away from it`)
assert(coroutine.resume(loop))
assert(#home == 0, "The fight still goes on")
table.clear(fighting)
assert(coroutine.resume(loop))
assert(
	#home == 1 and home[1] == sitter and sitter:GetAttribute("Watching") == nil,
	"They have to go back to their dock"
)
assert(sitter.body.Anchored, "Their device could undo the move")
-- One wait held still, then one free, for each of the two tries.
for _ = 1, 4 do
	assert(coroutine.resume(goingHome))
end
assert(#home == 2 and sitter.body.Position.X == 3, "They are still at the seats after the first try failed")
assert(sitter.humanoid.Sit == false, "They sit on nothing at their dock and can't walk")
assert(not sitter.body.Anchored and coroutine.status(goingHome) == "dead", "They can't walk at their dock")
assert(walker:GetAttribute("Watching") == "", "Someone who walked there stays until they get up")

print("ok: watching and practicing during a match")
