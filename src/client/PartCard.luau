--!strict
-- A card for one part, as in the design: a picture that fades into its grade's color, with how many the player has in
-- the corner, its name along the bottom and a line of the color under it. The parts window and the builder use it. Put
-- it in a grid that sets its size.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Parts = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Parts"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local PartCard = {}

export type Card = {
	button: TextButton,
	-- `isLeft` is false for a part with no copies left, which is grey.
	setCount: (text: string, isLeft: boolean?) -> (),
	pick: (isPicked: boolean) -> (),
	resize: (isSmall: boolean) -> (),
	-- Builds the 3D window. Only call it for a card that shows.
	draw: () -> (),
	-- Whether that window still waits for its meshes.
	isWaiting: () -> boolean,
}

-- The name's plate, big and small, and the line of the grade's color under it, which the plate's height includes.
local PLATE, SMALL_PLATE, LINE = 29, 22, 3
-- The letters of the name and of the count, big and small.
local NAME_TEXT, SMALL_NAME, COUNT_TEXT, SMALL_COUNT = 13, 11, 16, 12
-- How much of the grade's color the bottom of the picture has, and how see-through the name's plate is.
local COLOR_SHARE, NAME_FADE = 0.47, 0.2

-- The background of a part's picture: dark at the top, turning into its grade's color. The parts window uses it for its
-- bigger pictures too.
function PartCard.paint(art: Frame, color: Color3)
	Ui.fade(art, Ui.colors.plate, Ui.colors.steel:Lerp(color, COLOR_SHARE))
end

function PartCard.create(parent: Instance, id: string): Card
	local part = Parts.list[id]
	local color = Ui.gradeColor(part.grade)
	local button = Instance.new("TextButton")
	button.BorderSizePixel = 0
	button.Text = ""
	button.ClipsDescendants = true
	button.BackgroundColor3 = Ui.colors.steel
	-- The white line around the picked card, as in the frame.
	local outline = Ui.stroke(button, Color3.new(1, 1, 1), 2)
	outline.Enabled = false
	local art = Instance.new("Frame")
	art.Size = UDim2.fromScale(1, 1)
	art.BorderSizePixel = 0
	art.Parent = button
	local view = Ui.view(art)
	view.ZIndex = 3
	local count = Ui.label(button, "", 16, Ui.fonts.number)
	count.Position = UDim2.fromOffset(6, 2)
	count.Size = UDim2.new(1, -12, 0, 22)
	count.TextWrapped = false
	count.ZIndex = 5
	Ui.outline(count)
	local plate = Instance.new("Frame")
	plate.AnchorPoint = Vector2.new(0, 1)
	plate.Position = UDim2.fromScale(0, 1)
	plate.BackgroundColor3 = Ui.colors.steel
	plate.BackgroundTransparency = NAME_FADE
	plate.BorderSizePixel = 0
	plate.ZIndex = 4
	plate.Parent = button
	local line = Instance.new("Frame")
	line.AnchorPoint = Vector2.new(0, 1)
	line.Position = UDim2.fromScale(0, 1)
	line.Size = UDim2.new(1, 0, 0, LINE)
	line.BorderSizePixel = 0
	line.ZIndex = 5
	line.Parent = plate
	-- The builder lists one kind of block at a time, so its cards say only the shape.
	local block = Parts.block[id]
	local shown = if block then string.gsub(part.name, `^{block} `, "") else part.name
	local name = Ui.label(plate, string.upper(shown), 13, Ui.fonts.title)
	name.Position = UDim2.fromOffset(6, 0)
	name.Size = UDim2.new(1, -10, 1, -LINE)
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	name.ZIndex = 5
	button.Parent = parent

	local wasLeft: boolean? = nil
	-- Only the plate with the name flips, so the part's picture and its color stay.
	local isFlipped, wipe = false, nil :: UIGradient?
	local function paintName()
		name.TextColor3 = if isFlipped then Ui.colors.ink elseif wasLeft == false then Ui.colors.dim else Ui.colors.bone
	end
	local function addFlip(): UIGradient
		local flip = Instance.new("Frame")
		flip.Name = "Flip"
		flip.Size = UDim2.new(1, 0, 1, -LINE)
		flip.BackgroundColor3 = Ui.colors.on
		flip.BorderSizePixel = 0
		flip.ZIndex = plate.ZIndex
		flip.Parent = plate
		return HoverFlip.edge(flip)
	end
	HoverFlip.watch(button, function(isOn)
		if isOn == isFlipped then
			return
		end
		isFlipped = isOn
		local edge = wipe or addFlip()
		wipe = edge
		HoverFlip.wipe(edge, isOn)
		paintName()
	end)
	local card = {
		button = button,
		setCount = function(text: string, isLeft: boolean?)
			local has = isLeft ~= false
			count.Text = text
			if has == wasLeft then
				return
			end
			wasLeft = has
			PartCard.paint(art, if has then color else Ui.colors.dim)
			line.BackgroundColor3 = if has then color else Ui.colors.dim
			count.TextColor3 = if has then Ui.colors.bone else Ui.colors.short
			paintName()
		end,
		pick = function(isPicked: boolean)
			outline.Enabled = isPicked
		end,
		resize = function(isSmall: boolean)
			local tall = if isSmall then SMALL_PLATE else PLATE
			plate.Size = UDim2.new(1, 0, 0, tall)
			name.TextSize = if isSmall then Ui.text(SMALL_NAME, SMALL_NAME) else Ui.text(NAME_TEXT)
			count.TextSize = if isSmall then Ui.text(SMALL_COUNT, SMALL_COUNT) else Ui.text(COUNT_TEXT)
			view.Size = UDim2.new(1, 0, 1, -tall)
		end,
		draw = function()
			PartPreview.part(view, id)
		end,
		isWaiting = function()
			return view:GetAttribute("Loading") == true
		end,
	}
	card.resize(false)
	card.setCount("")
	return card
end

return PartCard
