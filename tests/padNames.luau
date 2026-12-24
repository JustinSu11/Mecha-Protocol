-- The hints name a button as the controller in the player's hand has it: a PlayStation has no B, Y or RT. The card after
-- being destroyed and the first fight's prompts run with the game's real code. Roblox is a stand-in for a PlayStation.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Enum = roblox.Enum
local PLAYSTATION: { [string]: string } = {
	ButtonA = "ButtonCross",
	ButtonB = "ButtonCircle",
	ButtonX = "ButtonSquare",
	ButtonY = "ButtonTriangle",
	ButtonR1 = "ButtonR1",
	ButtonR2 = "ButtonR2",
}

local function nothing() end
-- A piece of a screen: it takes anything, and the test reads what it was told to show.
local pieces: { any } = {}
local function piece(): any
	local made = setmetatable({ Activated = { Connect = nothing }, AddTag = nothing }, {
		__index = function()
			return nil
		end,
	})
	table.insert(pieces, made)
	return made
end

local attributes: { [string]: any } = { Guide = "Crate" }
local humanoid = { Health = 100 }
local player = {
	UserId = 7,
	Character = {
		FindFirstChildOfClass = function()
			return humanoid
		end,
	},
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
}
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	UserInputService = {
		PreferredInput = Enum.PreferredInput.Gamepad,
		GetStringForKeyCode = function(_, code: any)
			return PLAYSTATION[code.Name] or ""
		end,
	},
}
local modules: { [string]: any } = {
	HudText = {
		gains = function()
			return ""
		end,
	},
	UiText = {
		number = tostring,
		colored = function(text: string)
			return text
		end,
		escape = function(text: string)
			return text
		end,
	},
	ShopUi = {
		panel = piece,
		label = piece,
		button = piece,
		text = function(size: number)
			return size
		end,
		key = function(_, text: string)
			local made = piece()
			made.Text = text
			return made
		end,
		tint = nothing,
		colors = setmetatable({}, {
			__index = function()
				return roblox.Color3.new()
			end,
		}),
		fonts = {},
	},
	PadKeys = {
		create = function()
			return nothing
		end,
		isUsed = function()
			return true
		end,
	},
	HangarMenu = {},
	Trigger = {},
	TvScale = {},
}
local folder: any = {}
function folder.WaitForChild(_, name: string): any
	return if name == "Shared" then folder else name
end
folder.FindFirstChild = nothing
services.ReplicatedStorage = folder
local function load(path: string): any
	local environment: { [string]: any } = {
		game = {
			GetService = function(_, name: string)
				return services[name] or {}
			end,
		},
		script = { Parent = folder },
		workspace = { FindFirstChild = nothing },
		Instance = { new = piece },
		require = function(name: string)
			return modules[name]
		end,
	}
	for _, name in { "Vector2", "Color3", "UDim2", "UDim", "Enum" } do
		environment[name] = (roblox :: any)[name]
	end
	return luau.load(fs.readFile(path), { environment = setmetatable(environment, { __index = getfenv() }) })()
end
modules.FightButton = { PAD = (roblox :: any).Enum.KeyCode.ButtonR3 }
modules.KeyNames = load("src/client/KeyNames.luau")
modules.FirstFight = load("src/shared/FirstFight.luau")

-- The first fight.
local Guide = load("src/client/Guide.luau")
local _, crate = Guide.read()
assert(crate == "Press Triangle to open your free Rustbox", `The crate step says "{crate}"`)
attributes.Guide = "Repair"
local _, repair = Guide.read()
assert(repair == "Stand still and press Square to repair", `The repair step says "{repair}"`)
attributes.Guide = "Aim"
-- Firing shows once the crosshair was on the target, which the server's stand-in can't do, so the prompt is asked.
local fire = modules.FirstFight.prompt("Aim", {
	input = "Gamepad",
	isPiloting = true,
	hasAimed = true,
	isRepairing = false,
	hasCrateFailed = false,
	pad = { open = "Triangle", fire = "R2", repair = "Square" },
})
assert(fire == "Hold R2 to fire", `The aim step says "{fire}"`)

-- The card after being destroyed.
local AfterDeath = load("src/client/AfterDeath.luau")
local show = AfterDeath.create(piece())
show("Fight", { scrap = 1, xp = 1 }, false, roblox.Vector2.new(1920, 1080))
local names: { string } = {}
for _, made in pieces do
	local text = rawget(made, "Text")
	if text == "B" or text == "Circle" then
		table.insert(names, text)
	end
end
assert(table.concat(names, ",") == "Circle", `The Hangar button shows {table.concat(names, ",")}`)
print("ok: the hints name the buttons of a PlayStation controller")
