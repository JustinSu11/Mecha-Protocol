-- Seats bots' pilots with the real code. Roblox's own objects are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")

-- The marker of a rig, 3 studs over its base, and a body whose hips are 2.4 studs up.
local RIG, HIPS, ROOT = roblox.CFrame.new(5, 20, 9), 2.4, 2

local docks = 0
local function lend()
	docks -= 1
	return { rig = RIG }
end
local returned: { [any]: boolean } = {}
-- The pilots that mechs go through.
local plugged: { [any]: boolean } = {}
local Docks = {
	setInRig = function(body, inRig: boolean)
		plugged[body] = inRig
	end,
	takeBack = function(loan)
		assert(not returned[loan], "A dock came back twice")
		returned[loan] = true
		docks += 1
	end,
}

local made: { any } = {}
-- Runs while a body is being made, like a match that ends in that moment.
local whileMaking = function() end
local function newBody()
	whileMaking()
	local humanoid = { Health = 100, HipHeight = HIPS }
	local root = {
		Size = roblox.Vector3.new(2, ROOT, 1),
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
	function body.PivotTo(self, place)
		self.place = place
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
	ReplicatedStorage = { Shared = { DockPlan = DockPlan } },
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
		Vector3 = roblox.Vector3,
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

local first, second: any, any = {}, {}
BotPilots.seat(first, "Rusty Otter", lend())
BotPilots.seat(second, "Loud Goose", lend())
assert(docks == -2 and seated() == 2 and BotPilots.list()[made[1]] == first)
assert(made[1].Name == "Rusty Otter" and made[1].humanoid.DisplayName == "Rusty Otter")
assert(plugged[made[1]] and plugged[made[2]], "A mech can stand on the head of a bot's pilot in its rig")
local soles = made[1].place.Position.Y - ROOT / 2 - HIPS
assert(math.abs(soles - 17) < 1e-4, `A bot's pilot stands {soles - 17} studs off the base of the rig`)

-- The pilot dies with the mech, and the dock is free again a little later.
BotPilots.die(first)
assert(made[1].humanoid.Health == 0 and made[2].humanoid.Health == 100 and not made[1].gone)
for _, run in later do
	run()
end
assert(made[1].gone and docks == -1 and seated() == 1)
BotPilots.remove(first)

BotPilots.remove(second)
assert(made[2].gone and docks == 0 and seated() == 0, "A pilot stayed after the match")

-- The bot can leave before its pilot has loaded.
local late: any = {}
whileMaking = function()
	BotPilots.remove(late)
end
BotPilots.seat(late, "Mad Moose", lend())
assert(made[3].gone and docks == 0 and seated() == 0, "A pilot came after its bot had left")
print("ok: bots' pilots stand in their rigs, die with their mech and give the dock back")
