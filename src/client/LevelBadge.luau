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

-- The pictures reach this much past the square, with the opening for the number in its middle. See docs/screens/icons.
LevelBadge.PICTURE = 1.4

-- With `isDimmed` it is a border the player doesn't have yet. `stars` overrides how many the level itself has.
export type Badge = { frame: Frame, show: (level: number, isDimmed: boolean?, stars: number?) -> () }

-- The letters and the stars below them, as shares of the badge's size. Three digits are smaller.
local LETTERS, LONG_LETTERS, STAR = 0.29, 0.23, 0.13
local LEAST, MOST_LARGER = 11, 1.6
local MOST_STARS = 5
-- The stars hang in an arc below the number, the middle one the biggest: how far from the middle and how far apart in
-- degrees, and each one's size by how many steps it is from the middle, as shares of the badge's size.
local ARC, ARC_STEP = 0.54, 28
local STAR_SIZES = { 0.3, 0.26, 0.22 }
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
	picture.Size = UDim2.fromScale(LevelBadge.PICTURE, LevelBadge.PICTURE)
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
	local starPictures: { ImageLabel } = {}
	for i = 1, MOST_STARS do
		local star = Instance.new("ImageLabel")
		star.Name = `Star{i}`
		star.BackgroundTransparency = 1
		star.AnchorPoint = Vector2.new(0.5, 0.5)
		star.Visible = false
		star.Parent = frame
		starPictures[i] = star
	end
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
			local count = math.min(starCount or if border then border.stars else 0, MOST_STARS)
			local starImage = UiImages.icon("Star")
			stars.Text = if starImage then "" else string.rep("★", count)
			for i, star in starPictures do
				star.Visible = starImage ~= nil and i <= count
				if starImage and i <= count then
					local steps = i - (count + 1) / 2
					local angle = math.rad(steps * ARC_STEP)
					local wide = STAR_SIZES[math.min(math.floor(math.abs(steps)) + 1, #STAR_SIZES)]
					star.Position = UDim2.fromScale(0.5 + ARC * math.sin(angle), 0.5 + ARC * math.cos(angle))
					star.Size = UDim2.fromScale(wide, wide)
					star.ZIndex = 7 - math.floor(math.abs(steps))
					star.Image = starImage
					star.ImageTransparency = if isDimmed then DIM else 0
				end
			end
		end,
	}
end

return LevelBadge
