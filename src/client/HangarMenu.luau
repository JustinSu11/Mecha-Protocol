--!strict
-- The windows of the hangar: a button at the left edge for each, and one window open at a time.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local UiText = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UiText"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Track = require(script.Parent:WaitForChild("Track"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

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
-- The open window while a scene hides it.
local tucked: Frame? = nil
local hideOpened: (() -> ())? = nil
-- Whether the open window is the shop, which fills the whole screen.
local isShopOpen = false

-- The tabs of the shop window, and what opens each one. The shop opens on the first.
local TABS = { "Featured", "Parts", "Crates", "Black Market", "Extras", "Season" }
local openTab: { [string]: () -> () } = {}
-- Every window's row of tabs, to put the red dots on all of them.
local tabRows: { { open: string, tabs: { [string]: TextButton } } } = {}
local news: { [string]: boolean } = {}
-- The keys that open the shop's tabs while the shop is open, in the order of TABS.
local TAB_KEYS = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
}
-- How much of a split window the 3D column takes. In the shop the thing stands in the hangar, with more room.
local SIDE_SHARE, SHOP_SIDE_SHARE = 0.42, 0.6
-- Room in the shop's heading for its name, and at the right for the Scrap and the close button.
local SHOP_NAME, SHOP_RIGHT = 74, 212
-- How see-through the dark layer between the hangar and the shop's cards is.
local SHOP_FADE = 0.75
-- The room inside the shop's list and around the panel of a page.
local SHOP_INSET, PAGE_GAP = 14, 10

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

-- Whether the shop is open. Its panels are see-through, so texts behind it should hide.
function HangarMenu.isShop(): boolean
	return opened ~= nil and isShopOpen
end

-- The short names on the buttons at the left edge, from the design. The rest keep the text they were made with.
local SHORT_NAMES: { [string]: string } = {
	DAILY = "Daily",
	TRAVEL = "Travel",
	ACHIEVEMENTS = "Awards",
	SHOP = "Shop",
	INVENTORY = "Parts",
	INVITE = "Invite",
	CLAN = "Clan",
	["LEAVE MECH (X)"] = "Leave (X)",
}
-- The icon on a button, and where the name starts with one and without one, in pixels.
local ICON_SIZE, ICON_LEFT, NAME_LEFT, PLAIN_LEFT = 24, 12, 44, 14

-- One of the buttons at the left edge of the screen. Other screens use it for theirs, so the edge stays one column.
-- They are see-through tabs with an orange icon and name, like the kinds in Robocraft's inventory.
function HangarMenu.edgeButton(parent: Instance, text: string): TextButton
	local button = ShopUi.button(parent, SHORT_NAMES[text] or text)
	button:AddTag(ShopUi.CONTROL)
	ShopUi.flat(button)
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Size = UDim2.fromOffset(150, EdgeColumn.HEIGHT)
	button.TextXAlignment = Enum.TextXAlignment.Left
	button.TextTruncate = Enum.TextTruncate.AtEnd
	button.TextWrapped = false
	button.BackgroundColor3 = ShopUi.colors.steel
	button.BackgroundTransparency = ShopUi.PANEL_FADE
	-- Leaving is red on every screen.
	local color = if text == "LEAVE MECH (X)" then ShopUi.colors.short else ShopUi.colors.rust
	button.TextColor3 = color
	local image = UiImages.icon(text)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, if image then NAME_LEFT else PLAIN_LEFT)
	padding.Parent = button
	if image then
		local icon = Instance.new("ImageLabel")
		icon.Name = "Icon"
		icon.BackgroundTransparency = 1
		icon.Image = image
		icon.ImageColor3 = color
		icon.AnchorPoint = Vector2.new(0, 0.5)
		icon.Position = UDim2.new(0, ICON_LEFT - NAME_LEFT, 0.5, 0)
		icon.Size = UDim2.fromOffset(ICON_SIZE, ICON_SIZE)
		icon.Parent = button
	end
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
	frame.Size = if shop then UDim2.fromScale(1, 1) else UDim2.new(1, -20, 1, -20)
	frame.Visible = false
	if shop then
		-- The shop is a bar across the top with its cards over the hangar, not a box.
		frame.BackgroundTransparency = SHOP_FADE
		local edge = frame:FindFirstChildOfClass("UIStroke")
		if edge then
			edge:Destroy()
		end
	else
		local limit = Instance.new("UISizeConstraint")
		limit.MaxSize = if wide then Vector2.new(780, 560) else Vector2.new(400, 560)
		limit.Parent = frame
	end
	local panel = if shop then ShopUi.scroll(window.body, 10, SHOP_INSET) else ShopUi.scroll(window.body, 8, 10)
	panel.Size = UDim2.fromScale(1, 1)
	panel.BackgroundColor3 = ShopUi.colors.steel
	local sideShare = if shop then SHOP_SIDE_SHARE else SIDE_SHARE
	-- A page's panel is only as tall as what is in it.
	local fit = Instance.new("UISizeConstraint")
	fit.Parent = panel
	local rows = panel:FindFirstChildOfClass("UIListLayout")
	local side = Instance.new("Frame")
	side.Name = "Side"
	side.BackgroundTransparency = 1
	side.Size = UDim2.fromScale(sideShare, 1)
	side.Visible = false
	side.Parent = window.body
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	-- Where the list starts: a screen may put its own tabs above it before the first split.
	local firstTop: number? = nil
	gui.Parent = player:WaitForChild("PlayerGui")

	local function hide()
		if frame.Visible then
			UiSounds.play("Close")
		end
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
			local top = firstTop or panel.Position.Y.Offset
			firstTop = top
			side.Visible = on
			side.Position = UDim2.new(if onRight then 1 - sideShare else 0, 0, 0, top)
			side.Size = UDim2.new(sideShare, 0, 1, -top)
			panel.Position = UDim2.new(if on and not onRight then sideShare else 0, 0, 0, top)
			panel.Size = UDim2.new(if on then 1 - sideShare else 1, 0, 1, -top)
			if shop then
				-- A page is one panel at the right, and the hangar behind the picked thing stays clear.
				panel.BackgroundTransparency = if on then ShopUi.PANEL_FADE else 1
				frame.BackgroundTransparency = if on then 1 else SHOP_FADE
				local tall = if rows then rows.AbsoluteContentSize.Y + 2 * SHOP_INSET else math.huge
				fit.MaxSize = Vector2.new(math.huge, if on then tall else math.huge)
				if on then
					panel.Position += UDim2.fromOffset(0, PAGE_GAP)
					panel.Size -= UDim2.fromOffset(PAGE_GAP, 2 * PAGE_GAP)
				end
			end
		end,
		hide = hide,
		isShown = function()
			return frame.Visible
		end,
		show = function()
			if not opened then
				opened, hideOpened, isShopOpen = frame, hide, shop == true
				frame.Visible = true
				Ui.pop(frame)
				UiSounds.play("Open")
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
			-- A tucked window waits for the scene in front of it, which also turns prompts off.
			if not free and tucked ~= frame then
				hide()
			end
			toggle.Visible = free and wanted and not opened and not HangarMenu.showsResults()
		end,
	}
end

-- Hides the open window for a moment, for a scene in front of the hangar. Call what it returns to bring it back.
function HangarMenu.tuck(): () -> ()
	local frame = opened
	if frame then
		frame.Visible = false
	end
	tucked = frame
	return function()
		tucked = nil
		if frame and opened == frame then
			frame.Visible = true
		end
	end
end

-- Makes a window one of the shop's tabs: the tabs and the player's Scrap go in the heading.
-- The window must be made with `shop`.
function HangarMenu.addTab(menu: Menu, name: string, open: () -> ())
	local player = Players.LocalPlayer
	menu.window.title.Text = "Shop"
	menu.window.title.Size = UDim2.new(0, SHOP_NAME, 1, -2)
	local scrap = ShopUi.scrapPill(menu.window.header)
	scrap.AnchorPoint = Vector2.new(1, 0.5)
	scrap.Position = UDim2.new(1, -60, 0.5, -1)
	scrap.Size = UDim2.fromOffset(0, 30)
	-- On a page, "BACK" sits at the bottom left and an X in the heading closes the whole shop.
	local close, header = menu.close, menu.window.header
	local place = close.Position
	local leave = ShopUi.button(header, "X")
	leave.AnchorPoint, leave.Position = close.AnchorPoint, place
	leave.Size, leave.TextSize = close.Size, close.TextSize
	leave.Visible = false
	leave.Activated:Connect(function()
		menu.hide()
	end)
	local function placeBack()
		local isBack = close.Text == "BACK"
		leave.Visible = isBack
		close.Parent = if isBack then menu.window.body else header
		close.AnchorPoint = if isBack then Vector2.new(0, 1) else leave.AnchorPoint
		close.Position = if isBack then UDim2.new(0, 14, 1, -12) else place
	end
	close:GetPropertyChangedSignal("Text"):Connect(placeBack)
	placeBack()
	local function showScrap()
		local held = player:GetAttribute("Scrap")
		scrap.Text = `SCRAP {UiText.number(if typeof(held) == "number" then held else 0)}`
	end
	player:GetAttributeChangedSignal("Scrap"):Connect(showScrap)
	showScrap()
	local tabs = ShopUi.tabs(header, TABS)
	local row = header:FindFirstChild("Tabs")
	if row and row:IsA("ScrollingFrame") then
		row.Position = UDim2.fromOffset(SHOP_NAME, 0)
		row.Size = UDim2.new(1, -SHOP_NAME - SHOP_RIGHT, 1, -2)
	end
	table.insert(tabRows, { open = name, tabs = tabs })
	-- On a phone the row is wider than its room, so it scrolls to the open tab.
	local function showTab()
		local tab = tabs[name]
		if row and row:IsA("ScrollingFrame") and tab then
			local left = tab.AbsolutePosition.X - row.AbsolutePosition.X + row.CanvasPosition.X
			local middle = left + tab.AbsoluteSize.X / 2 - row.AbsoluteSize.X / 2
			row.CanvasPosition = Vector2.new(math.max(0, middle), 0)
		end
	end
	if row and row:IsA("ScrollingFrame") then
		-- The first time a window opens, its row only gets its width a moment later.
		row:GetPropertyChangedSignal("AbsoluteCanvasSize"):Connect(showTab)
		row:GetPropertyChangedSignal("AbsoluteSize"):Connect(showTab)
	end
	openTab[name] = function()
		open()
		showTab()
		-- The row has no places for its tabs until the open window has been drawn once.
		task.delay(0, showTab)
	end
	local function go(other: string)
		local show = openTab[other]
		if other ~= name and show then
			menu.hide()
			show()
		end
	end
	UserInputService.InputBegan:Connect(function(input, taken)
		local at = table.find(TAB_KEYS, input.KeyCode)
		if at and not taken and menu.isShown() then
			-- After every window has seen this key, or the next one would answer it too.
			task.defer(go, TABS[at])
		end
	end)
	for other, tab in tabs do
		ShopUi.pickTab(tab, other == name)
		ShopUi.markNew(tab, other ~= name and news[other] == true)
		if UserInputService.KeyboardEnabled then
			tab.Text = `{other} [{table.find(TABS, other)}]`
			tab.Size += UDim2.fromOffset(22, 0)
		end
		tab.Activated:Connect(function()
			go(other)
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
