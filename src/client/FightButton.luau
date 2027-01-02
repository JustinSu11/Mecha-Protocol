--!strict
-- The FIGHT button at the bottom of the hangar, from the frames "Hangar" and "Queued" in docs/screens/ten. Justin decided
-- on 2026-12-24 that it queues players for a match. In a mech in the yard the weapons have the bottom, so there it is
-- smaller and at the top. The Hud tells it often whether something else has the screen.
-- SOLO and TEAMS stand over it, from the frame in docs/screens/modes. Fortnite has its mode right above PLAY too. The
-- player's `Mode` attribute is what they picked.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudText = require(Shared:WaitForChild("HudText"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local FightQueue = require(script.Parent:WaitForChild("FightQueue"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TestBar = require(script.Parent:WaitForChild("TestBar"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FightButton = {}

-- A click of the right stick: every other button of a controller does something on foot or in a mech.
FightButton.PAD = Enum.KeyCode.ButtonR3

local pick = Ui.pick
-- The plate's size and letters at the bottom, and at the top over a mech.
type Fit = {
	wide: number,
	tall: number,
	mode: number,
	modeText: number,
	text: number,
	queued: number,
	clock: number,
	title: number,
	detail: number,
}
local BOTTOM_FIT: Fit = {
	wide = pick(300, 196),
	tall = pick(72, 52),
	mode = pick(42, 40),
	modeText = pick(19, 16),
	text = pick(38, 26),
	queued = pick(460, 330),
	clock = pick(38, 26),
	title = pick(17, 13),
	detail = pick(14, 11),
}
local TOP_FIT: Fit = {
	wide = pick(200, 150),
	tall = pick(46, 36),
	mode = pick(34, 34),
	modeText = pick(15, 13),
	text = pick(24, 18),
	queued = pick(360, 290),
	clock = pick(26, 20),
	title = pick(15, 12),
	detail = pick(12, 11),
}
-- From the bottom of the screen. An upright phone, less wide than NARROW, has its thumbstick and jump button there.
local BOTTOM, ABOVE_THUMBS, NARROW = pick(30, 12), 170, 600
-- Where it starts over a mech under the match plate, and under the bar of a test drive, in pixels of the whole screen.
local TOP, UNDER_BAR, HEAD_GAP = 6, pick(110, 74), 6
local MODES = { "Solo", "Teams" }
local GAP, LINE_TEXT, KEY_TEXT = pick(6, 3), pick(14, 11), 13
-- How long the reason for a "no" stays, in seconds.
local NOTE_FOR = 4

export type FightButton = {
	-- Call often. `hasYard` is whether the map queues players, `covered` whether something else has the screen, and
	-- `state` what the match is doing. `head` is the match plate at the top, to stay below it, and `cards` where the
	-- level row ends, where that is in its way.
	update: (hasYard: boolean, covered: boolean, state: HudText.State, head: GuiObject, cards: number) -> (),
	-- Asks to queue, to leave the queue or to go home, see FightQueue. A "no" shows its reason under the plate.
	ask: (join: boolean | "home") -> (),
}

local shown, room, ends, reach = false, 0, 0, 0

-- Whether it is on the screen, so that nothing else says what it says.
function FightButton.isShown(): boolean
	return shown
end

-- How much of the screen's bottom it takes up now, and how far down from the top it reaches over a mech.
function FightButton.room(): number
	return room
end
function FightButton.ends(): number
	return ends
end
-- How far it reaches to each side of the screen's middle over a mech.
function FightButton.reach(): number
	return reach
end

function FightButton.create(gui: ScreenGui): FightButton
	local player = Players.LocalPlayer
	local column = Instance.new("Frame")
	column.Name = "Fight"
	column.BackgroundTransparency = 1
	column.Visible = false
	column.Parent = gui
	local layout = Ui.list(column, GAP)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	Ui.hug(column, layout, Enum.AutomaticSize.XY)

	-- The key or button that does the same, in a thin box: Enter, or a controller's own name for it.
	local function keyBox(parent: GuiObject, color: () -> Color3): (TextLabel, () -> ())
		local key = Ui.label(parent, "", KEY_TEXT, Ui.fonts.number)
		key.AutomaticSize = Enum.AutomaticSize.X
		key.Size = UDim2.fromOffset(0, Ui.text(KEY_TEXT) + 6)
		key.TextWrapped = false
		key.TextXAlignment = Enum.TextXAlignment.Center
		local line = Ui.stroke(key, color(), 1)
		Ui.pad(key, 6, 0)
		return key,
			function()
				local onPad = KeyNames.onPad()
				key.Visible = onPad or KeyNames.onKeys()
				key.Text = string.upper(if onPad then KeyNames.pad(FightButton.PAD) else "Enter")
				key.TextColor3, line.Color = color(), color()
			end
	end

	-- One for each mode, side by side and as wide as the plate.
	local modes = Instance.new("Frame")
	modes.Name = "Modes"
	modes.BackgroundTransparency = 1
	modes.Parent = column
	local tabs: { [string]: TextButton } = {}
	for index, mode in MODES do
		local tab = Ui.button(modes, mode, index)
		tab.Name = mode
		tab.AnchorPoint = Vector2.new(index - 1, 0)
		tab.Position = UDim2.fromScale(index - 1, 0)
		tab.Size = UDim2.new(0.5, -GAP / 2, 1, 0)
		tab.TextWrapped = false
		tab.AutoButtonColor = false
		tab:AddTag(HoverFlip.PRESSABLE)
		tab:AddTag(Ui.CONTROL)
		tabs[mode] = tab
		Pad.addMenu(tab)
	end

	local plate = Ui.button(column, "", 1)
	plate.Name = "FightPlate"
	plate:AddTag(Ui.CONTROL)
	Ui.tint(plate, "Main")
	plate.AutomaticSize = Enum.AutomaticSize.None
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Size = UDim2.fromScale(1, 1)
	row.Parent = plate
	local inRow = Ui.list(row, pick(14, 10), true)
	inRow.HorizontalAlignment = Enum.HorizontalAlignment.Center
	inRow.VerticalAlignment = Enum.VerticalAlignment.Center
	local word = Ui.label(row, "FIGHT", BOTTOM_FIT.text, Ui.fonts.title)
	word.AutomaticSize = Enum.AutomaticSize.X
	word.Size = UDim2.fromScale(0, 1)
	word.TextWrapped = false
	word.TextColor3 = plate.TextColor3
	word.LayoutOrder = 1
	local plateKey, showPlateKey = keyBox(row, function()
		return plate.TextColor3
	end)
	plateKey.LayoutOrder = 2

	local queued = Ui.panel(column)
	queued.Name = "Queued"
	queued.LayoutOrder = 2
	queued:AddTag(Ui.CONTROL)
	local time = Ui.label(queued, "", BOTTOM_FIT.clock, Ui.fonts.number)
	time.TextWrapped = false
	local title = Ui.label(queued, "", BOTTOM_FIT.title, Ui.fonts.title)
	local detail = Ui.label(queued, "", BOTTOM_FIT.detail)
	detail.TextColor3 = Ui.colors.dim
	for _, label in { title, detail } do
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
	end
	local cancel = Ui.button(queued, "")
	cancel.Name = "Cancel"
	cancel.AnchorPoint = Vector2.new(1, 0)
	cancel.Position = UDim2.fromScale(1, 0)
	local cancelRow = Instance.new("Frame")
	cancelRow.BackgroundTransparency = 1
	cancelRow.Size = UDim2.fromScale(1, 1)
	cancelRow.Parent = cancel
	local inCancel = Ui.list(cancelRow, 8, true)
	inCancel.HorizontalAlignment = Enum.HorizontalAlignment.Center
	inCancel.VerticalAlignment = Enum.VerticalAlignment.Center
	local cancelWord = Ui.label(cancelRow, "CANCEL", BOTTOM_FIT.title, Ui.fonts.title)
	cancelWord.AutomaticSize = Enum.AutomaticSize.X
	cancelWord.Size = UDim2.fromScale(0, 1)
	cancelWord.TextWrapped = false
	cancelWord.LayoutOrder = 1
	local cancelKey, showCancelKey = keyBox(cancelRow, function()
		return cancel.TextColor3
	end)
	cancelKey.LayoutOrder = 2

	local under = Ui.label(column, "", LINE_TEXT, Ui.fonts.strong)
	under.TextSize = Ui.text(LINE_TEXT, LINE_TEXT)
	under.LayoutOrder = 3
	under.Size = UDim2.fromOffset(0, Ui.text(LINE_TEXT, LINE_TEXT) + 6)
	under.TextXAlignment = Enum.TextXAlignment.Center
	Ui.plate(under, true)

	local note, noteUntil, isAsking = "", 0, false
	local function ask(join: boolean | "home")
		if isAsking then
			return
		end
		isAsking = true
		task.spawn(function()
			local ok, why = FightQueue.ask(join)
			isAsking = false
			if not ok and why then
				note, noteUntil = why, os.clock() + NOTE_FOR
			else
				noteUntil = 0
			end
		end)
	end
	local function toggle()
		ask(player:GetAttribute("Queued") ~= true)
	end
	-- What the player just picked, until the server has said so.
	local picking: string? = nil
	for mode, tab in tabs do
		tab.Activated:Connect(function()
			picking = mode
			local ok, why = FightQueue.ask(mode)
			if picking == mode then
				picking = nil
			end
			if not ok and why then
				note, noteUntil = why, os.clock() + NOTE_FOR
			end
		end)
	end
	plate.Activated:Connect(function()
		ask(true)
	end)
	cancel.Activated:Connect(function()
		ask(false)
	end)
	Pad.addMenu(plate)
	Pad.addMenu(cancel)
	-- A controller's button is free while the plate is away, such as for the builder that uses it.
	local listen = PadKeys.create("Fight", { [FightButton.PAD] = toggle })
	UserInputService.InputBegan:Connect(function(input: InputObject, isTaken: boolean)
		-- Not the Enter that sends a chat message.
		if isTaken or not column.Visible or UserInputService:GetFocusedTextBox() then
			return
		end
		if input.KeyCode == Enum.KeyCode.Return or input.KeyCode == Enum.KeyCode.KeypadEnter then
			toggle()
		end
	end)

	local function update(hasYard: boolean, covered: boolean, state: HudText.State, head: GuiObject, cards: number)
		local mechs = workspace:FindFirstChild("Mechs")
		local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
		-- The first prompt of a first fight comes a moment after the fight itself.
		local lesson = player:GetAttribute("Guide") or (if player:GetAttribute("InFirstFight") then "Walk" else nil)
		shown = HudText.showsFight({
			hasYard = hasYard,
			loaded = player:GetAttribute("XP") ~= nil,
			lesson = if type(lesson) == "string" then lesson else nil,
			inMatch = mech ~= nil and mech:GetAttribute("InMatch") == true,
			covered = covered,
		})
		column.Visible = shown
		listen(shown)
		room, ends, reach = 0, 0, 0
		if not shown then
			return
		end
		local isQueued = player:GetAttribute("Queued") == true
		state.isReady = isQueued
		local waiting = HudText.waiting(state)
		local screen = TvScale.size(gui)
		local onTop = mech ~= nil and mech:GetAttribute("Piloted") == true
		local fit = if onTop then TOP_FIT else BOTTOM_FIT

		plate.Visible = waiting == nil
		-- The last step of the first fight is to press FIGHT, with nothing to choose yet.
		modes.Visible = waiting == nil and lesson == nil
		modes.Size = UDim2.fromOffset(fit.wide, fit.mode)
		local mode = picking or player:GetAttribute("Mode")
		for name, tab in tabs do
			Ui.pickTab(tab, name == mode)
			-- Not by its color alone: FIGHT below is white too.
			tab.Text = if name == mode then `✓ {name}` else name
			tab.TextSize = Ui.text(fit.modeText, fit.modeText)
		end
		queued.Visible = waiting ~= nil
		plate.Size = UDim2.fromOffset(fit.wide, fit.tall)
		word.TextSize = Ui.text(fit.text, fit.text)
		showPlateKey()
		if waiting then
			local wide = math.min(fit.queued, screen.X - 2 * GAP - 4)
			queued.Size = UDim2.fromOffset(wide, fit.tall)
			local side, gap = pick(18, 12), pick(16, 10)
			time.Visible = waiting.clock ~= nil
			time.Text = waiting.clock or ""
			time.TextSize = Ui.text(fit.clock, fit.clock)
			title.TextSize = Ui.text(fit.title, fit.title)
			detail.TextSize = Ui.text(fit.detail, fit.detail)
			cancelWord.TextSize = Ui.text(fit.title, fit.title)
			cancelWord.TextColor3 = cancel.TextColor3
			-- A controller's button is shown here too, because it is the way out as well as the way in.
			showCancelKey()
			cancelKey.Visible = cancelKey.Visible and KeyNames.onPad()
			local press = math.ceil(TextPx.capitals("CANCEL", fit.title) + 2 * pick(22, 14))
			press += if cancelKey.Visible then 36 else 0
			cancel.Size = UDim2.fromOffset(press, fit.tall)
			local left = side
			if waiting.clock then
				local clockWide = math.ceil(TextPx.number("0:00", fit.clock)) + 2
				time.Position, time.Size = UDim2.fromOffset(side, 0), UDim2.new(0, clockWide, 1, 0)
				left += clockWide + gap
			end
			title.Text = string.upper(waiting.title)
			detail.Text = waiting.detail or ""
			detail.Visible = waiting.detail ~= nil
			local words = UDim2.new(1, -left - press - 6, 0.5, 0)
			title.Position, title.Size = UDim2.fromOffset(left, if waiting.detail then 0 else fit.tall / 4), words
			title.TextYAlignment = if waiting.detail then Enum.TextYAlignment.Bottom else Enum.TextYAlignment.Center
			detail.Position, detail.Size = UDim2.new(0, left, 0.5, 0), words
			detail.TextYAlignment = Enum.TextYAlignment.Top
		end

		local problem = player:GetAttribute("QueueProblem")
		local isAway = player:GetAttribute("Testing") == true or player:GetAttribute("Trying") ~= nil
		local mates = player:GetAttribute("Coming")
		local line, color = "", Ui.colors.bone
		if os.clock() < noteUntil then
			line, color = note, Ui.colors.warn
		elseif type(problem) == "string" and problem ~= "" then
			line, color = problem, Ui.colors.warn
		elseif waiting then
			line = HudText.meanwhile(isAway, player:GetAttribute("Mustering") == true)
		else
			line = HudText.comes(if type(mates) == "string" then mates else "") or ""
		end
		under.Visible = line ~= ""
		under.Text = line
		under.TextColor3 = color
		-- A long reason takes more than one line on a narrow phone.
		local lines = math.ceil(TextPx.capitals(line, LINE_TEXT) / (screen.X - 40))
		under.TextWrapped = lines > 1
		under.AutomaticSize = if lines > 1 then Enum.AutomaticSize.None else Enum.AutomaticSize.X
		local underTall = math.max(lines, 1) * Ui.text(LINE_TEXT, LINE_TEXT) + 6
		under.Size = UDim2.fromOffset(if lines > 1 then screen.X - 24 else 0, underTall)

		local tall = fit.tall
			+ (if modes.Visible then fit.mode + GAP else 0)
			+ if under.Visible then GAP + underTall else 0
		if onTop then
			local y = TOP
			if player:GetAttribute("Testing") == true or player:GetAttribute("Trying") ~= nil then
				y = math.max(UNDER_BAR, TestBar.ends() + 4) - TopStrip.height()
			end
			if head.Visible then
				y = math.max(y, head.Size.Y.Offset - TopStrip.height() + HEAD_GAP)
			end
			if cards > 0 then
				y = math.max(y, cards + HEAD_GAP)
			end
			column.AnchorPoint = Vector2.new(0.5, 0)
			column.Position = UDim2.new(0.5, 0, 0, y)
			ends = y + tall
			reach = (if waiting then queued.Size.X.Offset else fit.wide) / 2
		else
			local below = if screen.X < NARROW then ABOVE_THUMBS else BOTTOM
			column.AnchorPoint = Vector2.new(0.5, 1)
			column.Position = UDim2.new(0.5, 0, 1, -below)
			room = below + tall
		end
	end

	return { update = update, ask = ask }
end

return FightButton
