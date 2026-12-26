--!strict
-- The flat pictures on the shop's offer cards: paint, a finish, a banner, Overtime, a mech slot and season levels. Built
-- to the "Small items" and "Packs" frames in docs/screens/extras.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Paint = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Paint"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))

local OfferArt = {}

local INK, WHITE = Color3.fromHex("#07090c"), Color3.new(1, 1, 1)
-- How round the corners of a picture's pieces are, in pixels.
local CORNER = 2
-- Where a picture's middle is, a little above the middle of its place, because the small line stands below it.
local MIDDLE = UDim2.fromScale(0.5, 0.45)
local COLUMNS = 4

local function middle(parent: Instance, size: UDim2): Frame
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = MIDDLE
	frame.Size = size
	frame.BorderSizePixel = 0
	frame.Parent = parent
	return frame
end

-- An empty place that fills `parent`, for one picture. Its size can be animated.
function OfferArt.place(parent: Instance): Frame
	local place = Instance.new("Frame")
	place.AnchorPoint = Vector2.new(0.5, 0.5)
	place.Position = UDim2.fromScale(0.5, 0.5)
	place.Size = UDim2.fromScale(1, 1)
	place.BackgroundTransparency = 1
	place.Parent = parent
	return place
end

-- The palette's colors as a tilted sheet. Returns the sheet and its squares.
function OfferArt.palette(parent: Instance, pack: Paint.Pack): (Frame, { Frame })
	local sheet = middle(parent, UDim2.fromScale(0.74, 0.72))
	sheet.Rotation = -3
	sheet.BackgroundColor3 = INK
	Ui.stroke(sheet)
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.new()
	grid.CellSize = UDim2.fromScale(1 / COLUMNS, 1 / math.ceil(#pack.colors / COLUMNS))
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = sheet
	local swatches: { Frame } = {}
	for order, color in pack.colors do
		local swatch = Instance.new("Frame")
		swatch.BorderSizePixel = 0
		swatch.BackgroundColor3 = Color3.fromRGB(color.rgb[1], color.rgb[2], color.rgb[3])
		swatch.LayoutOrder = order
		swatch.Parent = sheet
		swatches[order] = swatch
	end
	return sheet, swatches
end

-- The dark and the light side of each finish that the shop sells.
local FINISHES: { [string]: { dark: Color3, light: Color3 } } = {
	Rust = { dark = Color3.fromHex("#5a2b16"), light = Color3.fromHex("#d07a42") },
	Tread = { dark = Color3.fromHex("#343b43"), light = Color3.fromHex("#98a3af") },
	Foil = { dark = Color3.fromHex("#59636e"), light = Color3.fromHex("#f6fafc") },
	Concrete = { dark = Color3.fromHex("#66655f"), light = Color3.fromHex("#c3c1b9") },
}

-- A sheet in a finish, with light on it.
function OfferArt.finish(parent: Instance, id: string)
	local sheet = middle(parent, UDim2.fromScale(0.74, 0.6))
	sheet.BackgroundColor3 = WHITE
	Ui.stroke(sheet)
	local colors = FINISHES[id]
	local points: { ColorSequenceKeypoint } = {}
	for _, point in { { 0, 0 }, { 0.22, 0.85 }, { 0.38, 0.25 }, { 0.52, 1 }, { 0.7, 0.12 }, { 1, 0.7 } } do
		table.insert(points, ColorSequenceKeypoint.new(point[1], colors.dark:Lerp(colors.light, point[2])))
	end
	local light = Instance.new("UIGradient")
	light.Color = ColorSequence.new(points)
	light.Rotation = 25
	light.Parent = sheet
end

-- White letters as large as their box allows, with a soft shadow so they read on any picture.
function OfferArt.letters(parent: Instance): TextLabel
	local label = Ui.label(parent, "", 24, Ui.fonts.title)
	label.TextColor3 = WHITE
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextWrapped = false
	label.TextScaled = true
	Ui.outline(label)
	return label
end

local function letters(parent: Instance, text: string, position: UDim2, size: UDim2): TextLabel
	local label = OfferArt.letters(parent)
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.Position = position
	label.Size = size
	label.Text = text
	return label
end

-- The Wreck banner, small.
function OfferArt.banner(parent: Instance)
	local plate = middle(parent, UDim2.fromScale(0.86, 0.36))
	plate.BackgroundColor3 = WHITE
	Ui.stroke(plate)
	local red = Instance.new("UIGradient")
	red.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromHex("#5d0709")),
		ColorSequenceKeypoint.new(0.5, Color3.fromHex("#d8202c")),
		ColorSequenceKeypoint.new(1, Color3.fromHex("#5d0709")),
	})
	red.Parent = plate
	letters(plate, "WRECKED", UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.9, 0.7))
end

-- A picture from UiImages, in its own colors. `share` is the size of its place as a share of `constraint`. It stays square
-- in a place that isn't.
function OfferArt.picture(
	parent: Instance,
	image: string?,
	position: UDim2,
	share: number,
	constraint: Enum.SizeConstraint
): ImageLabel
	local picture = Instance.new("ImageLabel")
	picture.BackgroundTransparency = 1
	picture.AnchorPoint = Vector2.new(0.5, 0.5)
	picture.Position = position
	picture.Size = UDim2.fromScale(share, share)
	picture.SizeConstraint = constraint
	picture.ScaleType = Enum.ScaleType.Fit
	picture.Image = image or ""
	picture.Parent = parent
	return picture
end

-- More of something that players earn, such as Scrap and "x2".
function OfferArt.more(parent: Instance, icon: string, text: string)
	OfferArt.picture(parent, UiImages.icon(icon), UDim2.fromScale(0.29, 0.45), 0.4, Enum.SizeConstraint.RelativeXX)
	letters(parent, text, UDim2.fromScale(0.72, 0.45), UDim2.fromScale(0.42, 0.5))
end

-- An empty place for one more mech.
function OfferArt.slot(parent: Instance)
	-- A square that also fits a low card, below its name.
	local place = middle(parent, UDim2.fromScale(0.5, 0.7))
	Instance.new("UIAspectRatioConstraint").Parent = place
	place.BackgroundTransparency = 1
	Ui.corner(place, CORNER)
	Ui.stroke(place, WHITE, 2)
	letters(place, "+", UDim2.fromScale(0.5, 0.47), UDim2.fromScale(1, 1))
end

-- A number of season levels, such as "+10".
function OfferArt.levels(parent: Instance, count: string): TextLabel
	local number = letters(parent, count, UDim2.fromScale(0.5, 0.36), UDim2.fromScale(0.9, 0.56))
	letters(parent, "LEVELS", UDim2.fromScale(0.5, 0.73), UDim2.fromScale(0.9, 0.18))
	return number
end

-- The welder's pack: its two palettes, its finish and Overtime.
function OfferArt.kit(parent: Instance, palettes: { Paint.Pack }, finish: string)
	local function cell(x: number, y: number): Frame
		local place = OfferArt.place(parent)
		place.Position = UDim2.fromScale(x, y)
		place.Size = UDim2.fromScale(0.44, 0.44)
		return place
	end
	for at, pack in palettes do
		OfferArt.palette(cell(0.05 + 0.45 * at - 0.22, 0.25), pack)
	end
	OfferArt.finish(cell(0.28, 0.68), finish)
	OfferArt.more(cell(0.73, 0.68), "Scrap", "x2")
end

return OfferArt
