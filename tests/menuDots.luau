-- A red dot on the folded menu button always leads to a button with a dot: crates that wait show on Shop, and new
-- stock in the shop doesn't call the player in. Runs the real src/client/HangarMenu.luau on a phone held sideways.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Crates = require("../src/shared/Crates")
local TextPx = require("../src/shared/TextPx")
local TouchSize = require("../src/shared/TouchSize")

-- A stand-in for anything on the screen: every field and method is there, and it knows its children by name.
local function thing(fields: { [string]: any }?, class: string?): any
	local values: { [string]: any } = fields or {}
	local children: { any } = {}
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key: string)
		if values[key] ~= nil then
			return values[key]
		elseif key == "IsA" then
			return function(_, name: string)
				return name == class or name == "GuiObject"
			end
		elseif key == "FindFirstChild" then
			return function(_, name: string)
				for _, child in children do
					if child.Name == name then
						return child
					end
				end
				return nil
			end
		elseif key == "GetAttribute" or string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		elseif key == "children" then
			return children
		end
		values[key] = thing()
		return values[key]
	end
	function meta.__newindex(self, key: string, value: any)
		values[key] = value
		if key == "Parent" and value then
			table.insert(value.children, self)
		end
	end
	function meta.__call()
		return thing()
	end
	function meta.__add()
		return thing()
	end
	meta.__sub = meta.__add
	return proxy
end

local mech = thing({ GetAttribute = function() end })
local mechs = thing({
	FindFirstChild = function()
		return mech
	end,
})
local player = thing({ UserId = 1, GetAttribute = function() end })
local shared = thing({
	WaitForChild = function(self, name: string)
		return if name == "Shared" then self else name
	end,
	FindFirstChild = function() end,
})
local services: { [string]: any } = {
	Players = thing({ LocalPlayer = player }),
	ProximityPromptService = thing({ Enabled = true }),
	ReplicatedStorage = shared,
}

local modules: { [string]: any } = {
	EdgeColumn = require("../src/shared/EdgeColumn"),
	TvScale = {
		fit = function() end,
		size = function()
			return roblox.Vector2.new(844, 390)
		end,
	},
}
local made: { any } = {}
-- The sizes are a phone's, as HangarMenu works out places from them.
modules.ShopUi = thing({
	tall = function(pixels: number)
		return TouchSize.button(pixels, true)
	end,
	pick = function(_, phone: number)
		return phone
	end,
	text = function(design: number, phone: number?)
		return TextPx.size(design, true, phone)
	end,
	button = function(parent: any, text: string)
		local button = thing({ Name = text }, "TextButton")
		button.Parent = parent
		table.insert(made, button)
		return button
	end,
})

local HangarMenu = luau.load(fs.readFile("src/client/HangarMenu.luau"), {
	debugName = "HangarMenu",
	environment = setmetatable({
		game = {
			GetService = function(_, service: string)
				return services[service] or thing()
			end,
		},
		workspace = {
			WaitForChild = function()
				return mechs
			end,
			FindFirstChild = function()
				return mechs
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, module: string)
					return module
				end,
			},
		},
		require = function(module: string)
			modules[module] = modules[module] or thing()
			return modules[module]
		end,
		Instance = {
			new = function(class: string)
				return thing({}, class)
			end,
		},
		Enum = roblox.Enum,
		UDim = roblox.UDim,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Color3 = roblox.Color3,
	}, { __index = getfenv() }),
})() :: any

local shop = HangarMenu.create("Shop", -3, true, true)
local daily = HangarMenu.create("Daily", -1, true, true)
local burger: any = nil
for _, button in made do
	if button.Name == "Menu" then
		burger = button
	end
end
local function dotted(button: any): boolean
	shop.update(true)
	daily.update(true)
	local dot = button:FindFirstChild("New")
	return dot ~= nil and dot.Visible == true
end
assert(not dotted(burger) and not dotted(shop.toggle), "a dot with nothing new")

HangarMenu.markNew("Black Market", true)
assert(not dotted(burger), "new stock puts a dot on the menu button, and no button in it says why")
assert(not dotted(shop.toggle), "new stock calls the player into the shop")

HangarMenu.markNew("Crates", true)
assert(dotted(shop.toggle), "crates wait, and the Shop button has no dot")
assert(dotted(burger), "crates wait, and the menu button has no dot")
HangarMenu.markNew("Crates", false)
assert(not dotted(shop.toggle) and not dotted(burger), "the dot stays after the crates were seen")

HangarMenu.dot(daily.toggle, true)
assert(dotted(burger), "new contracts on Daily don't show on the menu button")
HangarMenu.dot(daily.toggle, false)
assert(not dotted(burger), "the menu button keeps its dot after Daily lost its own")

-- The leaderboard isn't one of these windows, and covered half of the buttons on a tablet and a TV.
assert(burger.Visible == true, "no menu button to hide")
HangarMenu.cover(true)
shop.update(true)
assert(burger.Visible == false, "the menu button shows beside the leaderboard")
HangarMenu.cover(false)
assert(burger.Visible == true, "the menu button stays away after the leaderboard closed")

-- The dot for crates goes once the player has seen them, and comes back for new ones.
local isOn, seen = Crates.dot(2, 0, false)
assert(isOn, "two crates wait and nothing says so")
isOn, seen = Crates.dot(2, seen, true)
assert(not isOn, "the dot stays while the player looks at the crates")
isOn, seen = Crates.dot(2, seen, false)
assert(not isOn, "the dot never clears")
isOn, seen = Crates.dot(3, seen, false)
assert(isOn, "a new crate has no dot")
isOn, seen = Crates.dot(0, seen, false)
assert(not isOn, "a dot with no crates")
isOn = Crates.dot(1, seen, false)
assert(isOn, "a crate won after all were opened has no dot")

-- The buttons are in the order of the approved frame, docs/screens/robocraft/hangar.jpg.
local order = {}
for at, name in { "Shop", "Inventory", "Daily", "Achievements", "Travel", "Invite", "Clan" } do
	local file = ({
		Shop = "StoreScreen",
		Inventory = "InventoryScreen",
		Daily = "ContractScreen",
		Achievements = "AchievementScreen",
		Travel = "TravelScreen",
		Invite = "InviteButton",
		Clan = "ClanScreen",
	})[name]
	local slot = string.match(fs.readFile(`src/client/{file}.luau`), `HangarMenu%.create%("{name}", (%-?%d+)`)
	order[at] = assert(tonumber(slot), `no button for {name}`)
	assert(at == 1 or order[at] > order[at - 1], `the {name} button is out of order`)
end

print(
	"ok: every dot leads to a button, the menu makes room for the leaderboard, crate dots clear once seen, and the buttons are in the frame's order"
)
