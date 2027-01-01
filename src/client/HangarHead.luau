--!strict
-- The top of the screen in the hangar, as in the frame "Hangar" in docs/screens/ten: a dark plate with what happens next
-- in the middle, the player's level and Scrap at the right, and below them the part they save for and a tip. The plate
-- and the level lie in the strip with Roblox's buttons, where there is room for them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local PartGoal = require(Shared:WaitForChild("PartGoal"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Parts = require(Shared:WaitForChild("Parts"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local LevelBadge = require(script.Parent:WaitForChild("LevelBadge"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Track = require(script.Parent:WaitForChild("Track"))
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
-- The level at the right: how far from the edges, how big its border is, how wide the words beside it and how thick the
-- bar, and the room around them.
local TOP, SIDE, BADGE = pick(10, 6), pick(16, 8), pick(50, 34)
local LEVEL_WIDTH, BAR, BAR_GAP = pick(172, 126), pick(6, 5), pick(4, 2)
local LEVEL_PAD, LEVEL_ENDS, LEVEL_GAP, GAP = pick(12, 7), pick(3, 1), pick(14, 10), pick(14, 8)
local LEVEL_TEXT, XP_TEXT, SCRAP_TEXT = pick(15, 11), pick(13, 11), pick(18, 13)
local ROW_HEIGHT = BADGE + 2 * LEVEL_ENDS
-- The least room between two texts that share a line.
local BETWEEN = 6
-- The part they save for: its card's size, the gap to the level above, the edge in the grade's color, the picture's
-- column and height, and its letters.
local GOAL_WIDTH, GOAL_HEIGHT, GOAL_BELOW = pick(326, 258), pick(76, 52), pick(12, 8)
local GOAL_EDGE, ART_WIDTH, ART_HEIGHT, ART_GAP = 4, pick(74, 50), pick(84, 56), pick(10, 6)
local GOAL_NAME, GOAL_TEXT = pick(16, 12), pick(13, 11)
-- The plate with the price, and its letters.
local GOAL_BUY, GOAL_PRICE = pick(34, 24), pick(18, 14)
-- From one card at the right to the next.
local STACK = pick(8, 6)
-- The tip: its width, the line at its left edge, the room inside, and its letters.
local TIP_WIDTH, TIP_LINE, TIP_SIDE, TIP_ENDS = pick(280, 210), 4, pick(12, 8), pick(8, 5)
local TIP_TITLE, TIP_TEXT = pick(16, 12), pick(13, 11)

-- `beside` is the width at the right edge that something else takes, such as the level.
export type Tag = { frame: Frame, show: (text: string?, isSmall: boolean, beside: number) -> () }
export type Goal = {
	-- Without a part Scrap buys it hides.
	show: (id: string?, scrap: number) -> (),
}
export type Level = {
	-- `text` is the XP toward the next level.
	show: (level: number, share: number, text: string, scrap: number) -> (),
	hide: () -> (),
	-- How far it reaches in from the right edge in the strip at the top, with a gap. Nothing while it isn't up there.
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

-- Where each card at the right ends, in pixels from the top of the screen, and nothing while it hides.
local ends: { [string]: number } = {}
local moved: { () -> () } = {}

local function setEnd(name: string, at: number?)
	if ends[name] ~= at then
		ends[name] = at
		for _, place in moved do
			place()
		end
	end
end

-- Where a card starts below the ones in `names`, and below the row of buttons that an upright phone has under the level.
local function under(gui: ScreenGui, names: { string }): number
	local screen = TvScale.size(gui)
	local top, row = EdgeColumn.topRight(screen.X, screen.Y), ends.menu
	if row then
		top = math.max(top, row + STACK)
	end
	for _, name in names do
		local at = ends[name]
		if at then
			top = math.max(top, at + (if name == "level" then GOAL_BELOW else STACK))
		end
	end
	return top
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
			local around = 2 * (fit.room + fit.slant)
			local share = math.clamp((screen - before - after - around) / wide, LEAST_TEXT / fit.text, 1)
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

-- The level in its border with its bar, and the Scrap beside it, each on a dark plate.
function HangarHead.level(gui: ScreenGui): Level
	local row = Instance.new("Frame")
	row.Name = "LevelAndScrap"
	row.AnchorPoint = Vector2.new(1, 0)
	row.Size = UDim2.fromOffset(0, ROW_HEIGHT)
	row.BackgroundTransparency = 1
	row.Visible = false
	row.Parent = gui
	Ui.hug(row, Ui.list(row, GAP, true), Enum.AutomaticSize.X)

	local panel = Ui.panel(row)
	panel.Size = UDim2.fromOffset(4 + BADGE + LEVEL_GAP + LEVEL_WIDTH + LEVEL_PAD, ROW_HEIGHT)
	panel.LayoutOrder = 1
	local badge = LevelBadge.create(panel, BADGE)
	badge.frame.Position = UDim2.fromOffset(4, LEVEL_ENDS)
	local words = Instance.new("Frame")
	words.BackgroundTransparency = 1
	words.AnchorPoint = Vector2.new(0, 0.5)
	words.Position = UDim2.new(0, 4 + BADGE + LEVEL_GAP, 0.5, 0)
	words.Size = UDim2.fromOffset(LEVEL_WIDTH, Ui.text(LEVEL_TEXT, LEVEL_TEXT) + BAR_GAP + BAR)
	words.Parent = panel
	local function text(size: number, font: Font, align: Enum.TextXAlignment): TextLabel
		local label = Ui.label(words, "", size, font)
		label.TextSize = Ui.text(size, size)
		label.Size = UDim2.new(1, 0, 1, -BAR - BAR_GAP)
		label.TextXAlignment = align
		label.TextYAlignment = Enum.TextYAlignment.Bottom
		label.TextWrapped = false
		return label
	end
	local level = text(LEVEL_TEXT, Ui.fonts.title, Enum.TextXAlignment.Left)
	local xp = text(XP_TEXT, Ui.fonts.number, Enum.TextXAlignment.Right)
	local bar = Ui.bar(words, Ui.colors.meter)
	bar.frame.AnchorPoint = Vector2.new(0, 1)
	bar.frame.Position = UDim2.fromScale(0, 1)
	bar.frame.Size = UDim2.new(1, 0, 0, BAR)
	local held, showHeld = Ui.scrapPill(row)
	held.TextSize = Ui.text(SCRAP_TEXT, SCRAP_TEXT)
	held.Size = UDim2.fromOffset(0, ROW_HEIGHT)
	held.LayoutOrder = 2

	-- In the strip where there is room beside the match plate, and below it on an upright screen.
	local reach = 0
	local function place()
		local screen = TvScale.size(gui)
		local _, right = TopStrip.taken(gui)
		local isUp = EdgeColumn.hasLevel(screen.X, screen.Y)
		local top = if isUp then TOP - TopStrip.height() else EdgeColumn.topRight(screen.X, screen.Y)
		local side = math.max(SIDE, if isUp then right else 0)
		row.Position = UDim2.new(1, -side, 0, top)
		reach = if row.Visible and isUp then row.Size.X.Offset + side + GAP else 0
		setEnd("level", if row.Visible then top + ROW_HEIGHT else nil)
	end
	TopStrip.follow(row, place)
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	row:GetPropertyChangedSignal("Visible"):Connect(place)
	return {
		show = function(at: number, share: number, said: string, scrap: number)
			badge.show(at)
			level.Text = `LEVEL {at}`
			xp.Text = `{said} XP`
			-- The level and the XP share a line, so from level 100 on a phone's plate has to be wider.
			local needs = TextPx.capitals(level.Text, LEVEL_TEXT) + BETWEEN + TextPx.number(xp.Text, XP_TEXT)
			local wide = math.max(LEVEL_WIDTH, needs + BETWEEN)
			words.Size = UDim2.fromOffset(wide, words.Size.Y.Offset)
			panel.Size = UDim2.fromOffset(4 + BADGE + LEVEL_GAP + wide + LEVEL_PAD, ROW_HEIGHT)
			bar.set(share)
			showHeld(scrap)
			row.Visible = true
		end,
		hide = function()
			row.Visible = false
		end,
		reach = function()
			return reach
		end,
	}
end

-- The part they save for, with how far their Scrap is. A press opens that part in the shop.
function HangarHead.goal(gui: ScreenGui): Goal
	local card = Instance.new("TextButton")
	card.Name = "PartGoal"
	card.AnchorPoint = Vector2.new(1, 0)
	card.Size = UDim2.fromOffset(GOAL_WIDTH, GOAL_HEIGHT)
	card.Text = ""
	card.AutoButtonColor = false
	card.BackgroundColor3 = Ui.colors.steel
	card.BackgroundTransparency = Ui.PANEL_FADE
	card.BorderSizePixel = 0
	card.Visible = false
	card:AddTag(Ui.CONTROL)
	local outline = Ui.stroke(card, Ui.colors.line)
	card.Parent = gui
	HoverFlip.watch(card, function(isOn: boolean)
		outline.Color = if isOn then Ui.colors.head else Ui.colors.line
		outline.Thickness = if isOn then 2 else 1
	end)
	local edge = Instance.new("Frame")
	edge.Size = UDim2.new(0, GOAL_EDGE, 1, 0)
	edge.BorderSizePixel = 0
	edge.Parent = card
	-- Its picture looks like the part's card in the shop.
	local art = Instance.new("Frame")
	art.Name = "Art"
	art.Position = UDim2.fromOffset(GOAL_EDGE, 0)
	art.Size = UDim2.new(0, ART_WIDTH, 1, 0)
	art.BorderSizePixel = 0
	Ui.art(art)
	art.Parent = card
	-- The picture is bigger than its column, because a model has room around it.
	local view = Ui.view(card)
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.Position = UDim2.new(0, GOAL_EDGE + ART_WIDTH / 2, 0.5, 0)
	view.Size = UDim2.fromOffset(ART_WIDTH + 2 * GOAL_EDGE, math.min(ART_HEIGHT, GOAL_HEIGHT))
	view.ZIndex = 3
	local words = Instance.new("Frame")
	words.BackgroundTransparency = 1
	words.AnchorPoint = Vector2.new(0, 0.5)
	words.Position = UDim2.new(0, GOAL_EDGE + ART_WIDTH + ART_GAP, 0.5, 0)
	local wide = GOAL_WIDTH - GOAL_EDGE - ART_WIDTH - ART_GAP - LEVEL_PAD
	words.Size = UDim2.fromOffset(wide, 0)
	words.Parent = card
	Ui.hug(words, Ui.list(words, pick(4, 2)), Enum.AutomaticSize.Y)
	local head = Instance.new("Frame")
	head.BackgroundTransparency = 1
	head.Size = UDim2.new(1, 0, 0, Ui.text(GOAL_NAME, GOAL_NAME))
	head.LayoutOrder = 1
	head.Parent = words
	local function text(parent: Instance, size: number, font: Font): TextLabel
		local label = Ui.label(parent, "", size, font)
		label.TextSize = Ui.text(size, size)
		label.Size = UDim2.fromScale(1, 1)
		label.TextWrapped = false
		return label
	end
	local name = text(head, GOAL_NAME, Ui.fonts.title)
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local count = text(head, GOAL_TEXT, Ui.fonts.number)
	count.TextXAlignment = Enum.TextXAlignment.Right
	count.TextColor3 = Ui.colors.dim
	local bar = Ui.bar(words, Ui.colors.scrap)
	bar.frame.Size = UDim2.new(1, 0, 0, pick(6, 5))
	bar.frame.LayoutOrder = 2
	local say = text(words, GOAL_TEXT, Ui.fonts.body)
	say.Size = UDim2.new(1, 0, 0, Ui.text(GOAL_TEXT, GOAL_TEXT))
	say.TextColor3 = Ui.colors.dim
	say.TextTruncate = Enum.TextTruncate.AtEnd
	say.LayoutOrder = 3

	-- Once the Scrap is there, a green plate with the price takes the place of the bar and its words.
	local buy = Instance.new("Frame")
	buy.Name = "Buy"
	buy.Size = UDim2.new(1, 0, 0, GOAL_BUY)
	buy.BackgroundColor3 = Ui.colors.sell
	buy.BorderSizePixel = 0
	buy.LayoutOrder = 4
	buy.Visible = false
	Ui.stroke(buy)
	buy.Parent = words
	local cost = BuyButton.letters(buy, GOAL_PRICE)
	cost.TextSize = Ui.text(GOAL_PRICE, GOAL_PRICE)
	cost.Size = UDim2.fromScale(1, 1)

	local picked = ""
	card.Activated:Connect(function()
		Track.from("Saved part card")
		HangarMenu.open("Parts", picked)
	end)
	Pad.addMenu(card)
	local function place()
		local screen = TvScale.size(gui)
		local top = under(gui, { "level" })
		local isUp = EdgeColumn.hasLevel(screen.X, screen.Y)
		local _, right = TopStrip.taken(gui)
		card.Position = UDim2.new(1, -math.max(SIDE, if isUp and top < 0 then right else 0), 0, top)
		setEnd("goal", if card.Visible then top + GOAL_HEIGHT else nil)
	end
	table.insert(moved, place)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
	return {
		show = function(id: string?, scrap: number)
			local progress = if id then PartGoal.progress(scrap, id) else nil
			local part = if id then Parts.list[id] else nil
			local isShown = progress ~= nil and part ~= nil
			if id and progress and part then
				picked = id
				PartPreview.part(view, id)
				edge.BackgroundColor3 = Ui.gradeColor(part.grade)
				Ui.paintArt(art, Ui.gradeColor(part.grade), 0)
				name.Text = string.upper(part.name)
				-- A phone only has room for what they have.
				count.Text = if pick(1, 0) == 1
					then `{UiText.number(scrap)} / {UiText.number(assert(PartPrices.buy(id)))}`
					else UiText.number(scrap)
				-- The name ends before the numbers, which stand on the same line.
				name.Size = UDim2.new(1, -TextPx.number(count.Text, GOAL_TEXT) - BETWEEN, 1, 0)
				bar.set(progress.share)
				say.Text = PartGoal.words(progress.missing)
				local isReady = progress.missing <= 0
				buy.Visible, bar.frame.Visible, say.Visible = isReady, not isReady, not isReady
				if isReady then
					count.Text = "READY"
					name.Size = UDim2.new(1, -TextPx.number(count.Text, GOAL_TEXT) - BETWEEN, 1, 0)
					cost.Text =
						`BUY  {BuyButton.price(UiText.number(assert(PartPrices.buy(id))), "Scrap", cost.TextSize)}`
				end
				count.TextColor3 = if isReady then Ui.colors.sell else Ui.colors.dim
			end
			if card.Visible ~= isShown then
				card.Visible = isShown
				place()
			end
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
		local top = under(gui, { "level", "goal" })
		frame.Position = UDim2.new(1, -SIDE, 0, top)
		line.Position = UDim2.new(1, TIP_LINE - SIDE - TIP_WIDTH, 0, top)
		line.Size = UDim2.fromOffset(TIP_LINE, TvScale.size(frame).Y)
		setEnd("tip", if frame.Visible then top + math.ceil(TvScale.size(frame).Y) else nil)
	end
	table.insert(moved, place)
	frame:GetPropertyChangedSignal("Visible"):Connect(place)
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

-- Says whether the player is on foot, where an upright phone has its menu's button and the shop's below the level.
function HangarHead.onFoot(gui: ScreenGui, isOnFoot: boolean)
	local screen = TvScale.size(gui)
	local row = EdgeColumn.rowEnds(screen.X, screen.Y)
	setEnd("menu", if isOnFoot and row > 0 then row else nil)
end

-- How far the goal and the tip reach from the screen's right edge.
HangarHead.CARDS = SIDE + math.max(GOAL_WIDTH, TIP_WIDTH)

-- Where something starts below the level row, in pixels from the top of `gui`.
function HangarHead.belowLevel(gui: ScreenGui): number
	return under(gui, { "level" })
end

-- Where the next card at the right starts, below what this file shows there, in pixels from the top of `gui`.
function HangarHead.below(gui: ScreenGui): number
	return under(gui, { "level", "goal", "tip" })
end

-- How wide something in the middle of the screen can be if it starts `top` pixels from the top of `gui`: beside the level,
-- which reaches in by `level`, or below it beside the cards. On a phone the weapons take the cards' place over a mech,
-- and at the left the buttons take less.
function HangarHead.middle(gui: ScreenGui, top: number, level: number): number
	local reach = if top >= HangarHead.belowLevel(gui) then HangarHead.CARDS else level
	return TvScale.size(gui).X - 2 * reach
end

return HangarHead
