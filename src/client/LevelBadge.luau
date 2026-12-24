--!strict
-- A player's level inside the border they earned (src/shared/Borders.luau), wherever a level shows: in the hangar, on the
-- loading screen, on the results and over a pilot. From the frames in docs/screens/ten. Until a border's picture is
-- uploaded, a plain edge in the color of its grade takes its place.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Borders = require(Shared:WaitForChild("Borders"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))

local LevelBadge = {}

export type Badge = { frame: Frame, show: (level: number) -> () }

-- The dark middle, the letters and the stars below them, as shares of the badge's size. Three digits are smaller.
local MIDDLE, LETTERS, LONG_LETTERS, STAR = 0.6, 0.25, 0.2, 0.13
local MOST_STARS = 5

-- `size` is its height and width in pixels.
function LevelBadge.create(parent: Instance, size: number): Badge
	local frame = Instance.new("Frame")
	frame.Name = "LevelBadge"
	frame.Size = UDim2.fromOffset(size, size)
	frame.BackgroundTransparency = 1
	frame.Parent = parent
	local middle = Instance.new("Frame")
	middle.AnchorPoint = Vector2.new(0.5, 0.5)
	middle.Position = UDim2.fromScale(0.5, 0.5)
	middle.Size = UDim2.fromScale(MIDDLE, MIDDLE)
	middle.BackgroundColor3 = Ui.colors.steel
	middle.BorderSizePixel = 0
	middle.Parent = frame
	local edge = Instance.new("UIStroke")
	edge.LineJoinMode = Enum.LineJoinMode.Miter
	edge.Parent = middle
	local picture = Instance.new("ImageLabel")
	picture.Name = "Border"
	picture.BackgroundTransparency = 1
	picture.Size = UDim2.fromScale(1, 1)
	picture.ZIndex = 2
	picture.Parent = frame
	local number = Ui.label(frame, "", size * LETTERS, Ui.fonts.number)
	number.Size = UDim2.fromScale(1, 1)
	number.TextXAlignment = Enum.TextXAlignment.Center
	number.TextWrapped = false
	number.ZIndex = 3
	local stars = Ui.label(frame, "", size * STAR, Ui.fonts.number)
	stars.AnchorPoint = Vector2.new(0.5, 1)
	stars.Position = UDim2.fromScale(0.5, 0.92)
	stars.Size = UDim2.fromScale(1, STAR)
	stars.TextXAlignment = Enum.TextXAlignment.Center
	stars.TextWrapped = false
	stars.ZIndex = 3
	return {
		frame = frame,
		show = function(level: number)
			local border = Borders.at(level)
			local image = if border then UiImages.icon(`Border{border.grade}`) else nil
			picture.Visible, picture.Image = image ~= nil, image or ""
			middle.Visible = image == nil
			edge.Color = if border then Ui.gradeColor(border.grade) else Ui.colors.line
			edge.Thickness = math.max(1, math.round(size * if border then 0.07 else 0.03))
			number.Text = tostring(level)
			number.TextSize = math.round(size * if level < 100 then LETTERS else LONG_LETTERS)
			stars.Text = string.rep("★", if border then math.min(border.stars, MOST_STARS) else 0)
		end,
	}
end

return LevelBadge
