-- Seats bots' pilots with the real code. Roblox's own objects are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local docks = 2
local lent: { [any]: boolean } = {}
local Docks = {
	lend = function(pilot)
		if docks == 0 then
			return false
		end
		docks -= 1
		lent[pilot] = true
		return true
	end,
	takeBack = function(pilot)
		if lent[pilot] then
			lent[pilot] = nil
			docks += 1
		end
	end,
}

local made: { any } = {}
-- Runs while a body is being made, like a match that ends in that moment.
local whileMaking = function() end
local function newBody()
	whileMaking()
	local humanoid = { Health = 100 }
	local root = {
		IsA = function()
			return true
		end,
	}
	local body: any = { humanoid = humanoid, gone = false }
	function body.FindFirstChild(_, name)
		return if name == "HumanoidRootPart" then root else {}
	end
	function body.FindFirstChildOfClass()
		return humanoid
	end
	function body.Destroy(self)
		self.gone = true
	end
	table.insert(made, body)
	return body
end

local later: { () -> () } = {}
local services: { [string]: any } = {
	Players = {
		CreateHumanoidModelFromDescriptionAsync = newBody,
	},
	ServerStorage = {
		FindFirstChild = function()
			return nil
		end,
	},
	Workspace = {
		FindFirstChild = function()
			return "Pilots"
		end,
	},
}
local BotPilots = luau.load(fs.readFile("src/server/BotPilots.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = { Docks = Docks, PilotTag = { show = function() end } } },
		require = function(module)
			return module
		end,
		Instance = {
			new = function()
				return {}
			end,
		},
		Enum = { HumanoidRigType = { R15 = 1 } },
		Random = {
			new = function()
				return {
					NextInteger = function()
						return 1
					end,
				}
			end,
		},
		task = {
			delay = function(_, run, ...)
				local given = { ... }
				table.insert(later, function()
					run(table.unpack(given))
				end)
			end,
		},
		warn = function(text)
			error(text)
		end,
	},
})()

local function seated(): number
	local count = 0
	for _ in BotPilots.list() do
		count += 1
	end
	return count
end

local first, second, third = { Parent = "Mechs" }, { Parent = "Mechs" }, { Parent = "Mechs" }
BotPilots.seat(first, "Rusty Otter")
BotPilots.seat(second, "Loud Goose")
assert(docks == 0 and seated() == 2 and BotPilots.list()[made[1]] == first)
assert(made[1].Name == "Rusty Otter" and made[1].humanoid.DisplayName == "Rusty Otter")
BotPilots.seat(third, "Bent Anvil")
assert(seated() == 2 and made[3].gone, "A pilot without a dock has to go")

-- The pilot dies with the mech, and the dock is free again a little later.
BotPilots.die(first)
assert(made[1].humanoid.Health == 0 and made[2].humanoid.Health == 100 and not made[1].gone)
for _, run in later do
	run()
end
assert(made[1].gone and docks == 1 and seated() == 1)

BotPilots.clear()
assert(made[2].gone and docks == 2 and seated() == 0, "A pilot stayed after the match")

-- The mech can be gone before its pilot is ready.
local late: any = { Parent = "Mechs" }
whileMaking = function()
	late.Parent = nil
end
BotPilots.seat(late, "Mad Moose")
assert(made[4].gone and docks == 2 and seated() == 0, "A pilot came after its mech was gone")
print("ok: bots' pilots take free docks, die with their mech and leave with it")
