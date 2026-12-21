--!strict
-- The match HUD: a steel plate at the top with the timer, what the squads are doing and how the player's mech is
-- holding up. It only shows what the server publishes.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local AlertBanner = require(script.Parent:WaitForChild("AlertBanner"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local Guide = require(script.Parent:WaitForChild("Guide"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ability = require(Shared:WaitForChild("Ability"))
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local HudText = require(Shared:WaitForChild("HudText"))
local Scoreboard = require(Shared:WaitForChild("Scoreboard"))
local UiText = require(Shared:WaitForChild("UiText"))

local Hud = {}

local REFRESH_EVERY = 0.2
-- Between the plate and an alert, in pixels. A phone on its side has none to spare above the crosshair.
local ALERT_GAP, SHORT_ALERT_GAP = 8, 4
-- The room a line can't use on a narrow screen: the plate's own padding and a gap at both sides.
local LINE_MARGIN = 44
-- How far the plate sits from the left edge of a short screen during a fight.
local SIDE = 10
-- The button that skips the first fight, in pixels.
local SKIP_WIDTH, SKIP_HEIGHT = 220, 40
-- On phones, the full text would reach the crosshair or the menu.
local SMALL = AlertLayout.SMALL
-- How long a weekly reward stays on screen, in seconds. Only time it can really be seen counts.
local NEWS_FOR = 180
-- Text sizes. The first line is the heading, and phones get a smaller one so the plate stays as short as before.
local HEAD_SIZE, SMALL_HEAD_SIZE, BODY_SIZE = 24, 19, 17
-- The plate is at least this wide, in pixels.
local WIDTH, SMALL_WIDTH = 220, 150
local BAR_HEIGHT = 6
-- The Power panel: its width, how far it sits from the screen's edges, and how tall its two bars are, in pixels.
local PANEL_WIDTH, PANEL_EDGE, POWER_HEIGHT, SHIELD_HEIGHT = 300, 18, 30, 20
-- The results table: how many fighters it lists on a big screen and on a small one, and a row's height. Its columns,
-- as shares of its width: the name, the score and the damage.
local TABLE_ROWS, SMALL_TABLE_ROWS, ROW_HEIGHT = 8, 3, 20
local COLUMNS = { { at = 0, width = 0.55 }, { at = 0.55, width = 0.2 }, { at = 0.75, width = 0.25 } }
-- The squads' scores at the top during a fight: a pill's height and the gap under the row.
local PILL_HEIGHT, PILL_GAP = 34, 6
-- The results card: its widest, the title's text size, the reward tiles and the room for "Level 12", in pixels.
local RESULTS_WIDTH, TITLE_SIZE, SMALL_TITLE_SIZE = 560, 64, 36
local TILE_WIDTH, TILE_HEIGHT, SMALL_TILE_HEIGHT, LEVEL_WIDTH = 150, 110, 76, 90
-- Scrap is gold, XP blue and anything new purple, like the shop's rarity colors.
local TILE_SCRAP, TILE_XP, TILE_NEW = Color3.fromHex("#b8860b"), Color3.fromHex("#1f8fe0"), Color3.fromHex("#8a3fd1")
local TONES: { [HudText.Tone]: Color3 } = {
	Plain = Ui.colors.bone,
	Good = Ui.colors.good,
	Warn = Ui.colors.hazard,
	Bad = Ui.colors.short,
	Scrap = Ui.colors.scrap,
	Quiet = Ui.colors.dim,
	Prize = Ui.colors.rust,
	Shield = Ui.colors.shield,
}

local function number(source: Instance, name: string): number
	local value = source:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end

local function ownMech(player: Player): Instance?
	local mechs = workspace:FindFirstChild("Mechs")
	return mechs and mechs:FindFirstChild(tostring(player.UserId))
end

-- The player's own mech, while it is in a match.
local function readFighter(player: Player): HudText.Fighter?
	local mech = ownMech(player)
	if not mech or mech:GetAttribute("InMatch") ~= true then
		return nil
	end
	return {
		score = number(mech, "SquadScore"),
		dealt = number(mech, "Dealt"),
		powerLeft = number(mech, "PowerLeft"),
		shield = number(mech, "Shield"),
		scrap = number(mech, "Scrap"),
		repairing = mech:GetAttribute("Repairing") == true,
	}
end

-- How full the boost meter of the mech the player pilots is, from 0 to 1. The pilot's own device keeps it.
local function readBoost(player: Player): number?
	local mech = ownMech(player)
	local left = mech and mech:GetAttribute("BoostLeft")
	return if typeof(left) == "number" then left else nil
end

local function isPracticing(player: Player): boolean
	local mech = ownMech(player)
	return mech ~= nil and mech:GetAttribute("Practice") ~= nil
end

local function readPracticeShield(player: Player): number
	local mech = ownMech(player)
	return if mech and isPracticing(player) then number(mech, "Shield") else 0
end

-- The ability part of the player's mech, while it may use it.
local function readAbility(player: Player): { label: string, wait: number }?
	local mech = ownMech(player)
	if not mech or mech:GetAttribute("Armed") ~= true then
		return nil
	end
	local ids = {}
	for _, block in mech:GetChildren() do
		table.insert(ids, block.Name)
	end
	local ability = Ability.of(ids)
	if not ability then
		return nil
	end
	local wait = Ability.left(number(mech, "AbilityReadyAt"), workspace:GetServerTimeNow())
	return { label = Ability.LABELS[ability.name], wait = wait }
end

-- Whether the player stands in the elevator, where the choices and the countdown need the room.
local function isInElevator(player: Player): boolean
	local yard = workspace:FindFirstChild("SoloYard")
	local elevator = yard and yard:FindFirstChild("Elevator")
	local zone = elevator and elevator:FindFirstChild("BoardingZone", true)
	local character = player.Character
	if not zone or not zone:IsA("BasePart") or not character then
		return false
	end
	local at, half = zone.CFrame:PointToObjectSpace(character:GetPivot().Position), zone.Size / 2
	return math.abs(at.X) < half.X and math.abs(at.Y) < half.Y and math.abs(at.Z) < half.Z
end

-- The plate at the top of the screen: one label for every line, and a bar under the lines that have one.
-- `measured` is the text that `width` belongs to.
type Slot = { label: TextLabel, bar: Ui.Bar, mark: Frame, measured: string, width: number }
type Plate = {
	frame: Frame,
	-- Shows these lines. With `isSmall`, for phones, everything is a little tighter. Lines wider than `most` wrap.
	show: (lines: { HudText.Line }, isSmall: boolean, most: number) -> (),
}

local function createPlate(parent: Instance): Plate
	local frame = Ui.panel(parent)
	frame.AutomaticSize = Enum.AutomaticSize.XY
	frame.BackgroundTransparency = 0.15
	Ui.list(frame, 1)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 14)
	padding.PaddingRight = UDim.new(0, 10)
	padding.Parent = frame
	-- Keeps the plate from changing width with every second of the timer.
	local least = Instance.new("Frame")
	least.BackgroundTransparency = 1
	least.Parent = frame
	-- The plate is as big as its lines, so the rust edge is sized to match from here.
	local block = Instance.new("Frame")
	block.BackgroundColor3 = Ui.colors.rust
	block.BorderSizePixel = 0
	block.ZIndex = 2
	block.Parent = parent
	local function fitBlock()
		block.Size = UDim2.fromOffset(4, frame.AbsoluteSize.Y)
		block.Visible = frame.Visible
	end
	frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitBlock)
	frame:GetPropertyChangedSignal("Visible"):Connect(fitBlock)

	local slots: { Slot } = {}
	local function slot(at: number): Slot
		local found = slots[at]
		if found then
			return found
		end
		local label = Ui.label(frame, "", BODY_SIZE, Ui.fonts.strong)
		label.AutomaticSize = Enum.AutomaticSize.XY
		label.LayoutOrder = at * 2
		label.TextWrapped = false
		local bar = Ui.bar(frame, Ui.colors.rust)
		bar.frame.LayoutOrder = at * 2 + 1
		local mark = Instance.new("Frame")
		mark.AnchorPoint = Vector2.new(0.5, 0.5)
		mark.Size = UDim2.new(0, 2, 1, 6)
		mark.BackgroundColor3 = Ui.colors.bone
		mark.BorderSizePixel = 0
		mark.ZIndex = 2
		mark.Parent = bar.frame
		local made: Slot = { label = label, bar = bar, mark = mark, measured = "", width = 0 }
		slots[at] = made
		return made
	end

	return {
		frame = frame,
		show = function(lines: { HudText.Line }, isSmall: boolean, most: number)
			padding.PaddingTop = UDim.new(0, if isSmall then 2 else 6)
			padding.PaddingBottom = UDim.new(0, if isSmall then 3 else 7)
			-- The bars are as wide as the widest line was a moment ago. They can't follow the plate itself, because
			-- they are part of what makes it wide.
			local widest = if isSmall then SMALL_WIDTH else WIDTH
			for at = 1, #lines do
				local found = slots[at]
				if found and found.label.Visible then
					widest = math.max(widest, found.label.AbsoluteSize.X)
				end
			end
			least.Size = UDim2.fromOffset(if isSmall then SMALL_WIDTH else WIDTH, 0)
			for at, line in lines do
				local made = slot(at)
				local color = TONES[line.tone]
				made.label.Text = if at == 1 then string.upper(line.text) else line.text
				made.label.TextColor3 = color
				made.label.TextSize = if at > 1 then BODY_SIZE elseif isSmall then SMALL_HEAD_SIZE else HEAD_SIZE
				-- The heading's own type is tall, and a phone on its side has no height to spare.
				made.label.FontFace = if at == 1 and not isSmall then Ui.fonts.title else Ui.fonts.strong
				made.label.Visible = true
				if most < math.huge and made.measured ~= made.label.Text then
					local text = made.label.Text
					made.width = Ui.textWidth(text, made.label.FontFace, made.label.TextSize) or 0
					made.measured = text
				end
				-- A line that is too long gets all the width there is, so it wraps between words and not inside them.
				local isLong = most < math.huge and made.width > most
				made.label.TextWrapped = isLong
				made.label.AutomaticSize = if isLong then Enum.AutomaticSize.Y else Enum.AutomaticSize.XY
				made.label.Size = UDim2.fromOffset(if isLong then most else 0, 0)
				local share = line.bar
				made.bar.frame.Visible = share ~= nil
				if share then
					made.bar.frame.Size = UDim2.fromOffset(widest, BAR_HEIGHT)
					-- A plain line's bar is rust, like everything that counts up.
					made.bar.set(share, if line.tone == "Plain" then Ui.colors.rust else color)
					made.mark.Visible = line.mark ~= nil
					made.mark.Position = UDim2.fromScale(line.mark or 0, 0.5)
				end
			end
			for at = #lines + 1, #slots do
				slots[at].label.Visible = false
				slots[at].bar.frame.Visible = false
			end
			frame.Visible = #lines > 0
		end,
	}
end

-- The Power and shield bars of the player's own mech during a fight, big and at the bottom left where the top games
-- put health, so they read at a glance (game screens canvas, 2026-12-21). On a touch screen the thumbstick has the
-- bottom left, so they sit at the bottom middle there.
type Panel = { show: (fighter: HudText.Fighter?) -> () }

local function createPanel(parent: Instance): Panel
	local frame = Instance.new("Frame")
	frame.Name = "PowerPanel"
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromOffset(PANEL_WIDTH, 0)
	frame.AutomaticSize = Enum.AutomaticSize.Y
	-- Follows the input the player uses now, so it moves when they switch, and a touch screen that also has a mouse
	-- still counts as touch.
	local function place()
		local onTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		frame.AnchorPoint = Vector2.new(if onTouch then 0.5 else 0, 1)
		frame.Position = if onTouch then UDim2.new(0.5, 0, 1, -PANEL_EDGE) else UDim2.new(0, PANEL_EDGE, 1, -PANEL_EDGE)
	end
	place()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(place)
	frame.Visible = false
	frame.Parent = parent
	Ui.list(frame, 4)
	local head = Instance.new("Frame")
	head.BackgroundTransparency = 1
	head.Size = UDim2.new(1, 0, 0, 20)
	head.LayoutOrder = 1
	head.Parent = frame
	local name = Ui.label(head, "POWER", 18, Ui.fonts.title)
	name.Size = UDim2.fromScale(0.5, 1)
	local limit = Ui.label(head, "explodes at 25%", 15, Ui.fonts.title)
	limit.AnchorPoint = Vector2.new(1, 0)
	limit.Position = UDim2.fromScale(1, 0)
	limit.Size = UDim2.fromScale(0.5, 1)
	limit.TextXAlignment = Enum.TextXAlignment.Right
	limit.TextColor3 = Ui.colors.rust
	for _, label in { name, limit } do
		label.TextStrokeColor3 = Ui.colors.ink
		label.TextStrokeTransparency = 0
	end

	local function meter(height: number, color: Color3, order: number): (Ui.Bar, TextLabel)
		local bar = Ui.bar(frame, color)
		bar.frame.Size = UDim2.new(1, 0, 0, height)
		bar.frame.LayoutOrder = order
		local text = Ui.label(bar.frame, "", height - 8, Ui.fonts.number)
		text.Size = UDim2.fromScale(1, 1)
		text.TextXAlignment = Enum.TextXAlignment.Center
		text.TextStrokeColor3 = Ui.colors.ink
		text.TextStrokeTransparency = 0
		text.ZIndex = 3
		return bar, text
	end
	local power, powerText = meter(POWER_HEIGHT, Ui.colors.good, 2)
	local mark = Instance.new("Frame")
	mark.AnchorPoint = Vector2.new(0.5, 0.5)
	mark.Position = UDim2.fromScale(0.25, 0.5)
	mark.Size = UDim2.new(0, 3, 1, 0)
	mark.BackgroundColor3 = Ui.colors.ink
	mark.BorderSizePixel = 0
	mark.ZIndex = 2
	mark.Parent = power.frame
	local shield, shieldText = meter(SHIELD_HEIGHT, Ui.colors.shield, 3)
	-- A shield starts the fight full, so the most it held this fight fills its bar.
	local fullShield = 0

	return {
		show = function(fighter: HudText.Fighter?)
			frame.Visible = fighter ~= nil
			if not fighter then
				fullShield = 0
				return
			end
			fullShield = math.max(fullShield, fighter.shield)
			local percent, tone = HudText.power(fighter.powerLeft)
			power.set(fighter.powerLeft, TONES[tone])
			powerText.Text = `{percent}%`
			shield.frame.Visible = fighter.shield > 0
			shield.set(if fullShield > 0 then fighter.shield / fullShield else 0, Ui.colors.shield)
			shieldText.Text = `Shield {fighter.shield}`
		end,
	}
end

-- The card at the end of a match, from the game screens design (2026-12-21): a big title, who won, a tile for each
-- thing the player took home and their level bar. Rewards get their own moment, like the top games' results.
type ResultsCard = {
	frame: Frame,
	show: (results: HudText.Results?, isSmall: boolean, board: { Scoreboard.Row }, own: number?) -> (),
}

local function createResults(parent: Instance): ResultsCard
	local frame = Instance.new("Frame")
	frame.Name = "Results"
	frame.AnchorPoint = Vector2.new(0.5, 0)
	frame.Position = UDim2.fromScale(0.5, 0.03)
	frame.Size = UDim2.new(1, -20, 0, 0)
	frame.AutomaticSize = Enum.AutomaticSize.Y
	frame.BackgroundTransparency = 1
	frame.Visible = false
	frame.Parent = parent
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(RESULTS_WIDTH, math.huge)
	limit.Parent = frame
	local layout = Ui.list(frame, 6)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center

	local function centered(size: number, font: Font, order: number): TextLabel
		local label = Ui.label(frame, "", size, font)
		label.Size = UDim2.new(1, 0, 0, size + 6)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.LayoutOrder = order
		Ui.outline(label)
		return label
	end
	local title = centered(TITLE_SIZE, Ui.fonts.title, 1)
	local winner = centered(18, Ui.fonts.title, 2)

	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Size = UDim2.new(1, 0, 0, TILE_HEIGHT)
	row.LayoutOrder = 3
	row.Parent = frame
	local rowLayout = Ui.list(row, 10, true)
	rowLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	type Tile = { frame: Frame, big: TextLabel, small: TextLabel }
	local function tile(color: Color3, order: number): Tile
		local box = Ui.panel(row)
		box.BackgroundColor3 = color
		box.LayoutOrder = order
		local big = Ui.label(box, "", 26, Ui.fonts.title)
		big.AnchorPoint = Vector2.new(0.5, 0.5)
		big.Position = UDim2.fromScale(0.5, 0.42)
		big.Size = UDim2.new(1, -12, 0.5, 0)
		big.TextXAlignment = Enum.TextXAlignment.Center
		big.TextScaled = true
		Ui.outline(big)
		local small = Ui.label(box, "", 14, Ui.fonts.title)
		small.AnchorPoint = Vector2.new(0.5, 1)
		small.Position = UDim2.new(0.5, 0, 1, -6)
		small.Size = UDim2.new(1, -8, 0, 18)
		small.TextXAlignment = Enum.TextXAlignment.Center
		Ui.outline(small)
		return { frame = box, big = big, small = small }
	end
	local scrap = tile(TILE_SCRAP, 1)
	scrap.small.Text = "Scrap"
	local xp = tile(TILE_XP, 2)
	xp.small.Text = "XP"
	local extras = tile(TILE_NEW, 3)
	extras.small.Text = "New!"

	local levelRow = Instance.new("Frame")
	levelRow.BackgroundTransparency = 1
	levelRow.Size = UDim2.new(1, 0, 0, 26)
	levelRow.LayoutOrder = 4
	levelRow.Parent = frame
	local level = Ui.label(levelRow, "", 18, Ui.fonts.title)
	level.Size = UDim2.new(0, LEVEL_WIDTH, 1, 0)
	Ui.outline(level)
	local bar = Ui.bar(levelRow, Ui.colors.shield)
	bar.frame.AnchorPoint = Vector2.new(1, 0.5)
	bar.frame.Position = UDim2.fromScale(1, 0.5)
	bar.frame.Size = UDim2.new(1, -LEVEL_WIDTH, 0, 22)
	local barText = Ui.label(bar.frame, "", 14, Ui.fonts.number)
	barText.Size = UDim2.fromScale(1, 1)
	barText.TextXAlignment = Enum.TextXAlignment.Center
	barText.ZIndex = 3
	Ui.outline(barText)

	-- Every fighter's score, the highest first, with the player's squad in blue and the others in red.
	local tableBox = Ui.panel(frame)
	tableBox.Size = UDim2.fromScale(1, 0)
	tableBox.AutomaticSize = Enum.AutomaticSize.Y
	tableBox.LayoutOrder = 5
	Ui.pad(tableBox, 12, 6)
	Ui.list(tableBox, 2)
	type Line = { frame: Frame, cells: { TextLabel } }
	local function line(order: number): Line
		local holder = Instance.new("Frame")
		holder.BackgroundColor3 = Ui.colors.shield
		holder.BackgroundTransparency = 1
		holder.Size = UDim2.new(1, 0, 0, ROW_HEIGHT)
		holder.LayoutOrder = order
		holder.Parent = tableBox
		Ui.corner(holder, 8)
		local cells: { TextLabel } = {}
		for at, share in COLUMNS do
			local cell = Ui.label(holder, "", 15, if at == 1 then Ui.fonts.title else Ui.fonts.number)
			cell.Position = UDim2.new(share.at, if at == 1 then 8 else 0, 0, 0)
			cell.Size = UDim2.new(share.width, if at == 1 then -8 else 0, 1, 0)
			cell.TextTruncate = Enum.TextTruncate.AtEnd
			cell.TextWrapped = false
			cells[at] = cell
		end
		return { frame = holder, cells = cells }
	end
	local header = line(0)
	for at, text in { "PLAYER", "SCORE", "DAMAGE" } do
		header.cells[at].Text = text
		header.cells[at].TextColor3 = Ui.colors.dim
		header.cells[at].FontFace = Ui.fonts.title
	end
	local lines: { Line } = {}

	return {
		frame = frame,
		show = function(results: HudText.Results?, isSmall: boolean, board: { Scoreboard.Row }, own: number?)
			frame.Visible = results ~= nil
			if not results then
				return
			end
			local rows = Scoreboard.sorted(board)
			local most = if isSmall then SMALL_TABLE_ROWS else TABLE_ROWS
			tableBox.Visible = #rows > 0
			for at = 1, math.max(#lines, math.min(#rows, most)) do
				local made = lines[at] or line(at)
				lines[at] = made
				local fighter = rows[at]
				made.frame.Visible = fighter ~= nil and at <= most
				if fighter and at <= most then
					local mine = fighter.squad == own
					made.cells[1].Text = fighter.name
					made.cells[1].TextColor3 = if mine then Ui.colors.shield else Ui.colors.short
					made.cells[2].Text = UiText.number(fighter.score)
					made.cells[3].Text = UiText.number(fighter.dealt)
					made.frame.BackgroundTransparency = if fighter.id == Players.LocalPlayer.UserId then 0.75 else 1
				end
			end
			title.Text = results.title
			title.TextColor3 = if results.won then Ui.colors.rust else Ui.colors.bone
			title.TextSize = if isSmall then SMALL_TITLE_SIZE else TITLE_SIZE
			title.Size = UDim2.new(1, 0, 0, title.TextSize + 6)
			winner.Text = results.winner
			local height = if isSmall then SMALL_TILE_HEIGHT else TILE_HEIGHT
			row.Size = UDim2.new(1, 0, 0, height)
			local hasExtras = results.extras ~= ""
			local width = if hasExtras then TILE_WIDTH else TILE_WIDTH + TILE_WIDTH // 2
			for _, each in { scrap, xp, extras } do
				each.frame.Size = UDim2.fromOffset(width, height)
			end
			scrap.big.Text = `+{UiText.number(results.scrap)}`
			xp.big.Text = `+{UiText.number(results.xp)}`
			extras.frame.Visible = hasExtras
			extras.big.Text = results.extras
			level.Text = `Level {results.level}`
			bar.frame.Visible = results.levelShare ~= nil
			bar.set(results.levelShare or 1, Ui.colors.shield)
			barText.Text = results.levelText
		end,
	}
end

-- Whether a line is one the Power panel shows instead.
local function isPanelLine(line: HudText.Line): boolean
	return line.mark ~= nil or line.tone == "Shield"
end

-- The squads' scores at the top during a fight, like the top games' team scores: the player's squad in blue and the
-- best other squad in red.
type Pills = { frame: Frame, show: (own: Scoreboard.Squad?, rival: Scoreboard.Squad?) -> () }

local function createPills(parent: Instance): Pills
	local frame = Instance.new("Frame")
	frame.Name = "SquadScores"
	frame.AnchorPoint = Vector2.new(0.5, 0)
	frame.Position = UDim2.fromScale(0.5, 0.02)
	frame.Size = UDim2.fromOffset(0, PILL_HEIGHT)
	frame.AutomaticSize = Enum.AutomaticSize.X
	frame.BackgroundTransparency = 1
	frame.Visible = false
	frame.Parent = parent
	local layout = Ui.list(frame, 8, true)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	local function pill(color: Color3, order: number): TextLabel
		local label = Ui.label(frame, "", 20, Ui.fonts.title)
		label.BackgroundColor3 = color
		label.BackgroundTransparency = 0
		label.AutomaticSize = Enum.AutomaticSize.X
		label.Size = UDim2.fromOffset(0, PILL_HEIGHT)
		label.TextWrapped = false
		label.LayoutOrder = order
		Ui.corner(label, 10)
		Ui.stroke(label)
		Ui.pad(label, 12, 0)
		Ui.outline(label)
		return label
	end
	local mine = pill(Color3.fromHex("#1f8fe0"), 1)
	local theirs = pill(Ui.colors.bad, 2)
	return {
		frame = frame,
		show = function(own: Scoreboard.Squad?, rival: Scoreboard.Squad?)
			frame.Visible = own ~= nil
			if own then
				mine.Text = `YOUR SQUAD  {UiText.number(own.score)}`
			end
			theirs.Visible = rival ~= nil
			if rival then
				theirs.Text = `{if rival.alive then "BEST RIVAL" else "OUT"}  {UiText.number(rival.score)}`
			end
		end,
	}
end

local function join(lines: { HudText.Line }): string
	local texts: { string } = {}
	for at, line in lines do
		texts[at] = line.text
	end
	return table.concat(texts, "\n")
end

function Hud.start()
	local player = Players.LocalPlayer
	-- The server only publishes this when the map can run matches.
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))

	local gui = Instance.new("ScreenGui")
	gui.Name = "MatchHud"
	gui.ResetOnSpawn = false
	local top = Instance.new("Frame")
	top.AnchorPoint = Vector2.new(0.5, 0)
	top.Position = UDim2.fromScale(0.5, 0.02)
	top.AutomaticSize = Enum.AutomaticSize.XY
	top.BackgroundTransparency = 1
	top.Parent = gui
	local plate = createPlate(top)
	-- The ADMIN button finds it by this name to keep clear of it.
	plate.frame.Name = "MatchPlate"
	local panel = createPanel(gui)
	local resultsCard = createResults(gui)
	local pills = createPills(gui)
	-- Alerts go in front of the hangar windows, right below the match text, however many lines that has.
	local alertGui = Instance.new("ScreenGui")
	alertGui.Name = "Alerts"
	alertGui.DisplayOrder = 5
	alertGui.ResetOnSpawn = false
	local alerts = Instance.new("Frame")
	alerts.AnchorPoint = Vector2.new(0.5, 0)
	alerts.AutomaticSize = Enum.AutomaticSize.XY
	alerts.BackgroundTransparency = 1
	alerts.Parent = alertGui
	local updateAlert = AlertBanner.create(alerts)
	-- During a first fight, this takes the place of the alerts.
	local skip = Ui.button(gui, "")
	skip.AnchorPoint = Vector2.new(0.5, 0)
	skip.Size = UDim2.fromOffset(SKIP_WIDTH, SKIP_HEIGHT)
	skip.Visible = false
	skip.Activated:Connect(Guide.skip)

	local function readEarned(): HudText.Earned?
		local crates = player:GetAttribute("EarnedCrates")
		if typeof(crates) ~= "string" then
			return nil
		end
		local feats = player:GetAttribute("EarnedFeats")
		local contracts = player:GetAttribute("EarnedContracts")
		local rewards = player:GetAttribute("EarnedMatchRewards")
		local matchRewards: { number } = {}
		if typeof(rewards) == "string" and rewards ~= "" then
			for _, text in string.split(rewards, " ") do
				table.insert(matchRewards, tonumber(text) or 0)
			end
		end
		return {
			scrap = number(player, "EarnedScrap"),
			xp = number(player, "EarnedXP"),
			crates = if crates == "" then {} else string.split(crates, " "),
			feats = if typeof(feats) == "string" and feats ~= "" then string.split(feats, " ") else {},
			contracts = if typeof(contracts) == "string" and contracts ~= "" then string.split(contracts, " ") else {},
			matchRewards = matchRewards,
		}
	end

	local news, newsSeen = "", 0
	local function readNews(): string
		local latest = player:GetAttribute("WeekNews")
		if typeof(latest) == "string" and latest ~= news then
			news, newsSeen = latest, 0
		end
		return if newsSeen < NEWS_FOR then news else ""
	end

	local function refresh()
		local fighter = readFighter(player)
		local screen, inElevator = alertGui.AbsoluteSize, isInElevator(player)
		local isNarrow = screen.X < SMALL
		local phase, winner = state:GetAttribute("Phase"), state:GetAttribute("Winner")
		local isShort = screen.Y < SMALL
		local isTight = (isNarrow or isShort) and isPracticing(player)
		local isOpening = CrateScene.isPlaying()
		local step, prompt = Guide.read()
		-- The match results leave no room for an alert above the crosshair.
		updateAlert(fighter ~= nil, step ~= nil or inElevator or isOpening or (isTight and phase == "End"), screen)
		local mates, shownNews = player:GetAttribute("Squadmates"), if isTight then "" else readNews()
		local winners = if typeof(winner) == "string" then winner else ""
		local shown: HudText.State = {
			phase = if typeof(phase) == "string" then phase else "",
			timeLeft = number(state, "TimeLeft"),
			ready = number(state, "Ready"),
			needed = number(state, "Needed"),
			alive = number(state, "Alive"),
			isReady = player:GetAttribute("Ready") == true,
			powerLimit = if isTight then 0 else number(player, "PowerLimit"),
			mates = if typeof(mates) == "string" then mates else "",
			winner = if isNarrow or isShort then HudText.shortWinner(winners) else winners,
			fighter = fighter,
			practiceShield = readPracticeShield(player),
			ability = readAbility(player),
			earned = readEarned(),
			bank = number(player, "Scrap"),
			xp = number(player, "XP"),
			news = shownNews,
			boost = readBoost(player),
			won = player:GetAttribute("Won") == true,
		}
		local full = HudText.format(shown)
		local hasNews = shownNews ~= "" and string.find(full, shownNews, 1, true) ~= nil
		local isCompact = isTight or ((isNarrow or isShort) and hasNews)
		local lines = if isCompact then HudText.compactLines(shown) else HudText.lines(shown)
		if step then
			lines = HudText.guideLines(shown, prompt, step == "Airlock")
		end
		-- The builder turns prompts off while it is open. The first line has the time. The rest would cover the mech.
		if (not ProximityPromptService.Enabled or inElevator) and #lines > 1 then
			lines = { lines[1] }
		end
		-- A window fills a phone. On bigger screens the first line fits above it.
		if HangarMenu.isOpen() or Tablet.isOpen() then
			lines = if isNarrow or isShort or HangarMenu.isShop() then {} else { lines[1] }
		end
		if isOpening then
			lines = {}
		end
		local hasPanel = fighter ~= nil and step == nil and not isOpening
		panel.show(if hasPanel then fighter else nil)
		if hasPanel then
			local kept: { HudText.Line } = {}
			for _, line in lines do
				if not isPanelLine(line) then
					table.insert(kept, line)
				end
			end
			lines = kept
		end
		-- The card takes the place of the results lines. Windows and crate openings cover it, like the plate.
		local results = HudText.results(shown)
		local hasCard = results ~= nil and step == nil and not isOpening and #lines > 0
		local scoreText = state:GetAttribute("Scoreboard")
		local board = Scoreboard.decode(if typeof(scoreText) == "string" then scoreText else "")
		local ownSquad = Scoreboard.squadOf(board, player.UserId)
		resultsCard.show(if hasCard then results else nil, isNarrow or isShort, board, ownSquad)
		-- The squads' scores show during the player's own fight, above the plate.
		local ownScore: Scoreboard.Squad? = nil
		if hasPanel and ownSquad then
			for _, squad in Scoreboard.squads(board) do
				if squad.squad == ownSquad then
					ownScore = squad
				end
			end
		end
		pills.show(ownScore, if ownScore and ownSquad then Scoreboard.rival(board, ownSquad) else nil)
		local pillRoom = if pills.frame.Visible then PILL_HEIGHT + PILL_GAP else 0
		if hasCard then
			lines = {}
		end
		plate.show(lines, isNarrow or isShort, if isNarrow then screen.X - LINE_MARGIN else math.huge)
		-- A whole fight's worth of lines would reach the crosshair of a phone on its side.
		local isAside = isShort and fighter ~= nil
		top.AnchorPoint = Vector2.new(if isAside then 0 else 0.5, 0)
		top.Position = if isAside then UDim2.new(0, SIDE, 0.02, 0) else UDim2.new(0.5, 0, 0.02, pillRoom)
		if shownNews ~= "" and string.find(join(lines), shownNews, 1, true) then
			newsSeen += REFRESH_EVERY
		end
		local gap = if isShort then SHORT_ALERT_GAP else ALERT_GAP
		local below = pillRoom + (if #lines > 0 then plate.frame.AbsoluteSize.Y + gap else 0)
		if hasCard then
			below = resultsCard.frame.AbsoluteSize.Y + gap
		end
		skip.Visible = step ~= nil and #lines > 0
		skip.Position = UDim2.new(0.5, 0, 0.02, below)
		skip.Text = if step == "Crate" or step == "Airlock" then "HIDE" else "SKIP (NO FREE RUSTBOX)"
		if skip.Visible then
			local at, size = plate.frame.AbsolutePosition, plate.frame.AbsoluteSize
			local button = skip.AbsolutePosition
			Guide.keepClear({
				left = math.min(at.X, button.X),
				right = math.max(at.X + size.X, button.X + SKIP_WIDTH),
				top = math.min(at.Y, button.Y),
				bottom = button.Y + SKIP_HEIGHT,
			})
		else
			Guide.keepClear(nil)
		end
		-- Next to the menu on an upright phone.
		alerts.AnchorPoint = Vector2.new(if isNarrow then 1 else 0.5, 0)
		alerts.Position = if isNarrow then UDim2.new(1, -10, 0.02, below) else UDim2.new(0.5, 0, 0.02, below)
	end
	gui.Parent = player:WaitForChild("PlayerGui")
	alertGui.Parent = gui.Parent
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return Hud
