-- In a mech on the smallest iPhone, "5 minutes played" lay over FIRE (Studio's device emulator, 2026-12-25). A small alert
-- waits while a thumb button is where it would be, and the player's own reward isn't lost when the match starts before
-- that. Runs the real src/client/AlertBanner.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- A stand-in for an instance, or for anything that is only set up.
local function thing(fields: any?): any
	local item: any = fields or {}
	return setmetatable(item, {
		__index = function(_, name)
			local made = thing()
			rawset(item, name, made)
			return made
		end,
		__call = function()
			return thing()
		end,
	})
end

local rung = 0
local boxes: { any } = {}
local earned: () -> ()
local player = {
	GetAttribute = function(_, name: string)
		return if name == "EarnedTimeReward" then 5 else nil
	end,
	GetAttributeChangedSignal = function(_, name: string)
		return {
			Connect = function(_, run)
				if name == "EarnedTimeReward" then
					earned = run
				end
			end,
		}
	end,
}
local corner: any = nil
local modules: { [string]: any } = {
	GameSounds = {
		play = function(name: string)
			rung += if name == "Reward" then 1 else 0
		end,
	},
	LevelCard = {
		isShown = function()
			return false
		end,
	},
	TipEdge = {
		of = function()
			return 0
		end,
	},
	TopSlot = {
		hasCard = false,
		blockers = function()
			return {}
		end,
	},
	TouchButtons = {
		boxes = function()
			return boxes
		end,
	},
	ShopUi = thing({
		pick = function(_, phone)
			return phone
		end,
	}),
}
for _, name in
	{
		"AlertLayout",
		"Crates",
		"EdgeColumn",
		"FirstSteps",
		"Grades",
		"MatchRewards",
		"NoticeLayout",
		"Parts",
		"ServerBoost",
		"TimeRewards",
		"UiText",
	}
do
	modules[name] = (require)(`../src/shared/{name}`)
end
local shared: any = thing({
	GetAttribute = function() end,
	WaitForChild = function(self, name: string)
		return if name == "Shared" then self else name
	end,
})
local AlertBanner = luau.load(luau.compile(fs.readFile("src/client/AlertBanner.luau")), {
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return if name == "Players"
					then { LocalPlayer = player }
					elseif name == "ReplicatedStorage" then shared
					else thing()
			end,
		},
		script = { Parent = shared },
		require = function(name: string): any
			return modules[name] or thing()
		end,
		Instance = {
			new = function()
				local item = thing()
				corner = corner or item
				return item
			end,
		},
		Color3 = roblox.Color3,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Enum = thing(),
		TweenInfo = thing(),
		task = { spawn = function() end },
	}, { __index = getfenv() }) :: any,
})() :: any

local update = AlertBanner.create(thing({
	AbsolutePosition = roblox.Vector2.zero,
	IsA = function()
		return true
	end,
}))
local screen = roblox.Vector2.new(667, 375 - 58)
-- FIRE, and the FIGHT plate over the mech with its line, which ends at 67.
boxes = { { left = 561, right = 650, top = 74, bottom = 164 } }
earned()
update(false, false, screen, 67, 0)
assert(rung == 0 and corner.Visible == false, "the reward lies over FIRE")
-- The match starts, and after it the pilot is on foot again.
update(true, false, screen, 0, 0)
boxes = {}
update(false, false, screen, 0, 0)
assert(rung == 1 and corner.Visible == true, "the reward is lost once the match starts")
update(false, false, screen, 0, 0)
assert(rung == 1, "the reward comes twice")
print("ok: small alerts keep clear of the thumb buttons")
