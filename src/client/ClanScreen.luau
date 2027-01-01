--!strict
-- The clan window: the player's clan and its pilots, inviting pilots of this server, starting a clan, this week's top
-- clans and open invites. One panel at the right, with the hangar visible beside it. Built to the frames in
-- docs/screens/clans. The server checks everything a player does here.
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Archive = require(Shared:WaitForChild("Archive"))
local Clans = require(Shared:WaitForChild("Clans"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local PilotFrame = require(Shared:WaitForChild("PilotFrame"))
local PilotTagText = require(Shared:WaitForChild("PilotTagText"))
local Products = require(Shared:WaitForChild("Products"))
local UiText = require(Shared:WaitForChild("UiText"))
local ClanAlert = require(script.Parent:WaitForChild("ClanAlert"))
local ClanLink = require(script.Parent:WaitForChild("ClanLink"))
local ClanPodium = require(script.Parent:WaitForChild("ClanPodium"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local ClanScreen = {}

-- Seconds a press can hold back a new drawing, in case its end never arrives.
local LONGEST_PRESS = 1
local REFRESH_EVERY = 0.2
local TABS = { "My clan", "Top clans", "Invites" }
local TAB_KEYS = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three }
-- The color [TAG] has over a pilot's head. See PilotTag on the server.
local TAG_COLOR = "7FE0FF"
local SILVER, BRONZE = Color3.fromHex("#c3cad4"), Color3.fromHex("#b5713a")
-- Red letters on a dark button, for leaving and removing, so nothing shouts louder than Invite.
local LEAVE_LINE = Color3.fromHex("#6b2a2d")
local ONLINE = Color3.fromHex("#5fd3ff")
local ROBUX = utf8.char(0xE002)
-- Screens lower than this get the phone's sizes, in pixels.
local SHORT = 500
-- So do narrower ones, or the panel would cover the pilot.
local NARROW = 1000
-- The most of a wide screen's width the panel takes, so the pilot has room beside it. It is the phone design's share.
local PANEL_SHARE = 0.62
-- The room between the window's name and its tabs, and what the close button takes at the right.
local TITLE_GAP, CLOSE_WIDTH = ShopUi.pick(16, 10), 60
-- How long a problem stays, and how long a button that can't be undone waits for its second tap, in seconds.
local NOTE_TIME, SURE_TIME = 5, 3
-- Read the board and the clan again after this many seconds while the window is open.
local KEEP_BOARD, KEEP_INFO = 60, 20
-- While the window is open, the pilot stands in the middle of the free part of the screen. On Top clans they stand
-- here instead, as a share of the screen's width, behind the panel, because the podium is at the left. The rate is how
-- fast the view gets there.
local STAND_BEHIND, SLIDE_RATE = 0.75, 8
-- How near and far the view may be from the pilot meanwhile, in studs.
local NEAR, FAR = 9, 16
local WALL_GAP = 0.5
-- On an upright phone the pilot stands below the panel, if at least this many pixels are free there. The view may be
-- this far away for that, in studs.
local LEAST_BELOW, FAR_BELOW = 200, 24
-- The room for the panel's edge while it scrolls, in pixels.
local EDGE = 2
-- A button's width: this much, and room for each letter as a share of the text's size. Measuring the text would wait
-- for Roblox in the middle of drawing.
local BUTTON_ROOM, LETTER = 24, 0.55

local ACTION_NAMES: { [Clans.Action]: string } =
	{ officer = "Make officer", member = "Make member", handover = "Hand over clan", kick = "Remove" }
-- These need a second tap.
local NEEDS_SURE: { [Clans.Action]: boolean } = { handover = true, kick = true }

local colors, fonts = ShopUi.colors, ShopUi.fonts

local function tagText(tag: string): string
	return UiText.colored(`[{tag}]`, TAG_COLOR)
end

-- A line of text at a fixed place that never wraps.
local function text(parent: Instance, content: string, size: number, font: Font?): TextLabel
	local label = ShopUi.label(parent, content, size, font)
	label.RichText = true
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	return label
end

local function smallButton(parent: Instance, words: string, look: ShopUi.Look, tall: number, size: number): TextButton
	local button = ShopUi.button(parent, words)
	button.TextSize = ShopUi.text(size)
	button.TextWrapped = false
	button.AnchorPoint = Vector2.new(1, 0.5)
	button.Size = UDim2.fromOffset(BUTTON_ROOM + math.ceil(#words * size * LETTER), ShopUi.tall(tall))
	ShopUi.tint(button, look)
	return button
end

local function redButton(parent: Instance, words: string, tall: number, size: number): TextButton
	local button = smallButton(parent, words, "Plain", tall, size)
	button.TextColor3 = colors.short
	local edge = button:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Color = LEAVE_LINE
	end
	return button
end

function ClanScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Clan", 3, true, true)
	local window = menu.window
	local body = window.body
	-- The hangar stays clear, and the player can still look around in it.
	window.frame.BackgroundTransparency = 1
	window.frame.Active = false
	menu.panel.Visible = false
	local tabs = ShopUi.tabs(window.header, TABS)
	local tabRow = window.header:FindFirstChild("Tabs")
	if tabRow and tabRow:IsA("ScrollingFrame") then
		-- The heading lies beside Roblox's own buttons, so the tabs start after the window's name. They shrink until
		-- all of them show, and where even that isn't enough, on an upright phone, the name makes room for them.
		local title = window.title
		local named = ShopUi.textWidth(title.Text, title.FontFace, title.TextSize) or title.TextSize * 3
		local keys: { [string]: string } = {}
		for at, name in TABS do
			keys[name] = tostring(at)
		end
		local function placeTabs()
			local left = title.Position.X.Offset
			local beside = TvScale.size(window.frame).X - left - CLOSE_WIDTH
			local isNamed = beside - named - TITLE_GAP >= ShopUi.leastTabs(TABS)
			title.Visible = isNamed
			if isNamed then
				left += named + TITLE_GAP
				beside -= named + TITLE_GAP
			end
			tabRow.Position = UDim2.fromOffset(left, 0)
			tabRow.Size = UDim2.fromOffset(beside, ShopUi.HEADER_HEIGHT - 2)
			ShopUi.fitTabs(tabs, beside, if KeyNames.onKeys() then keys else nil)
		end
		title:GetPropertyChangedSignal("Position"):Connect(placeTabs)
		window.frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeTabs)
		KeyNames.follow(tabRow, placeTabs)
		placeTabs()
	end
	local toggleDot = Instance.new("Frame")
	toggleDot.Name = "New"
	toggleDot.AnchorPoint = Vector2.new(0.5, 0.5)
	toggleDot.Position = UDim2.new(1, -2, 0, 2)
	toggleDot.Size = UDim2.fromOffset(12, 12)
	toggleDot.BackgroundColor3 = colors.bad
	toggleDot.Visible = false
	ShopUi.corner(toggleDot, 999)
	ShopUi.stroke(toggleDot, colors.ink, 2)
	toggleDot.Parent = menu.toggle
	local panel = ShopUi.panel(body)
	panel.AnchorPoint = Vector2.new(1, 0)
	panel.Active = true
	panel.ClipsDescendants = true
	-- Holds the panel on a screen that is too short for it, and scrolls.
	local sheet = Instance.new("ScrollingFrame")
	sheet.Selectable = false
	sheet.Name = "Sheet"
	sheet.AnchorPoint = Vector2.new(1, 0)
	sheet.BackgroundTransparency = 1
	sheet.BorderSizePixel = 0
	sheet.ScrollingDirection = Enum.ScrollingDirection.Y
	sheet.ScrollBarThickness = 6
	sheet.ScrollBarImageColor3 = colors.dim
	sheet.Visible = false
	sheet.Parent = body
	local podium = ClanPodium.create(body)

	local tab = TABS[1]
	-- On My clan: the roster, or the pilots of this server to invite.
	local isInviting = false
	local info: Clans.Info? = nil
	local infoAt = -math.huge
	local board: { Clans.BoardRow }? = nil
	local boardAt = -math.huge
	-- The pilot whose buttons are open in the roster.
	local managed: number? = nil
	-- When an invite sent from here runs out, by user ID.
	local sent: { [number]: number } = {}
	local typedName, typedTag = "", ""
	-- Set while Roblox's purchase window is open, to start the clan once the purchase arrives.
	local isBuying = false
	local isBusy = false
	-- Whether the last try to read the board failed.
	local isBoardLost = false
	local note, noteUntil = "", 0
	local sure, sureUntil = "", 0
	-- Texts that count down, and what they say.
	local clocks: { [TextLabel]: () -> string } = {}
	local render: () -> ()
	-- When the press began that is still held, and whether a new drawing waits for its end.
	local pressedAt, isLate = -math.huge, false

	local function isSmall(): boolean
		local size = TvScale.size(body)
		return size.Y + ShopUi.HEADER_HEIGHT < SHORT or size.X < NARROW
	end
	local function pick(big: number, small: number): number
		return if isSmall() then small else big
	end
	local function now(): number
		return workspace:GetServerTimeNow()
	end
	local function say(problem: unknown)
		note = if type(problem) == "string" then problem else "That didn't work. Try again in a minute."
		noteUntil = os.clock() + NOTE_TIME
	end

	-- Reads the clan and the board again if they are old, or right away with `isForced`.
	local function load(isForced: boolean?)
		if isForced or os.clock() - infoAt > KEEP_INFO then
			infoAt = os.clock()
			local ok, answer = ClanLink.ask("info")
			if ok and type(answer) == "table" then
				local fresh = answer :: Clans.Info
				info = fresh
				ClanLink.setInvites(fresh.invites)
			else
				say(answer)
			end
			render()
		end
		if os.clock() - boardAt > KEEP_BOARD then
			boardAt = os.clock()
			local ok, answer = ClanLink.ask("board")
			if ok and type(answer) == "table" then
				board, isBoardLost = answer :: { Clans.BoardRow }, false
			else
				-- Asks again with the next load, not only after KEEP_BOARD.
				boardAt, isBoardLost = -math.huge, true
				if tab == TABS[2] then
					say(answer)
				end
			end
			render()
		end
	end

	-- Sends a change to the server, then shows the clan as it is now.
	local function act(action: string, user: number?): boolean
		if isBusy then
			return false
		end
		isBusy = true
		render()
		local ok, answer = ClanLink.ask(action, user)
		isBusy = false
		if not ok then
			say(answer)
		end
		load(true)
		return ok
	end

	-- Whether this is the second tap on a button that can't be undone.
	local function isSure(what: string): boolean
		if sure == what and os.clock() < sureUntil then
			sure = ""
			return true
		end
		sure, sureUntil = what, os.clock() + SURE_TIME
		render()
		return false
	end
	local function askSure(what: string, words: string): string
		if sure ~= what or os.clock() >= sureUntil then
			return words
		end
		return if KeyNames.onPad() then `Press {KeyNames.pad(Enum.KeyCode.ButtonA)} again` else "Tap again"
	end

	local function startClan()
		if isBusy then
			return
		end
		local name, tag = Clans.cleanName(typedName), Clans.cleanTag(typedTag)
		if not name or not tag then
			say(if not name then Clans.NAME_RULE else Clans.TAG_RULE)
			render()
			return
		end
		isBusy = true
		render()
		-- The server says NeedsPurchase only once the name and the tag are free to use.
		local ok, answer = ClanLink.ask("found", name, tag)
		if not ok and answer == "NeedsPurchase" then
			local offer = Products.offers("Clan", "")[1]
			local remote = ReplicatedStorage:FindFirstChild("BuyProduct")
			local opened, worked = false, false
			if offer and remote and remote:IsA("RemoteFunction") then
				isBuying = true
				opened, worked = pcall(function()
					return remote:InvokeServer(offer.product) == true
				end)
			end
			if not (opened and worked) then
				isBuying = false
				say("The purchase didn't open. Try again in a moment.")
			end
		elseif not ok then
			say(answer)
		end
		isBusy = false
		if ok then
			typedName, typedTag = "", ""
		end
		load(ok)
		render()
	end

	-- One line of a list, with a thin rule under it. `isPicked` gives it a white edge.
	local function line(parent: Instance, y: number, tall: number, isPicked: boolean?): Frame
		local row = Instance.new("Frame")
		row.Position = UDim2.fromOffset(0, y)
		row.Size = UDim2.new(1, 0, 0, tall)
		row.BackgroundColor3 = colors.on
		row.BackgroundTransparency = if isPicked then 0.88 else 1
		row.BorderSizePixel = 0
		row.Parent = parent
		local rule = Instance.new("Frame")
		rule.AnchorPoint = Vector2.new(0, 1)
		rule.Position = UDim2.fromScale(0, 1)
		rule.Size = UDim2.new(1, 0, 0, 1)
		rule.BackgroundColor3 = colors.line
		rule.BorderSizePixel = 0
		rule.Parent = row
		if isPicked then
			local edge = Instance.new("Frame")
			edge.Size = UDim2.new(0, 3, 1, 0)
			edge.BackgroundColor3 = colors.head
			edge.BorderSizePixel = 0
			edge.Parent = row
		end
		return row
	end
	-- The strip with a panel's name.
	local function strip(words: string): (Frame, number)
		local tall = pick(30, 24)
		local bar = ShopUi.tape(panel, tall)
		local label = text(bar, string.upper(words), pick(15, 12), fonts.title)
		label.TextColor3 = colors.head
		label.Position = UDim2.fromOffset(pick(14, 9), 0)
		label.Size = UDim2.fromScale(0.7, 1)
		return bar, tall
	end
	-- Two lines of text in a row: a name and something quieter under it.
	local function words(row: Frame, x: number, right: number, name: string, under: string): TextLabel
		local top = text(row, name, pick(15, 13))
		top.AnchorPoint = Vector2.new(0, 1)
		top.Position = UDim2.new(0, x, 0.5, pick(3, 2))
		top.Size = UDim2.new(1, -x - right, 0, pick(22, 18))
		local low = text(row, under, pick(13, 11))
		low.TextColor3 = colors.dim
		low.Position = UDim2.new(0, x, 0.5, pick(3, 2))
		low.Size = UDim2.new(1, -x - right, 0, pick(16, 14))
		return low
	end
	-- A pilot's picture, over their first letter until it has loaded.
	local function face(row: Frame, user: number, name: string, online: boolean?)
		local size = pick(34, 26)
		local square = text(row, UiText.initial(name), pick(15, 12), fonts.title)
		square.AnchorPoint = Vector2.new(0, 0.5)
		square.Position = UDim2.new(0, pick(14, 9), 0.5, 0)
		square.Size = UDim2.fromOffset(size, size)
		square.BackgroundTransparency = 0
		square.BackgroundColor3 = colors.line
		square.TextXAlignment = Enum.TextXAlignment.Center
		square.RichText = false
		local picture = Instance.new("ImageLabel")
		picture.BackgroundTransparency = 1
		picture.Size = UDim2.fromScale(1, 1)
		picture.Image = if user > 0 then `rbxthumb://type=AvatarHeadShot&id={user}&w=48&h=48` else ""
		picture.Parent = square
		if online ~= nil then
			local dot = Instance.new("Frame")
			dot.AnchorPoint = Vector2.new(0.5, 0.5)
			dot.Position = UDim2.new(1, -1, 1, -1)
			dot.Size = UDim2.fromOffset(10, 10)
			dot.BackgroundColor3 = if online then ONLINE else colors.steel
			dot.ZIndex = 2
			ShopUi.corner(dot, 999)
			ShopUi.stroke(dot, if online then colors.ink else colors.dim, 2)
			dot.Parent = square
		end
	end
	-- The list in the middle of the panel. It scrolls once its rows need more than the room that is left.
	local function listAt(y: number, tall: number, foot: number): (ScrollingFrame, number)
		local shown = math.max(math.min(tall, TvScale.size(body).Y - 2 * pick(14, 8) - y - foot), 0)
		local list = Instance.new("ScrollingFrame")
		list.Selectable = false
		list.Name = "List"
		list.BackgroundTransparency = 1
		list.BorderSizePixel = 0
		list.Position = UDim2.fromOffset(0, y)
		list.Size = UDim2.new(1, 0, 0, shown)
		list.CanvasSize = UDim2.fromOffset(0, tall)
		list.ScrollingDirection = Enum.ScrollingDirection.Y
		list.ScrollBarThickness = 6
		list.ScrollBarImageColor3 = colors.dim
		list.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
		list.Parent = panel
		return list, y + shown
	end
	-- The quiet line at the bottom of a panel. A problem takes its place for a few seconds.
	local function footText(y: number, tall: number, x: number, right: number, usual: string): TextLabel
		local isProblem = os.clock() < noteUntil
		local label = ShopUi.label(panel, if isProblem then note else usual, pick(14, 12))
		label.TextColor3 = if isProblem then colors.short else colors.dim
		label.Position = UDim2.fromOffset(x, y)
		label.Size = UDim2.new(1, -x - right, 0, tall)
		return label
	end

	local function rosterPage(clan: Clans.Clan, pilots: { Clans.Pilot }, score: number): number
		local pad = pick(14, 9)
		local mine = Clans.roleOf(clan, player.UserId)
		local top = pick(80, 52)
		local name = text(
			panel,
			`{UiText.escape(string.upper(clan.name))} <font size="{ShopUi.text(pick(16, 13))}">{tagText(clan.tag)}</font>`,
			pick(24, 18),
			fonts.title
		)
		name.Position = UDim2.fromOffset(pad, pick(8, 3))
		name.Size = UDim2.new(1, -pad - pick(110, 86), 0, ShopUi.text(pick(24, 18)))
		local rank: number? = nil
		for _, row in board or {} do
			if row.id == clan.id then
				rank = row.rank
			end
		end
		local place = if rank then `<font color="#ffffff">#{rank}</font> this week with ` else "This week "
		local facts = text(
			panel,
			`<font color="#ffffff">{#pilots}</font>/{Clans.MAX_MEMBERS} pilots · {place}`
				.. `<font color="#ffffff">{UiText.number(score)}</font>`,
			pick(15, 12)
		)
		facts.TextColor3 = colors.dim
		facts.Position = UDim2.fromOffset(pad, pick(46, 28))
		facts.Size = UDim2.new(1, -pad - pick(110, 86), 0, pick(20, 16))
		if mine == "Leader" or mine == "Officer" then
			local invite = smallButton(panel, "Invite", "Main", pick(36, 32), pick(16, 13))
			invite.Position = UDim2.new(1, -pad, 0, top / 2)
			invite.Activated:Connect(function()
				isInviting = true
				render()
			end)
		end
		line(panel, top - 1, 1)
		local head = pick(28, 18)
		for at, title in { "PILOT", "SCORE THIS WEEK" } do
			local label = text(panel, title, pick(13, 12), fonts.title)
			label.TextColor3 = colors.dim
			label.Position = UDim2.fromOffset(pick(60, 43), top)
			label.Size = UDim2.new(1, -pick(60, 43) - pad - ShopUi.tall(34) - 8, 0, head)
			label.TextXAlignment = if at == 1 then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
		end
		-- Rows and the foot leave a little room around the buttons in them.
		local tall, foot = math.max(pick(50, 39), ShopUi.tall(0) + 4), math.max(pick(54, 44), ShopUi.tall(0) + 4)
		local isOpen = false
		for _, pilot in pilots do
			isOpen = isOpen or (pilot.user == managed and #Clans.actions(mine, pilot.role) > 0)
		end
		-- The pilot whose buttons were open may have left, or changed role.
		if not isOpen then
			managed = nil
		end
		local list, bottom = listAt(top + head, (#pilots + if isOpen then 1 else 0) * tall, foot)
		local y = 0
		for at, pilot in pilots do
			local actions = Clans.actions(mine, pilot.role)
			local isManaged = pilot.user == managed and #actions > 0
			local row = line(list, y, tall, isManaged)
			y += tall
			face(row, pilot.user, pilot.name, pilot.online)
			local role = words(row, pick(60, 43), pick(180, 130), UiText.escape(pilot.name), string.upper(pilot.role))
			role.FontFace = fonts.title
			role.TextColor3 = if pilot.role == "Leader"
				then colors.head
				elseif pilot.role == "Officer" then colors.bone
				else colors.dim
			local points = text(row, UiText.number(pilot.score), pick(15, 13), fonts.number)
			points.AnchorPoint = Vector2.new(1, 0)
			-- Left of the button that opens a row, which is at least a thumb wide on touch.
			points.Position = UDim2.new(1, -pad - ShopUi.tall(34) - 8, 0, 0)
			points.Size = UDim2.new(0, 120, 1, 0)
			points.TextXAlignment = Enum.TextXAlignment.Right
			if #actions > 0 then
				local more = smallButton(row, if isManaged then "▲" else "▼", "Plain", pick(34, 30), 14)
				more.Position = UDim2.new(1, -pad, 0.5, 0)
				more.Size = UDim2.fromOffset(ShopUi.tall(34), ShopUi.tall(pick(34, 30)))
				-- The whole line opens the buttons, so a thumb can't miss.
				local hit = Instance.new("TextButton")
				hit.BackgroundTransparency = 1
				hit.Text = ""
				hit.Size = UDim2.fromScale(1, 1)
				hit.ZIndex = 3
				hit.Parent = row
				hit.Activated:Connect(function()
					managed = if isManaged then nil else pilot.user
					render()
					-- On a low screen the buttons can open below the edge of the list.
					local fresh = panel:FindFirstChild("List")
					if not isManaged and fresh and fresh:IsA("ScrollingFrame") then
						local low = at * tall + tall - fresh.Size.Y.Offset
						fresh.CanvasPosition = Vector2.new(0, math.max(fresh.CanvasPosition.Y, low * TvScale.now()))
					end
				end)
			end
			if isManaged then
				local choices = line(list, y, tall, true)
				y += tall
				local gap = pick(12, 8)
				local share = 1 / #actions
				for column, action in actions do
					local key = `{action}{pilot.user}`
					local title = if NEEDS_SURE[action]
						then askSure(key, ACTION_NAMES[action])
						else ACTION_NAMES[action]
					local button = if action == "kick"
						then redButton(choices, title, pick(34, 31), pick(15, 12))
						else smallButton(choices, title, "Plain", pick(34, 31), pick(15, 12))
					button.AnchorPoint = Vector2.new(0, 0.5)
					local width = -(2 * pad - gap) * share - gap
					button.Position = UDim2.new((column - 1) * share, pad + (column - 1) * (width + gap), 0.5, 0)
					button.Size = UDim2.new(share, width, 0, ShopUi.tall(pick(34, 31)))
					button.Activated:Connect(function()
						if not NEEDS_SURE[action] or isSure(key) then
							managed = nil
							act(action, pilot.user)
						end
					end)
				end
			end
		end
		-- A leader can't walk away from their pilots, so they close the clan instead.
		local closes = mine == "Leader" and #pilots > 1
		local leaveAction = if closes then "disband" else "leave"
		local leave = redButton(
			panel,
			askSure(leaveAction, if closes then "Close clan" else "Leave clan"),
			pick(34, 32),
			pick(15, 12)
		)
		leave.Position = UDim2.new(1, -pad, 0, bottom + foot / 2)
		leave.Activated:Connect(function()
			if isSure(leaveAction) then
				act(leaveAction)
			end
		end)
		footText(bottom, foot, pad, leave.Size.X.Offset + 2 * pad, "Match scores add up for the clan")
		return bottom + foot
	end

	local function invitePage(): number
		local _, top = strip("Invite pilots in this server")
		local others: { Player } = {}
		for _, other in Players:GetPlayers() do
			if other ~= player then
				table.insert(others, other)
			end
		end
		table.sort(others, function(one: Player, two: Player)
			return string.lower(one.DisplayName) < string.lower(two.DisplayName)
		end)
		local tall, foot, pad =
			math.max(pick(50, 39), ShopUi.tall(0) + 4), math.max(pick(54, 44), ShopUi.tall(0) + 4), pick(14, 9)
		local list, bottom = listAt(top, math.max(#others, 1) * tall, foot)
		if #others == 0 then
			local empty = text(line(list, 0, tall), "Nobody else is here right now", pick(15, 12))
			empty.TextColor3 = colors.dim
			empty.Position, empty.Size = UDim2.fromOffset(pad, 0), UDim2.new(1, -2 * pad, 1, 0)
		end
		for at, other in others do
			local row = line(list, (at - 1) * tall, tall)
			face(row, other.UserId, other.DisplayName)
			local clone = other:GetAttribute("Clone")
			words(
				row,
				pick(60, 43),
				pick(170, 130),
				UiText.escape(other.DisplayName),
				if typeof(clone) == "number" then `Clone #{clone}` else ""
			)
			local theirs = other:GetAttribute("ClanTag")
			local untilThen = sent[other.UserId]
			if typeof(theirs) == "string" or (untilThen and untilThen > now()) then
				local state = text(row, "", pick(15, 12))
				state.TextColor3 = colors.dim
				state.AnchorPoint = Vector2.new(1, 0)
				state.Position, state.Size = UDim2.new(1, -pad, 0, 0), UDim2.new(0, 160, 1, 0)
				state.TextXAlignment = Enum.TextXAlignment.Right
				if typeof(theirs) == "string" then
					state.Text = `In {tagText(theirs)}`
				else
					clocks[state] = function()
						return `Invited, <font color="#ffffff">{UiText.clock(untilThen - now())}</font> left`
					end
				end
			else
				local invite = smallButton(row, "Invite", "Main", pick(34, 31), pick(15, 12))
				invite.Position = UDim2.new(1, -pad, 0.5, 0)
				invite.Activated:Connect(function()
					if sent[other.UserId] and sent[other.UserId] > now() then
						return
					end
					-- Shows as invited right away, and comes back if the server says no.
					sent[other.UserId] = now() + Clans.INVITE_SECONDS
					render()
					local ok, problem = ClanLink.ask("invite", other.UserId)
					if not ok then
						sent[other.UserId] = nil
						say(problem)
						render()
					end
				end)
			end
		end
		local back = smallButton(panel, "Back", "Plain", pick(34, 32), pick(15, 12))
		back.AnchorPoint = Vector2.new(0, 0.5)
		back.Position = UDim2.fromOffset(pad, bottom + foot / 2)
		back.Activated:Connect(function()
			isInviting = false
			render()
		end)
		footText(bottom, foot, back.Size.X.Offset + 2 * pad, pad, "They have 2 minutes to join")
		return bottom + foot
	end

	local function field(
		title: string,
		hint: string,
		limit: number,
		value: string,
		x: UDim,
		width: UDim,
		y: number,
		changed: (string) -> string
	)
		local label = text(panel, string.upper(title), pick(14, 12), fonts.title)
		label.Position = UDim2.new(x, UDim.new(0, y))
		label.Size = UDim2.new(width, UDim.new(0, pick(20, 16)))
		local count = text(panel, "", pick(14, 12), fonts.number)
		count.TextColor3 = colors.dim
		count.TextXAlignment = Enum.TextXAlignment.Right
		count.Position, count.Size = label.Position, label.Size
		local box = Instance.new("TextBox")
		box.Position = UDim2.new(x, UDim.new(0, y + pick(22, 17)))
		box.Size = UDim2.new(width, UDim.new(0, pick(46, 36)))
		box.BackgroundColor3 = colors.well
		box.BorderSizePixel = 0
		box.FontFace = fonts.body
		box.TextSize = ShopUi.text(pick(20, 16))
		box.TextColor3 = colors.bone
		box.PlaceholderText = hint
		box.PlaceholderColor3 = Color3.fromHex("#7c8693")
		box.ClearTextOnFocus = false
		box.TextXAlignment = Enum.TextXAlignment.Left
		box.ClipsDescendants = true
		box.Text = value
		ShopUi.stroke(box)
		ShopUi.pad(box, 10, 0)
		local function show()
			local clean = changed(box.Text)
			if box.Text ~= clean then
				box.Text = clean
			end
			count.Text = `{#clean}/{limit}`
		end
		box:GetPropertyChangedSignal("Text"):Connect(show)
		show()
		box.Parent = panel
	end

	-- The price on the button that starts a clan, or why there is none yet.
	local function clanPrice(): (number?, string)
		local offer = Products.offers("Clan", "")[1]
		local price = offer and RobuxPrices.get(offer.product)
		if price then
			return price, `Start clan  {ROBUX} {UiText.number(price)}`
		end
		local why = RobuxPrices.without(offer and offer.product)
		return nil, string.sub(why, 1, 1) .. string.lower(string.sub(why, 2))
	end
	local drawnPrice: string? = nil

	local function startPage(): number
		local _, top = strip("Start a clan")
		local pad = pick(18, 10)
		local y = top + pad
		-- Three quarters for the name, one for the tag, and a gap between them.
		local gap = pick(12, 8)
		field(
			"Clan name",
			"Grim Reapers",
			Clans.NAME_LENGTH.max,
			typedName,
			UDim.new(0, pad),
			UDim.new(0.75, -pad - gap / 2),
			y,
			function(value)
				typedName = string.sub(value, 1, Clans.NAME_LENGTH.max)
				return typedName
			end
		)
		field(
			"Tag",
			"GRIM",
			Clans.TAG_LENGTH.max,
			typedTag,
			UDim.new(0.75, gap / 2),
			UDim.new(0.25, -pad - gap / 2),
			y,
			function(value)
				-- Other signs go first, so a pasted "GR-IM" still gives four letters.
				local letters = string.gsub(string.upper(value), "[^A-Z0-9]", "")
				typedTag = string.sub(letters, 1, Clans.TAG_LENGTH.max)
				return typedTag
			end
		)
		y += pick(22 + 46, 17 + 36) + pick(14, 8)
		for _, fact in
			{
				"Your pilots wear the tag over their heads",
				`Up to {Clans.MAX_MEMBERS} pilots, and {Clans.MAX_OFFICERS} of them can be officers`,
				"Every match score counts on the weekly Top clans list",
			}
		do
			local label = text(panel, `•  {fact}`, pick(16, 13))
			label.Position = UDim2.fromOffset(pad, y)
			label.Size = UDim2.new(1, -2 * pad, 0, pick(25, 18))
			y += pick(25, 18)
		end
		y += pick(14, 8)
		local credits = player:GetAttribute("ClanCredits")
		local isPaid = typeof(credits) == "number" and credits > 0
		local price, priceWords = clanPrice()
		drawnPrice = priceWords
		local button = ShopUi.button(panel, "")
		button.Position = UDim2.fromOffset(pad, y)
		button.Size = UDim2.new(1, -2 * pad, 0, ShopUi.tall(pick(56, 42)))
		button.TextSize = ShopUi.text(pick(22, 17))
		if isBusy or isBuying then
			button.Text = "One moment"
			ShopUi.tint(button, "Off")
		elseif isPaid then
			-- Already bought, so it no longer spends anything.
			button.Text = "Start clan"
			ShopUi.tint(button, "Main")
		elseif price then
			button.Text = priceWords
			ShopUi.tintBuy(button)
		else
			button.Text = priceWords
			ShopUi.tint(button, "Off")
		end
		button.Activated:Connect(function()
			if isPaid or price then
				startClan()
			end
		end)
		y += ShopUi.tall(pick(56, 42)) + pick(6, 3)
		local foot = pick(44, 34)
		local usual = if isPaid
			then "Paid. Pick a name and a tag nobody has yet."
			else "Joining a clan is free. A leader or officer has to invite you."
		local label = footText(y, foot, pad, pad, usual)
		label.TextXAlignment = Enum.TextXAlignment.Center
		return y + foot
	end

	local function boardPage(): number
		local bar, top = strip("This week")
		local pad = pick(14, 9)
		local resets = text(bar, "", pick(15, 12), fonts.title)
		resets.TextColor3 = colors.head
		resets.AnchorPoint = Vector2.new(1, 0)
		resets.Position, resets.Size = UDim2.new(1, -pad, 0, 0), UDim2.fromScale(0.5, 1)
		resets.TextXAlignment = Enum.TextXAlignment.Right
		clocks[resets] = function()
			return `RESETS IN {string.upper(UiText.days(Archive.weekLeft(now())))}`
		end
		local tall = pick(50, 39)
		local rows = board or {}
		local own = info and info.clan
		local ownScore = if info then info.score else 0
		local isListed = false
		for _, row in rows do
			isListed = isListed or (own ~= nil and row.id == own.id)
		end
		local function put(parent: Instance, y: number, row: Clans.BoardRow, rank: string)
			local holder = line(parent, y, tall, own ~= nil and row.id == own.id)
			local size = pick(34, 26)
			local badge = text(holder, rank, pick(18, 13), fonts.title)
			badge.AnchorPoint = Vector2.new(0, 0.5)
			badge.Position, badge.Size = UDim2.new(0, pad, 0.5, 0), UDim2.fromOffset(size, size)
			badge.BackgroundTransparency = 0
			badge.BackgroundColor3 = if row.rank == 1
				then colors.scrap
				elseif row.rank == 2 then SILVER
				elseif row.rank == 3 then BRONZE
				else colors.line
			badge.TextColor3 = if row.rank >= 1 and row.rank <= 3 then colors.ink else colors.bone
			badge.TextXAlignment = Enum.TextXAlignment.Center
			words(
				holder,
				pick(60, 43),
				pick(150, 110),
				`{UiText.escape(row.name)} {tagText(row.tag)}`,
				`{row.size}/{Clans.MAX_MEMBERS} pilots`
			)
			local points = text(holder, UiText.number(row.score), pick(15, 13), fonts.number)
			points.AnchorPoint = Vector2.new(1, 0)
			points.Position, points.Size = UDim2.new(1, -pad, 0, 0), UDim2.new(0, 140, 1, 0)
			points.TextXAlignment = Enum.TextXAlignment.Right
		end
		-- A clan further down than the board goes still sees itself, under the list.
		local foot = if own and not isListed then tall else 0
		-- An empty list already says that it can't be reached.
		local isProblem = os.clock() < noteUntil and not (isBoardLost and #rows == 0)
		if isProblem then
			foot += pick(36, 28)
		end
		local list, bottom = listAt(top, math.max(#rows, 1) * tall, foot)
		if #rows == 0 then
			local emptyText = if board
				then "No clan has scored yet this week"
				elseif isBoardLost then "The list can't be reached right now"
				else "Loading"
			local empty = text(line(list, 0, tall), emptyText, pick(15, 12))
			empty.TextColor3 = colors.dim
			empty.Position, empty.Size = UDim2.fromOffset(pad, 0), UDim2.new(1, -2 * pad, 1, 0)
		end
		for at, row in rows do
			put(list, (at - 1) * tall, row, tostring(row.rank))
		end
		if own and not isListed then
			put(panel, bottom, {
				rank = 0,
				id = own.id,
				name = own.name,
				tag = own.tag,
				score = ownScore,
				size = Clans.size(own),
			}, "-")
		end
		if isProblem then
			footText(bottom + foot - pick(36, 28), pick(36, 28), pad, pad, "")
		end
		return bottom + foot
	end

	local function invitesPage(): number
		local _, top = strip("Clan invites")
		local open = ClanLink.invites()
		local tall, pad = pick(74, 52), pick(14, 9)
		-- Room around the button in the foot.
		local foot = math.max(pick(46, 38), ShopUi.tall(0) + 4)
		local list, bottom = listAt(top, math.max(#open, 1) * tall, foot)
		if #open == 0 then
			local empty = text(line(list, 0, tall), "No invites right now", pick(15, 12))
			empty.TextColor3 = colors.dim
			empty.Position, empty.Size = UDim2.fromOffset(pad, 0), UDim2.new(1, -2 * pad, 1, 0)
		end
		for at, invite in open do
			local row = line(list, (at - 1) * tall, tall)
			local join = smallButton(row, "Join", "Main", pick(36, 32), pick(16, 13))
			join.Position = UDim2.new(1, -pad, 0.5, 0)
			local no = smallButton(row, "No", "Plain", pick(36, 32), pick(16, 13))
			no.Position = UDim2.new(1, -pad - join.Size.X.Offset - 8, 0.5, 0)
			local right = 2 * pad + join.Size.X.Offset + no.Size.X.Offset + 8
			local name =
				text(row, `{UiText.escape(string.upper(invite.name))} {tagText(invite.tag)}`, pick(15, 13), fonts.title)
			name.AnchorPoint = Vector2.new(0, 1)
			name.Position = UDim2.new(0, pad, 0.5, 3)
			name.Size = UDim2.new(1, -pad - right, 0, pick(28, 20))
			local detail = text(row, "", pick(14, 12))
			detail.TextColor3 = colors.dim
			detail.Position = UDim2.new(0, pad, 0.5, 3)
			detail.Size = UDim2.new(1, -pad - right, 0, pick(20, 15))
			clocks[detail] = function()
				local clock = UiText.clock(invite.expires - now())
				-- The time comes first, because a long name of a pilot takes the whole line on a phone.
				return `<font color="#ffffff">{clock}</font> left · {UiText.escape(invite.from)} invited you · `
					.. `{invite.size}/{Clans.MAX_MEMBERS} pilots`
			end
			local function answer(accept: boolean)
				if isBusy then
					return
				end
				isBusy = true
				if accept then
					join.Text = "Joining"
					ShopUi.tint(join, "Off")
				end
				local problem = ClanLink.answer(invite.clan, accept)
				isBusy = false
				if problem then
					-- The server takes an invite back once it was answered.
					ClanLink.drop(invite.clan)
					say(problem)
				elseif accept then
					tab, isInviting = TABS[1], false
				end
				load(accept)
				render()
			end
			join.Activated:Connect(function()
				answer(true)
			end)
			no.Activated:Connect(function()
				answer(false)
			end)
		end
		local hasClan = player:GetAttribute("ClanId") ~= nil
		local usual = "You can be in one clan at a time."
		local label = footText(bottom, foot, pad, if hasClan then pad else pick(150, 120), usual)
		label.TextTruncate = Enum.TextTruncate.AtEnd
		if not hasClan then
			local start = smallButton(panel, "Start a clan", "Plain", pick(34, 30), pick(15, 12))
			start.Position = UDim2.new(1, -pad, 0, bottom + foot / 2)
			start.Activated:Connect(function()
				tab = TABS[1]
				render()
			end)
		end
		return bottom + foot
	end

	local function loadingPage(): number
		local tall = pick(80, 60)
		local isProblem = os.clock() < noteUntil
		local pad = pick(14, 9)
		footText(0, tall, pad, if isProblem then pick(130, 110) else pad, "Loading your clan")
		if isProblem then
			local again = smallButton(panel, "Try again", "Plain", pick(36, 32), pick(15, 12))
			again.Position = UDim2.new(1, -pad, 0, tall / 2)
			again.Activated:Connect(function()
				noteUntil = 0
				load(true)
			end)
		end
		return tall
	end

	-- Draws the open tab from scratch. Typing doesn't come through here, so a text box keeps its cursor.
	function render()
		if not menu.isShown() then
			return
		end
		-- Drawing replaces the buttons, and a press only counts if it ends on the button it began on.
		isLate = os.clock() - pressedAt < LONGEST_PRESS
		if isLate then
			return
		end
		local list = panel:FindFirstChild("List")
		local scrolled = if list and list:IsA("ScrollingFrame") then list.CanvasPosition else Vector2.zero
		local wasOn = panel:GetAttribute("Page")
		for _, child in panel:GetChildren() do
			if child:IsA("GuiObject") then
				child:Destroy()
			end
		end
		table.clear(clocks)
		local clan = info and info.clan
		local hasClan = player:GetAttribute("ClanId") ~= nil
		local page: string
		local tall: number
		if tab == TABS[2] then
			page = "Board"
			tall = boardPage()
		elseif tab == TABS[3] then
			page = "Invites"
			tall = invitesPage()
		elseif not hasClan then
			page = "Start"
			tall = startPage()
		elseif not info or not clan then
			page = "Loading"
			tall = loadingPage()
		elseif isInviting then
			page = "Invite"
			tall = invitePage()
		else
			page = "Roster"
			tall = rosterPage(clan, info.pilots, info.score)
		end
		local width = if page == "Start" then pick(560, 500) else pick(640, 520)
		local margin = pick(16, 8)
		local top = pick(14, 8)
		local size = TvScale.size(body)
		local isWide = size.X > size.Y + ShopUi.HEADER_HEIGHT
		local most = if isWide then math.floor(size.X * PANEL_SHARE) else size.X - 2 * margin
		width = math.min(width, most)
		panel.Size = UDim2.fromOffset(width, tall)
		local room = size.Y - 2 * top
		local isLong = tall > room
		sheet.Visible = isLong
		if isLong then
			sheet.Position = UDim2.new(1, EDGE - margin, 0, top - EDGE)
			sheet.Size = UDim2.fromOffset(width + 2 * EDGE, room + 2 * EDGE)
			sheet.CanvasSize = UDim2.fromOffset(0, tall + 2 * EDGE)
			panel.Position = UDim2.new(1, -EDGE, 0, EDGE)
			panel.Parent = sheet
		else
			panel.Position = UDim2.new(1, -margin, 0, top)
			panel.Parent = body
		end
		if wasOn ~= page then
			sheet.CanvasPosition = Vector2.zero
		end
		panel:SetAttribute("Page", page)
		local fresh = panel:FindFirstChild("List")
		if fresh and fresh:IsA("ScrollingFrame") and wasOn == page then
			fresh.CanvasPosition = scrolled
		end
		for label, read in clocks do
			label.Text = read()
		end
		local hasInvite = #ClanLink.invites() > 0
		for name, button in tabs do
			ShopUi.pickTab(button, name == tab)
			ShopUi.markNew(button, name == TABS[3] and tab ~= name and hasInvite)
		end
		podium.show(if page == "Board" then board or {} else {}, panel.Size.X.Offset + margin, pick(22, 14))
	end

	local function open()
		menu.show()
		managed = nil
		render()
		load()
	end
	local function go(name: string)
		if name ~= tab or isInviting then
			tab, isInviting, managed = name, false, nil
			render()
			load()
		end
	end
	for _, name in TABS do
		local button = tabs[name]
		button.Activated:Connect(function()
			go(name)
		end)
	end
	Pad.tabs(menu.window.frame, function(step)
		go(TABS[PadPick.step(table.find(TABS, tab) or 1, step, #TABS)])
	end)
	-- A button may be waiting for its second press.
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		if menu.isShown() then
			render()
		end
	end)
	UserInputService.InputBegan:Connect(function(input, taken)
		local at = table.find(TAB_KEYS, input.KeyCode)
		if at and not taken and menu.isShown() then
			go(TABS[at])
		end
	end)
	local function isPress(input: InputObject): boolean
		return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
	end
	UserInputService.InputBegan:Connect(function(input)
		if isPress(input) then
			pressedAt = os.clock()
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if isPress(input) then
			pressedAt = -math.huge
			if isLate then
				-- After the button has had its press.
				task.defer(render)
			end
		end
	end)
	menu.toggle.Activated:Connect(open)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)
	-- A controller's B leaves the invite page, or closes a pilot's buttons, before it closes the window.
	Pad.steps(menu.window.frame, function()
		if tab ~= TABS[1] or not (isInviting or managed) then
			return false
		end
		if isInviting then
			isInviting = false
		else
			managed = nil
		end
		render()
		return true
	end)
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(render)

	-- The server changes these when the player joins, leaves, is removed or gets another role.
	for _, name in { "ClanId", "ClanRole" } do
		player:GetAttributeChangedSignal(name):Connect(function()
			if player:GetAttribute("ClanId") == nil then
				info, isInviting, managed = nil, false, nil
			end
			infoAt = -math.huge
			render()
			if menu.isShown() then
				load()
			end
		end)
	end
	player:GetAttributeChangedSignal("ClanCredits"):Connect(function()
		local credits = player:GetAttribute("ClanCredits")
		if isBuying and typeof(credits) == "number" and credits > 0 then
			isBuying = false
			startClan()
		else
			render()
		end
	end)
	-- Closing Roblox's window without paying brings the button back.
	game:GetService("MarketplaceService").PromptProductPurchaseFinished:Connect(function(_, _, isPurchased)
		if isBuying and not isPurchased then
			isBuying = false
			render()
		end
	end)
	ClanLink.invitesChanged:Connect(function()
		if tab == TABS[3] or menu.isShown() then
			render()
		end
	end)

	-- Moves the view closer and sideways, so the pilot stands in the free part of the screen and not behind the panel. On
	-- an upright phone it turns up instead, which works under a dock's roof too.
	local slide, closeness, tilt = 0, 0, 0
	-- Roblox's camera keeps its angle from one frame to the next, so a turn would add up. This is the angle without it, and
	-- it goes back before Roblox reads it.
	local straight: CFrame? = nil
	RunService:BindToRenderStep("ClanViewBack", Enum.RenderPriority.First.Value, function()
		local camera, angle = workspace.CurrentCamera, straight
		straight = nil
		if angle and camera and camera.CameraType ~= Enum.CameraType.Scriptable then
			camera.CFrame = angle + camera.CFrame.Position
		end
	end)
	-- How near and far the view may be, kept while the window closes.
	local near, far = NEAR, FAR
	local solid = RaycastParams.new()
	solid.RespectCanCollide = true
	RunService:BindToRenderStep("ClanView", Enum.RenderPriority.Camera.Value + 1, function(step: number)
		local camera, character = workspace.CurrentCamera, player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if
			not camera
			or not character
			or camera.CameraSubject ~= humanoid
			or camera.CameraType == Enum.CameraType.Scriptable
		then
			slide, closeness, tilt = 0, 0, 0
			return
		end
		local isShown = menu.isShown()
		local screen = camera.ViewportSize
		-- An upright phone has no free part beside the panel, but there is one below it.
		local isUpright = screen.X <= screen.Y
		local free: PilotFrame.Box? = nil
		if isShown and isUpright then
			local bottom = panel.AbsolutePosition.Y + panel.AbsoluteSize.Y + GuiService:GetGuiInset().Y
			if screen.Y - bottom >= LEAST_BELOW then
				free = { x = 0, y = bottom, width = screen.X, height = screen.Y - bottom }
			end
		end
		local goal = if not isShown or isUpright
			then 0.5
			elseif tab == TABS[2] then STAND_BEHIND
			else panel.AbsolutePosition.X / 2 / screen.X
		local share = 1 - math.exp(-SLIDE_RATE * step)
		slide += (0.5 - goal - slide) * share
		closeness += ((if isShown then 1 else 0) - closeness) * share
		if closeness < 0.002 and math.abs(slide) < 0.002 and math.abs(tilt) < 0.002 then
			return
		end
		solid.FilterDescendantsInstances = { character }
		-- How far the view can go that way before something is in it.
		local function reach(from: Vector3, way: Vector3, length: number): number
			local hit = workspace:Raycast(from, way * (length + WALL_GAP), solid)
			return if hit then math.max(hit.Distance - WALL_GAP, 0) else length
		end
		-- After a round the camera is still as far out as it was for the mech, with other mechs in between.
		local middle, back = camera.Focus.Position, -camera.CFrame.LookVector
		local away = (camera.CFrame.Position - middle).Magnitude
		local halfTall = math.tan(math.rad(camera.FieldOfView / 2))
		local down = math.asin(math.clamp(back.Y, -1, 1))
		local root = humanoid and humanoid.RootPart
		local focus = if root then middle.Y - root.Position.Y else 0
		if free then
			local fits = PilotFrame.away(free, screen.Y, halfTall, down, focus, NEAR, FAR_BELOW)
			near, far = fits, fits
		elseif isShown then
			near, far = NEAR, FAR
		end
		local wanted = away + (math.clamp(away, near, far) - away) * closeness
		local distance = reach(middle, back, wanted)
		local halfWide = halfTall * screen.X / screen.Y
		local shift = 2 * slide * halfWide * distance
		local side = camera.CFrame.RightVector * math.sign(shift)
		local spot = middle + back * distance
		spot += side * reach(spot, side, math.abs(shift))
		local turn = if free then PilotFrame.tilt(free, screen.Y, halfTall, math.max(distance, 1), down, focus) else 0
		tilt += (turn - tilt) * share
		straight = camera.CFrame.Rotation
		camera.CFrame = camera.CFrame.Rotation * CFrame.Angles(tilt, 0, 0) + spot
		if away < NEAR and isShown then
			-- Roblox hides the pilot when the player has zoomed all the way in.
			for _, item in character:GetDescendants() do
				if item:IsA("BasePart") or item:IsA("Decal") then
					item.LocalTransparencyModifier = 0
				end
			end
		end
	end)

	-- Shows the tag being typed over the player's own head. Only they see it, and it goes when they leave the page.
	local shownOver: TextLabel? = nil
	local function overHead(clan: unknown): string
		local clone, title = player:GetAttribute("Clone"), player:GetAttribute("Title")
		return PilotTagText.write(
			player.DisplayName,
			if typeof(clone) == "number" then clone else nil,
			if typeof(title) == "string" then title else nil,
			if typeof(clan) == "string" and clan ~= "" then clan else nil
		)
	end
	local function preview()
		local character = player.Character
		local head = character and character:FindFirstChild("Head")
		local holder = head and head:FindFirstChild("PilotTag")
		local found = holder and holder:FindFirstChild("Label")
		local label = if found and found:IsA("TextLabel") then found else nil
		local isTyping = menu.isShown() and panel:GetAttribute("Page") == "Start" and typedTag ~= ""
		if shownOver and (shownOver ~= label or not isTyping) then
			shownOver.Text = overHead(player:GetAttribute("ClanTag"))
			shownOver = nil
		end
		if label and isTyping then
			label.Text = overHead(typedTag)
			shownOver = label
		end
	end

	task.spawn(ClanLink.start)
	task.spawn(ClanAlert.start, `#{TAG_COLOR}`, function()
		tab, isInviting = TABS[1], false
		infoAt = -math.huge
		open()
	end)
	local wasNoted, wasSure, invitesShown, othersShown = false, false, 0, 0
	while true do
		menu.update(true)
		toggleDot.Visible = #ClanLink.invites() > 0
		preview()
		if menu.isShown() then
			for label, read in clocks do
				label.Text = read()
			end
			-- Draws again when a problem or a second tap runs out, an invite ends, or someone comes or goes.
			local isNoted, isWaiting = os.clock() < noteUntil, sure ~= "" and os.clock() < sureUntil
			local invites, others = #ClanLink.invites(), #Players:GetPlayers()
			local isTyping = UserInputService:GetFocusedTextBox() ~= nil
			local _, priceWords = clanPrice()
			local hasChanged = (drawnPrice ~= nil and priceWords ~= drawnPrice)
				or isNoted ~= wasNoted
				or isWaiting ~= wasSure
				or invites ~= invitesShown
				or others ~= othersShown
				or isLate
			if hasChanged and not isTyping then
				wasNoted, wasSure, invitesShown, othersShown = isNoted, isWaiting, invites, others
				render()
			end
			if not isBusy and os.clock() - infoAt > KEEP_INFO and not isTyping then
				task.spawn(load, false)
			end
		end
		task.wait(REFRESH_EVERY)
	end
end

return ClanScreen
