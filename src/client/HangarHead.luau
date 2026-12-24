--!strict
-- The top of the screen in the hangar, as in the Hangar frame: a dark plate with what happens next in the middle,
-- and the player's level and Scrap at the right.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local HangarHead = {}

-- The dark plate: its height, its text, the room at each side, and how wide its slanted ends are. A phone's is lower.
type Fit = { height: number, text: number, room: number, slant: number }
local BIG: Fit = { height = 44, text = 24, room = 14, slant = 14 }
local SMALL: Fit = { height = 28, text = 16, room = 8, slant = 9 }
-- The level at the right: how far from the edges, how wide its bar is, how tall the row is, and the gap to the Scrap.
local EDGE, LEVEL_WIDTH, LEVEL_HEIGHT, GAP, BAR = 10, 170, 32, 14, 4

export type Tag = { frame: Frame, show: (text: string?, isSmall: boolean) -> () }
export type Level = {
	show: (level: number, share: number?, text: string, scrap: string) -> (),
	hide: () -> (),
}

-- One slanted end. A frame can't be a triangle, so a hard step in a turned see-through fade cuts it along its diagonal.
local function slantedEnd(parent: Instance, isRight: boolean): (Frame, UIGradient)
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(if isRight then 0 else 1, 0)
	frame.Position = UDim2.fromScale(if isRight then 1 else 0, 0)
	frame.BackgroundColor3 = Ui.colors.steel
	frame.BorderSizePixel = 0
	local cut = Instance.new("UIGradient")
	cut.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.49, 1),
		NumberSequenceKeypoint.new(0.51, 0),
		NumberSequenceKeypoint.new(1, 0),
	})
	cut.Parent = frame
	frame.Parent = parent
	return frame, cut
end

-- The dark plate with one line, such as "NEXT MATCH IN 0:42".
function HangarHead.tag(gui: ScreenGui): Tag
	local frame = Instance.new("Frame")
	frame.Name = "NextMatch"
	frame.AnchorPoint = Vector2.new(0.5, 0)
	frame.BackgroundColor3 = Ui.colors.steel
	frame.BorderSizePixel = 0
	frame.Visible = false
	frame.Parent = gui
	local label = Ui.label(frame, "", BIG.text, Ui.fonts.title)
	label.Size = UDim2.fromScale(1, 1)
	label.TextColor3 = Ui.colors.head
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextWrapped = false
	local left, leftCut = slantedEnd(frame, false)
	local right, rightCut = slantedEnd(frame, true)
	-- Measuring text takes a moment, so it only happens for a new one.
	local measured, wide = "", 0
	return {
		frame = frame,
		show = function(text: string?, isSmall: boolean)
			frame.Visible = text ~= nil
			if not text then
				return
			end
			local fit = if isSmall then SMALL else BIG
			label.TextSize = Ui.text(fit.text)
			label.Text = string.upper(text)
			-- As wide as the text would be with every digit a 0, so the plate doesn't twitch with every second.
			local steady = string.gsub(label.Text, "%d", "0")
			local key = `{steady} {fit.text}`
			if measured ~= key then
				measured = key
				wide = Ui.textWidth(steady, label.FontFace, fit.text) or #steady * fit.text * 0.5
			end
			frame.Size = UDim2.fromOffset(math.ceil(wide) + 2 * fit.room, fit.height)
			local whole = frame.Size.X.Offset + 2 * fit.slant
			frame.Position = UDim2.fromOffset(EdgeColumn.clock(TvScale.size(gui).X, TvScale.size(gui).Y, whole), 0)
			left.Size, right.Size = UDim2.new(0, fit.slant, 1, 0), UDim2.new(0, fit.slant, 1, 0)
			-- The plate is wide at the top and narrow at the bottom.
			local angle = math.deg(math.atan2(fit.slant, fit.height))
			leftCut.Rotation, rightCut.Rotation = -angle, 180 + angle
		end,
	}
end

-- The level with its bar, and the Scrap beside it.
function HangarHead.level(parent: Instance): Level
	local row = Instance.new("Frame")
	row.Name = "LevelAndScrap"
	row.AnchorPoint = Vector2.new(1, 0)
	row.Position = UDim2.new(1, -EDGE, 0, EDGE)
	row.Size = UDim2.fromOffset(0, LEVEL_HEIGHT)
	row.AutomaticSize = Enum.AutomaticSize.X
	row.BackgroundTransparency = 1
	row.Visible = false
	row.Parent = parent
	Ui.list(row, GAP, true)
	-- The hangar is bright, so the thin letters need a plate.
	local plate = Ui.panel(row)
	plate.Size = UDim2.fromOffset(LEVEL_WIDTH + 16, LEVEL_HEIGHT)
	plate.LayoutOrder = 1
	local function text(size: number, font: Font, align: Enum.TextXAlignment): TextLabel
		local label = Ui.label(plate, "", size, font)
		label.Position = UDim2.fromOffset(8, 3)
		label.Size = UDim2.new(1, -16, 0, 18)
		label.TextXAlignment = align
		label.TextWrapped = false
		return label
	end
	local level = text(15, Ui.fonts.title, Enum.TextXAlignment.Left)
	local xp = text(13, Ui.fonts.number, Enum.TextXAlignment.Right)
	xp.TextColor3 = Ui.colors.dim
	local bar = Ui.bar(plate, Ui.colors.meter)
	bar.frame.Position = UDim2.new(0, 8, 1, -BAR - 4)
	bar.frame.Size = UDim2.new(1, -16, 0, BAR)
	local held = Ui.scrapPill(row)
	held.Size = UDim2.fromOffset(0, LEVEL_HEIGHT)
	held.LayoutOrder = 2
	return {
		show = function(at: number, share: number?, words: string, scrap: string)
			row.Visible = true
			level.Text = `LEVEL {at}`
			xp.Text = words
			bar.set(share or 1)
			held.Text = `SCRAP {scrap}`
		end,
		hide = function()
			row.Visible = false
		end,
	}
end

return HangarHead
