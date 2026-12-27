--!strict
-- The screen over the hangar while the lifts load (docs/screens/ten): the arena's name, a line of the show, a tip, who
-- goes into the match and the steps of getting there. It also covers a move to another server and back, where a copy of
-- it is what Roblox shows (src/first/Join puts that up on the other side). It covers everything, Roblox's top bar too,
-- and can't stay: see Loading. The screen for joining the game is src/first/Join.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Levels = require(Shared:WaitForChild("Levels"))
local Loading = require(Shared:WaitForChild("Loading"))
local LoadingWords = require(Shared:WaitForChild("LoadingWords"))
local Maps = require(Shared:WaitForChild("Maps"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LevelBadge = require(script.Parent:WaitForChild("LevelBadge"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local LoadingScreen = {}

-- How often the list of pilots is looked at again while the screen is up, in seconds.
local LOOK_EVERY = 0.25
-- Over every other screen of ours.
local ORDER = 100

local pick = Ui.pick
-- The frame's numbers, on a PC and on a phone.
local SIDE, BOTTOM, TOP = pick(40, 20), pick(30, 14), pick(40, 14)
local NAME_TEXT, NAME_GAP, LINE_TEXT, TIP_TEXT, STEP_TEXT, GAP =
	pick(84, 46), pick(8, 4), pick(24, 15), pick(18, 13), pick(14, 11), pick(20, 9)
local BAR, BAR_GAP = pick(5, 4), pick(8, 5)
local PANEL_WIDE, PANEL_PAD, PANEL_GAP = pick(300, 196), pick(16, 8), pick(16, 7)
local BADGE, BADGE_GAP, WHO_TEXT, TITLE_TEXT = pick(46, 32), pick(18, 12), pick(18, 13), pick(14, 11)
local ROW_GAP, HEAD_TEXT, REST_TEXT = pick(16, 8), pick(14, 11), pick(15, 12)

type Pilot = { player: Player, name: string, level: number, title: string, isMine: boolean }

local function layer(name: string, order: number, insets: Enum.ScreenInsets): ScreenGui
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = name
	gui.DisplayOrder = order
	gui.ScreenInsets = insets
	gui.ResetOnSpawn = false
	gui.Enabled = false
	return gui
end

local function frame(parent: Instance, color: Color3?, see: number?): Frame
	local made = Instance.new("Frame")
	made.BorderSizePixel = 0
	made.BackgroundColor3 = color or Ui.colors.ink
	made.BackgroundTransparency = if color then see or 0 else 1
	made.Parent = parent
	return made
end

local function words(parent: Instance, size: number, font: Font?): TextLabel
	local label = Ui.label(parent, "", size, font)
	label.Size = UDim2.fromScale(1, 0)
	Ui.fitText(label)
	return label
end

function LoadingScreen.start()
	local player = Players.LocalPlayer
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))
	local playerGui = player:WaitForChild("PlayerGui")

	-- The picture reaches the real edges of the glass. The words keep clear of a notch.
	local glass = layer("LoadingGlass", ORDER, Enum.ScreenInsets.None)
	local content = layer("LoadingScreen", ORDER + 1, Enum.ScreenInsets.DeviceSafeInsets)

	-- What the fade takes away. Each is told how far it has gone, from 0 to 1.
	local fading: { (gone: number) -> () } = {}
	local function between(shown: number, gone: number): number
		return shown + (1 - shown) * gone
	end

	local back = frame(glass, Color3.new(1, 1, 1))
	back.Size = UDim2.fromScale(1, 1)
	-- Nothing under it can be pressed.
	back.Active = true
	Ui.fade(back, Ui.colors.base, Ui.colors.ink)
	table.insert(fading, function(gone)
		back.BackgroundTransparency = gone
	end)
	-- The stand-in for an arena's picture: rings around a sight, as if from a lift's shaft.
	local art = frame(back)
	art.AnchorPoint = Vector2.new(0.5, 0.5)
	art.Position = UDim2.fromScale(0.42, 0.42)
	art.Size = UDim2.fromScale(1, 1)
	art.SizeConstraint = Enum.SizeConstraint.RelativeYY
	for at, size in { 0.3, 0.52, 0.78, 1.08 } do
		local ring = frame(art)
		ring.AnchorPoint = Vector2.new(0.5, 0.5)
		ring.Position = UDim2.fromScale(0.5, 0.5)
		ring.Size = UDim2.fromScale(size, size)
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(1, 0)
		round.Parent = ring
		local line = Ui.stroke(ring, Ui.colors.bone, if at == 1 then 3 else 1)
		table.insert(fading, function(gone)
			line.Transparency = between(0.88, gone)
		end)
	end
	for _, across in { true, false } do
		local line = frame(art, Ui.colors.bone, 0.92)
		line.AnchorPoint = Vector2.new(0.5, 0.5)
		line.Position = UDim2.fromScale(0.5, 0.5)
		line.Size = if across then UDim2.new(1.4, 0, 0, 1) else UDim2.new(0, 1, 1.4, 0)
		table.insert(fading, function(gone)
			line.BackgroundTransparency = between(0.92, gone)
		end)
	end
	local picture = Instance.new("ImageLabel")
	picture.BackgroundTransparency = 1
	picture.Size = UDim2.fromScale(1, 1)
	picture.ScaleType = Enum.ScaleType.Crop
	picture.Parent = back
	table.insert(fading, function(gone)
		picture.ImageTransparency = gone
	end)
	-- Darker at the right, behind the list, and at the bottom, behind the words.
	local function veil(rotation: number, keys: { NumberSequenceKeypoint })
		local made = frame(back, Ui.colors.ink)
		made.Size = UDim2.fromScale(1, 1)
		local shade = Instance.new("UIGradient")
		shade.Rotation = rotation
		shade.Transparency = NumberSequence.new(keys)
		shade.Parent = made
		table.insert(fading, function(gone)
			made.BackgroundTransparency = gone
		end)
	end
	veil(0, {
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.45, 1),
		NumberSequenceKeypoint.new(1, 0.28),
	})
	veil(90, {
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.48, 1),
		NumberSequenceKeypoint.new(1, 0.06),
	})

	local low = frame(content)
	low.AnchorPoint = Vector2.new(0, 1)
	low.Position = UDim2.new(0, SIDE, 1, -BOTTOM)
	low.Size = UDim2.new(1, -2 * SIDE, 0, 0)
	Ui.hug(low, Ui.list(low, GAP), Enum.AutomaticSize.Y)
	local nameRow = frame(low)
	nameRow.LayoutOrder = 1
	local name = Ui.label(nameRow, "", NAME_TEXT, Ui.fonts.title)
	name.TextWrapped = false
	name.TextColor3 = Ui.colors.head
	Ui.outline(name)
	-- What the show says about it.
	local saying = words(low, LINE_TEXT)
	saying.LayoutOrder = 2
	saying.TextColor3 = Ui.colors.head
	Ui.outline(saying)
	local tip = words(low, TIP_TEXT)
	tip.LayoutOrder = 3
	tip.RichText = true
	Ui.outline(tip)
	local bars = frame(low)
	bars.LayoutOrder = 4
	bars.Size = UDim2.fromScale(1, 0)
	Ui.hug(bars, Ui.list(bars, BAR_GAP, true), Enum.AutomaticSize.Y)
	-- Done, under way and to come.
	local steps: { TextLabel } = {}
	for at = 1, 3 do
		local step = frame(bars)
		step.LayoutOrder = at
		step.Size = UDim2.new(1 / 3, -math.ceil(BAR_GAP * 2 / 3), 0, 0)
		Ui.hug(step, Ui.list(step, pick(4, 1)), Enum.AutomaticSize.Y)
		local bar = frame(step, Ui.colors.bone, Loading.bar(at, 2))
		bar.Size = UDim2.new(1, 0, 0, BAR)
		local label = words(step, STEP_TEXT)
		label.LayoutOrder = 1
		label.TextColor3 = if at == 3 then Ui.colors.dim else Ui.colors.bone
		Ui.outline(label)
		steps[at] = label
	end

	local panel = Ui.panel(content)
	panel.AnchorPoint = Vector2.new(1, 0)
	panel.Position = UDim2.new(1, -pick(32, 14), 0, TOP)
	panel.Size = UDim2.fromOffset(PANEL_WIDE, 0)
	Ui.pad(panel, PANEL_PAD)
	Ui.hug(panel, Ui.list(panel, PANEL_GAP), Enum.AutomaticSize.Y)

	local rows: { GuiObject } = {}
	local function group(order: number, heading: string, pilots: { Pilot })
		local holder = frame(panel)
		holder.LayoutOrder = order
		holder.Size = UDim2.fromScale(1, 0)
		Ui.hug(holder, Ui.list(holder, ROW_GAP), Enum.AutomaticSize.Y)
		table.insert(rows, holder)
		local head = words(holder, HEAD_TEXT, Ui.fonts.title)
		head.Text = string.upper(heading)
		head.TextColor3 = Ui.colors.dim
		for at, pilot in pilots do
			local row = frame(holder)
			row.LayoutOrder = at
			row.Size = UDim2.new(1, 0, 0, BADGE)
			LevelBadge.create(row, BADGE).show(pilot.level)
			local text = frame(row)
			text.AnchorPoint = Vector2.new(0, 0.5)
			text.Position = UDim2.new(0, BADGE + BADGE_GAP, 0.5, 0)
			text.Size = UDim2.new(1, -BADGE - BADGE_GAP, 0, 0)
			Ui.hug(text, Ui.list(text, 0), Enum.AutomaticSize.Y)
			for line, value in { pilot.name, pilot.title } do
				local size = if line == 1 then WHO_TEXT else TITLE_TEXT
				local label = Ui.label(text, value, size, if line == 1 then Ui.fonts.title else Ui.fonts.body)
				label.LayoutOrder = line
				label.Size = UDim2.new(1, 0, 0, math.floor(Ui.text(size) * 0.92))
				label.TextWrapped = false
				label.TextTruncate = Enum.TextTruncate.AtEnd
				label.TextColor3 = if line == 1 then Ui.colors.bone else Ui.colors.dim
			end
		end
	end

	-- How many bots would come, as the break last said.
	local bots = 0
	-- Where the screen takes the player, and whether that is another server.
	local way: Loading.Way = "Match"
	local isMoving = false

	local function going(): { Pilot }
		local mates: { [string]: boolean } = {}
		local said = player:GetAttribute("Squadmates")
		for _, each in string.split(if type(said) == "string" then said else "", ", ") do
			mates[each] = true
		end
		local found: { Pilot } = {}
		for _, other in Players:GetPlayers() do
			local mech = mechs:FindFirstChild(tostring(other.UserId))
			-- Another player's mech may not be on this device, so the server says on the player who goes up.
			local isIn = other == player
				or (mech ~= nil and mech:GetAttribute("InMatch") == true)
				or other:GetAttribute("Riding") == true
				or other:GetAttribute("Arriving") == true
				-- The squad moves to a match together.
				or (mates[other.DisplayName] == true and other:GetAttribute("Moving") == "Match")
			if isIn then
				local xp = other:GetAttribute("XP")
				local title = other:GetAttribute("Title")
				table.insert(found, {
					player = other,
					name = if other == player then "You" else other.DisplayName,
					level = Levels.at(if typeof(xp) == "number" then xp else 0),
					title = if typeof(title) == "string" then title else "No title yet",
					isMine = other == player or mates[other.DisplayName] == true,
				})
			end
		end
		table.sort(found, function(a: Pilot, b: Pilot): boolean
			if (a.player == player) ~= (b.player == player) then
				return a.player == player
			end
			return a.name < b.name
		end)
		return found
	end

	local drawn = ""
	local function drawList(force: boolean)
		local pilots = going()
		local screen = TvScale.size(content)
		local shownBots = if isMoving then 0 else bots
		local parts: { string } = { way, tostring(shownBots), tostring(screen), tostring(TvScale.size(low).Y) }
		for _, pilot in pilots do
			table.insert(parts, `{pilot.name}/{pilot.level}/{pilot.title}/{pilot.isMine}`)
		end
		local key = table.concat(parts, "|")
		if key == drawn and not force then
			return
		end
		drawn = key
		for _, row in rows do
			row:Destroy()
		end
		table.clear(rows)
		-- The way back has no list, and no steps.
		panel.Visible, bars.Visible = way == "Match", way == "Match"
		if way == "Hangar" then
			return
		end
		local squad: { Pilot } = {}
		local others: { Pilot } = {}
		for _, pilot in pilots do
			table.insert(if pilot.isMine then squad else others, pilot)
		end
		-- On its side, the big name stands beside the list, so only the lines under it need room.
		local below = TvScale.size(low).Y
		if screen.X >= screen.Y then
			below -= TvScale.size(nameRow).Y
		end
		local heading = Ui.text(HEAD_TEXT) + 4
		local room = screen.Y - TOP - BOTTOM - below - GAP - 2 * PANEL_PAD
		room -= 2 * heading + 2 * PANEL_GAP + #squad * (BADGE + ROW_GAP) + Ui.text(REST_TEXT) + PANEL_GAP + 12
		local shown = Loading.fits(room, BADGE + ROW_GAP, #others)
		local rest = Loading.rest(#others - shown, shownBots)
		others = table.move(others, 1, shown, 1, {})
		group(1, "Your squad", squad)
		if #others > 0 then
			group(2, "Other pilots", others)
		end
		if rest then
			local last = frame(panel)
			last.LayoutOrder = 3
			last.Size = UDim2.fromScale(1, 0)
			Ui.hug(last, Ui.list(last, pick(10, 5)), Enum.AutomaticSize.Y)
			table.insert(rows, last)
			frame(last, Ui.colors.line, 0.3).Size = UDim2.new(1, 0, 0, 1)
			local label = words(last, REST_TEXT)
			label.LayoutOrder = 1
			label.Text = rest
		end
	end

	-- The words, what this player has already read since they joined, and since when the tip stands there.
	local tipText, lineText, tipAt = "", "", 0
	local seen: { [string]: boolean } = {}
	local function writeWords()
		local heavy = `<font face="Oswald" weight="600" size="{Ui.text(pick(16, 12))}">TIP</font>`
		tip.Text, saying.Text = `{heavy}   {UiText.escape(tipText)}`, lineText
	end
	local function nextTip(now: number)
		local xp = player:GetAttribute("XP")
		local tips = LoadingWords.tips(way, if type(xp) == "number" then Levels.at(xp) else nil)
		tipText, tipAt = LoadingWords.pick(tips, seen, math.random(), tipText), now
	end

	-- The arena map of the match it leads to, once that is known. A test copy of another map says itself which it is.
	local function mapAhead(): Maps.Map?
		if way ~= "Match" then
			return nil
		elseif isMoving then
			local place = player:GetAttribute("MovingTo")
			return if type(place) == "number" then Maps.on(place) else nil
		end
		local arena = yard:FindFirstChild("Arena")
		local id = arena and arena:GetAttribute("Map")
		return if type(id) == "string" then Maps.get(id) else Maps.on(game.PlaceId)
	end

	-- Whether the line fits any arena, because it wasn't known yet which one it is.
	local isAnyArena = false
	local function nextLine()
		local map = mapAhead()
		local lines = if way == "Hangar" then LoadingWords.HOME else LoadingWords.arena(if map then map.id else nil)
		lineText = LoadingWords.pick(lines, seen, math.random(), lineText)
		isAnyArena = way == "Match" and map == nil
	end

	-- Puts the words and the picture of where it goes on.
	local written = ""
	local function write(force: boolean)
		local map = mapAhead()
		-- Right after joining, the screen has no size yet.
		local room = TvScale.size(content).X - 2 * SIDE
		local key = `{way} {if map then map.id else ""} {room}`
		if key == written and not force then
			return
		end
		written = key
		if map and isAnyArena then
			nextLine()
			writeWords()
		end
		local image = if way == "Hangar"
			then UiImages.icon("LoadingHome")
			elseif map then UiImages.icon(`Arena{map.id}`)
			else nil
		picture.Visible, picture.Image = image ~= nil, image or ""
		art.Visible = image == nil
		local heading = if way == "Hangar" then Loading.HOME else Loading.title(if map then map.name else nil)
		local title = string.upper(heading)
		local size = Ui.text(NAME_TEXT)
		local wide = Ui.textWidth(title, Ui.fonts.title, size)
		if wide and room > 0 and wide > room then
			size = math.floor(size * room / wide)
		end
		name.Text, name.TextSize = title, size
		name.Size = UDim2.new(1, 0, 0, math.ceil(size * 1.15))
		nameRow.Size = UDim2.new(1, 0, 0, math.ceil(size * 1.15) + NAME_GAP - GAP)
		for at, step in Loading.steps(if map then map.name else nil) do
			steps[at].Text = step
		end
	end

	local function fade(gone: number)
		for _, each in fading do
			each(gone)
		end
	end

	-- When it was taken down, while it still fades.
	local goneAt: number? = nil

	local function show(isShown: boolean)
		content.Enabled = isShown
		if isShown then
			goneAt = nil
			fade(0)
			glass.Enabled = true
			writeWords()
			write(true)
			drawList(true)
		else
			goneAt = os.clock()
		end
		HangarMenu.cover(isShown)
	end

	-- The screen as one ScreenGui that needs nothing outside itself, which Roblox shows while it moves the player.
	local function travelling(since: number): ScreenGui
		local copy = glass:Clone()
		copy.Name = Loading.SCREEN
		-- On the other side it stays over ours until ours has laid itself out.
		copy.DisplayOrder = ORDER + 2
		copy:SetAttribute("Way", way)
		copy:SetAttribute("Since", since)
		copy:SetAttribute("Tip", tipText)
		copy:SetAttribute("Line", lineText)
		-- The words stay as far from the edges as they are now.
		local corner = TvScale.at(content.AbsolutePosition - glass.AbsolutePosition)
		local far = TvScale.size(glass) - TvScale.size(content) - corner
		local safe = frame(copy)
		safe.ZIndex = 2
		safe.Position = UDim2.fromOffset(corner.X, corner.Y)
		safe.Size = UDim2.new(1, -corner.X - far.X, 1, -corner.Y - far.Y)
		for _, child in content:GetChildren() do
			if not child:IsA("UIScale") then
				child:Clone().Parent = safe
			end
		end
		return copy
	end

	glass.Parent = playerGui
	content.Parent = playerGui

	-- What came along with a player who was moved here.
	local arrival = playerGui:FindFirstChild(Loading.SCREEN)
	local since = arrival and arrival:GetAttribute("Since")
	local carriedTip = arrival and arrival:GetAttribute("Tip")
	local carriedLine = arrival and arrival:GetAttribute("Line")
	local arrived =
		Loading.arrived(TeleportService:GetLocalPlayerTeleportData(), arrival and arrival:GetAttribute("Way"))
	local memo = Loading.new(arrived, if type(since) == "number" then os.time() - since else 0)
	local isUp = false
	local lookAt = 0
	local function dropArrival()
		local came = playerGui:FindFirstChild(Loading.SCREEN)
		if came then
			came:Destroy()
		end
	end
	RunService.PreRender:Connect(function()
		local now = os.clock()
		if state:GetAttribute("Phase") == "Break" then
			local said = state:GetAttribute("Bots")
			bots = if type(said) == "number" then said else 0
		end
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local character = player.Character
		local isLoaded = player:GetAttribute("XP") ~= nil
		local hasBody = character ~= nil and character:FindFirstChild("HumanoidRootPart") ~= nil
		local wanted = Loading.shows(memo, {
			isInMatch = mech ~= nil and mech:GetAttribute("InMatch") == true,
			lift = Loading.lift(player:GetAttribute("Lift"), yard:GetAttribute("LiftState")),
			moving = player:GetAttribute("Moving"),
			arriving = player:GetAttribute("Arriving") == true,
			isLoaded = isLoaded,
			isReady = isLoaded and hasBody and game:IsLoaded(),
		}, now)
		way, isMoving = wanted or way, memo.moving ~= nil
		if (wanted ~= nil) ~= isUp then
			isUp = wanted ~= nil
			lookAt = now + LOOK_EVERY
			if isUp then
				nextTip(now)
				nextLine()
				-- The same words as on the screen that came along, so it looks like one screen all the way.
				tipText = if type(carriedTip) == "string" then carriedTip else tipText
				if type(carriedLine) == "string" then
					lineText, isAnyArena = carriedLine, false
				end
				carriedTip, carriedLine = nil, nil
			end
			show(isUp)
		elseif isUp and now >= lookAt then
			lookAt = now + LOOK_EVERY
			if now - tipAt >= LoadingWords.EVERY then
				nextTip(now)
				writeWords()
			end
			-- Set again and again until the move, so a second try has it too. Before anything is drawn anew: the copy
			-- can't lay itself out, so it takes what has had the time to.
			if isMoving then
				local copy = travelling(os.time() - math.floor(now - (memo.since or now)))
				-- Roblox's docs take a ScreenGui here. Its type definitions say GuiObject, which a ScreenGui isn't.
				TeleportService:SetTeleportGui((copy :: Instance) :: GuiObject)
			end
			write(false)
			drawList(false)
			-- Ours has had the time to lay itself out, so it takes over from the one that came along.
			dropArrival()
		end
		if not isUp then
			dropArrival()
		end
		if goneAt then
			local gone = math.min((now - goneAt) / Loading.FADE, 1)
			fade(gone)
			if gone >= 1 then
				goneAt = nil
				glass.Enabled = false
			end
		end
	end)
end

return LoadingScreen
