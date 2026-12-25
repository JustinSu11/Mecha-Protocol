-- The admins' move test loads the arena, not the hangar beside it, so its time is the one a player would wait.
local roblox = require("@lune/roblox")

local StandIns = require("./lib/standIns")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local silent = StandIns.silent()
local world = StandIns.server({
	["server/Docks"] = silent,
	["server/Match"] = silent,
	["server/MatchServers"] = silent,
	["server/MechHealth"] = silent,
	["server/MoveGuard"] = silent,
	["server/PlayerData"] = silent,
})

local PIVOT, MIDDLE = Vector3.new(0, 0, 0), Vector3.new(16200, 40, 0)
local marked: any = nil
local arena = {
	GetAttribute = function(_, name: string): any
		return if name == "Middle" then marked else nil
	end,
}
local yard = {
	Name = "SoloYard",
	IsA = function()
		return true
	end,
	GetPivot = function()
		return CFrame.new(PIVOT)
	end,
	FindFirstChild = function(_, name: string): any
		return if name == "Arena" then arena else nil
	end,
}
for _, service in { "HttpService", "MessagingService", "TeleportService" } do
	world.services[service] = world.services[service] or {}
end
world.workspace.FindFirstChild = function(_, name: string): any
	return if name == "SoloYard" then yard else nil
end

local asked: any = nil
local admin = {
	RequestStreamAroundAsync = function(_, at: any)
		asked = at
	end,
}

local AdminTools = world.load("server/AdminTools")
assert(AdminTools.move(admin, "arena").ok and asked == PIVOT, "A map whose arena is around the yard's middle")
marked = MIDDLE
assert(AdminTools.move(admin, "arena").ok and asked == MIDDLE, `It loaded {asked}, not the arena`)

print("adminMove: ok")
