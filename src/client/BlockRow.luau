--!strict
-- The four kinds of body block in a row above the part list, as in docs/screens/robocraft/builder-blocks.jpg: a cube of
-- each kind with its name and numbers. The picked one is white, like the picked kind of part.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Chassis = require(Shared:WaitForChild("Chassis"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local BlockRow = {}

export type Row = {
	frame: Frame,
	pick: (name: string) -> (),
	-- `width` and `height` are the row's own, in pixels.
	resize: (isSmall: boolean, width: number, height: number, columns: number) -> (),
	-- Builds the cubes. Only call it while the row shows.
	draw: () -> (),
}

type Fit = { icon: number, inset: number, gap: number, name: number, text: number }
local BIG: Fit = { icon = 46, inset = 8, gap = 6, name = 18, text = 14 }
local SMALL: Fit = { icon = 28, inset = 4, gap = 4, name = 14, text = 12 }
-- The line under the picked one.
local LINE = 3

type Tab = { button: TextButton, icon: ViewportFrame, name: TextLabel, numbers: TextLabel, line: Frame }

local function words(parent: Instance, text: string, font: Font): TextLabel
	local label = Ui.label(parent, text, 14, font)
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	return label
end

function BlockRow.create(parent: Instance, onPick: (name: string) -> ()): Row
	local frame = Instance.new("Frame")
	frame.Name = "BlockRow"
	frame.BackgroundTransparency = 1
	frame.Active = true
	local grid = Instance.new("UIGridLayout")
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = frame
	frame.Parent = parent

	local tabs: { [string]: Tab } = {}
	for order, kind in Chassis.KINDS do
		local button = Ui.button(frame, "", order)
		Ui.flat(button)
		local icon = Ui.view(button)
		icon.AnchorPoint = Vector2.new(0, 0.5)
		local line = Instance.new("Frame")
		line.AnchorPoint = Vector2.new(0, 1)
		line.Position = UDim2.fromScale(0, 1)
		line.Size = UDim2.new(1, 0, 0, LINE)
		line.BackgroundColor3 = Ui.colors.line
		line.BorderSizePixel = 0
		line.Parent = button
		tabs[kind.name] = {
			button = button,
			icon = icon,
			name = words(button, string.upper(kind.name), Ui.fonts.title),
			numbers = words(button, "", Ui.fonts.strong),
			line = line,
		}
		button.Activated:Connect(function()
			onPick(kind.name)
		end)
	end

	local row = {
		frame = frame,
		pick = function(name: string)
			for at, tab in tabs do
				local isPicked = at == name
				tab.button.BackgroundColor3 = if isPicked then Ui.colors.bone else Ui.colors.steel
				tab.button.BackgroundTransparency = if isPicked then 0 else Ui.PANEL_FADE
				tab.name.TextColor3 = if isPicked then Ui.colors.ink else Ui.colors.bone
				tab.numbers.TextColor3 = if isPicked then Ui.colors.ink else Ui.colors.dim
				tab.line.Visible = isPicked
			end
		end,
		resize = function(isSmall: boolean, width: number, height: number, columns: number)
			local fit = if isSmall then SMALL else BIG
			local rows = math.ceil(#Chassis.KINDS / columns)
			grid.CellPadding = UDim2.fromOffset(fit.gap, fit.gap)
			grid.CellSize = UDim2.fromOffset(GridFit.cell(width, columns, fit.gap), GridFit.cell(height, rows, fit.gap))
			-- A phone has room for one line of numbers.
			local lines = if isSmall then 1 else 2
			local nameTall, textTall = fit.name + 3, fit.text + 2
			local tall = nameTall + lines * textTall
			for _, kind in Chassis.KINDS do
				local tab = tabs[kind.name]
				local left = fit.inset + fit.icon + fit.inset
				tab.icon.Position = UDim2.new(0, fit.inset, 0.5, 0)
				tab.icon.Size = UDim2.fromOffset(fit.icon, fit.icon)
				tab.name.Position = UDim2.new(0, left, 0.5, -tall / 2)
				tab.name.Size = UDim2.new(1, -left - 2, 0, nameTall)
				tab.name.TextSize = Ui.text(fit.name)
				tab.numbers.Position = UDim2.new(0, left, 0.5, nameTall - tall / 2)
				tab.numbers.Size = UDim2.new(1, -left - 2, 0, lines * textTall)
				tab.numbers.TextSize = Ui.text(fit.text)
				tab.numbers.Text = `{PartInfo.number(kind.health)} health`
					.. (if isSmall then "" else `\n{PartInfo.number(kind.weight)} weight`)
			end
		end,
		draw = function()
			for _, kind in Chassis.KINDS do
				PartPreview.part(tabs[kind.name].icon, `{kind.prefix}JunkCube`)
			end
		end,
	}
	row.pick(Chassis.KINDS[1].name)
	return row
end

return BlockRow
