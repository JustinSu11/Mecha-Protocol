-- CLIMB IN names the controller's button as soon as one connects, like the other hints. Roblox only says that a prompt is
-- for a controller after its first press. Runs the real src/client/PromptPanel.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- A stand-in for an instance, or for anything that is only set up.
local function thing(): any
	local item: any = {}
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

local onPad = false
local switched: () -> () = function() end
local keys: { any } = {}
local modules: { [string]: any } = {
	KeyNames = {
		onPad = function()
			return onPad
		end,
		pad = function()
			return "X"
		end,
		follow = function(_, show)
			switched = show
			show()
		end,
	},
	ShopUi = setmetatable({
		colors = thing(),
		fonts = thing(),
		pick = function(pc: number)
			return pc
		end,
		tall = function(pixels: number)
			return pixels
		end,
		key = function(_, text: string)
			local key: any = { Text = text }
			table.insert(keys, key)
			return key
		end,
	}, {
		__index = function()
			return function()
				return thing()
			end
		end,
	}),
}
local PromptPanel = luau.load(luau.compile(fs.readFile("src/client/PromptPanel.luau")), {
	environment = {
		game = {
			GetService = function()
				return {
					GetStringForKeyCode = function()
						return "E"
					end,
				}
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			return modules[name]
		end,
		Instance = { new = thing },
		Enum = roblox.Enum,
		UDim2 = roblox.UDim2,
	},
})()

local input = roblox.Enum.ProximityPromptInputType
local function prompt(): any
	local made = thing()
	made.ActionText, made.ObjectText = "Climb in", ""
	return made
end
PromptPanel.create(prompt(), input.Keyboard)
assert(keys[1].Text == "E", "a keyboard isn't told its key")
onPad = true
switched()
assert(keys[1].Text == "X", "CLIMB IN keeps saying E after a controller connected")
PromptPanel.create(prompt(), input.Keyboard)
assert(keys[2].Text == "X", "a prompt that shows with a controller connected says E")
onPad = false
switched()
assert(keys[2].Text == "E", "the key doesn't come back with the keyboard")

print("ok: a prompt names the button of what the player holds")
