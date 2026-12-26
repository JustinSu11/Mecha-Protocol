-- The three buttons at the left edge of the hangar, as Justin asked on 2026-12-24: the shop, under it the menu with all the
-- others in it, and under that the settings. A red dot on the menu's button always leads to a button with a dot. Crates
-- that wait show on the shop's, and new stock doesn't call the player in. Runs the real src/client/HangarMenu.luau.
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

local screen, piloted = roblox.Vector2.new(844, 390), false
local mech = thing({
	GetAttribute = function(_, name: string)
		return name == "Piloted" and piloted
	end,
})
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
			return screen
		end,
	},
}
local made: { any } = {}
-- What a press of each button runs.
local pressed: { [any]: { () -> () } } = {}
local function press(button: any)
	for _, run in pressed[button] do
		run()
	end
end
local onPad = false
modules.KeyNames = {
	onPad = function()
		return onPad
	end,
	pad = function(code)
		return code.Name
	end,
	follow = function() end,
}
-- The keys that each button shows, such as a controller's.
local keys: { any } = {}
local function keyOn(button: any): string?
	for _, key in keys do
		if key.Parent == button and key.Visible == true then
			return key.Text
		end
	end
	return nil
end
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
	key = function(parent: any, text: string)
		local key = thing({ Text = text, Visible = true })
		key.Parent = parent
		table.insert(keys, key)
		return key
	end,
	button = function(parent: any, text: string)
		local runs: { () -> () } = {}
		local button = thing({
			Name = text,
			TextTransparency = 0,
			FindFirstAncestorOfClass = function()
				return thing()
			end,
			Activated = {
				Connect = function(_, run: () -> ())
					table.insert(runs, run)
				end,
			},
		}, "TextButton")
		pressed[button] = runs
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
local invite = HangarMenu.create("Invite", 2)
local settings = HangarMenu.create("Settings", 6, false, true)
local burger: any = nil
for _, button in made do
	if button.Name == "Menu" then
		burger = button
	end
end
-- What the screens do several times a second. Only the shop and Invite also show in a mech.
local function update()
	shop.update(true, true)
	invite.update(true, true)
	daily.update(true)
	settings.update(true)
end
local function dotted(button: any): boolean
	update()
	local dot = button:FindFirstChild("New")
	return dot ~= nil and dot.Visible == true
end
assert(not dotted(burger) and not dotted(shop.toggle), "a dot with nothing new")

HangarMenu.markNew("Black Market", true)
assert(not dotted(burger), "new stock puts a dot on the menu button, and no button in it says why")
assert(not dotted(shop.toggle), "new stock calls the player into the shop")

HangarMenu.markNew("Crates", true)
assert(dotted(shop.toggle), "crates wait, and the Shop button has no dot")
assert(not dotted(burger), "crates wait in the shop, and the dot on the menu button leads nowhere")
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

-- On every device only the three show, one below the other. The menu opens the rest beside them, and they stay in place.
local function at(button: any): (number, number)
	return button.Position.X.Offset, button.Position.Y.Offset
end
for name, size in
	{
		["a phone on its side"] = { 844, 332 },
		["an upright phone"] = { 402, 816 },
		["a tablet"] = { 1180, 762 },
		["a PC"] = { 1280, 662 },
		["a TV"] = { 1280, 681 },
	}
do
	screen = roblox.Vector2.new(size[1], size[2])
	update()
	local shown: { any } = {}
	for _, button in made do
		if button.Visible == true then
			table.insert(shown, button)
		end
	end
	assert(#shown == 3, `{#shown} buttons instead of three on {name}`)
	assert(shop.toggle.Visible and burger.Visible and settings.toggle.Visible, `the wrong three on {name}`)
	local x, shopY = at(shop.toggle)
	local menuX, menuY = at(burger)
	local lastX, lastY = at(settings.toggle)
	assert(x == menuX and x == lastX and shopY < menuY and menuY < lastY, `the three are out of order on {name}`)
	assert(shop.toggle.TextTransparency == 0, `the shop's button has no name on {name}`)

	press(burger)
	assert(daily.toggle.Visible and invite.toggle.Visible, `the open menu lacks a button on {name}`)
	for _, button in { daily.toggle, invite.toggle } do
		local left, y = at(button)
		assert(left >= menuX + burger.Size.X.Offset, `the open menu covers its own button on {name}`)
		assert(y >= shopY, `the open menu starts above the shop on {name}`)
	end
	local _, stillY = at(shop.toggle)
	local _, stillLast = at(settings.toggle)
	assert(stillY == shopY and stillLast == lastY, `the open menu moves the other buttons on {name}`)
	assert(HangarMenu.coversTop() == (size[1] < 500 or size[2] < 500), `the open menu and the tip share {name}`)
	press(burger)
	assert(not daily.toggle.Visible and not invite.toggle.Visible, `the menu doesn't close on {name}`)
	press(burger)
	press(daily.toggle)
	assert(not daily.toggle.Visible, `the menu stays open after a pick on {name}`)
	assert(not HangarMenu.coversTop(), `the closed menu hides the tip on {name}`)
end

-- In a mech a phone only has room for the shop's icon, in a square, and Invite is in the menu.
screen, piloted = roblox.Vector2.new(844, 332), true
update()
assert(shop.toggle.Visible and shop.toggle.Size.X.Offset == 44, "the shop has no button in a mech")
assert(shop.toggle.TextTransparency == 1, "the shop's name is cut off in a mech")
assert(burger.Visible and not invite.toggle.Visible, "Invite isn't in the menu in a mech on a phone")
assert(not settings.toggle.Visible and not HangarMenu.isOnFoot(), "the settings show in a mech")
-- A big screen has room for it right below the shop, so a menu with one button would only cost a press.
screen = roblox.Vector2.new(1280, 662)
update()
assert(
	shop.toggle.Visible and invite.toggle.Visible and not burger.Visible,
	"a pilot on a PC has a menu for one button"
)
assert(invite.toggle.Position.Y.Offset == shop.toggle.Position.Y.Offset + 48, "Invite isn't right below the shop")
piloted, screen = false, roblox.Vector2.new(844, 332)
update()
assert(HangarMenu.isOnFoot(), "the three don't come back on foot")

-- With a controller on foot, the menu's button says that left on the D-pad goes there. In the yard the D-pad switches the
-- mech's weapons, so there the shop's button names View, which Roblox answers by selecting the lowest SelectionOrder.
onPad = true
for name, size in { ["a phone"] = { 844, 332 }, ["a TV"] = { 1280, 681 } } do
	screen, piloted = roblox.Vector2.new(size[1], size[2]), false
	update()
	assert(keyOn(burger) == "DPadLeft" and keyOn(shop.toggle) == nil, `wrong hint on foot on {name}`)
	piloted = true
	update()
	assert(keyOn(shop.toggle) == "ButtonSelect", `nothing says how to reach the shop from the mech on {name}`)
	assert(keyOn(burger) == nil, `the menu names a button that switches weapons on {name}`)
end
assert(shop.toggle.SelectionOrder < settings.toggle.SelectionOrder, "View doesn't land on the shop")
onPad = false
update()
assert(keyOn(shop.toggle) == nil, "a keyboard player is shown a controller's button")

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

-- The buttons in the menu are in the order of the approved frame, docs/screens/robocraft/hangar.jpg.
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
