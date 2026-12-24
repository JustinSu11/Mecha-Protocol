--!strict
-- A part's page as frame 09 draws it: its grade's strip, its name and one line about it above the number bars, and
-- under them the part the player saves for, TRY IT beside the buy button and a line about the minute in the yard. The
-- Parts tab, whose buttons stay in sight below its list, and the Black Market use it, so both work the same.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local PartGoal = require(Shared:WaitForChild("PartGoal"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local TryPart = require(Shared:WaitForChild("TryPart"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartGoalAsk = require(script.Parent:WaitForChild("PartGoalAsk"))
local TestDrive = require(script.Parent:WaitForChild("TestDrive"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local PartSheet = {}

export type Head = {
	frame: Frame,
	-- Holds the number bars, under the name.
	bars: Frame,
	show: (id: string?) -> (),
}
export type Row = {
	frame: Frame,
	-- `said` is what the screen has to say about the last press, such as "Bought one.".
	show: (id: string?, said: string?) -> (),
}

local pick = Ui.pick
local STRIP, NAME, BLURB = pick(24, 18), pick(44, 24), pick(15, 11)
local GAP, BAR_GAP = pick(14, 4), pick(9, 2)
local BUTTON, TRY_WIDTH, BUTTON_GAP = Ui.tall(pick(54, 42)), pick(150, 116), pick(8, 6)
-- The least room "BUY 24,000 SCRAP" needs. On a page as narrow as an upright tablet's, TRY IT gets smaller for it.
local BUY_LEAST = pick(170, 130)
-- The room around the row where it has a plate of its own.
local PLATE_ROOM = 8
local GOAL, GOAL_WORDS = Ui.tall(pick(52, 40)), pick(14, 11)
-- The goal's box is taller while its words need a line of their own under the bar.
local GOAL_SAVING = Ui.tall(pick(70, 52))
local CHECK, DROP, BAR = pick(30, 22), Ui.tall(pick(36, 30)), pick(6, 5)
-- How wide the row gets where the list is much wider than a page's panel, as in the Black Market.
local WIDEST = pick(560, 420)
local TRY_NOTE = `Try it: {TryPart.SECONDS} seconds in the yard, on your own mech.`
local GOAL_FAILED = "That didn't work. Try again."

-- A box as tall as what is in it, one thing under another, with `room` around it.
local function stack(parent: Instance, order: number, gap: number, room: number?): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromScale(1, 0)
	frame.LayoutOrder = order
	frame.Parent = parent
	if room then
		Ui.pad(frame, room)
	end
	Ui.hug(frame, Ui.list(frame, gap), Enum.AutomaticSize.Y)
	return frame
end

local function line(parent: Instance, letters: number, font: Font, order: number): TextLabel
	local label = Ui.label(parent, "", letters, font)
	label.TextSize = Ui.text(letters, letters)
	label.Size = UDim2.fromScale(1, 0)
	label.LayoutOrder = order
	Ui.fitText(label)
	return label
end

-- The one line under the name: what sets this part apart. Nothing for a plain one.
local function blurb(id: string): string?
	local lines = PartInfo.lines(id)
	for _, said in lines do
		-- Its passive, or what its style gains over the plain one.
		local gains = string.match(said, "^%+ (.+)$")
		if gains then
			return `{gains}.`
		end
	end
	local gun = Parts.list[id].gun
	if gun then
		for _, said in lines do
			if string.find(said, " every ", 1, true) then
				return `{said}.`
			end
		end
	end
	return nil
end

-- `parent` is the page's list, which has room around it that the strip reaches across.
function PartSheet.head(parent: Instance, order: number): Head
	local frame = stack(parent, order, GAP)
	local room = parent:FindFirstChildOfClass("UIPadding")
	local side, top = if room then room.PaddingLeft.Offset else 0, if room then room.PaddingTop.Offset else 0
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.new(1, 0, 0, STRIP - top)
	holder.LayoutOrder = 1
	holder.Parent = frame
	local strip = Ui.label(holder, "", 13, Ui.fonts.title)
	strip.TextSize = Ui.text(14, 12)
	strip.Position = UDim2.fromOffset(-side, -top)
	strip.Size = UDim2.new(1, 2 * side, 0, STRIP)
	strip.BackgroundTransparency = 0
	strip.TextColor3 = Ui.colors.ink
	strip.TextWrapped = false
	Ui.pad(strip, side, 0)
	local name = line(frame, NAME, Ui.fonts.title, 2)
	name.TextColor3 = Ui.colors.head
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local about = line(frame, BLURB, Ui.fonts.body, 3)
	about.TextColor3 = Ui.colors.dim
	local bars = stack(frame, 4, BAR_GAP)
	return {
		frame = frame,
		bars = bars,
		show = function(id: string?)
			local part = id and Parts.list[id]
			frame.Visible = part ~= nil
			if not id or not part then
				return
			end
			strip.BackgroundColor3 = Ui.gradeColor(part.grade)
			strip.Text = string.upper(`{Grades.names[part.grade]} · {PartInfo.short(id)}`)
			name.Text = string.upper(part.name)
			local said = blurb(id)
			about.Text = said or ""
			about.Visible = said ~= nil
		end,
	}
end

-- `buy` is the screen's own buy button. It moves into the row, and the screen still sets its words and color. `tab` is
-- the shop's tab it stands in, if that isn't Parts, so a tried part leads back there and costs the same. `list` is the
-- page's list, where the row itself stays in sight below it: the goal goes in there, right after the head.
function PartSheet.row(parent: Instance, order: number, buy: TextButton, tab: string?, list: Instance?): Row
	local player = Players.LocalPlayer
	local frame = stack(parent, order, GAP, if tab then PLATE_ROOM else nil)
	if tab then
		-- The list there has no panel behind it, and the line under the buttons has to be readable over the hangar.
		frame.BackgroundColor3 = Ui.colors.steel
		frame.BackgroundTransparency = Ui.PANEL_FADE
	end
	local widest = Instance.new("UISizeConstraint")
	widest.MaxSize = Vector2.new(WIDEST, math.huge)
	widest.Parent = frame

	local shown: string? = nil
	local told: string? = nil
	-- What went wrong with a press here, which the note says until another part shows.
	local problem: string? = nil
	local busy = false
	local draw: () -> ()

	local goal = Instance.new("Frame")
	goal.BackgroundTransparency = 1
	goal.Size = UDim2.new(1, 0, 0, GOAL)
	goal.LayoutOrder = if list then 2 else 1
	goal.Parent = list or frame
	local save = Ui.button(goal, PartGoal.SAVE)
	save.Size = UDim2.fromScale(1, 1)
	save.TextSize = Ui.text(17, 13)
	local mine = Instance.new("Frame")
	mine.Size = UDim2.fromScale(1, 1)
	mine.BackgroundColor3 = Ui.colors.well
	mine.BorderSizePixel = 0
	mine.Parent = goal
	local check = Ui.label(mine, utf8.char(0x2713), 20, Ui.fonts.title)
	check.TextXAlignment = Enum.TextXAlignment.Center
	check.Size = UDim2.new(0, CHECK, 1, 0)
	local title = Ui.label(mine, "YOUR GOAL", 15, Ui.fonts.title)
	title.TextSize = Ui.text(15, 12)
	title.TextWrapped = false
	local progress = Ui.label(mine, "", 14)
	progress.TextSize = Ui.text(GOAL_WORDS, GOAL_WORDS)
	progress.TextWrapped = false
	progress.TextTruncate = Enum.TextTruncate.AtEnd
	local bar = Ui.bar(mine, Ui.colors.scrap)
	local drop = Ui.button(mine, "X")
	drop.AnchorPoint = Vector2.new(1, 0.5)
	drop.Position = UDim2.new(1, -4, 0.5, 0)
	drop.Size = UDim2.fromOffset(DROP, DROP)
	drop.TextSize = Ui.text(15, 13)
	local right = CHECK + DROP + 14
	local head = Ui.text(15, 12) + 4
	local gap = pick(4, 2)
	title.Position = UDim2.fromOffset(CHECK, pick(6, 3))
	title.Size = UDim2.new(1, -right, 0, head)
	bar.frame.Position = UDim2.fromOffset(CHECK, pick(6, 3) + head + gap)
	bar.frame.Size = UDim2.new(1, -right, 0, BAR)

	local buttons = Instance.new("Frame")
	buttons.BackgroundTransparency = 1
	buttons.Size = UDim2.new(1, 0, 0, BUTTON)
	buttons.LayoutOrder = 2
	buttons.Parent = frame
	local try = Ui.button(buttons, "TRY IT", 1)
	try.TextSize = Ui.text(22, 16)
	buy.Parent = buttons
	buy.TextSize = Ui.text(22, 16)
	local note = line(frame, pick(14, 11), Ui.fonts.body, 3)

	function draw()
		local id = shown
		frame.Visible = id ~= nil
		if not id then
			goal.Visible = false
			return
		end
		local scrap = Ui.scrap()
		local button = PartGoal.button(id, player:GetAttribute("PartGoal"), scrap)
		goal.Visible = button ~= nil
		if button then
			save.Visible, mine.Visible = not button.isMine, button.isMine
			if button.isMine then
				-- "Ready to buy" stands beside the heading, and the longer way there under the bar.
				local isReady = button.share >= 1
				progress.Text = button.words
				progress.TextXAlignment = if isReady then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left
				progress.Position = if isReady
					then title.Position
					else UDim2.fromOffset(CHECK, bar.frame.Position.Y.Offset + BAR + gap)
				progress.Size = title.Size
				bar.set(button.share)
			end
			goal.Size = UDim2.new(1, 0, 0, if button.isMine and button.share < 1 then GOAL_SAVING else GOAL)
		end
		local canTry = TryPart.isSold(id)
		try.Visible = canTry
		local tryWide = math.min(TRY_WIDTH, TvScale.size(buttons).X - BUTTON_GAP - BUY_LEAST)
		try.Size = UDim2.fromOffset(tryWide, BUTTON)
		buy.Position = UDim2.fromOffset(if canTry then tryWide + BUTTON_GAP else 0, 0)
		buy.Size = UDim2.new(1, if canTry then -tryWide - BUTTON_GAP else 0, 0, BUTTON)
		local said = problem or told or (if canTry then TRY_NOTE else nil)
		note.Text = said or ""
		note.TextColor3 = if problem then Ui.colors.short elseif told then Ui.colors.head else Ui.colors.dim
		note.Visible = said ~= nil
	end

	-- One press at a time. `work` returns what to say if it didn't work.
	local function press(work: (id: string) -> string?)
		local id = shown
		if busy or not id then
			return
		end
		busy, problem = true, nil
		local why = work(id)
		busy = false
		if why then
			UiSounds.play("Failure")
			if shown == id then
				problem = why
			end
		end
		draw()
	end
	save.Activated:Connect(function()
		press(function(id)
			return if PartGoalAsk.set(id) then nil else GOAL_FAILED
		end)
	end)
	drop.Activated:Connect(function()
		press(function()
			return if PartGoalAsk.set("") then nil else GOAL_FAILED
		end)
	end)
	try.Activated:Connect(function()
		press(function(id)
			local worked, why = TestDrive.try(id, tab)
			if not worked then
				return why or GOAL_FAILED
			end
			-- The mech is in the yard now, so nothing stands in front of it.
			HangarMenu.close()
			return nil
		end)
	end)
	player:GetAttributeChangedSignal("PartGoal"):Connect(function()
		draw()
	end)
	buttons:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		draw()
	end)

	draw()
	return {
		frame = frame,
		show = function(id: string?, said: string?)
			if id ~= shown then
				problem = nil
			end
			shown, told = id, said
			draw()
		end,
	}
end

return PartSheet
