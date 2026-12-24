--!strict
-- A player's level inside the border they earned (src/shared/Borders.luau), wherever a level shows: in the hangar, on the
-- loading screen, on the results and over a pilot. From the frames in docs/screens/ten. Until a border's picture is
-- uploaded, flat strips in its shape and color take its place.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BorderShapes = require(Shared:WaitForChild("BorderShapes"))
local Borders = require(Shared:WaitForChild("Borders"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))

local LevelBadge = {}

-- With `isDimmed` it is a border the player doesn't have yet. `stars` overrides how many the level itself has.
export type Badge = { frame: Frame, show: (level: number, isDimmed: boolean?, stars: number?) -> () }

-- The letters and the stars below them, as shares of the badge's size. Three digits are smaller.
local LETTERS, LONG_LETTERS, STAR = 0.25, 0.2, 0.13
local LEAST, MOST_LARGER = 11, 1.6
local MOST_STARS = 5
-- The pictures have this much room around the square for their glow. See docs/screens/icons.
local PICTURE = 1.125
-- How far a border the player lacks fades into the panel behind it.
local DIM = 0.62
local MIDDLE_COLOR = Color3.fromHex("#14161a")
local PLAIN_EDGE = Color3.fromHex("#7b838d")

-- One shape in one color, lighter at its top and darker at its bottom when `isLit`.
local function draw(parent: Instance, shape: { { number } }, color: Color3, isLit: boolean, zIndex: number)
	local function shade(y: number): Color3
		local share = y / 120
		return if share < 0.35
			then color:Lerp(Color3.new(1, 1, 1), 0.55 * (1 - share / 0.35))
			else color:Lerp(Color3.new(), 0.55 * (share - 0.35) / 0.65)
	end
	for _, strip in BorderShapes.strips(shape) do
		local piece = Instance.new("Frame")
		piece.BorderSizePixel = 0
		piece.Position = UDim2.fromScale(strip.left / 120, strip.top / 120)
		piece.Size = UDim2.fromScale((strip.right - strip.left) / 120, (strip.bottom - strip.top) / 120)
		piece.BackgroundColor3 = color
		piece.ZIndex = zIndex
		if isLit then
			piece.BackgroundColor3 = Color3.new(1, 1, 1)
			local light = Instance.new("UIGradient")
			light.Rotation = 90
			light.Color = ColorSequence.new(shade(strip.top), shade(strip.bottom))
			light.Parent = piece
		end
		piece.Parent = parent
	end
end

-- `size` is its height and width in pixels.
function LevelBadge.create(parent: Instance, size: number): Badge
	local frame = Instance.new("Frame")
	frame.Name = "LevelBadge"
	frame.Size = UDim2.fromOffset(size, size)
	frame.BackgroundTransparency = 1
	frame.Parent = parent
	local shapes = Instance.new("Frame")
	shapes.Name = "Shapes"
	shapes.Size = UDim2.fromScale(1, 1)
	shapes.BackgroundTransparency = 1
	shapes.Parent = frame
	local picture = Instance.new("ImageLabel")
	picture.Name = "Border"
	picture.BackgroundTransparency = 1
	picture.AnchorPoint = Vector2.new(0.5, 0.5)
	picture.Position = UDim2.fromScale(0.5, 0.5)
	picture.Size = UDim2.fromScale(PICTURE, PICTURE)
	picture.ZIndex = 4
	picture.Parent = frame
	local number = Ui.label(frame, "", size * LETTERS, Ui.fonts.number)
	number.Size = UDim2.fromScale(1, 1)
	number.TextXAlignment = Enum.TextXAlignment.Center
	number.TextWrapped = false
	number.ZIndex = 5
	local stars = Ui.label(frame, "", size * STAR, Ui.fonts.number)
	stars.AnchorPoint = Vector2.new(0.5, 1)
	stars.Position = UDim2.fromScale(0.5, 0.92)
	stars.Size = UDim2.fromScale(1, STAR)
	stars.TextXAlignment = Enum.TextXAlignment.Center
	stars.TextWrapped = false
	stars.ZIndex = 5
	Ui.outline(stars)
	-- The strips are only made again for another border.
	local drawn: string? = nil
	return {
		frame = frame,
		show = function(level: number, isDimmed: boolean?, starCount: number?)
			local border = Borders.at(level)
			local image = if border then UiImages.icon(`Border{border.grade}`) else nil
			picture.Visible, picture.Image = image ~= nil, image or ""
			picture.ImageTransparency = if isDimmed then DIM else 0
			shapes.Visible = image == nil
			local key = `{if border then border.grade else 0} {isDimmed == true}`
			if image == nil and drawn ~= key then
				drawn = key
				shapes:ClearAllChildren()
				local function faded(color: Color3): Color3
					return if isDimmed then color:Lerp(Ui.colors.steel, DIM) else color
				end
				local color = faded(if border then Ui.gradeColor(border.grade) else PLAIN_EDGE)
				if border then
					draw(shapes, BorderShapes.borders[border.grade], color, true, 1)
				end
				draw(shapes, BorderShapes.well, color, false, 2)
				draw(shapes, BorderShapes.inside, faded(MIDDLE_COLOR), false, 3)
			end
			number.Text = tostring(level)
			number.TextColor3 = if isDimmed then Ui.colors.dim else Ui.colors.bone
			-- A small badge can't have the design's small number, which nobody could read.
			local letters = size * if level < 100 then LETTERS else LONG_LETTERS
			number.TextSize = math.round(math.max(letters, math.min(LEAST, letters * MOST_LARGER)))
			local count = starCount or if border then border.stars else 0
			stars.Text = string.rep("★", math.min(count, MOST_STARS))
		end,
	}
end

return LevelBadge
