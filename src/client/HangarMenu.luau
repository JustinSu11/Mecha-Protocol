--!strict
-- The plain window that the hangar screens share until the real ones are designed. Only one can be open at a time.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")

local HangarMenu = {}

export type Menu = {
	toggle: TextButton,
	panel: ScrollingFrame,
	show: () -> (),
	hide: () -> (),
	-- Call often. The button only shows if it is wanted, the mech is docked and no other window is open.
	update: (wanted: boolean) -> (),
}

HangarMenu.DARK = Color3.fromRGB(25, 25, 30)
HangarMenu.PICKED = Color3.fromRGB(190, 120, 40)

local TOGGLE_SPACING = 50

local opened: ScrollingFrame? = nil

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
		update = function(wanted: boolean)
			local mech = mechs:FindFirstChild(tostring(player.UserId))
			-- The builder turns prompts off while it is open.
			local free = mech ~= nil and mech:GetAttribute("Piloted") ~= true and ProximityPromptService.Enabled
			if not free then
				hide()
			end
			toggle.Visible = free and wanted and not opened
		end,
	}
end

return HangarMenu
