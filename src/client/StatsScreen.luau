--!strict
-- The Stats window: the player's own totals, everyone in this server, and one page for any pilot with the mech they
-- use now standing in the hangar. Built to the frames in docs/screens/stats. It is only to look at.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local BuildSummary = require(Shared:WaitForChild("BuildSummary"))
local Brackets = require(Shared:WaitForChild("Brackets"))
local ColumnFit = require(Shared:WaitForChild("ColumnFit"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local PilotStats = require(Shared:WaitForChild("PilotStats"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local StatsLink = require(script.Parent:WaitForChild("StatsLink"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local StatsScreen = {}

local REFRESH_EVERY = 0.2
local MINE, HERE = "My stats", "Players here"
local TABS = { MINE, HERE }
local TAB_KEYS = { Enum.KeyCode.One, Enum.KeyCode.Two }
-- The color [TAG] has over a pilot's head, and the one of a title there. See PilotTagText.
local TAG_COLOR, TITLE_COLOR = "7FE0FF", "F0BE28"
-- The clan tag on the white row, where the light blue can't be read.
local TAG_ON_WHITE = "0B5A73"
-- Screens lower or narrower than this get the phone's sizes, in pixels.
local SHORT, NARROW = 500, 700
-- The room between the window's name and its tabs, and what the close button takes at the right.
local TITLE_GAP, CLOSE_WIDTH = ShopUi.pick(16, 10), 60
-- What the server said is asked for again after this many seconds.
local KEEP = 20
-- And after this many when it failed.
local RETRY = 5
-- On an upright phone: the share of the height for the mech, and for the numbers under it.
local STAND_SHARE, STATS_SHARE = 0.32, 0.4
local FAILED = "That didn't work. Try again in a minute."

local colors, fonts = ShopUi.colors, ShopUi.fonts

-- `look` is the build as text, so the same mech isn't made again each time its numbers are read.
type Kept = { at: number, file: PilotStats.File, look: string }
type ListColumn = ColumnFit.Column & { name: string, read: (PilotStats.Line) -> string }

-- A line of text at a fixed place that never wraps.
local function text(parent: Instance, content: string, size: number, font: Font?): TextLabel
	local label = ShopUi.label(parent, content, size, font)
	label.RichText = true
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	return label
end

local function box(parent: Instance, x: number, y: number, width: UDim, tall: number, color: Color3?): Frame
	local frame = Instance.new("Frame")
	frame.Position = UDim2.fromOffset(x, y)
	frame.Size = UDim2.new(width, UDim.new(0, tall))
	frame.BorderSizePixel = 0
	frame.BackgroundTransparency = if color then 0 else 1
	frame.BackgroundColor3 = color or colors.plate
	frame.Parent = parent
	return frame
end

local function withClan(name: string, clan: string?, color: string): string
	return UiText.escape(name) .. (if clan then ` {UiText.colored(`[{UiText.escape(clan)}]`, color)}` else "")
end

-- A panel whose content scrolls once it is taller than its room.
local function scrollPanel(parent: Instance): (Frame, ScrollingFrame)
	local panel = ShopUi.panel(parent)
	panel.Active = true
	panel.ClipsDescendants = true
	local scroll = Instance.new("ScrollingFrame")
	scroll.Selectable = false
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Size = UDim2.fromScale(1, 1)
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.ScrollBarThickness = 6
	scroll.ScrollBarImageColor3 = colors.dim
	scroll.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	scroll.Parent = panel
	return panel, scroll
end

local function clear(parent: Instance)
	for _, child in parent:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

-- The three bars in front of the button's word.
local function addBars(button: TextButton)
	local padding = button:FindFirstChildOfClass("UIPadding")
	if padding then
		padding.PaddingLeft = UDim.new(0, 45)
	end
	for at, tall in { 9, 18, 13 } do
		local bar = Instance.new("Frame")
		bar.AnchorPoint = Vector2.new(0, 1)
		bar.Position = UDim2.new(0, -34 + at * 6, 0.5, 9)
		bar.Size = UDim2.fromOffset(4, tall)
		bar.BackgroundColor3 = colors.bone
		bar.BorderSizePixel = 0
		bar.Parent = button
	end
end

-- Everything that hides the player's own pilot, so it doesn't stand inside the mech. Only they see that.
local function hidePilot(hidden: boolean)
	local character = Players.LocalPlayer.Character
	if not character then
		return
	end
	for _, item in character:GetDescendants() do
		if item:IsA("BasePart") or item:IsA("Decal") then
			item.LocalTransparencyModifier = if hidden then 1 else 0
		elseif item.Name == "PilotTag" and item:IsA("BillboardGui") then
			item.Enabled = not hidden
		end
	end
end

function StatsScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Stats", 4, true, true)
	local window, body = menu.window, menu.window.body
	-- The hangar stays clear, and the player can still look around in it.
	window.frame.BackgroundTransparency = 1
	window.frame.Active = false
	menu.panel.Visible = false
	addBars(menu.toggle)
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

	local stage = Instance.new("Frame")
	stage.BackgroundTransparency = 1
	stage.Parent = body
	local stand = ShopUi.stand(stage)
	stand.paint(colors.line)
	-- The name over the mech beside the list, and what the window is waiting for or couldn't do.
	local namePlate = Instance.new("Frame")
	namePlate.AnchorPoint = Vector2.new(0.5, 0)
	namePlate.BackgroundColor3 = colors.steel
	namePlate.BackgroundTransparency = ShopUi.PANEL_FADE
	ShopUi.pad(namePlate, 10, 2)
	local plateList = ShopUi.list(namePlate, 0)
	plateList.HorizontalAlignment = Enum.HorizontalAlignment.Center
	ShopUi.hug(namePlate, plateList, Enum.AutomaticSize.XY)
	namePlate.Parent = body
	local caption, under = text(namePlate, "", 22), text(namePlate, "", 15)
	under.TextColor3 = colors.dim
	for order, label in { caption, under } do
		label.LayoutOrder = order
		label.Size = UDim2.new()
		label.AutomaticSize = Enum.AutomaticSize.XY
	end
	local mechPanel, mechBox = scrollPanel(body)
	local statsPanel, statsBox = scrollPanel(body)
	local listPanel = ShopUi.panel(body)
	listPanel.Active = true
	listPanel.ClipsDescendants = true
	local back = ShopUi.button(body, "◀ Players here")
	back.AnchorPoint = Vector2.new(0, 1)

	local tab = MINE
	-- The pilot whose page is open, and on the list the one whose mech stands beside it.
	local seen: number? = nil
	local picked: number? = nil
	local kept: { [number]: Kept } = {}
	local lines: { PilotStats.Line }? = nil
	local linesAt = -math.huge
	local problem: string? = nil
	-- What is being asked for, so nothing is asked for twice.
	local waiting: { [string]: boolean } = {}
	local failedAt: { [string]: number } = {}
	local render: () -> ()

	local function isSmall(): boolean
		local size = TvScale.size(body)
		return size.Y + ShopUi.HEADER_HEIGHT < SHORT or size.X < NARROW
	end
	local function pick(big: number, small: number): number
		return if isSmall() then small else big
	end
	-- Whose mech and numbers are on the screen.
	local function shownPilot(): number?
		return if tab == MINE then player.UserId else seen or picked
	end

	local function loadPilot(id: number)
		local have = kept[id]
		local key = tostring(id)
		local isFresh = have ~= nil and os.clock() - have.at < KEEP
		if waiting[key] or isFresh or os.clock() - (failedAt[key] or -math.huge) < RETRY then
			return
		end
		waiting[key] = true
		local ok, answer = StatsLink.ask("pilot", id)
		waiting[key] = nil
		if ok and type(answer) == "table" then
			local file = answer :: PilotStats.File
			-- Read like every other build, so an odd one never reaches the 3D view.
			file.build = MechLayout.read(file.build) or {}
			kept[id] = { at = os.clock(), file = file, look = `{id} {HttpService:JSONEncode(file.build)}` }
			problem = nil
		else
			-- Older numbers stay on the screen.
			problem = if type(answer) == "string" then answer else FAILED
			failedAt[key] = os.clock()
		end
		render()
	end

	local function loadLines()
		if waiting.here or os.clock() - linesAt < KEEP or os.clock() - (failedAt.here or -math.huge) < RETRY then
			return
		end
		waiting.here = true
		local ok, answer = StatsLink.ask("here")
		waiting.here = nil
		if ok and type(answer) == "table" then
			linesAt = os.clock()
			problem = nil
			local fresh = answer :: { PilotStats.Line }
			lines = fresh
			local isThere = false
			for _, line in fresh do
				isThere = isThere or line.id == picked
			end
			if not isThere then
				picked = nil
				for _, line in fresh do
					-- The first one who isn't the player, or the player if nobody else is here.
					if not picked or (picked == player.UserId and line.id ~= player.UserId) then
						picked = line.id
					end
				end
			end
		else
			problem = if type(answer) == "string" then answer else FAILED
			failedAt.here = os.clock()
		end
		render()
	end

	-- Asks for whatever the open page needs. Call it again as often as you like.
	local function load()
		if tab == HERE and not seen then
			loadLines()
		end
		local id = shownPilot()
		if id then
			loadPilot(id)
		end
	end

	-- A pilot's picture, over their first letter until it has loaded.
	local function face(parent: Instance, id: number, name: string, x: number, y: UDim, size: number)
		local square = text(parent, string.upper(string.sub(name, 1, 1)), size * 0.46, fonts.title)
		square.RichText = false
		square.AnchorPoint = Vector2.new(0, 0.5)
		square.Position = UDim2.new(UDim.new(0, x), y)
		square.Size = UDim2.fromOffset(size, size)
		square.BackgroundTransparency = 0
		square.BackgroundColor3 = colors.line
		square.TextXAlignment = Enum.TextXAlignment.Center
		local picture = Instance.new("ImageLabel")
		picture.BackgroundTransparency = 1
		picture.Size = UDim2.fromScale(1, 1)
		picture.Image = if id > 0 then `rbxthumb://type=AvatarHeadShot&id={id}&w=100&h=100` else ""
		picture.Parent = square
	end
	local function strip(parent: Instance, words: string): number
		local tall = pick(30, 24)
		local bar = ShopUi.tape(parent, tall)
		local label = text(bar, string.upper(words), pick(15, 12), fonts.title)
		label.TextColor3 = colors.head
		label.Position = UDim2.fromOffset(pick(12, 8), 0)
		label.Size = UDim2.new(1, -pick(24, 16), 1, 0)
		return tall
	end
	-- A name at the left and a number at the right of the same line.
	local function pair(parent: Instance, y: number, tall: number, left: number, name: string, value: string): TextLabel
		local pad, size = pick(12, 8), pick(14, 12)
		local label = text(parent, UiText.escape(name), size)
		label.Position, label.Size = UDim2.fromOffset(left, y), UDim2.new(1, -left - pad - 70, 0, tall)
		local number = text(parent, value, size, fonts.number)
		number.AnchorPoint = Vector2.new(1, 0)
		number.Position, number.Size = UDim2.new(1, -pad, 0, y), UDim2.fromOffset(70, tall)
		number.TextXAlignment = Enum.TextXAlignment.Right
		return label
	end

	-- The panel at the left: the mech's numbers and its parts. Returns how tall it is.
	local function drawMech(build: BuildRules.Build): number
		local pad = pick(12, 8)
		local y = strip(mechBox, "Current mech") + pick(8, 4)
		if #build == 0 then
			local none = text(mechBox, "No mech yet", pick(16, 13))
			none.Position, none.Size = UDim2.fromOffset(pad, y), UDim2.new(1, -2 * pad, 0, 24)
			return y + 24 + pad
		end
		local power = BuildRules.power(build)
		local small = `<font size="{ShopUi.text(pick(13, 11))}" color="#{colors.dim:ToHex()}"> POWER · {string.upper(
			Brackets.of(power)
		)}</font>`
		local top = text(mechBox, UiText.number(power) .. small, pick(30, 18), fonts.number)
		top.Position, top.Size = UDim2.fromOffset(pad, y), UDim2.new(1, -2 * pad, 0, pick(34, 21))
		y += pick(38, 23)
		-- An unfinished mech has no numbers yet.
		if #MechLayout.problems(build) == 0 then
			local summary = BuildSummary.of(build, {})
			for _, line in
				{
					{ "Health", UiText.number(summary.health) },
					{ "Damage a second", PartInfo.number(summary.firepower) },
					{ "Speed", PartInfo.number(summary.speed) },
				}
			do
				pair(mechBox, y, pick(26, 16), pad, line[1], line[2]).TextColor3 = colors.dim
				y += pick(26, 16)
			end
		end
		y += pick(6, 2)
		for _, line in PilotStats.parts(build) do
			local tall = pick(28, 20)
			box(mechBox, pad, y, UDim.new(1, -2 * pad), 1, colors.line)
			local square = pick(10, 8)
			box(mechBox, pad, y + (tall - square) / 2, UDim.new(0, square), square, ShopUi.gradeColor(line.grade))
			pair(mechBox, y, tall, pad + square + 8, line.name, `x{line.count}`)
			y += tall
		end
		return y + pick(8, 4)
	end

	-- The panel at the right: who it is and their totals. Returns how tall it is.
	local function drawStats(file: PilotStats.File): number
		local sheet = file.sheet
		local pad, gap = pick(14, 9), pick(8, 5)
		local tall = pick(78, 46)
		local faceSize = pick(54, 34)
		face(statsBox, file.id, file.name, pad, UDim.new(0, tall / 2), faceSize)
		local badge = pick(64, 48)
		local x, right = pad + faceSize + pick(12, 8), pad + badge + 8
		local name = text(statsBox, withClan(file.name, file.clan, TAG_COLOR), pick(24, 15), fonts.strong)
		name.AnchorPoint = Vector2.new(0, 1)
		name.Position = UDim2.fromOffset(x, tall / 2 + pick(5, 3))
		name.Size = UDim2.new(1, -x - right, 0, pick(30, 20))
		local title = if file.title then `{UiText.colored(UiText.escape(file.title), TITLE_COLOR)} · ` else ""
		local clone = text(statsBox, `{title}Clone #{file.clone}`, pick(14, 12))
		clone.TextColor3 = colors.dim
		clone.Position = UDim2.fromOffset(x, tall / 2 + pick(5, 3))
		clone.Size = UDim2.new(1, -x - right, 0, pick(20, 15))
		local level = box(statsBox, 0, 0, UDim.new(0, badge), pick(50, 34), colors.on)
		level.AnchorPoint = Vector2.new(1, 0.5)
		level.Position = UDim2.new(1, -pad, 0, tall / 2)
		for _, part in
			{
				{ words = "LEVEL", size = pick(13, 12), font = fonts.title, y = 0, share = 0.42 },
				{ words = tostring(sheet.level), size = pick(26, 16), font = fonts.number, y = 0.38, share = 0.6 },
			}
		do
			local label = text(level, part.words, part.size, part.font)
			label.TextColor3 = colors.ink
			label.TextXAlignment = Enum.TextXAlignment.Center
			label.Position, label.Size = UDim2.fromScale(0, part.y), UDim2.fromScale(1, part.share)
		end
		box(statsBox, 0, tall - 1, UDim.new(1, 0), 1, colors.line)

		local y = tall + pad
		local hasFought = sheet.fights > 0
		local function each(total: number): string
			local average = PilotStats.perFight(sheet, total)
			return if average < 100
				then string.format("%.1f a fight", average)
				else `{PilotStats.short(average)} a fight`
		end
		local tiles = {
			{
				"WINS",
				UiText.number(sheet.wins),
				if hasFought
					then `{PilotStats.winRate(sheet)}% of {UiText.number(sheet.fights)} fights`
					else "No fights yet",
			},
			{ "MECHS DESTROYED", UiText.number(sheet.kills), if hasFought then each(sheet.kills) else "No fights yet" },
			{
				"K/D",
				PilotStats.ratio(sheet),
				`Died {UiText.number(sheet.deaths)} {if sheet.deaths == 1 then "time" else "times"}`,
			},
			{
				"DAMAGE DEALT",
				PilotStats.short(sheet.damage),
				if hasFought then each(sheet.damage) else "No fights yet",
			},
		}
		local tileTall, inner = pick(92, 56), pick(10, 6)
		for at, tile in tiles do
			local isRight = at % 2 == 0
			local frame = box(statsBox, 0, 0, UDim.new(0.5, -pad - gap / 2), tileTall, colors.plate)
			frame.Position = UDim2.new(if isRight then 0.5 else 0, if isRight then gap / 2 else pad, 0, y)
			local line = box(frame, 0, tileTall - 2, UDim.new(1, 0), 2, colors.line)
			line.ZIndex = 2
			local head = text(frame, tile[1], pick(13, 12), fonts.title)
			head.TextColor3 = colors.dim
			local big = text(frame, tile[2], pick(32, 20), fonts.number)
			big.TextColor3 = colors.head
			local low = text(frame, tile[3], pick(13, 12))
			low.TextColor3 = colors.dim
			local from = pick(8, 4)
			for index, label in { head, big, low } do
				local high = if index == 1 then pick(18, 14) elseif index == 2 then pick(36, 20) else pick(18, 14)
				label.Position, label.Size = UDim2.fromOffset(inner, from), UDim2.new(1, -2 * inner, 0, high)
				from += high
			end
			if isRight then
				y += tileTall + gap
			end
		end

		y += pick(4, 0)
		local heading = text(statsBox, "HOW THEY WERE DESTROYED", pick(15, 12), fonts.title)
		heading.TextColor3 = colors.head
		heading.Position, heading.Size = UDim2.fromOffset(pad, y), UDim2.new(1, -2 * pad, 0, pick(26, 17))
		y += pick(28, 18)
		local ways = {
			{ name = "GUNS", count = sheet.guns },
			{ name = "RAMMING", count = sheet.rams },
			{ name = "BLADES", count = sheet.blades },
			{ name = "FISTS", count = sheet.fists },
		}
		local most = math.max(sheet.guns, sheet.rams, sheet.blades, sheet.fists)
		local names, counts, rowTall = pick(94, 69), pick(54, 41), pick(26, 17)
		for _, way in ways do
			local label = text(statsBox, way.name, pick(14, 12), fonts.title)
			label.Position, label.Size = UDim2.fromOffset(pad, y), UDim2.fromOffset(names - 6, rowTall)
			local thick = pick(10, 7)
			local track = box(
				statsBox,
				pad + names,
				y + (rowTall - thick) / 2,
				UDim.new(1, -2 * pad - names - counts),
				thick,
				colors.well
			)
			local fill = box(track, 0, 0, UDim.new(UiText.share(way.count, math.max(most, 1)), 0), thick, colors.meter)
			fill.Name = "Fill"
			local number = text(statsBox, UiText.number(way.count), pick(15, 12), fonts.number)
			number.AnchorPoint = Vector2.new(1, 0)
			number.Position, number.Size = UDim2.new(1, -pad, 0, y), UDim2.fromOffset(counts - 6, rowTall)
			number.TextXAlignment = Enum.TextXAlignment.Right
			y += rowTall
		end
		local whose = if file.id == player.UserId then "your" else "their"
		local giants = text(
			statsBox,
			`<font color="#ffffff"><b>{UiText.number(sheet.giants)}</b></font> had at least twice {whose} Power`,
			pick(14, 12)
		)
		giants.TextColor3 = colors.dim
		giants.Position, giants.Size = UDim2.fromOffset(pad, y + 2), UDim2.new(1, -2 * pad, 0, pick(22, 16))
		return y + 2 + pick(22, 16) + pick(12, 6)
	end

	local function goTo(id: number)
		seen, problem = id, nil
		render()
		load()
	end

	-- Everyone in this server. Returns how tall the panel is.
	local function drawList(room: number, width: number): number
		local pad = pick(14, 9)
		local columns: { ListColumn } = {
			{
				name = "LEVEL",
				wide = pick(70, 46),
				read = function(line: PilotStats.Line): string
					return tostring(line.sheet.level)
				end,
			},
			{
				name = "WINS",
				wide = pick(70, 46),
				drop = 2,
				read = function(line: PilotStats.Line): string
					return UiText.number(line.sheet.wins)
				end,
			},
			{
				name = "DESTROYED",
				wide = pick(100, 76),
				drop = 1,
				read = function(line: PilotStats.Line): string
					return UiText.number(line.sheet.kills)
				end,
			},
			{
				name = "K/D",
				wide = pick(70, 44),
				drop = 3,
				read = function(line: PilotStats.Line): string
					return PilotStats.ratio(line.sheet)
				end,
			},
			{
				name = "POWER",
				wide = pick(84, 56),
				read = function(line: PilotStats.Line): string
					return UiText.number(line.power)
				end,
			},
		}
		local seeWide = pick(92, 59)
		local faceSize = pick(34, 26)
		local nameAt, buttonRoom, gap = pad + faceSize + pick(12, 8), pad + seeWide + pick(14, 7), pick(8, 5)
		-- A narrow window has no room for every number, and the names come first.
		columns = ColumnFit.keep(columns, width - nameAt - buttonRoom, pick(200, 90), gap)
		local head = ShopUi.tape(listPanel, pick(30, 24))
		-- Writes one line of cells, from the right. Returns where the free room at the left ends.
		local function cells(
			parent: Instance,
			read: (number) -> string,
			size: number,
			font: Font,
			color: Color3
		): number
			local right = buttonRoom
			for at = #columns, 1, -1 do
				local label = text(parent, read(at), size, font)
				label.TextColor3 = color
				label.AnchorPoint = Vector2.new(1, 0)
				label.Position, label.Size = UDim2.new(1, -right, 0, 0), UDim2.new(0, columns[at].wide, 1, 0)
				label.TextXAlignment = Enum.TextXAlignment.Right
				right += columns[at].wide + gap
			end
			return right
		end
		local headRight = cells(head, function(at)
			return columns[at].name
		end, pick(14, 12), fonts.title, colors.head)
		local pilotHead = text(head, "PILOT", pick(14, 12), fonts.title)
		pilotHead.TextColor3 = colors.head
		pilotHead.Position, pilotHead.Size = UDim2.fromOffset(pad, 0), UDim2.new(1, -pad - headRight, 1, 0)

		local rows = lines or {}
		local rowTall, headTall = math.max(pick(52, 40), ShopUi.tall(0) + 4), pick(30, 24)
		local tall = math.max(#rows, 1) * rowTall
		local shown = math.min(tall, room - headTall)
		local list = Instance.new("ScrollingFrame")
		list.Selectable = false
		list.Name = "List"
		list.BackgroundTransparency = 1
		list.BorderSizePixel = 0
		list.Position, list.Size = UDim2.fromOffset(0, headTall), UDim2.new(1, 0, 0, shown)
		list.CanvasSize = UDim2.fromOffset(0, tall)
		list.ScrollingDirection = Enum.ScrollingDirection.Y
		list.ScrollBarThickness = 6
		list.ScrollBarImageColor3 = colors.dim
		list.Parent = listPanel
		if #rows == 0 then
			local empty = text(list, if problem then UiText.escape(problem) else "Loading...", pick(15, 12))
			empty.TextColor3 = colors.dim
			empty.Position, empty.Size = UDim2.fromOffset(pad, 0), UDim2.new(1, -2 * pad, 0, rowTall)
		end
		for at, line in rows do
			local isMe = line.id == player.UserId
			local ink = if isMe then colors.ink else colors.bone
			local row = Instance.new("TextButton")
			row.Text = ""
			row.AutoButtonColor = false
			row:AddTag(UiSounds.PRESSABLE)
			row.BorderSizePixel = 0
			row.Position, row.Size = UDim2.fromOffset(0, (at - 1) * rowTall), UDim2.new(1, 0, 0, rowTall)
			row.BackgroundColor3 = colors.on
			row.BackgroundTransparency = if isMe then 0 elseif line.id == picked then 0.88 else 1
			row.Parent = list
			box(row, 0, rowTall - 1, UDim.new(1, 0), 1, colors.line)
			local right = cells(row, function(column)
				return columns[column].read(line)
			end, pick(17, 13), fonts.number, ink)
			face(row, line.id, line.name, pad, UDim.new(0.5, 0), faceSize)
			local name =
				text(row, withClan(line.name, line.clan, if isMe then TAG_ON_WHITE else TAG_COLOR), pick(15, 13))
			name.TextColor3 = ink
			name.Position, name.Size = UDim2.fromOffset(nameAt, 0), UDim2.new(1, -nameAt - right, 1, 0)
			if isMe then
				local you = text(row, "YOU", pick(14, 12), fonts.title)
				you.TextColor3 = ink
				you.AnchorPoint = Vector2.new(1, 0)
				you.Position, you.Size = UDim2.new(1, -pad, 0, 0), UDim2.new(0, seeWide, 1, 0)
				you.TextXAlignment = Enum.TextXAlignment.Center
			else
				local see = ShopUi.button(row, "See")
				see.TextSize = ShopUi.text(pick(15, 12))
				see.AnchorPoint = Vector2.new(1, 0.5)
				see.Position, see.Size =
					UDim2.new(1, -pad, 0.5, 0), UDim2.fromOffset(seeWide, ShopUi.tall(pick(34, 30)))
				ShopUi.tint(see, if line.id == picked then "Main" else "Plain")
				see.Activated:Connect(function()
					picked = line.id
					goTo(line.id)
				end)
			end
			-- The rest of the line puts that pilot's mech beside the list.
			row.Activated:Connect(function()
				if picked ~= line.id then
					picked = line.id
					render()
					load()
				end
			end)
		end
		return headTall + shown
	end

	render = function()
		if not menu.isShown() then
			return
		end
		local oldList = listPanel:FindFirstChild("List")
		local scrolled = if oldList and oldList:IsA("ScrollingFrame") then oldList.CanvasPosition else Vector2.zero
		clear(mechBox)
		clear(statsBox)
		clear(listPanel)
		for name, button in tabs do
			ShopUi.pickTab(button, name == tab)
		end
		local size = TvScale.size(body)
		local isUpright = size.X < size.Y
		local isList = tab == HERE and not seen
		local margin, top = pick(16, 8), pick(14, 8)
		local id = shownPilot()
		local file = if id and kept[id] then kept[id].file else nil
		local room = size.Y - top - margin
		back.Visible = tab == HERE and seen ~= nil
		back.TextSize = ShopUi.text(pick(15, 12))
		back.Position, back.Size =
			UDim2.new(0, margin, 1, -margin), UDim2.fromOffset(pick(136, 112), ShopUi.tall(pick(34, 32)))
		local backRoom = if back.Visible then back.Size.Y.Offset + pick(10, 6) else 0

		-- The free part of the screen, where the mech stands: from `left` to `right`, and how tall it is.
		local left, right, standTall = 0, size.X, size.Y
		listPanel.Visible = isList
		mechPanel.Visible, statsPanel.Visible = not isList and file ~= nil, not isList and file ~= nil
		if isList then
			local width = if isUpright then size.X - 2 * margin else math.min(pick(800, 560), size.X * 0.66)
			local from = if isUpright then size.Y * STAND_SHARE else top
			local tall = drawList(size.Y - from - margin, width)
			listPanel.Position, listPanel.Size = UDim2.new(1, -margin - width, 0, from), UDim2.fromOffset(width, tall)
			if isUpright then
				standTall = from
			else
				right = size.X - margin - width
			end
			local fresh = listPanel:FindFirstChild("List")
			if fresh and fresh:IsA("ScrollingFrame") then
				fresh.CanvasPosition = scrolled
			end
		elseif file then
			local mechWide = if isUpright then size.X - 2 * margin else pick(270, 196)
			local statsWide = if isUpright then size.X - 2 * margin else math.min(pick(450, 390), size.X * 0.45)
			local mechTall, statsTall = drawMech(file.build), drawStats(file)
			mechBox.CanvasSize, statsBox.CanvasSize = UDim2.fromOffset(0, mechTall), UDim2.fromOffset(0, statsTall)
			local statsRoom = if isUpright then size.Y * STATS_SHARE else room
			local statsY = if isUpright then size.Y * STAND_SHARE else top
			local statsShown = math.min(statsTall, statsRoom)
			statsPanel.Position = UDim2.fromOffset(size.X - margin - statsWide, statsY)
			statsPanel.Size = UDim2.fromOffset(statsWide, statsShown)
			local mechY = if isUpright then statsY + statsShown + margin else top
			mechPanel.Position = UDim2.fromOffset(margin, mechY)
			mechPanel.Size = UDim2.fromOffset(mechWide, math.min(mechTall, size.Y - mechY - margin - backRoom))
			if isUpright then
				standTall = statsY
			else
				left, right = margin + mechWide, size.X - margin - statsWide
			end
		end
		stage.Position, stage.Size = UDim2.fromOffset(left, 0), UDim2.fromOffset(right - left, standTall)

		-- Words over the mech: whose it is beside the list, or why nothing is there yet.
		caption.TextSize, under.TextSize = ShopUi.text(pick(16, 13)), ShopUi.text(pick(13, 11))
		namePlate.Position = UDim2.fromOffset(math.floor((left + right) / 2), top + 4)
		if file and isList then
			caption.Text = withClan(file.name, file.clan, TAG_COLOR)
			local power = UiText.number(BuildRules.power(file.build))
			under.Text = `Current mech, <font color="#ffffff"><b>{power}</b></font> Power`
		else
			caption.Text = ""
			under.Text = if file then "" elseif problem then UiText.escape(problem) elseif id then "Loading..." else ""
		end
		caption.Visible, under.Visible = caption.Text ~= "", under.Text ~= ""
		namePlate.Visible = caption.Visible or under.Visible
		if file and #MechLayout.problems(file.build) == 0 then
			PartPreview.build(stand.view, kept[file.id].look, file.build)
			stage.Visible = true
		else
			PartPreview.clear(stand.view)
			stage.Visible = false
		end
	end

	local function open(name: string, id: number?)
		tab, seen, problem = name, id, nil
		menu.show()
		render()
		load()
	end
	for _, name in TABS do
		local button = tabs[name]
		button.Activated:Connect(function()
			open(name)
		end)
	end
	UserInputService.InputBegan:Connect(function(input, taken)
		local at = table.find(TAB_KEYS, input.KeyCode)
		if at and not taken and menu.isShown() then
			open(TABS[at])
		end
	end)
	Pad.tabs(menu.window.frame, function(step)
		open(TABS[PadPick.step(table.find(TABS, tab) or 1, step, #TABS)])
	end)
	menu.toggle.Activated:Connect(function()
		open(MINE)
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)
	-- On a pilot's page a controller's B goes back to the list, like the button there.
	Pad.steps(menu.window.frame, function()
		local isDeeper = tab == HERE and seen ~= nil
		if isDeeper then
			open(HERE)
		end
		return isDeeper
	end)
	back.Activated:Connect(function()
		open(HERE)
	end)
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(render)
	StatsLink.wanted:Connect(function(id: number)
		if StatsLink.canOpen then
			open(if id == player.UserId then MINE else HERE, if id == player.UserId then nil else id)
		end
	end)

	local wasShown = false
	-- After the camera, which sets how see-through the pilot is each frame.
	RunService:BindToRenderStep("StatsView", Enum.RenderPriority.Camera.Value + 1, function(step: number)
		local isShown = menu.isShown()
		if isShown or wasShown then
			hidePilot(isShown)
			wasShown = isShown
		end
		if isShown and stage.Visible then
			stand.turn(step)
		end
	end)

	while true do
		menu.update(true)
		StatsLink.canOpen = menu.canOpen()
		if Tablet.isOpen() then
			menu.update(false)
		end
		if menu.isShown() then
			-- Asks again once what is on the screen is old.
			task.spawn(load)
		end
		task.wait(REFRESH_EVERY)
	end
end

return StatsScreen
