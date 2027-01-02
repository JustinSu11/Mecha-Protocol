--!strict
-- The small card at the right of the hangar after a level up, with what the levels gave. It waits for the hangar, goes
-- by itself, and never opens a crate. Built to the frames 15 and 16. What it says and when is in LevelShow.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local LevelShow = require(Shared:WaitForChild("LevelShow"))
local Levels = require(Shared:WaitForChild("Levels"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Guide = require(script.Parent:WaitForChild("Guide"))
local HangarHead = require(script.Parent:WaitForChild("HangarHead"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LevelBadge = require(script.Parent:WaitForChild("LevelBadge"))
local MatchRewardPopup = require(script.Parent:WaitForChild("MatchRewardPopup"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Track = require(script.Parent:WaitForChild("Track"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSparks = require(script.Parent:WaitForChild("UiSparks"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))

local LevelCard = {}

local pick = Ui.pick
local REFRESH_EVERY = 0.2
-- The card, the room inside it and between its lines, and how far it stays from the edge of the screen.
local WIDTH, ROOM, GAP, SIDE = pick(326, 258), pick(14, 7), pick(12, 5), pick(16, 8)
-- How narrow a phone makes it beside the match texts. With less room than that it goes below them.
local LEAST = pick(326, 220)
local HEADING, CLOSE = pick(32, 20), pick(36, 30)
-- A line's picture and its letters.
local ART_WIDE, ART_TALL, NAME, DETAIL = pick(84, 50), pick(60, 40), pick(20, 14), pick(14, 11)
local BUTTON = pick(44, 34)

local isUp = false

-- Whether the card is on the screen. Alerts wait meanwhile, because they stand in the same corner.
function LevelCard.isShown(): boolean
	return isUp
end

-- Returns what the sparks behind the picture come from.
local function line(parent: Instance, row: LevelShow.Row, order: number): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.new(1, 0, 0, ART_TALL)
	frame.LayoutOrder = order
	frame.Parent = parent
	local art = Instance.new("Frame")
	art.BackgroundTransparency = 1
	art.Size = UDim2.fromOffset(ART_WIDE, ART_TALL)
	art.Parent = frame
	local bed = UiSparks.bed(art)
	if row.kind == "border" then
		local badge = LevelBadge.create(art, ART_TALL)
		badge.frame.AnchorPoint = Vector2.new(0.5, 0.5)
		badge.frame.Position = UDim2.fromScale(0.5, 0.5)
		badge.show(tonumber(row.picture) or 0)
	else
		local view = Ui.view(art)
		view.Size = UDim2.fromScale(1, 1)
		if row.kind == "crate" then
			PartPreview.crates(view, row.picture, 1)
		else
			PartPreview.part(view, row.picture)
		end
	end
	local words = Instance.new("Frame")
	words.BackgroundTransparency = 1
	words.AnchorPoint = Vector2.new(0, 0.5)
	words.Position = UDim2.new(0, ART_WIDE + GAP, 0.5, 0)
	words.Size = UDim2.new(1, -ART_WIDE - GAP, 0, 0)
	words.Parent = frame
	-- `fitText` makes each label 4 pixels taller than its words, which would push the two apart.
	Ui.hug(words, Ui.list(words, -4), Enum.AutomaticSize.Y)
	-- Long words make the line taller than its picture.
	words:GetPropertyChangedSignal("Size"):Connect(function()
		frame.Size = UDim2.new(1, 0, 0, math.max(ART_TALL, words.Size.Y.Offset))
	end)
	for at, text in { string.upper(row.name), row.detail } do
		local size = if at == 1 then NAME else DETAIL
		local label = Ui.label(words, text, size, if at == 1 then Ui.fonts.title else Ui.fonts.body)
		label.TextSize = Ui.text(size, size)
		label.TextColor3 = if at == 1 then Ui.colors.bone else Ui.colors.dim
		label.Size = UDim2.fromScale(1, 0)
		label.LayoutOrder = at
		Ui.fitText(label)
	end
	return bed
end

function LevelCard.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "LevelCard"
	-- Above the match texts and behind the windows of the hangar.
	gui.DisplayOrder = 1
	gui.ResetOnSpawn = false
	local panel = Ui.panel(gui)
	panel.Name = "Card"
	panel.Active = true
	panel.AnchorPoint = Vector2.new(1, 0)
	panel.Size = UDim2.fromOffset(WIDTH, 0)
	panel.Visible = false
	Ui.pad(panel, ROOM, ROOM)
	Ui.hug(panel, Ui.list(panel, GAP), Enum.AutomaticSize.Y)
	local playerGui = player:WaitForChild("PlayerGui")
	gui.Parent = playerGui

	local head = Instance.new("Frame")
	head.BackgroundTransparency = 1
	head.Size = UDim2.new(1, 0, 0, CLOSE)
	head.LayoutOrder = 1
	head.Parent = panel
	local heading = Ui.label(head, "", HEADING, Ui.fonts.title)
	heading.TextSize = Ui.text(HEADING, HEADING)
	heading.TextColor3 = Ui.colors.head
	heading.Size = UDim2.new(1, -CLOSE - GAP, 1, 0)
	heading.TextWrapped = false
	local close = Ui.button(head, "X")
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.fromScale(1, 0)
	close.Size = UDim2.fromOffset(CLOSE, CLOSE)
	close.TextSize = Ui.text(pick(15, 12), pick(15, 12))
	local rows = Instance.new("Frame")
	rows.BackgroundTransparency = 1
	rows.Size = UDim2.fromScale(1, 0)
	rows.LayoutOrder = 2
	rows.Parent = panel
	Ui.hug(rows, Ui.list(rows, GAP), Enum.AutomaticSize.Y)
	local open = Ui.button(panel, "", 3)
	open.Size = UDim2.new(1, 0, 0, Ui.tall(BUTTON))
	open.TextSize = Ui.text(pick(17, 13), pick(17, 13))

	-- The levels the card is about, from `from` up to `to`, and how long it has been on the screen.
	local from: number?, to = nil, 0
	local up: number? = nil
	local crate = ""
	-- What the sparks fly from: a new border if there is one, or the first crate.
	local star: { bed: Frame, isBorder: boolean }? = nil
	local function drop()
		from, up, isUp = nil, nil, false
		panel.Visible = false
	end
	Pad.onBack(close, drop)
	open.Activated:Connect(function()
		local id = crate
		drop()
		Track.from("Level card")
		HangarMenu.open("Crates", id)
	end)
	-- A controller reaches both with left on the D-pad, as it reaches the buttons at the edges.
	Pad.addMenu(open)
	Pad.addMenu(close)

	local function write()
		local card = from and LevelShow.card(from, to)
		if not card then
			return
		end
		crate = card.crate
		heading.Text = string.upper(card.heading)
		open.Text = card.button
		for _, child in rows:GetChildren() do
			if child:IsA("GuiObject") then
				child:Destroy()
			end
		end
		star = nil
		for order, row in card.rows do
			local bed = line(rows, row, order)
			local isBorder = row.kind == "border"
			if isBorder or (row.kind == "crate" and not star) then
				star = { bed = bed, isBorder = isBorder }
			end
		end
	end

	-- The level the player already knows about. The one they join with isn't new.
	local seen: number? = nil
	local function readLevel()
		local xp = player:GetAttribute("XP")
		if type(xp) ~= "number" then
			return
		end
		local level = Levels.at(xp)
		if seen and level > seen then
			-- Levels that come before the card is gone go on the same one, which then starts over.
			from, to, up = from or seen, level, nil
			isUp = false
			panel.Visible = false
			write()
		end
		seen = level
	end
	player:GetAttributeChangedSignal("XP"):Connect(readLevel)
	readLevel()

	local function around(): LevelShow.Around
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		return {
			inMatch = mech ~= nil and mech:GetAttribute("InMatch") == true,
			isQueued = player:GetAttribute("Queued") == true or player:GetAttribute("Mustering") == true,
			isWindowOpen = HangarMenu.isOpen() or Tablet.isOpen(),
			isResults = HangarMenu.showsResults(),
			isBusy = not ProximityPromptService.Enabled
				or (mech ~= nil and mech:GetAttribute("Armed") == true)
				or player:GetAttribute("Watching") ~= nil
				or Guide.read() ~= nil
				or CrateScene.isPlaying()
				or RevealScreen.isOpen()
				or MatchRewardPopup.isOpen()
				or Wheel.isOpen(),
		}
	end

	-- Below what HangarHead shows at the right, beside the match texts, or below those where they leave too little room,
	-- as on an upright phone. A phone on its side has no height for the goal and the tip too, so Hud hides them, or the
	-- card would reach down to FIGHT and Jump.
	local function place()
		local screen, wide = TvScale.size(gui), WIDTH
		local at = if screen.Y < AlertLayout.SMALL then HangarHead.belowLevel(gui) else HangarHead.below(gui)
		local hud = playerGui:FindFirstChild("MatchHud")
		local plate = hud and hud:FindFirstChild("MatchPlate", true)
		if plate and plate:IsA("GuiObject") and plate.Visible then
			local corner = TvScale.at(plate.AbsolutePosition - gui.AbsolutePosition)
			local size = TvScale.size(plate)
			local room = screen.X - SIDE - GAP - corner.X - size.X
			if size.Y > 0 and room >= LEAST then
				wide = math.min(WIDTH, room)
			elseif size.Y > 0 then
				at = math.max(at, corner.Y + size.Y + GAP)
			end
		end
		panel.Position = UDim2.new(1, -SIDE, 0, at)
		panel.Size = UDim2.fromOffset(wide, panel.Size.Y.Offset)
	end

	local last = os.clock()
	while true do
		local now = os.clock()
		local passed = now - last
		last = now
		if from and state.Parent then
			local what, after = LevelShow.step(up, passed, around())
			if what == "gone" then
				drop()
			else
				local isFirst = what == "show" and up == nil
				if isFirst then
					GameSounds.play("Reward")
				end
				up, isUp = after, what == "show"
				panel.Visible = isUp
				place()
				if isFirst and star then
					local spot = { x = ART_WIDE / 2, y = ART_TALL / 2, width = ART_TALL, height = ART_TALL }
					UiSparks.burst(star.bed, spot, if star.isBorder then UiSparks.SPECIAL else UiSparks.USUAL)
				end
			end
		end
		task.wait(REFRESH_EVERY)
	end
end

return LevelCard
