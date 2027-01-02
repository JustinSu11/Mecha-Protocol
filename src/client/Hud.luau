--!strict
-- The match HUD: a steel plate at the top with the timer, what the squads are doing and how the player's mech is
-- holding up. It only shows what the server publishes.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local AbilityDials = require(script.Parent:WaitForChild("AbilityDials"))
local AfterDeath = require(script.Parent:WaitForChild("AfterDeath"))
local AlertBanner = require(script.Parent:WaitForChild("AlertBanner"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local FightButton = require(script.Parent:WaitForChild("FightButton"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Guide = require(script.Parent:WaitForChild("Guide"))
local HangarHead = require(script.Parent:WaitForChild("HangarHead"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local LevelCard = require(script.Parent:WaitForChild("LevelCard"))
local MatchRewardPopup = require(script.Parent:WaitForChild("MatchRewardPopup"))
local MouseLock = require(script.Parent:WaitForChild("MouseLock"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local ResultsBand = require(script.Parent:WaitForChild("ResultsBand"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local StarterOffer = require(script.Parent:WaitForChild("StarterOffer"))
local TopSlot = require(script.Parent:WaitForChild("TopSlot"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))
local WreckPlate = require(script.Parent:WaitForChild("WreckPlate"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ability = require(Shared:WaitForChild("Ability"))
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local FirstFight = require(Shared:WaitForChild("FirstFight"))
local FirstSteps = require(Shared:WaitForChild("FirstSteps"))
local HudText = require(Shared:WaitForChild("HudText"))
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local Scoreboard = require(Shared:WaitForChild("Scoreboard"))
local TouchLayout = require(Shared:WaitForChild("TouchLayout"))
local UiText = require(Shared:WaitForChild("UiText"))

local Hud = {}

local REFRESH_EVERY = 0.2
-- Between the plate and an alert, in pixels. A phone on its side has none to spare above the crosshair.
local ALERT_GAP, SHORT_ALERT_GAP = 8, 4
-- The room a line can't use on a narrow screen: the plate's own padding and a gap at both sides.
local LINE_MARGIN = 44
-- The room inside that plate, left and right of its lines.
local PLATE_LEFT, PLATE_RIGHT = 14, 10
-- From the plate in the hangar to the lines below it, in pixels.
local HEAD_GAP = 6
-- When the level, the Scrap and the part they save for show at the top right: all the time in the hangar, but not over
-- the results, which say it.
local LEVEL_PHASES = { Break = true, Launch = true, Fight = true }
-- How far the plate sits from the left edge of a short screen during a fight.
local SIDE = 10
-- The button that skips the first fight, in pixels.
local SKIP_WIDTH, SKIP_HEIGHT = 220, 44
-- On an upright phone SHOP stands beside it. On a phone held sideways it stands beside the prompt, this far from it, because
-- the mark on the red mech is right below the prompt.
local SKIP_NARROW, SKIP_BESIDE = 84, 6
-- On a controller it is a button held for this many seconds, next to the trigger that fires.
local SKIP_HOLD = 0.6
-- On phones, the full text would reach the crosshair or the menu.
local SMALL = AlertLayout.SMALL
-- How long a weekly reward stays on screen, in seconds. Only time it can really be seen counts.
local NEWS_FOR = 180
-- Text sizes. The first line is the heading, and phones get a smaller one so the plate stays as short as before.
local HEAD_SIZE, SMALL_HEAD_SIZE, BODY_SIZE = 24, 15, 14
-- The plate is at least this wide, in pixels.
local WIDTH, SMALL_WIDTH = 220, 150
local BAR_HEIGHT = 6
-- Text in the corner of a fight, on a PC and on a phone, as in the design.
local BARE_SIZE = Ui.pick(14, 11)
-- The Power panel: its width, how far it sits from the screen's edges, the rows for the percent, the Power and the
-- shield, how many cells the Power has, and its letters, in pixels as in the design.
local PANEL_WIDTH, PANEL_EDGE = Ui.pick(300, 190), Ui.pick(20, 10)
local HEAD_ROW, POWER_HEIGHT, SHIELD_HEIGHT = Ui.pick(32, 22), Ui.pick(14, 9), Ui.pick(18, 16)
local SHIELD_BAR, PANEL_GAP, CELLS = Ui.pick(5, 4), Ui.pick(4, 3), 20
local PERCENT_TEXT, POWER_TEXT, LIMIT_TEXT, SHIELD_TEXT =
	Ui.pick(30, 20), Ui.pick(14, 11), Ui.pick(13, 11), Ui.pick(13, 11)
-- From the panel to the lines above it.
local LINES_GAP = Ui.pick(6, 4)
-- The squads' scores: how far from the top of the screen, how tall, how thick the bars are, how wide a side is, the
-- room for the clock, the letters of the names, the scores and the clock, and the gap below.
local TEAMS = {
	big = { top = 10, height = 40, bar = 8, side = 190, clock = 80, name = 15, score = 20, time = 26 },
	small = { top = 5, height = 29, bar = 6, side = 116, clock = 52, name = 11, score = 14, time = 17 },
}
local TEAM_GAP, TEAM_TOP = 6, 8
-- The player's squad and the other one, and how see-through the empty part of a bar is.
local MINE, RIVAL = Color3.fromHex("#4fb3ff"), Color3.fromHex("#ff7a7d")
local EMPTY = 0.5
local TONES: { [HudText.Tone]: Color3 } = {
	Plain = Ui.colors.bone,
	Good = Ui.colors.good,
	Warn = Ui.colors.warn,
	Bad = Ui.colors.short,
	Scrap = Ui.colors.scrap,
	Quiet = Ui.colors.dim,
	Prize = Ui.colors.head,
	Shield = MINE,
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
		shieldFull = number(mech, "ShieldFull"),
	}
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
local function readAbility(player: Player): { label: string, wait: number, on: number? }?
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
	local on: number? = nil
	-- A cloak that is on. The old passive sets no `CloakSeen`, and no mech has both.
	if ability.name == "Cloak" and ability.lasts and mech:GetAttribute("CloakSeen") ~= nil then
		on = (Ability.cloakLeft(number(mech, "EnergyLeft"), ability.lasts))
	end
	return { label = Ability.LABELS[ability.name], wait = wait, on = on }
end

-- Whether the pilot is alive. After their mech is destroyed they are not, until they wake up as a new clone.
local function isAwake(player: Player): boolean
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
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
type PlateLook = "Full" | "Lines" | "Bare"
-- `width` is how wide the text `measured` is on one line, and `height` how tall it is when it wraps at `wrapped`.
type Slot = {
	label: TextLabel,
	bar: Ui.Bar,
	mark: Frame,
	measured: string,
	width: number,
	wrapped: number,
	height: number,
}
type Plate = {
	frame: Frame,
	-- Shows these lines. With `isSmall`, for phones, everything is a little tighter. Lines wider than `most` wrap.
	-- "Bare", for a fight, floats the lines over the arena without a plate. "Lines" has no heading, because the
	-- plate above it says what happens next.
	show: (lines: { HudText.Line }, isSmall: boolean, most: number, look: PlateLook) -> (),
}

local function createPlate(parent: Frame): Plate
	local frame = Ui.panel(parent)
	frame.BackgroundTransparency = 0.15
	local edge = assert(frame:FindFirstChildOfClass("UIStroke"))
	local rows = Ui.list(frame, 1)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, PLATE_LEFT)
	padding.PaddingRight = UDim.new(0, PLATE_RIGHT)
	padding.Parent = frame
	Ui.hug(frame, rows, Enum.AutomaticSize.XY)
	-- Keeps the plate from changing width with every second of the timer.
	local least = Instance.new("Frame")
	least.BackgroundTransparency = 1
	least.Parent = frame
	-- The plate is as big as its lines, so the white edge is sized to match from here.
	local block = Instance.new("Frame")
	block.BackgroundColor3 = Ui.colors.head
	block.BorderSizePixel = 0
	block.ZIndex = 2
	block.Parent = parent
	local function fitBlock()
		parent.Size = frame.Size
		block.Size = UDim2.fromOffset(4, frame.Size.Y.Offset)
		block.Visible = frame.Visible
	end
	frame:GetPropertyChangedSignal("Size"):Connect(fitBlock)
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
		Ui.outline(label)
		local bar = Ui.bar(frame, Ui.colors.meter)
		bar.frame.LayoutOrder = at * 2 + 1
		local mark = Instance.new("Frame")
		mark.AnchorPoint = Vector2.new(0.5, 0.5)
		mark.Size = UDim2.new(0, 2, 1, 6)
		mark.BackgroundColor3 = Ui.colors.bone
		mark.BorderSizePixel = 0
		mark.ZIndex = 2
		-- The bar is as white as the mark, so the mark needs an edge.
		Ui.stroke(mark, Ui.colors.ink)
		mark.Parent = bar.frame
		local made: Slot = { label = label, bar = bar, mark = mark, measured = "", width = 0, wrapped = 0, height = 0 }
		slots[at] = made
		return made
	end

	return {
		frame = frame,
		show = function(lines: { HudText.Line }, isSmall: boolean, most: number, look: PlateLook)
			local isBare, hasHeading = look == "Bare", look == "Full"
			frame.BackgroundTransparency = if isBare then 1 else 0.15
			edge.Enabled = not isBare
			block.BackgroundTransparency = if hasHeading then 0 else 1
			padding.PaddingTop = UDim.new(0, if isBare then 0 elseif isSmall or not hasHeading then 2 else 6)
			padding.PaddingBottom = UDim.new(0, if isBare then 0 elseif isSmall or not hasHeading then 3 else 7)
			-- In a fight the lines start at the same edge as the Power panel below them.
			padding.PaddingLeft = UDim.new(0, if isBare then 0 elseif hasHeading then PLATE_LEFT else 10)
			-- The bars are as wide as the widest line was a moment ago. They can't follow the plate itself, because
			-- they are part of what makes it wide.
			local widest = if isSmall then SMALL_WIDTH else WIDTH
			for at = 1, #lines do
				local found = slots[at]
				if found and found.label.Visible then
					widest = math.max(widest, TvScale.size(found.label).X)
				end
			end
			least.Size = UDim2.fromOffset(if not hasHeading then 0 elseif isSmall then SMALL_WIDTH else WIDTH, 0)
			for at, line in lines do
				local made = slot(at)
				local color = TONES[line.tone]
				-- Only letters over the arena need a shadow around them.
				for _, shadow in made.label:GetChildren() do
					if shadow:IsA("UIShadow") then
						shadow.Enabled = isBare
					end
				end
				made.label.Text = if at == 1 and hasHeading then string.upper(line.text) else line.text
				made.label.TextColor3 = color
				made.label.TextSize = Ui.text(
					if isBare
						then BARE_SIZE
						elseif at > 1 or not hasHeading then BODY_SIZE
						elseif isSmall then SMALL_HEAD_SIZE
						else HEAD_SIZE
				)
				-- The heading's own type is tall, and a phone on its side has no height to spare.
				made.label.FontFace = if at == 1 and not isSmall and hasHeading then Ui.fonts.title else Ui.fonts.strong
				made.label.Visible = true
				local text, font, size = made.label.Text, made.label.FontFace, made.label.TextSize
				if most < math.huge and made.measured ~= text then
					made.width, made.wrapped = Ui.textWidth(text, font, size) or 0, 0
					made.measured = text
				end
				-- A line that is too long gets all the width there is, so it wraps between words and not inside them. Its
				-- height is measured, because AutomaticSize left the second line out in Studio on 2026-12-25.
				local isLong = most < math.huge and made.width > most
				if isLong and made.wrapped ~= most then
					local room = Ui.textRoom(text, font, size, most)
					made.wrapped, made.height = most, if room then room.Y else 2 * size
				end
				made.label.TextWrapped = isLong
				made.label.AutomaticSize = if isLong then Enum.AutomaticSize.None else Enum.AutomaticSize.XY
				made.label.Size = if isLong then UDim2.fromOffset(most, made.height) else UDim2.new()
				local share = line.bar
				made.bar.frame.Visible = share ~= nil
				if share then
					made.bar.frame.Size = UDim2.fromOffset(widest, BAR_HEIGHT)
					made.bar.set(share, color)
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

-- The Power and shield of the player's own mech during a fight, at the bottom left as in the design: a big percent over
-- a row of white cells, with a red line where the mech explodes. No box around it, so the arena shows. On a touch
-- screen the thumbstick has the bottom left, so it sits at the bottom middle there.
type Panel = { frame: Frame, show: (fighter: HudText.Fighter?) -> () }

local function createPanel(parent: ScreenGui): Panel
	local frame = Instance.new("Frame")
	frame.Name = "PowerPanel"
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromOffset(PANEL_WIDTH, 0)
	-- Follows the input the player uses now, so it moves when they switch, and a touch screen that also has a mouse
	-- still counts as touch.
	local function place()
		local onTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		frame.AnchorPoint = Vector2.new(if onTouch then 0.5 else 0, 1)
		local screen = TvScale.size(parent)
		local up = TouchLayout.middleUp(screen.X, screen.Y, PANEL_WIDTH, PANEL_EDGE)
		frame.Position = if onTouch then UDim2.new(0.5, 0, 1, -up) else UDim2.new(0, PANEL_EDGE, 1, -PANEL_EDGE)
	end
	place()
	parent:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(place)
	frame.Visible = false
	frame.Parent = parent
	Ui.hug(frame, Ui.list(frame, PANEL_GAP), Enum.AutomaticSize.Y)
	local function row(height: number, order: number): Frame
		local made = Instance.new("Frame")
		made.BackgroundTransparency = 1
		made.Size = UDim2.new(1, 0, 0, height)
		made.LayoutOrder = order
		made.Parent = frame
		return made
	end
	local function text(holder: Instance, words: string, size: number, font: Font, color: Color3): TextLabel
		local label = Ui.label(holder, words, size, font)
		label.Size = UDim2.fromScale(1, 1)
		label.TextColor3 = color
		label.TextWrapped = false
		label.TextYAlignment = Enum.TextYAlignment.Bottom
		Ui.outline(label)
		return label
	end
	local head = row(HEAD_ROW, 1)
	local percentText = text(head, "", PERCENT_TEXT, Ui.fonts.number, Ui.colors.bone)
	local name = text(head, "POWER", POWER_TEXT, Ui.fonts.title, Ui.colors.bone)
	-- The word stands right after the percent, however wide that is.
	local function placeName()
		name.Position = UDim2.fromOffset(TvScale.at(percentText.TextBounds).X + 8, -Ui.pick(4, 2))
	end
	percentText:GetPropertyChangedSignal("TextBounds"):Connect(placeName)
	placeName()
	local limit = text(head, "explodes at 25%", LIMIT_TEXT, Ui.fonts.strong, RIVAL)
	limit.Position = UDim2.fromOffset(0, -Ui.pick(4, 2))
	limit.TextXAlignment = Enum.TextXAlignment.Right

	local power = row(POWER_HEIGHT, 2)
	local cells: { Frame } = {}
	for at = 1, CELLS do
		local cell = Instance.new("Frame")
		cell.BorderSizePixel = 0
		cell.Position = UDim2.fromScale((at - 1) / CELLS, 0)
		cell.Size = UDim2.new(1 / CELLS, -2, 1, 0)
		cell.Parent = power
		cells[at] = cell
	end
	local mark = Instance.new("Frame")
	mark.AnchorPoint = Vector2.new(0.5, 0.5)
	mark.Position = UDim2.new(0.25, -1, 0.5, 0)
	mark.Size = UDim2.new(0, 2, 1, 6)
	mark.BackgroundColor3 = RIVAL
	mark.BorderSizePixel = 0
	mark.ZIndex = 2
	mark.Parent = power

	local shieldRow = row(SHIELD_HEIGHT, 3)
	local shield = Ui.bar(shieldRow, MINE)
	shield.frame.AnchorPoint = Vector2.new(0, 0.5)
	shield.frame.Position = UDim2.fromScale(0, 0.5)
	shield.frame.BackgroundColor3 = Color3.new()
	shield.frame.BackgroundTransparency = EMPTY
	local edge = shield.frame:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Enabled = false
	end
	local shieldText = text(shieldRow, "", SHIELD_TEXT, Ui.fonts.number, MINE)
	shieldText.TextXAlignment = Enum.TextXAlignment.Right
	-- The bar ends before the number, whatever its width.
	local function fitShield()
		shield.frame.Size = UDim2.new(1, -TvScale.at(shieldText.TextBounds).X - 6, 0, SHIELD_BAR)
	end
	shieldText:GetPropertyChangedSignal("TextBounds"):Connect(fitShield)
	fitShield()

	return {
		frame = frame,
		show = function(fighter: HudText.Fighter?)
			frame.Visible = fighter ~= nil
			if not fighter then
				return
			end
			local percent, tone = HudText.power(fighter.powerLeft)
			percentText.Text = `{percent}%`
			-- White while all is well, then yellow, then red. The orange of other warnings is the color of the ground.
			local color = if tone == "Good"
				then Ui.colors.bone
				elseif tone == "Warn" then Ui.colors.scrap
				else TONES[tone]
			percentText.TextColor3 = color
			local full = math.ceil(fighter.powerLeft * CELLS - 1e-6)
			for at, cell in cells do
				cell.BackgroundColor3 = if at <= full then color else Color3.new()
				cell.BackgroundTransparency = if at <= full then 0 else 0.45
			end
			shieldRow.Visible = fighter.shield > 0
			shield.set(if fighter.shieldFull > 0 then fighter.shield / fighter.shieldFull else 0, MINE)
			shieldText.Text = `Shield {UiText.number(fighter.shield)}`
		end,
	}
end

-- Whether a line is one the Power panel shows instead.
local function isPanelLine(line: HudText.Line): boolean
	return line.mark ~= nil or line.tone == "Shield"
end

-- The squads' scores at the top during a fight, as in the design: the player's squad in blue at the left, the best
-- other squad in red at the right, and the time left between them. The bars share out the points the two have together.
-- They lie in the strip beside Roblox's own buttons, where there is room between those.
type Teams = {
	frame: Frame,
	show: (
		own: Scoreboard.Squad?,
		rival: Scoreboard.Squad?,
		time: string,
		isSmall: boolean,
		board: { Scoreboard.Row }?
	) -> (),
}
type Side = { frame: Frame, name: TextLabel, score: TextLabel, track: Frame, fill: Frame }

local function createTeams(parent: ScreenGui): Teams
	local frame = Instance.new("Frame")
	-- The ADMIN button finds it by this name to keep clear of it.
	frame.Name = "SquadScores"
	frame.AnchorPoint = Vector2.new(0.5, 0)
	frame.BackgroundTransparency = 1
	frame.Visible = false
	frame.Parent = parent
	local clock = Ui.label(frame, "", TEAMS.big.time, Ui.fonts.number)
	clock.TextXAlignment = Enum.TextXAlignment.Center
	clock.TextYAlignment = Enum.TextYAlignment.Bottom
	clock.TextWrapped = false
	Ui.outline(clock)
	-- `right` is 1 for the side right of the clock and 0 for the left one. The scores and the fills start at the clock.
	local function side(right: number, color: Color3): Side
		local holder = Instance.new("Frame")
		holder.AnchorPoint = Vector2.new(right, 0)
		holder.Position = UDim2.fromScale(right, 0)
		holder.BackgroundTransparency = 1
		holder.Parent = frame
		local function label(font: Font, atRight: boolean): TextLabel
			local made = Ui.label(holder, "", TEAMS.big.name, font)
			made.TextXAlignment = if atRight then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left
			made.TextYAlignment = Enum.TextYAlignment.Bottom
			made.TextWrapped = false
			Ui.outline(made)
			return made
		end
		local name = label(Ui.fonts.title, right == 1)
		name.TextColor3 = color
		local score = label(Ui.fonts.number, right == 0)
		local track = Instance.new("Frame")
		track.AnchorPoint = Vector2.new(0, 1)
		track.Position = UDim2.fromScale(0, 1)
		track.BackgroundColor3 = Color3.new()
		track.BackgroundTransparency = EMPTY
		track.BorderSizePixel = 0
		track.Parent = holder
		local fill = Instance.new("Frame")
		fill.AnchorPoint = Vector2.new(1 - right, 0)
		fill.Position = UDim2.fromScale(1 - right, 0)
		fill.BackgroundColor3 = color
		fill.BorderSizePixel = 0
		fill.Parent = track
		return { frame = holder, name = name, score = score, track = track, fill = fill }
	end
	local mine, theirs = side(0, MINE), side(1, RIVAL)
	return {
		frame = frame,
		show = function(
			own: Scoreboard.Squad?,
			rival: Scoreboard.Squad?,
			time: string,
			isSmall: boolean,
			board: { Scoreboard.Row }?
		)
			frame.Visible = own ~= nil
			if not own then
				return
			end
			local fit = if isSmall then TEAMS.small else TEAMS.big
			local whole = 2 * fit.side + fit.clock
			frame.Size = UDim2.fromOffset(whole, fit.height)
			local before, after = TopStrip.taken(parent)
			local hasRoom = (TvScale.size(parent).X - whole) / 2 >= math.max(before, after)
			frame.Position = UDim2.new(0.5, 0, 0, if hasRoom then fit.top - TopStrip.height() else TEAM_TOP)
			clock.Text = time
			clock.TextSize = Ui.text(fit.time, fit.time)
			-- The clock's digits stand on the line of the bars' lower edge.
			clock.Position = UDim2.fromOffset(0, math.floor(fit.time / 6))
			clock.Size = UDim2.fromScale(1, 1)
			for _, each in { mine, theirs } do
				each.frame.Size = UDim2.new(0, fit.side, 1, 0)
				for _, label in { each.name, each.score } do
					label.Size = UDim2.new(1, 0, 1, -fit.bar - 1)
				end
				each.name.TextSize = Ui.text(fit.name, fit.name)
				each.score.TextSize = Ui.text(fit.score, fit.score)
				each.track.Size = UDim2.new(1, 0, 0, fit.bar)
			end
			local all = own.score + (if rival then rival.score else 0)
			mine.name.Text = if board then "YOUR TEAM" else "YOUR SQUAD"
			mine.score.Text = HudText.score(own.score)
			mine.fill.Size = UDim2.fromScale(if all > 0 then own.score / all else 0, 1)
			theirs.frame.Visible = rival ~= nil
			if rival then
				theirs.name.Text = if not rival.alive then "OUT" elseif board then "ENEMY TEAM" else "BEST RIVAL"
				theirs.score.Text = HudText.score(rival.score)
				theirs.fill.Size = UDim2.fromScale(if all > 0 then rival.score / all else 0, 1)
			end
			-- The last team with a working mech wins, so of two teams the mechs count, not the score.
			if board and rival then
				for _, each in { { side = mine, team = own.squad }, { side = theirs, team = rival.squad } } do
					local left, of = Scoreboard.left(board, each.team)
					each.side.score.Text = `{left} LEFT`
					each.side.fill.Size = UDim2.fromScale(if of > 0 then left / of else 0, 1)
				end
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

-- The next of the first steps, for the line in the hangar. Nothing before the save has loaded or once all are done.
local function readNextStep(
	player: Player
): { done: number, name: string, how: string, yardHow: string?, reward: string }?
	if player:GetAttribute("XP") == nil then
		return nil
	end
	local done, step = FirstSteps.progress(function(id)
		return player:GetAttribute(FirstSteps.key(id)) ~= nil
	end)
	return if step
		then {
			done = done,
			name = step.name,
			how = step.how,
			yardHow = step.yardHow,
			reward = MatchRewards.describe(step),
		}
		else nil
end

function Hud.start()
	local player = Players.LocalPlayer
	-- Roblox blurs the whole screen and puts a box on it while the world around the player loads, also over a wreck, the
	-- results and a fight they only watch. Here a line says it, and only to someone who can't move because of it.
	GuiService:SetGameplayPausedNotificationEnabled(false)
	local pausedAt: number? = nil
	local started = os.clock()
	-- The server only publishes this when the map can run matches.
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))

	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "MatchHud"
	gui.ResetOnSpawn = false
	local top = Instance.new("Frame")
	top.AnchorPoint = Vector2.new(0.5, 0)
	top.Position = UDim2.fromScale(0.5, 0.02)
	top.BackgroundTransparency = 1
	top.Parent = gui
	local plate = createPlate(top)
	-- The ADMIN button finds it by this name to keep clear of it.
	plate.frame.Name = "MatchPlate"
	local panel = createPanel(gui)
	local nextMatch = HangarHead.tag(gui)
	local levelRow = HangarHead.level(gui)
	local goalCard = HangarHead.goal(gui)
	local tip = HangarHead.tip(gui)
	local starterOffer = StarterOffer.create(gui, function()
		return number(player, "FeatFights")
	end, function()
		return player:GetAttribute("StarterPack") ~= nil
	end)
	local resultsBand = ResultsBand.create(gui)
	local teams = createTeams(gui)
	local fightButton = FightButton.create(gui)
	local updateAfterDeath = AfterDeath.create(gui, fightButton.ask)
	-- Alerts stand in the top right corner, clear of the middle of the screen.
	local playerGui = player:WaitForChild("PlayerGui")
	local alertGui = Instance.new("ScreenGui")
	TvScale.fit(alertGui)
	alertGui.Name = "Alerts"
	alertGui.DisplayOrder = 5
	alertGui.ResetOnSpawn = false
	local updateAlert = AlertBanner.create(alertGui)
	-- Shows during a first fight. Alerts wait until it is over.
	local skip = Ui.button(gui, "")
	skip.Name = "Skip"
	skip.AnchorPoint = Vector2.new(0.5, 0)
	skip.Size = UDim2.fromOffset(SKIP_WIDTH, SKIP_HEIGHT)
	skip.Visible = false
	skip.Activated:Connect(Guide.skip)
	local listenForSkip = PadKeys.create("SkipGuide", { [Enum.KeyCode.ButtonR1] = Guide.skip }, SKIP_HOLD)
	-- It stands below the lines, or where they start if they are somewhere else. New lines only know how tall they are
	-- after they were drawn, so it moves with them, or it covers a step's hint until the next refresh.
	local skipFrom, skipGap: number? = 0, nil
	local isSkipBeside = false
	local function placeSkip()
		if isSkipBeside then
			local aside = (plate.frame.Size.X.Offset + SKIP_NARROW) / 2 + SKIP_BESIDE
			skip.Position = UDim2.new(0.5, aside, 0.02, skipFrom)
			return
		end
		local room = if skipGap then plate.frame.Size.Y.Offset + skipGap else 0
		skip.Position = UDim2.new(0.5, 0, 0.02, skipFrom + room)
	end
	plate.frame:GetPropertyChangedSignal("Size"):Connect(placeSkip)

	local function readEarned(): HudText.Earned?
		local crates = player:GetAttribute("EarnedCrates")
		if typeof(crates) ~= "string" then
			return nil
		end
		local feats = player:GetAttribute("EarnedFeats")
		local contracts = player:GetAttribute("EarnedContracts")
		local rewards = player:GetAttribute("EarnedMatchRewards")
		local rank = player:GetAttribute("EarnedRank")
		local best: { id: string, value: number, note: string }? = nil
		local id, value, note =
			player:GetAttribute("EarnedBest"),
			player:GetAttribute("EarnedBestValue"),
			player:GetAttribute("EarnedBestNote")
		if typeof(id) == "string" and typeof(value) == "number" and typeof(note) == "string" then
			best = { id = id, value = value, note = note }
		end
		local stats: { [string]: number }? = nil
		local numbers = player:GetAttribute("EarnedStats")
		if typeof(numbers) == "string" then
			local each = string.split(numbers, " ")
			stats = {
				kills = tonumber(each[1]) or 0,
				parts = tonumber(each[2]) or 0,
				damage = tonumber(each[3]) or 0,
				survived = tonumber(each[4]) or 0,
			}
		end
		local matchRewards: { number } = {}
		if typeof(rewards) == "string" and rewards ~= "" then
			for _, text in string.split(rewards, " ") do
				table.insert(matchRewards, tonumber(text) or 0)
			end
		end
		return {
			scrap = number(player, "EarnedScrap"),
			overtime = number(player, "EarnedOvertime"),
			friends = number(player, "EarnedFriends"),
			xp = number(player, "EarnedXP"),
			crates = if crates == "" then {} else string.split(crates, " "),
			feats = if typeof(feats) == "string" and feats ~= "" then string.split(feats, " ") else {},
			contracts = if typeof(contracts) == "string" and contracts ~= "" then string.split(contracts, " ") else {},
			matchRewards = matchRewards,
			rank = if typeof(rank) == "string" then rank else nil,
			best = best,
			stats = stats,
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

	-- How many contracts and achievements the reward sound has rung for.
	local heard = 0
	-- Whether they watched the fight from a seat, for the results.
	local watched = false

	local function refresh()
		local fighter = readFighter(player)
		local screen, inElevator = TvScale.size(alertGui), isInElevator(player)
		local isNarrow = screen.X < SMALL
		local phase, winner = state:GetAttribute("Phase"), state:GetAttribute("Winner")
		local isShort = screen.Y < SMALL
		local isTight = (isNarrow or isShort) and isPracticing(player)
		local isOpening = CrateScene.isPlaying() or RevealScreen.isOpen()
		local step, prompt = Guide.read()
		local mates, shownNews = player:GetAttribute("Squadmates"), if isTight then "" else readNews()
		local queueProblem = player:GetAttribute("QueueProblem")
		local searchEnds = player:GetAttribute("SearchEnds")
		local winners = if typeof(winner) == "string" then winner else ""
		local scoreText = state:GetAttribute("Scoreboard")
		local board = Scoreboard.decode(if typeof(scoreText) == "string" then scoreText else "")
		local ownSquad = Scoreboard.squadOf(board, player.UserId)
		local isTeams = state:GetAttribute("Mode") == "Teams"
		local goal = player:GetAttribute("PartGoal")
		-- With keys, the dials show the ability.
		local hasDials = AbilityDials.isUsed()
		-- The level and the Scrap have a place of their own in the hangar.
		local isWatching = player:GetAttribute("Watching") ~= nil
		local showsLevel = fighter == nil
			and step == nil
			and not isWatching
			and typeof(phase) == "string"
			and LEVEL_PHASES[phase] == true
		watched = HudText.watched(watched, if typeof(phase) == "string" then phase else "", isWatching)
		local shown: HudText.State = {
			phase = if typeof(phase) == "string" then phase else "",
			timeLeft = number(state, "TimeLeft"),
			players = number(state, "Players"),
			bots = number(state, "Bots"),
			alive = number(state, "Alive"),
			isReady = player:GetAttribute("Ready") == true,
			airlockTaken = player:GetAttribute("AirlockTaken") == true,
			problem = if typeof(queueProblem) == "string" then queueProblem else nil,
			searchLeft = if typeof(searchEnds) == "number" then searchEnds - workspace:GetServerTimeNow() else nil,
			hasYard = state:GetAttribute("HasYard") == true,
			testing = player:GetAttribute("Testing") == true or player:GetAttribute("Trying") ~= nil,
			powerLimit = if isTight then 0 else number(player, "PowerLimit"),
			mates = if typeof(mates) == "string" then mates else "",
			winner = if isNarrow or isShort then HudText.shortWinner(winners) else winners,
			fighter = fighter,
			practiceShield = readPracticeShield(player),
			ability = if hasDials then nil else readAbility(player),
			earned = readEarned(),
			bank = number(player, "Scrap"),
			-- Also while the player holds the key it names: SKIP stands below that line, and moved away from the cursor.
			holdsMouse = MouseLock.steers(),
			xp = number(player, "XP"),
			news = shownNews,
			won = player:GetAttribute("Won") == true,
			showsLevel = showsLevel,
			showsTip = showsLevel,
			nextStep = if isTight then nil else readNextStep(player),
			board = board,
			squad = ownSquad,
			teams = isTeams,
			watching = watched,
			goal = if typeof(goal) == "string" then goal else nil,
		}
		local rings
		rings, heard = HudText.chime(shown.earned, heard, isOpening or WreckPlate.isUp())
		if rings then
			GameSounds.play("Reward")
		end
		local full = HudText.format(shown)
		local hasNews = shownNews ~= "" and string.find(full, shownNews, 1, true) ~= nil
		local isCompact = isTight or ((isNarrow or isShort) and hasNews)
		local lines, hasTime = if isCompact then HudText.compactLines(shown) else HudText.lines(shown), true
		local hasWindow = HangarMenu.isOpen() or Tablet.isOpen() or Wheel.isOpen()
		-- Prompts are off in scenes and the builder. The first line has the time. The rest would be in the way, and also
		-- behind the card for a match reward.
		local hasReward = MatchRewardPopup.isOpen()
		if not ProximityPromptService.Enabled or inElevator or hasReward then
			lines = { lines[1] }
		elseif step and not hasWindow then
			lines, hasTime = HudText.guideLines(shown, prompt)
		end
		-- The builder has a place for that line, or for FIGHT, on its own bar.
		local forBar = table.clone(shown)
		forBar.isReady = player:GetAttribute("Queued") == true
		local lesson = player:GetAttribute("Guide")
		local barFight = HudText.barFight(
			forBar,
			player:GetAttribute("XP") ~= nil,
			if typeof(lesson) == "string" then lesson else nil
		)
		local isInBuilder = Builder.showClock(if lines[1] then lines[1].text else "", barFight)
		if isInBuilder then
			lines = {}
		end
		-- A window fills a phone. On bigger screens the first line fits above it.
		if hasWindow then
			lines = if isNarrow or isShort or HangarMenu.isShop() then {} else { lines[1] }
		end
		if isOpening then
			lines = {}
		end
		-- On a test drive the bar at the top says what is going on. See TestBar.
		if shown.testing then
			lines = {}
		end
		-- Windows and crate openings cover the match results, like these lines.
		local coversResults = isOpening or #lines == 0
		-- The FIGHT plate says when the next match starts, so the top of the screen doesn't say it too.
		local isSaid = FightButton.isShown() and shown.phase == "Break" and not isInBuilder
		if isSaid and hasTime and #lines > 0 then
			table.remove(lines, 1)
		end
		-- The open menu lies over these lines on a phone.
		if HangarMenu.coversTop() then
			lines = {}
		end
		-- The band takes the place of the results lines, and of the plates below.
		local results = HudText.results(shown)
		resultsBand.show(results, shown, screen, coversResults, WreckPlate.isUp())
		-- Also while they wait for that plate.
		local hasCard = HangarMenu.showsResults()
		local isFree = not hasCard
			and ProximityPromptService.Enabled
			and not HangarMenu.isOpen()
			and not Tablet.isOpen()
		-- From the wreck until the pilot is awake again, the plate that says who destroyed the mech has the screen to itself.
		-- It comes first, because the death can arrive after the mech is gone.
		local isDown = WreckPlate.isUp() or not isAwake(player)
		local isThere = showsLevel and isFree and not inElevator and not isOpening and not shown.testing and not isDown
		local own = ownMech(player)
		HangarHead.onFoot(gui, own == nil or own:GetAttribute("Piloted") ~= true)
		if HudText.showsProgress(player:GetAttribute("XP") ~= nil, isThere) then
			local level, share, words = HudText.level(shown.xp)
			levelRow.show(level, share, words, shown.bank)
			-- With weapons out in the yard, a phone has them there.
			local isArmed = own ~= nil and own:GetAttribute("Armed") == true
			local onTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			-- The FIGHT plate over a mech is beside them, or below them without the level. A small phone has no room for both.
			local isBeside = EdgeColumn.hasLevel(screen.X, screen.Y)
				and FightButton.ends() > 0
				and screen.X / 2 + FightButton.reach() > screen.X - HangarHead.CARDS
			local isCovered = isBeside
				or HangarMenu.coversTop()
				or TopSlot.takesRoom(screen)
				or (isShort and LevelCard.isShown())
			goalCard.show(if (isArmed and onTouch) or isCovered then nil else shown.goal, shown.bank)
			if isArmed or isCovered then
				tip.show(nil, "")
			else
				tip.show(HudText.tip(shown))
			end
			-- One offer at a time: the part they save for comes first. On foot only, and never over an invite or a card.
			starterOffer.show(
				HangarMenu.isOnFoot()
					and not HangarMenu.isUnfolded()
					and not isArmed
					and not isCovered
					and not shown.goal
					and not LevelCard.isShown()
					and not TopSlot.hasInvite(),
				HangarHead.below(gui)
			)
		else
			levelRow.hide()
			starterOffer.show(false, 0)
			goalCard.show(nil, 0)
			tip.show(nil, "")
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
		-- The squads' scores show during the player's own fight, above the plate.
		local ownScore: Scoreboard.Squad? = nil
		if hasPanel and ownSquad then
			for _, squad in Scoreboard.squads(board) do
				if squad.squad == ownSquad then
					ownScore = squad
				end
			end
		end
		local rival = if ownScore and ownSquad then Scoreboard.rival(board, ownSquad) else nil
		teams.show(ownScore, rival, HudText.clock(shown.timeLeft), isNarrow or isShort, if isTeams then board else nil)
		-- How far below the usual place of the plate it has to start, to stay clear of the scores.
		local teamRoom = 0
		if ownScore then
			local scores = teams.frame
			local ends = scores.Position.Y.Offset + scores.Size.Y.Offset
			teamRoom = math.max(0, ends + TEAM_GAP - 0.02 * screen.Y)
		end
		-- The clock between the squads says the time, so the plate's first line would say it twice.
		if ownScore and #lines > 0 then
			table.remove(lines, 1)
		end
		-- Also once the player closed the results, which the lines would only say again.
		if results or hasCard then
			lines = {}
		end
		-- Outside of a fight, the first line is the plate at the top.
		local head = if fighter == nil and step == nil and not isSaid then lines[1] else nil
		nextMatch.show(if head then head.text else nil, isNarrow or isShort, levelRow.reach())
		if head then
			table.remove(lines, 1)
			-- The lines start 2% down the screen, and the plate at its very top, in the strip with Roblox's buttons.
			local under = nextMatch.frame.Size.Y.Offset + HEAD_GAP - TopStrip.height()
			-- On an upright phone the lines are as wide as the screen, so they start below Roblox's buttons.
			teamRoom = (if isNarrow then math.max(under, 0) else under) - 0.02 * screen.Y
		end
		if fighter == nil and step == nil and TopSlot.takesRoom(screen) then
			lines = {}
		end
		-- Below the FIGHT button over a mech, and on an upright screen below the cards at the right.
		local clear = FightButton.ends()
		if showsLevel and not EdgeColumn.hasLevel(screen.X, screen.Y) then
			clear = math.max(clear, HangarHead.below(gui), HangarMenu.columnEnds())
		end
		if clear > 0 then
			teamRoom = math.max(teamRoom, clear + HEAD_GAP - 0.02 * screen.Y)
		end
		-- The save's trouble goes under everything else, also where the other lines made room. The XP comes with the save.
		local loadingFor = if player:GetAttribute("XP") == nil then os.clock() - started else nil
		local notice = HudText.saveNotice(loadingFor, number(player, "SaveFails"))
		pausedAt = if player.GameplayPaused then pausedAt or os.clock() else nil
		if not notice and pausedAt and not isDown and not isWatching and not hasCard then
			notice = HudText.loadNotice(os.clock() - pausedAt)
		end
		if notice and not isOpening and not isInBuilder then
			table.insert(lines, notice)
		end
		-- On its own it isn't the heading of the plate.
		local isAlone = notice ~= nil and lines[1] == notice
		local look: PlateLook = if ownScore then "Bare" elseif head or isAlone then "Lines" else "Full"
		-- Beside the level or the cards below it, the lines keep as much room on the other side, to stay centered. A plate
		-- with a heading always takes some room, so its lines get at least that.
		local reach = if showsLevel then levelRow.reach() else 0
		local beside = if reach > 0
			then HangarHead.middle(gui, 0.02 * screen.Y + teamRoom, reach) - PLATE_LEFT - PLATE_RIGHT
			else math.huge
		if look == "Full" then
			beside = math.max(beside, if isShort then SMALL_WIDTH else WIDTH)
		end
		plate.show(lines, isNarrow or isShort, if isNarrow then screen.X - LINE_MARGIN else beside, look)
		-- In a fight the lines go to the corner, out of the way of the arena.
		local isAside = fighter ~= nil and (isShort or (ownScore ~= nil and not isNarrow))
		-- With a mouse or a controller the Power is in the corner, and the lines stand right above it.
		local isAbove = hasPanel and ownScore ~= nil and UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
		top.AnchorPoint = Vector2.new(if isAside or isAbove then 0 else 0.5, if isAbove then 1 else 0)
		top.Position = if isAbove
			then UDim2.new(0, PANEL_EDGE, 1, -(PANEL_EDGE + TvScale.size(panel.frame).Y + LINES_GAP))
			elseif isAside then UDim2.new(0, SIDE, 0.02, 0)
			else UDim2.new(0.5, 0, 0.02, teamRoom)
		if shownNews ~= "" and string.find(join(lines), shownNews, 1, true) then
			newsSeen += REFRESH_EVERY
		end
		local gap = if isShort then SHORT_ALERT_GAP else ALERT_GAP
		local isOver = #lines > 0 and not (isAbove or (isAside and ownScore ~= nil))
		local below = teamRoom + (if isOver then TvScale.size(plate.frame).Y + gap else 0)
		if hasCard then
			local band = resultsBand.frame
			below = TvScale.at(band.AbsolutePosition - alertGui.AbsolutePosition).Y + TvScale.size(band).Y + gap
		end
		skip.Visible = step ~= nil and #lines > 0
		skipFrom, skipGap = teamRoom, if isOver then gap else nil
		isSkipBeside = isShort and not isNarrow and not PadKeys.isUsed() and step ~= nil and FirstFight.isFight(step)
		placeSkip()
		local isSkipSmall = isSkipBeside or (isNarrow and not PadKeys.isUsed())
		local skipWidth = if isSkipSmall then SKIP_NARROW else SKIP_WIDTH
		skip.Size = UDim2.fromOffset(skipWidth, SKIP_HEIGHT)
		listenForSkip(skip.Visible)
		local skipName = if step == "Crate" or step == "Airlock" then "HIDE" else "SKIP"
		skip.Text = if PadKeys.isUsed() then `HOLD {KeyNames.pad(Enum.KeyCode.ButtonR1)} TO {skipName}` else skipName
		if skip.Visible then
			local at, size = plate.frame.AbsolutePosition, plate.frame.AbsoluteSize
			local button = skip.AbsolutePosition
			-- In screen pixels, like everything the guide keeps clear of.
			local scale = TvScale.now()
			Guide.keepClear({
				left = math.min(at.X, button.X),
				right = math.max(at.X + size.X, button.X + skipWidth * scale),
				top = math.min(at.Y, button.Y),
				bottom = math.max(at.Y + size.Y, button.Y + SKIP_HEIGHT * scale),
			})
		else
			Guide.keepClear(nil)
		end
		-- Windows, the builder, the match results and the day's match reward need the room, so alerts wait for them. They
		-- also wait until a destroyed pilot is awake again, because the results come a moment after the death.
		local isInFront = inElevator or isOpening or hasCard or HangarMenu.isOpen() or Tablet.isOpen()
		local isBusy = step ~= nil or isInFront
		local mustWait = isBusy
			or hasReward
			or isDown
			or not ProximityPromptService.Enabled
			or (isTight and phase == "End")
		local invite = 0
		for _, name in { "ClanAlert", "SquadAlert" } do
			local inviteGui = playerGui:FindFirstChild(name)
			invite = math.max(invite, if inviteGui then number(inviteGui, "Bottom") else 0)
		end
		local isCovered = isBusy or Wheel.isOpen() or not ProximityPromptService.Enabled
		updateAfterDeath(shown.phase, shown.earned, isCovered or WreckPlate.isUp(), screen)
		updateAlert(fighter ~= nil, mustWait, screen, screen.Y * 0.02 + below, invite)
		-- Last, when the results and the card of a destroyed mech have decided whether they are up.
		-- A first fight's step doesn't count here: its last one is to press FIGHT, and the button knows which.
		local isHidden = isInFront
			or Wheel.isOpen()
			or not ProximityPromptService.Enabled
			or hasReward == true
			or isWatching
			or isDown
			or AfterDeath.room() > 0
		local isUnderStrip = showsLevel and not EdgeColumn.hasLevel(screen.X, screen.Y)
		local cards = if isUnderStrip then HangarHead.below(gui) else 0
		-- On a TV the row of a high level reaches the plate that says they wait for a match, and covered its CANCEL.
		if not isUnderStrip and FightButton.reach() + levelRow.reach() > screen.X / 2 then
			cards = HangarHead.belowLevel(gui)
		end
		fightButton.update(shown.hasYard == true, isHidden, table.clone(shown), nextMatch.frame, cards)
	end
	gui.Parent = playerGui
	alertGui.Parent = gui.Parent
	-- A scene such as a crate that opens cuts the view at once, so the buttons can't wait for their turn.
	ProximityPromptService:GetPropertyChangedSignal("Enabled"):Connect(refresh)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return Hud
