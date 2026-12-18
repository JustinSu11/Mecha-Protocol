--!strict
-- The windows of the hangar: a button at the left edge for each, and one window open at a time.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UiText = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UiText"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local HangarMenu = {}

export type Menu = {
	toggle: TextButton,
	window: Ui.Window,
	-- The list inside the window. Give its children a LayoutOrder.
	panel: ScrollingFrame,
	-- The button in the heading. A screen turns it into "BACK" while it shows a second page.
	close: TextButton,
	isShown: () -> boolean,
	show: () -> (),
	hide: () -> (),
	-- Call often. The button only shows if it is wanted, the mech is docked and no other window is open.
	-- With `whilePiloting`, the window also works in the mech, except during a match.
	update: (wanted: boolean, whilePiloting: boolean?) -> (),
}

local TOGGLE_SPACING = 50
local TABS_HEIGHT = 38

local opened: Frame? = nil

-- The tabs of the shop window, and what opens each one.
local TABS = { "Parts", "Crates", "Black Market" }
local openTab: { [string]: () -> () } = {}

-- Whether one of the windows is open.
function HangarMenu.isOpen(): boolean
	return opened ~= nil
end

-- One of the buttons at the left edge of the screen. Other screens use it for theirs, so the edge stays one column.
function HangarMenu.edgeButton(parent: Instance, text: string): TextButton
	local button = Ui.button(parent, text)
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Size = UDim2.fromOffset(150, 44)
	button.TextXAlignment = Enum.TextXAlignment.Left
	button.TextTruncate = Enum.TextTruncate.AtEnd
	button.TextWrapped = false
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 14)
	padding.PaddingRight = UDim.new(0, 6)
	padding.Parent = button
	local block = Instance.new("Frame")
	block.Name = "Block"
	-- The padding moves children too, so this goes back out to the edge.
	block.Position = UDim2.fromOffset(-14, 0)
	block.Size = UDim2.new(0, 4, 1, 0)
	block.BackgroundColor3 = Ui.colors.rust
	block.BorderSizePixel = 0
	block.Parent = button
	return button
end

-- `slot` is where the button sits at the left edge, counted down from the middle. A `wide` window has room for
-- several shop cards side by side on a big screen.
function HangarMenu.create(name: string, slot: number, wide: boolean?): Menu
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	-- In front of the match text, which the window covers on a phone.
	gui.DisplayOrder = 2
	gui.ResetOnSpawn = false
	local toggle = HangarMenu.edgeButton(gui, string.upper(name))
	toggle.Position = UDim2.new(0, 10, 0.5, slot * TOGGLE_SPACING)
	local window = Ui.window(gui, name)
	local frame = window.frame
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.new(1, -20, 1, -20)
	frame.Visible = false
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(if wide then 780 else 400, 560)
	limit.Parent = frame
	local panel = Ui.scroll(window.body, 6, 8)
	panel.Size = UDim2.fromScale(1, 1)
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	gui.Parent = player:WaitForChild("PlayerGui")

	local function hide()
		frame.Visible = false
		if opened == frame then
			opened = nil
		end
	end
	return {
		toggle = toggle,
		window = window,
		panel = panel,
		close = window.close,
		hide = hide,
		isShown = function()
			return frame.Visible
		end,
		show = function()
			if not opened then
				opened = frame
				frame.Visible = true
				Ui.pop(frame)
			end
		end,
		update = function(wanted: boolean, whilePiloting: boolean?)
			local mech = mechs:FindFirstChild(tostring(player.UserId))
			local piloting = mech ~= nil and mech:GetAttribute("Piloted") == true
			local allowed = mech ~= nil and mech:GetAttribute("InMatch") ~= true and (whilePiloting or not piloting)
			-- The builder turns prompts off while it is open.
			local free = allowed and ProximityPromptService.Enabled
			-- The button for leaving the mech sits in the middle.
			local row = if piloting then slot + 1 else slot
			toggle.Position = UDim2.new(0, 10, 0.5, row * TOGGLE_SPACING)
			if not free then
				hide()
			end
			-- The match results need the room on small phones.
			local state = ReplicatedStorage:FindFirstChild("MatchState")
			local showsResults = state ~= nil and state:GetAttribute("Phase") == "End"
			toggle.Visible = free and wanted and not opened and not showsResults
		end,
	}
end

-- Makes a window one of the shop's tabs: the player's Scrap goes in the heading and a button for every tab below it.
function HangarMenu.addTab(menu: Menu, name: string, open: () -> ())
	local player = Players.LocalPlayer
	openTab[name] = open
	menu.window.title.Text = "SHOP"
	local scrap = Ui.label(menu.window.header, "", 15, Ui.fonts.number)
	scrap.AnchorPoint = Vector2.new(1, 0)
	scrap.Position = UDim2.new(1, -100, 0, 0)
	scrap.Size = UDim2.new(0, 150, 1, 0)
	scrap.TextColor3 = Ui.colors.scrap
	scrap.TextWrapped = false
	scrap.TextXAlignment = Enum.TextXAlignment.Right
	local function showScrap()
		local held = player:GetAttribute("Scrap")
		scrap.Text = `SCRAP {UiText.number(if typeof(held) == "number" then held else 0)}`
	end
	player:GetAttributeChangedSignal("Scrap"):Connect(showScrap)
	showScrap()
	local row = Instance.new("Frame")
	row.Size = UDim2.new(1, 0, 0, TABS_HEIGHT)
	row.BackgroundColor3 = Ui.colors.ink
	row.BorderSizePixel = 0
	row.Parent = menu.window.body
	menu.panel.Position = UDim2.fromOffset(0, TABS_HEIGHT)
	menu.panel.Size = UDim2.new(1, 0, 1, -TABS_HEIGHT)
	for index, other in TABS do
		local tab = Ui.button(row, string.upper(other))
		tab.Size = UDim2.new(1 / #TABS, -2, 1, -6)
		tab.Position = UDim2.new((index - 1) / #TABS, 1, 0, 3)
		tab.TextSize = 15
		Ui.tint(tab, if other == name then "Hot" else "Plain")
		tab.Activated:Connect(function()
			local show = openTab[other]
			if other ~= name and show then
				menu.hide()
				show()
			end
		end)
	end
end

return HangarMenu
