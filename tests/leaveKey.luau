-- X leaves the mech in the hangar, but not while a window such as the shop is open over it: the Leave button is hidden
-- then too. The key runs with the game's real code, and everything around it is a stand-in that takes whatever it gets.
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

local isWindowOpen, asked = false, 0
local press: any = nil
local leave: any = {
	IsA = function()
		return true
	end,
	FireServer = function()
		asked += 1
	end,
}
local services: { [string]: any } = {
	ContextActionService = {
		BindAction = function(_, name: string, run)
			if name == "LeaveMech" then
				press = run
			end
		end,
	},
	ReplicatedStorage = {
		WaitForChild = anything,
		FindFirstChild = function(_, name: string)
			return if name == "LeaveMech" then leave else nil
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
local addLeaveButton = luau.load(string.gsub(source, "return Pilot%s*$", "return addLeaveButton"), {
	debugName = "Pilot",
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = { WaitForChild = find } },
		require = function(name: any)
			if name ~= "HangarMenu" then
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
	},
})()

local mech: any = {
	GetAttribute = function()
		return nil
	end,
}
local ok, problem = pcall(addLeaveButton, mech)
assert(press, `the key for leaving was never bound: {if ok then "" else problem}`)

local Begin = roblox.Enum.UserInputState.Begin
press("LeaveMech", Begin)
assert(asked == 1, "X in the hangar has to leave the mech")
isWindowOpen = true
press("LeaveMech", Begin)
assert(asked == 1, "X over an open window left the mech behind it")
isWindowOpen = false
press("LeaveMech", Begin)
assert(asked == 2, "after the window closed X has to leave the mech again")
print("X leaves the mech, but not from behind an open window")
