--!strict
-- The windows of the hangar: a button at the left edge for each, and one window open at a time.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local UiText = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UiText"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Track = require(script.Parent:WaitForChild("Track"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local HangarMenu = {}

export type Menu = {
	toggle: TextButton,
	window: Ui.Window,
	-- The list inside the window. Give its children a LayoutOrder.
	panel: ScrollingFrame,
	-- The button in the heading. A screen turns it into "BACK" while it shows a second page.
	close: TextButton,
	-- A column at the left for a big 3D view, shown only while `split` is on. The list then takes the rest.
	side: Frame,
	split: (on: boolean, onRight: boolean?) -> (),
	isShown: () -> boolean,
	show: () -> (),
	hide: () -> (),
	-- Call often. The button only shows if it is wanted, the mech is docked and no other window is open.
	-- With `whilePiloting`, the window also works in the mech, except during a match.
	update: (wanted: boolean, whilePiloting: boolean?) -> (),
}

local opened: Frame? = nil
local hideOpened: (() -> ())? = nil

-- The tabs of the shop window, and what opens each one. The shop opens on the first.
local TABS = { "Featured", "Parts", "Crates", "Black Market" }
local openTab: { [string]: () -> () } = {}
-- Every window's row of tabs, to put the red dots on all of them.
local tabRows: { { open: string, tabs: { [string]: TextButton } } } = {}
local news: { [string]: boolean } = {}
-- How much of a split window the 3D column takes.
local SIDE_SHARE = 0.42

-- Closes whichever window is open.
function HangarMenu.close()
	local hide = hideOpened
	if hide then
		hide()
	end
end

-- Whether one of the windows is open.
-- Whether the match results are up. They need the room, so the buttons on foot hide meanwhile.
function HangarMenu.showsResults(): boolean
	local state = ReplicatedStorage:FindFirstChild("MatchState")
	return state ~= nil and state:GetAttribute("Phase") == "End"
end

function HangarMenu.isOpen(): boolean
	return opened ~= nil
end

-- The color of each button at the left edge, so a player finds one by its color (the top games' menus do the same).
-- Buttons not listed are blue.
local EDGE_COLORS: { [string]: Color3 } = {
	DAILY = Color3.fromHex("#ffcf2e"),
	TRAVEL = Color3.fromHex("#38bdf8"),
	ACHIEVEMENTS = Color3.fromHex("#b45cff"),
	SHOP = Color3.fromHex("#33d14a"),
	INVENTORY = Color3.fromHex("#ff7a45"),
	INVITE = Color3.fromHex("#ff6fb5"),
	["LEAVE MECH (X)"] = Color3.fromHex("#ff4a4a"),
}
-- Dark text reads better than white on these.
local DARK_TEXT: { [string]: boolean } = { DAILY = true }
-- The short names under the square buttons, from the design. The rest keep the text they were made with.
local SHORT_NAMES: { [string]: string } = {
	DAILY = "Daily",
	TRAVEL = "Travel",
	ACHIEVEMENTS = "Awards",
	SHOP = "Shop",
	INVENTORY = "Parts",
	INVITE = "Invite",
	["LEAVE MECH (X)"] = "Leave (X)",
}
-- The icon in a square button, and the gap from the square to its name, in pixels.
local ICON_SIZE, NAME_GAP = 32, 6

-- Puts a square button's name on the side away from the edge of the screen.
function HangarMenu.placeEdgeName(button: TextButton, isRight: boolean)
	local name = button:FindFirstChild("EdgeName")
	if name and name:IsA("TextLabel") then
		name.AnchorPoint = Vector2.new(if isRight then 1 else 0, 0.5)
		name.Position = if isRight then UDim2.new(0, -NAME_GAP, 0.5, 0) else UDim2.new(1, NAME_GAP, 0.5, 0)
		name.TextXAlignment = if isRight then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left
	end
end

-- Changes what an edge button says: the name beside a square button, or the text on a wide one.
function HangarMenu.setEdgeText(button: TextButton, text: string)
	local name = button:FindFirstChild("EdgeName")
	if name and name:IsA("TextLabel") then
		name.Text = text
	else
		button.Text = text
	end
end

-- One of the buttons at the left edge of the screen. Other screens use it for theirs, so the edge stays one column.
-- A button with an uploaded icon is a colored square with its name beside it, like the top games' side menus.
-- One without an icon stays a wide button with its text on it.
function HangarMenu.edgeButton(parent: Instance, text: string): TextButton
	local button = ShopUi.button(parent, text)
	button:AddTag(ShopUi.CONTROL)
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Size = UDim2.fromOffset(150, EdgeColumn.HEIGHT)
	button.TextSize = 17
	button.TextXAlignment = Enum.TextXAlignment.Left
	button.TextTruncate = Enum.TextTruncate.AtEnd
	button.TextWrapped = false
	local color = EDGE_COLORS[text]
	if color then
		ShopUi.flat(button)
		button.BackgroundColor3 = color
		if DARK_TEXT[text] then
			button.TextColor3 = ShopUi.colors.ink
			button.TextStrokeTransparency = 1
		end
	end
	local image = UiImages.icon(text)
	if not image then
		local padding = Instance.new("UIPadding")
		padding.PaddingLeft = UDim.new(0, 14)
		padding.PaddingRight = UDim.new(0, 6)
		padding.Parent = button
		return button
	end
	button.Size = UDim2.fromOffset(EdgeColumn.HEIGHT, EdgeColumn.HEIGHT)
	button.Text = ""
	local icon = Instance.new("ImageLabel")
	icon.Name = "Icon"
	icon.BackgroundTransparency = 1
	icon.Image = image
	icon.AnchorPoint = Vector2.new(0.5, 0.5)
	icon.Position = UDim2.fromScale(0.5, 0.5)
	icon.Size = UDim2.fromOffset(ICON_SIZE, ICON_SIZE)
	icon.Parent = button
	-- The name sits outside the square, in outlined text so it reads over the hangar.
	local name = Instance.new("TextLabel")
	name.Name = "EdgeName"
	name.BackgroundTransparency = 1
	name.AutomaticSize = Enum.AutomaticSize.X
	name.Size = UDim2.fromOffset(0, EdgeColumn.HEIGHT)
	name.Font = button.Font
	name.TextSize = 18
	name.TextColor3 = Color3.new(1, 1, 1)
	name.TextStrokeColor3 = ShopUi.colors.ink
	name.TextStrokeTransparency = 0
	name.Text = SHORT_NAMES[text] or text
	name.Parent = button
	HangarMenu.placeEdgeName(button, false)
	return button
end

-- `slot` is the row of the button in `EdgeColumn`, counted down from the middle. A `wide` window has room for
-- several shop cards side by side on a big screen. A `shop` window fills the screen and has the shop's tabs.
function HangarMenu.create(name: string, slot: number, wide: boolean?, shop: boolean?): Menu
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	-- In front of the match text, which the window covers on a phone.
	gui.DisplayOrder = 2
	gui.ResetOnSpawn = false
	local toggle = HangarMenu.edgeButton(gui, string.upper(name))
	local window = ShopUi.window(gui, name)
	local frame = window.frame
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = if shop then UDim2.new(1, -12, 1, -12) else UDim2.new(1, -20, 1, -20)
	frame.Visible = false
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = if shop then Vector2.new(1224, 664) elseif wide then Vector2.new(780, 560) else Vector2.new(400, 560)
	limit.Parent = frame
	local panel = if shop then ShopUi.scroll(window.body, 12, 14) else ShopUi.scroll(window.body, 8, 10)
	panel.Size = UDim2.fromScale(1, 1)
	local side = Instance.new("Frame")
	side.Name = "Side"
	side.BackgroundTransparency = 1
	side.Size = UDim2.fromScale(SIDE_SHARE, 1)
	side.Visible = false
	side.Parent = window.body
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	gui.Parent = player:WaitForChild("PlayerGui")

	local function hide()
		frame.Visible = false
		if opened == frame then
			opened, hideOpened = nil, nil
		end
	end
	return {
		toggle = toggle,
		window = window,
		panel = panel,
		close = window.close,
		side = side,
		split = function(on: boolean, onRight: boolean?)
			local top = panel.Position.Y.Offset
			side.Visible = on
			side.Position = UDim2.new(if onRight then 1 - SIDE_SHARE else 0, 0, 0, top)
			side.Size = UDim2.new(SIDE_SHARE, 0, 1, -top)
			panel.Position = UDim2.new(if on and not onRight then SIDE_SHARE else 0, 0, 0, top)
			panel.Size = UDim2.new(if on then 1 - SIDE_SHARE else 1, 0, 1, -top)
		end,
		hide = hide,
		isShown = function()
			return frame.Visible
		end,
		show = function()
			if not opened then
				opened, hideOpened = frame, hide
				frame.Visible = true
				Ui.pop(frame)
				Track.screen(name)
			end
		end,
		update = function(wanted: boolean, whilePiloting: boolean?)
			local mech = mechs:FindFirstChild(tostring(player.UserId))
			local piloting = mech ~= nil and mech:GetAttribute("Piloted") == true
			local allowed = mech ~= nil and mech:GetAttribute("InMatch") ~= true and (whilePiloting or not piloting)
			-- The builder turns prompts off while it is open.
			local free = allowed and ProximityPromptService.Enabled
			local row = if piloting then EdgeColumn.pilotRow(slot) else slot
			local height = gui.AbsoluteSize.Y
			local isRight, y = EdgeColumn.isRight(row, height, piloting), EdgeColumn.middle(row, height, piloting)
			toggle.AnchorPoint = Vector2.new(if isRight then 1 else 0, 0.5)
			toggle.Position = if isRight then UDim2.new(1, -10, 0, y) else UDim2.fromOffset(10, y)
			HangarMenu.placeEdgeName(toggle, isRight)
			if not free then
				hide()
			end
			toggle.Visible = free and wanted and not opened and not HangarMenu.showsResults()
		end,
	}
end

-- Makes a window one of the shop's tabs: the player's Scrap goes in the heading and a pill for every tab below it.
-- The window must be made with `shop`.
function HangarMenu.addTab(menu: Menu, name: string, open: () -> ())
	local player = Players.LocalPlayer
	openTab[name] = open
	menu.window.title.Text = "Shop"
	menu.window.title.Size = UDim2.new(1, -300, 1, -4)
	local scrap = ShopUi.scrapPill(menu.window.header)
	scrap.AnchorPoint = Vector2.new(1, 0.5)
	scrap.Position = UDim2.new(1, -66, 0.5, -2)
	scrap.Size = UDim2.fromOffset(0, 40)
	-- The close button grows into "BACK" on a second page.
	menu.close:GetPropertyChangedSignal("Size"):Connect(function()
		scrap.Position = UDim2.new(1, -22 - menu.close.Size.X.Offset, 0.5, -2)
	end)
	local function showScrap()
		local held = player:GetAttribute("Scrap")
		scrap.Text = `SCRAP {UiText.number(if typeof(held) == "number" then held else 0)}`
	end
	player:GetAttributeChangedSignal("Scrap"):Connect(showScrap)
	showScrap()
	menu.panel.Position = UDim2.fromOffset(0, ShopUi.TABS_HEIGHT)
	menu.panel.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT)
	local tabs = ShopUi.tabs(menu.window.body, TABS)
	table.insert(tabRows, { open = name, tabs = tabs })
	for other, tab in tabs do
		ShopUi.pickTab(tab, other == name)
		ShopUi.markNew(tab, other ~= name and news[other] == true)
		tab.Activated:Connect(function()
			local show = openTab[other]
			if other ~= name and show then
				menu.hide()
				show()
			end
		end)
	end
end

-- Opens one of the shop's tabs, such as "Featured".
function HangarMenu.open(name: string)
	local show = openTab[name]
	if show then
		show()
	end
end

-- Puts a red dot on a shop tab while it has something new, on every window's row of tabs.
function HangarMenu.markNew(name: string, isNew: boolean)
	if news[name] == isNew then
		return
	end
	news[name] = isNew
	for _, row in tabRows do
		local tab = row.tabs[name]
		-- The open tab never needs a dot: the player is looking at it.
		if tab and row.open ~= name then
			ShopUi.markNew(tab, isNew)
		end
	end
end

return HangarMenu
