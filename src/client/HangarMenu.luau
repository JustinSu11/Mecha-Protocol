--!strict
-- The plain window that the hangar screens share until the real ones are designed. Only one can be open at a time.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HangarMenu = {}

export type Menu = {
	toggle: TextButton,
	panel: ScrollingFrame,
	show: () -> (),
	hide: () -> (),
	-- Call often. The button only shows if it is wanted, the mech is docked and no other window is open.
	-- With `whilePiloting`, the window also works in the mech, except during a match.
	update: (wanted: boolean, whilePiloting: boolean?) -> (),
}

HangarMenu.DARK = Color3.fromRGB(25, 25, 30)
HangarMenu.PICKED = Color3.fromRGB(190, 120, 40)

local TOGGLE_SPACING = 50

local opened: ScrollingFrame? = nil

-- The tabs of the shop window, and what opens each one.
local TABS = { "Parts", "Crates", "Black Market" }
local openTab: { [string]: () -> () } = {}

function HangarMenu.button(parent: Instance, text: string, order: number): TextButton
	local made = Instance.new("TextButton")
	made.Size = UDim2.new(1, 0, 0, 44)
	made.BackgroundColor3 = HangarMenu.DARK
	made.TextColor3 = Color3.new(1, 1, 1)
	made.Font = Enum.Font.GothamBold
	made.TextSize = 16
	made.TextWrapped = true
	made.Text = text
	made.LayoutOrder = order
	made.Parent = parent
	return made
end

-- Whether one of the windows is open.
function HangarMenu.isOpen(): boolean
	return opened ~= nil
end

-- `slot` is where the button sits at the left edge, counted down from the middle.
function HangarMenu.create(name: string, slot: number): Menu
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.ResetOnSpawn = false
	local toggle = HangarMenu.button(gui, name, 0)
	toggle.AnchorPoint = Vector2.new(0, 0.5)
	toggle.Position = UDim2.new(0, 10, 0.5, slot * TOGGLE_SPACING)
	toggle.Size = UDim2.fromOffset(150, 44)
	local panel = Instance.new("ScrollingFrame")
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.new(0, 340, 1, -20)
	panel.BackgroundColor3 = Color3.new(0, 0, 0)
	panel.BackgroundTransparency = 0.3
	-- Keeps the text clear of the scroll bar.
	panel.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	panel.Visible = false
	panel.Parent = gui
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(340, 480)
	limit.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 4)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	-- Roblox's automatic size cut off the end of long lists on phones.
	layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		panel.CanvasSize = UDim2.fromOffset(0, layout.AbsoluteContentSize.Y)
	end)
	layout.Parent = panel
	gui.Parent = player:WaitForChild("PlayerGui")

	local function hide()
		panel.Visible = false
		if opened == panel then
			opened = nil
		end
	end
	return {
		toggle = toggle,
		panel = panel,
		hide = hide,
		show = function()
			if not opened then
				opened = panel
				panel.Visible = true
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

-- Makes a window one of the shop's tabs: the player's Scrap and a button for every tab go at the top.
function HangarMenu.addTab(menu: Menu, name: string, open: () -> ())
	local player = Players.LocalPlayer
	openTab[name] = open
	local scrap = HangarMenu.button(menu.panel, "", -2)
	scrap.AutoButtonColor = false
	scrap.Size = UDim2.new(1, 0, 0, 30)
	local function showScrap()
		scrap.Text = `Your Scrap: {player:GetAttribute("Scrap") or 0}`
	end
	player:GetAttributeChangedSignal("Scrap"):Connect(showScrap)
	showScrap()
	local row = Instance.new("Frame")
	row.Size = UDim2.new(1, 0, 0, 44)
	row.BackgroundTransparency = 1
	row.LayoutOrder = -1
	row.Parent = menu.panel
	for index, other in TABS do
		local tab = HangarMenu.button(row, other, 0)
		tab.Size = UDim2.fromScale(1 / #TABS, 1)
		tab.Position = UDim2.fromScale((index - 1) / #TABS, 0)
		tab.BackgroundColor3 = if other == name then HangarMenu.PICKED else HangarMenu.DARK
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
