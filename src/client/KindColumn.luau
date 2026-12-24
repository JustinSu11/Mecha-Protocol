--!strict
-- The kinds of parts in a column, as in Robocraft's inventory: the picked one is white, the rest are see-through with an
-- orange icon and name. The parts window and the builder use it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Parts = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Parts"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local KindColumn = {}

export type Column = {
	frame: ScrollingFrame,
	-- Nothing means every kind.
	pick: (kind: Parts.Kind?) -> (),
	resize: (isSmall: boolean) -> (),
	-- Builds the icons. Only call it while the column shows.
	draw: () -> (),
}

-- `shows` is the part whose model is the icon.
type Entry = { name: string, kind: Parts.Kind?, shows: string? }
local ENTRIES: { Entry } = {
	{ name = "ALL" },
	{ name = "WEAPONS", kind = "Weapon", shows = "JunkCannon" },
	{ name = "MOVEMENT", kind = "Movement", shows = "JunkLeg" },
	{ name = "STRUCTURE", kind = "Structure", shows = "JunkFrame" },
	{ name = "UTILITY", kind = "Utility", shows = "JunkShield" },
}

type Fit = { height: number, gap: number, icon: number, left: number, text: number }
local BIG: Fit = { height = 40, gap = 4, icon = 28, left = 45, text = 18 }
local SMALL: Fit = { height = 34, gap = 3, icon = 22, left = 34, text = 14 }
-- The orange bar at the left of the picked one, and how far the icon is from the left edge.
local BAR, ICON_X = 3, 8

type Tab = {
	button: TextButton,
	padding: UIPadding,
	icon: Frame,
	paint: (Color3) -> (),
	view: ViewportFrame?,
	bar: Frame,
}

-- Four small squares, for every kind at once.
local function squares(parent: Frame): (Color3) -> ()
	local made: { Frame } = {}
	for at = 0, 3 do
		local square = Instance.new("Frame")
		square.AnchorPoint = Vector2.new(0.5, 0.5)
		square.Position = UDim2.fromScale(0.3 + 0.4 * (at % 2), 0.3 + 0.4 * (at // 2))
		square.Size = UDim2.fromScale(0.3, 0.3)
		square.BorderSizePixel = 0
		square.Parent = parent
		table.insert(made, square)
	end
	return function(color: Color3)
		for _, square in made do
			square.BackgroundColor3 = color
		end
	end
end

-- The kind a number of places further down the column, starting over at its end.
function KindColumn.after(kind: Parts.Kind?, by: number): Parts.Kind?
	for at, entry in ENTRIES do
		if entry.kind == kind then
			return ENTRIES[(at - 1 + by) % #ENTRIES + 1].kind
		end
	end
	return nil
end

function KindColumn.create(parent: Instance, onPick: (kind: Parts.Kind?) -> ()): Column
	local frame = Instance.new("ScrollingFrame")
	frame.Selectable = false
	frame.BackgroundTransparency = 1
	frame.BorderSizePixel = 0
	frame.CanvasSize = UDim2.new()
	frame.ScrollingDirection = Enum.ScrollingDirection.Y
	frame.ScrollBarThickness = 0
	frame.Active = true
	local list = Ui.list(frame, BIG.gap)
	list:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		frame.CanvasSize = UDim2.fromOffset(0, list.AbsoluteContentSize.Y / TvScale.now())
	end)
	frame.Parent = parent

	local tabs: { [Entry]: Tab } = {}
	for order, entry in ENTRIES do
		local button = Ui.button(frame, entry.name, order)
		Ui.flat(button)
		button.TextXAlignment = Enum.TextXAlignment.Left
		button.TextWrapped = false
		local padding = Instance.new("UIPadding")
		padding.Parent = button
		local icon = Instance.new("Frame")
		icon.AnchorPoint = Vector2.new(0, 0.5)
		icon.BackgroundTransparency = 1
		icon.Parent = button
		local view: ViewportFrame? = nil
		local paint: (Color3) -> ()
		if entry.shows then
			local made = Ui.view(icon)
			made.Size = UDim2.fromScale(1, 1)
			made.Ambient = Color3.new(1, 1, 1)
			view = made
			paint = function(color: Color3)
				made.ImageColor3 = color
			end
		else
			paint = squares(icon)
		end
		local bar = Instance.new("Frame")
		bar.Size = UDim2.new(0, BAR, 1, 0)
		bar.BackgroundColor3 = Ui.colors.rust
		bar.BorderSizePixel = 0
		bar.Parent = button
		tabs[entry] = { button = button, padding = padding, icon = icon, paint = paint, view = view, bar = bar }
		button.Activated:Connect(function()
			onPick(entry.kind)
		end)
	end

	local column = {
		frame = frame,
		pick = function(kind: Parts.Kind?)
			for entry, tab in tabs do
				local isPicked = entry.kind == kind
				tab.button.BackgroundColor3 = if isPicked then Ui.colors.bone else Ui.colors.steel
				tab.button.BackgroundTransparency = if isPicked then 0 else Ui.PANEL_FADE
				tab.button.TextColor3 = if isPicked then Ui.colors.ink else Ui.colors.rust
				tab.paint(if isPicked then Ui.colors.ink else Ui.colors.rust)
				tab.bar.Visible = isPicked
			end
		end,
		resize = function(isSmall: boolean)
			local fit = if isSmall then SMALL else BIG
			list.Padding = UDim.new(0, fit.gap)
			for _, tab in tabs do
				tab.button.Size = UDim2.new(1, 0, 0, Ui.tall(fit.height))
				tab.button.TextSize = fit.text
				-- The padding moves everything inside the button, so the icon and the bar step back out.
				tab.padding.PaddingLeft = UDim.new(0, fit.left)
				tab.icon.Position = UDim2.new(0, ICON_X - fit.left, 0.5, 0)
				tab.icon.Size = UDim2.fromOffset(fit.icon, fit.icon)
				tab.bar.Position = UDim2.fromOffset(-fit.left, 0)
			end
		end,
		draw = function()
			for entry, tab in tabs do
				if tab.view and entry.shows then
					PartPreview.part(tab.view, entry.shows)
				end
			end
		end,
	}
	column.resize(false)
	column.pick(nil)
	return column
end

return KindColumn
