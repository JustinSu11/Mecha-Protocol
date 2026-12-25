--!strict
-- A controller can reach STAY on the countdown of a ride from Solo to Duo, which walking away doesn't call off. The
-- real SquadSigns module makes its bar here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local buttons: { [string]: any } = {}
local reachable: { [any]: boolean } = {}

-- Anything that only has to take what the code does with it.
local function any_(): any
	local made: any = {}
	return setmetatable(made, {
		__index = function(self, name: string)
			local field = any_()
			rawset(self, name, field)
			return field
		end,
		__call = function()
			return any_()
		end,
		__add = function()
			return any_()
		end,
	})
end

local ui = any_()
ui.button = function(_, text: string)
	buttons[text] = any_()
	return buttons[text]
end
local pad = {
	addMenu = function(button: any)
		reachable[button] = true
	end,
}

local environment: { [string]: any } = {
	game = {
		GetService = function()
			return any_()
		end,
	},
	script = {
		Parent = {
			WaitForChild = function(_, name: string)
				return name
			end,
		},
	},
	require = function(name: any)
		return if name == "ShopUi" then ui elseif name == "Pad" then pad else any_()
	end,
	Instance = { new = any_ },
	workspace = any_(),
	task = { spawn = function() end },
}
for _, name in { "Vector2", "Vector3", "Color3", "UDim2", "UDim", "Enum", "CFrame" } do
	environment[name] = (roblox :: any)[name]
end
local SquadSigns = luau.load(fs.readFile("src/client/SquadSigns.luau"), {
	environment = setmetatable(environment, { __index = getfenv() }),
})()
SquadSigns.start()

assert(buttons.Stay, "The countdown has no STAY button")
assert(reachable[buttons.Stay], "A controller can't reach STAY, so its player can't call off the ride")
print("ok: a controller can reach STAY on the countdown of a ride")
