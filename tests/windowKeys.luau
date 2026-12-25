-- The keys that act for the mech stay quiet while a window such as the shop is open over it: X would leave it, E blink or
-- cloak it, F make it skate and Q spot an enemy, all behind the window. They run with the game's real code, and everything
-- around them is a stand-in that takes whatever it gets.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- Takes any call and gives another one of its kind.
local function anything(): any
	return setmetatable({}, {
		__index = function()
			return anything()
		end,
		__call = function()
			return anything()
		end,
	})
end

local isWindowOpen = false
local asked: { [string]: number } = {}
local presses: { [string]: any } = {}
-- What the server hears each key through.
local remotes: { [string]: any } = {}
for _, name in { "LeaveMech", "Skate", "Ability", "Spot" } do
	asked[name] = 0
	remotes[name] = {
		IsA = function()
			return true
		end,
		FireServer = function()
			asked[name] += 1
		end,
	}
end
local services: { [string]: any } = {
	ContextActionService = {
		BindAction = function(_, name: string, run)
			presses[name] = run
		end,
		GetAllBoundActionInfo = function()
			return {}
		end,
	},
	ReplicatedStorage = {
		WaitForChild = anything,
		FindFirstChild = function(_, name: string)
			return remotes[name]
		end,
	},
	Players = anything(),
	RunService = anything(),
	UserInputService = anything(),
}
local function find(_, name: string)
	return name
end
local source = fs.readFile("src/client/Pilot.luau")
local ends = "return { addLeaveButton, bindSkate, bindAbility, bindSpot }"
local binds: { any } = luau.load(string.gsub(source, "return Pilot%s*$", ends), {
	debugName = "Pilot",
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = { WaitForChild = find } },
		require = function(name: any)
			if name == "TouchButtons" then
				return {
					bind = function(action: string, _, _, run)
						presses[action] = run
					end,
				}
			elseif name ~= "HangarMenu" then
				return anything()
			end
			return {
				isOpen = function()
					return isWindowOpen
				end,
				tall = function()
					return 40
				end,
				edgeButton = anything,
			}
		end,
		Enum = roblox.Enum,
		Instance = { new = anything },
		UDim2 = roblox.UDim2,
		workspace = {
			CurrentCamera = { CFrame = roblox.CFrame.new() },
		},
	},
})()

local mech: any = {
	GetAttribute = function(_, name: string)
		return if name == "SkateSpeed" then 100 else nil
	end,
	GetChildren = function()
		return {}
	end,
}
local Begin = roblox.Enum.UserInputState.Begin
for at, name in { "LeaveMech", "Skate", "Ability", "Spot" } do
	local ok, problem = pcall(binds[at], mech)
	local press = presses[name]
	assert(press, `the key for {name} was never bound: {if ok then "" else problem}`)
	press(name, Begin)
	assert(asked[name] == 1, `without a window the key for {name} has to work`)
	isWindowOpen = true
	press(name, Begin)
	assert(asked[name] == 1, `the key for {name} worked behind an open window`)
	isWindowOpen = false
	press(name, Begin)
	assert(asked[name] == 2, `after the window closed the key for {name} has to work again`)
end
print("The mech's keys work, but not behind an open window")
