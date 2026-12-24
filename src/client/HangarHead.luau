--!strict
-- The top of the screen in the hangar, as in the Hangar frame: a dark plate with what happens next in the middle, the
-- player's level and Scrap at the right, and a tip below them. All but the tip lies in the strip with Roblox's buttons.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local HangarHead = {}

local pick = Ui.pick
-- The dark plate: its height, its text, the room at each side, and how wide its slanted ends are. A phone's is lower.
type Fit = { height: number, text: number, room: number, slant: number }
local BIG: Fit = { height = 48, text = 24, room = 14, slant = 14 }
local SMALL: Fit = { height = 28, text = 15, room = 8, slant = 8 }
-- The smallest its letters get where the line is too long for the room between Roblox's buttons and the level.
local LEAST_TEXT = 11
-- The level at the right: how far from the edges, how wide its bar is and how thick, the letters of the level and of the
-- XP, the gap to the bar, and the gap to the Scrap with its height.
local TOP, SIDE, LEVEL_WIDTH, BAR = pick(12, 6), pick(16, 8), pick(170, 100), 4
local LEVEL_TEXT, XP_TEXT, BAR_GAP, GAP, SCRAP_HEIGHT = pick(15, 11), pick(13, 11), 3, pick(14, 8), pick(30, 24)
-- The tip: its width, the line at its left edge, the room inside, and its letters.
local TIP_WIDTH, TIP_LINE, TIP_SIDE, TIP_ENDS = pick(280, 210), 4, pick(12, 8), pick(8, 5)
local TIP_TITLE, TIP_TEXT = pick(16, 12), pick(13, 11)

-- `beside` is the width at the right edge that something else takes, such as the level.
export type Tag = { frame: Frame, show: (text: string?, isSmall: boolean, beside: number) -> () }
export type Level = {
	-- `text` is the XP toward the next level.
	show: (level: number, share: number?, text: string, scrap: number) -> (),
	hide: () -> (),
	-- How far it reaches in from the right edge, with a gap. Nothing while it is hidden.
	reach: () -> number,
}
-- Without a title it hides.
export type Tip = { frame: Frame, show: (title: string?, text: string) -> () }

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
		show = function(text: string?, isSmall: boolean, beside: number)
			frame.Visible = text ~= nil
			if not text then
				return
			end
			local fit = if isSmall then SMALL else BIG
			local full = Ui.text(fit.text, fit.text)
			label.Text = string.upper(text)
			-- As wide as the text would be with every digit a 0, so the plate doesn't twitch with every second.
			local steady = string.gsub(label.Text, "%d", "0")
			local key = `{steady} {fit.text}`
			if measured ~= key then
				measured = key
				wide = Ui.textWidth(steady, label.FontFace, full) or TextPx.capitals(steady, fit.text)
			end
			local screen = TvScale.size(gui).X
			local before, after = TopStrip.taken(gui)
			after = math.max(after, beside)
			local ends = 2 * (fit.room + fit.slant)
			local share = math.clamp((screen - before - after - ends) / wide, LEAST_TEXT / fit.text, 1)
			label.TextSize = math.floor(full * share)
			frame.Size = UDim2.fromOffset(math.ceil(wide * share) + 2 * fit.room, fit.height)
			frame.Position = UDim2.fromOffset(
				EdgeColumn.clock(screen, frame.Size.X.Offset + 2 * fit.slant, before, after),
				-TopStrip.height()
			)
			left.Size, right.Size = UDim2.new(0, fit.slant, 1, 0), UDim2.new(0, fit.slant, 1, 0)
			-- The plate is wide at the top and narrow at the bottom.
			local angle = math.deg(math.atan2(fit.slant, fit.height))
			leftCut.Rotation, rightCut.Rotation = -angle, 180 + angle
		end,
	}
end

-- The level with its bar, and the Scrap beside it. The words float over the hangar without a plate.
function HangarHead.level(gui: ScreenGui): Level
	local row = Instance.new("Frame")
	row.Name = "LevelAndScrap"
	row.AnchorPoint = Vector2.new(1, 0)
	row.Size = UDim2.fromOffset(0, SCRAP_HEIGHT)
	row.BackgroundTransparency = 1
	row.Visible = false
	row.Parent = gui
	Ui.hug(row, Ui.list(row, GAP, true), Enum.AutomaticSize.X)
	TopStrip.follow(row, function()
		local _, right = TopStrip.taken(gui)
		row.Position = UDim2.new(1, -math.max(SIDE, right), 0, TOP - TopStrip.height())
	end)
	local words = Instance.new("Frame")
	words.BackgroundTransparency = 1
	words.Size = UDim2.fromOffset(LEVEL_WIDTH, SCRAP_HEIGHT)
	words.LayoutOrder = 1
	words.Parent = row
	local function text(size: number, font: Font, align: Enum.TextXAlignment): TextLabel
		local label = Ui.label(words, "", size, font)
		label.TextSize = Ui.text(size, size)
		label.Size = UDim2.new(1, 0, 1, -BAR - BAR_GAP)
		label.TextXAlignment = align
		label.TextWrapped = false
		Ui.outline(label)
		return label
	end
	local level = text(LEVEL_TEXT, Ui.fonts.title, Enum.TextXAlignment.Left)
	local xp = text(XP_TEXT, Ui.fonts.number, Enum.TextXAlignment.Right)
	local bar = Ui.bar(words, Ui.colors.meter)
	bar.frame.AnchorPoint = Vector2.new(0, 1)
	bar.frame.Position = UDim2.fromScale(0, 1)
	bar.frame.Size = UDim2.new(1, 0, 0, BAR)
	local held, showHeld = Ui.scrapPill(row)
	held.Size = UDim2.fromOffset(0, SCRAP_HEIGHT)
	held.LayoutOrder = 2
	return {
		show = function(at: number, share: number?, said: string, scrap: number)
			row.Visible = true
			level.Text = `LEVEL {at}`
			-- A phone only has room for how much of the way that is.
			xp.Text = if LEVEL_WIDTH > 100 or not share then said else `{math.floor(share * 100)}%`
			bar.set(share or 1)
			showHeld(scrap)
		end,
		hide = function()
			row.Visible = false
		end,
		reach = function()
			return if row.Visible then row.Size.X.Offset - row.Position.X.Offset + GAP else 0
		end,
	}
end

-- A small card at the right with what to do next, such as "Walk to your dock".
function HangarHead.tip(gui: ScreenGui): Tip
	local frame = Ui.panel(gui)
	frame.Name = "Tip"
	frame.AnchorPoint = Vector2.new(1, 0)
	frame.Size = UDim2.fromOffset(TIP_WIDTH, 0)
	frame.Visible = false
	local room = Instance.new("UIPadding")
	room.PaddingLeft, room.PaddingRight = UDim.new(0, TIP_LINE + TIP_SIDE), UDim.new(0, TIP_SIDE)
	room.PaddingTop, room.PaddingBottom = UDim.new(0, TIP_ENDS), UDim.new(0, TIP_ENDS)
	room.Parent = frame
	-- `fitText` makes each label 4 pixels taller than its words, which would push the two apart.
	Ui.hug(frame, Ui.list(frame, -4), Enum.AutomaticSize.Y)
	-- The line can't be in the card, whose padding and list would move it.
	local line = Instance.new("Frame")
	line.AnchorPoint = Vector2.new(1, 0)
	line.BackgroundColor3 = Ui.colors.line
	line.BorderSizePixel = 0
	line.ZIndex = 2
	line.Visible = false
	line.Parent = gui
	local title = Ui.label(frame, "", TIP_TITLE, Ui.fonts.title)
	title.TextSize = Ui.text(TIP_TITLE, TIP_TITLE)
	title.LayoutOrder = 1
	local words = Ui.label(frame, "", TIP_TEXT)
	words.TextSize = Ui.text(TIP_TEXT, TIP_TEXT)
	words.TextColor3 = Ui.colors.dim
	words.LayoutOrder = 2
	for _, label in { title, words } do
		label.Size = UDim2.fromScale(1, 0)
		Ui.fitText(label)
	end
	local function place()
		local screen = TvScale.size(gui)
		local top = EdgeColumn.topRight(screen.X, screen.Y)
		frame.Position = UDim2.new(1, -SIDE, 0, top)
		line.Position = UDim2.new(1, TIP_LINE - SIDE - TIP_WIDTH, 0, top)
		line.Size = UDim2.fromOffset(TIP_LINE, TvScale.size(frame).Y)
	end
	frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
	return {
		frame = frame,
		show = function(heading: string?, said: string)
			frame.Visible, line.Visible = heading ~= nil, heading ~= nil
			title.Text = string.upper(heading or "")
			words.Text = said
		end,
	}
end

return HangarHead
