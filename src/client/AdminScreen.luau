--!strict
-- The admin panel, for Justin's and Danny's accounts only. Its button shows only for players the server marked as
-- admins, and the server checks every press again. Built from the design in docs/screens/admin/.
-- Everyone runs the announcement banner, because announcements reach every player.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
-- First, so it notes the time the scripts started before the other modules load. See its top.
local MoveTest = require(script.Parent:WaitForChild("MoveTest"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AdminActions = require(Shared:WaitForChild("AdminActions"))
local Crates = require(Shared:WaitForChild("Crates"))
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local Parts = require(Shared:WaitForChild("Parts"))
local ScreenFit = require(Shared:WaitForChild("ScreenFit"))
local UiText = require(Shared:WaitForChild("UiText"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local AdminScreen = {}

type Seen = { userId: number, name: string, level: number, scrap: number, clone: number, status: string, left: number? }
type Ban = { userId: number, name: string, reason: string, by: string, ends: number }
type Option = { id: string, name: string }

-- Under this screen height, in pixels, the panel draws smaller so it fits a phone held sideways.
local COMPACT_BELOW, COMPACT_SCALE = 560, 0.75
-- How wide the list of players is, and how wide the Give and Move cards must be together to sit side by side.
local LIST_WIDTH, SIDE_BY_SIDE = 300, 640
-- Under this screen width, such as on a phone held upright, everything stands in one column. The player list then takes
-- this much of the window's height.
local NARROW, LIST_SHARE = 700, 0.35
-- The least room for the note in front of a button and for the name of a picked part or crate.
local NOTE_WIDTH, PICK_WIDTH = 100, 160
-- The left thumb steers in this much of the bottom of a phone.
local THUMB = 96
local TOAST_FOR, BANNER_FOR = 4, 8
-- Seconds between two reloads of the player list while it shows.
local RELOAD_EVERY = 2
-- Its place in the hangar's menu, after all others.
local MENU_ORDER = 9
-- How long a switch takes to slide, the same as the window's pop.
local SLIDE = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local PURPLE = Color3.fromHex("#c18cff")
local SWITCH_OFF = Color3.fromHex("#3a414d")
-- The colors of the round letters in front of names, picked by the name.
local FACES = { "#ff8a3d", "#3d7bff", "#33d14a", "#b45cff", "#ff5c8a", "#2ec4d6" }
local TABS = { "Players", "Match & me", "Bans" }
local BAN_NAMES = { "1 day", "7 days", "Forever" }

-- Whether nothing around it hides it.
local function isShown(item: GuiObject): boolean
	local at: Instance? = item
	while at and not at:IsA("LayerCollector") do
		if at:IsA("GuiObject") and not at.Visible then
			return false
		end
		at = at.Parent
	end
	return at ~= nil and at:IsA("LayerCollector") and at.Enabled
end

local function flex(item: GuiObject)
	local grow = Instance.new("UIFlexItem")
	grow.FlexMode = Enum.UIFlexMode.Fill
	grow.Parent = item
end

-- A see-through frame with nothing but a list in it. The caller gives it a height.
local function holder(parent: Instance, order: number, sideways: boolean?, gap: number?): (Frame, UIListLayout)
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromScale(1, 0)
	frame.LayoutOrder = order
	frame.Parent = parent
	local layout = Ui.list(frame, gap or 10, sideways)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	return frame, layout
end

-- A row of controls, `height` pixels tall.
local function line(parent: Instance, order: number, height: number?): Frame
	local frame = holder(parent, order, true)
	frame.Size = UDim2.new(1, 0, 0, height or 40)
	return frame
end

-- A row of buttons. The ones that don't fit go on a line below.
local function buttonRow(parent: Instance, order: number): Frame
	local frame, layout = holder(parent, order, true)
	layout.Wraps = true
	Ui.hug(frame, layout, Enum.AutomaticSize.Y)
	return frame
end

-- Small capitals above a group or a field.
local function caption(parent: Instance, text: string, order: number, size: number?): TextLabel
	local label = Ui.label(parent, text, size or 13, Ui.fonts.number)
	label.TextColor3 = Ui.colors.dim
	label.Size = UDim2.new(1, 0, 0, 16)
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	label.LayoutOrder = order
	return label
end

-- A line of plain text that grows to fit what it says.
local function note(parent: Instance, text: string, order: number): TextLabel
	local label = Ui.label(parent, text, 14)
	label.TextColor3 = Ui.colors.dim
	label.Size = UDim2.fromScale(1, 0)
	label.LayoutOrder = order
	Ui.fitText(label)
	return label
end

local function card(parent: Instance, title: string, order: number): Frame
	local frame = Instance.new("Frame")
	frame.BorderSizePixel = 0
	frame.Size = UDim2.fromScale(1, 0)
	frame.LayoutOrder = order
	frame.BackgroundColor3 = Ui.colors.plate
	Ui.corner(frame, 14)
	Ui.stroke(frame)
	Ui.pad(frame, 18, 14)
	Ui.hug(frame, Ui.list(frame, 8), Enum.AutomaticSize.Y)
	frame.Parent = parent
	if title ~= "" then
		caption(frame, title, 0)
	end
	return frame
end

local function button(parent: Instance, text: string, look: Ui.Look, width: number, order: number): TextButton
	local made = Ui.button(parent, text, order)
	made.Size = UDim2.fromOffset(width, 40)
	made.TextSize = Ui.text(17)
	Ui.tint(made, look)
	return made
end

local function input(parent: Instance, hint: string, order: number): TextBox
	local box = Instance.new("TextBox")
	box.BackgroundColor3 = Ui.colors.well
	box.BorderSizePixel = 0
	box.Size = UDim2.new(1, 0, 0, 40)
	box.FontFace = Ui.fonts.strong
	box.TextSize = Ui.text(16)
	box.TextColor3 = Ui.colors.bone
	box.PlaceholderText = hint
	box.PlaceholderColor3 = Ui.colors.dim
	box.Text = ""
	box.ClearTextOnFocus = false
	box.TextXAlignment = Enum.TextXAlignment.Left
	box.TextTruncate = Enum.TextTruncate.AtEnd
	box.LayoutOrder = order
	Ui.corner(box, 10)
	Ui.stroke(box)
	Ui.pad(box, 14, 0)
	box.Parent = parent
	return box
end

-- A round letter in a color picked by the name.
local function face(parent: Instance, name: string, size: number, order: number, faded: boolean?): TextLabel
	local sum = 0
	for at = 1, #name do
		sum += string.byte(name, at)
	end
	local letter = Ui.label(parent, string.upper(string.sub(name, 1, 1)), math.floor(size * 0.5), Ui.fonts.title)
	letter.BackgroundTransparency = 0
	letter.BackgroundColor3 = if faded then SWITCH_OFF else Color3.fromHex(FACES[sum % #FACES + 1])
	letter.Size = UDim2.fromOffset(size, size)
	letter.TextXAlignment = Enum.TextXAlignment.Center
	letter.LayoutOrder = order
	Ui.corner(letter, 999)
	Ui.stroke(letter)
	return letter
end

-- A sliding on and off switch with its words at the left. `changed` runs when the admin flips it.
local function switch(parent: Instance, text: string, order: number, changed: (on: boolean) -> ()): (on: boolean) -> ()
	local row = line(parent, order, 30)
	local words = Ui.label(row, text, 16, Ui.fonts.strong)
	words.Size = UDim2.fromScale(0, 1)
	words.TextWrapped = false
	words.TextTruncate = Enum.TextTruncate.AtEnd
	flex(words)
	local track = Instance.new("TextButton")
	track.Text = ""
	track.AutoButtonColor = false
	track.Size = UDim2.fromOffset(54, 28)
	track.BorderSizePixel = 0
	track.LayoutOrder = 2
	Ui.corner(track, 999)
	Ui.stroke(track)
	track.Parent = row
	local knob = Instance.new("Frame")
	knob.AnchorPoint = Vector2.new(0, 0.5)
	knob.Size = UDim2.fromOffset(20, 20)
	knob.BorderSizePixel = 0
	Ui.corner(knob, 999)
	knob.Parent = track
	local isOn = false
	local function show(on: boolean)
		isOn = on
		track.BackgroundColor3 = if on then Ui.colors.on else SWITCH_OFF
		knob.BackgroundColor3 = if on then Ui.colors.ink else Ui.colors.head
		TweenService:Create(knob, SLIDE, { Position = UDim2.new(0, if on then 30 else 4, 0.5, 0) }):Play()
	end
	show(false)
	track.Activated:Connect(function()
		show(not isOn)
		changed(isOn)
	end)
	return show
end

-- A number with a minus and a plus button. Returns a function that reads it.
local function stepper(parent: Instance, start: number, low: number, high: number, order: number): () -> number
	local frame = holder(parent, order, true, 6)
	frame.Size = UDim2.fromOffset(124, 40)
	local value = start
	local less = button(frame, "-", "Plain", 36, 1)
	local shown = Ui.label(frame, tostring(value), 20, Ui.fonts.number)
	shown.Size = UDim2.fromOffset(40, 40)
	shown.TextXAlignment = Enum.TextXAlignment.Center
	shown.LayoutOrder = 2
	local more = button(frame, "+", "Plain", 36, 3)
	less.Activated:Connect(function()
		value = math.max(low, value - 1)
		shown.Text = tostring(value)
	end)
	more.Activated:Connect(function()
		value = math.min(high, value + 1)
		shown.Text = tostring(value)
	end)
	return function()
		return value
	end
end

-- Buttons of which one is picked, such as how long a ban lasts. Returns a function that reads the picked one's index.
local function choice(parent: Instance, names: { string }, picked: number, order: number): () -> number
	local buttons: { TextButton } = {}
	local function show()
		for index, made in buttons do
			Ui.pickTab(made, index == picked)
		end
	end
	for index, name in names do
		local made = button(parent, name, "Plain", 62 + 8 * #name, order + index)
		made.TextSize = Ui.text(15)
		made.Size = UDim2.fromOffset(made.Size.X.Offset, 34)
		made.Activated:Connect(function()
			picked = index
			show()
		end)
		table.insert(buttons, made)
	end
	show()
	return function()
		return picked
	end
end

local function partOptions(): { Option }
	local list: { Option } = {}
	for id, part in Parts.list do
		table.insert(list, { id = id, name = `{part.name} (grade {part.grade})` })
	end
	table.sort(list, function(a: Option, b: Option)
		return a.name < b.name
	end)
	return list
end

local function crateOptions(): { Option }
	local list: { Option } = {}
	for id, crate in Crates.list do
		table.insert(list, { id = id, name = crate.name })
	end
	table.sort(list, function(a: Option, b: Option)
		return a.name < b.name
	end)
	return list
end

-- Reads the server's player list. Anything the wrong shape is skipped.
local function readSeen(raw: unknown): { Seen }
	local list: { Seen } = {}
	if type(raw) ~= "table" then
		return list
	end
	for _, entry in raw :: { unknown } do
		if type(entry) == "table" then
			local item = entry :: { [string]: unknown }
			local userId, name, level, scrap, clone, status, left =
				item.userId, item.name, item.level, item.scrap, item.clone, item.status, item.left
			if type(userId) == "number" and type(name) == "string" and type(level) == "number" then
				table.insert(list, {
					userId = userId,
					name = name,
					level = level,
					scrap = if type(scrap) == "number" then scrap else 0,
					clone = if type(clone) == "number" then clone else 0,
					status = if type(status) == "string" then status else "",
					left = if type(left) == "number" then left else nil,
				})
			end
		end
	end
	return list
end

local function readBans(raw: unknown): { Ban }
	local list: { Ban } = {}
	if type(raw) ~= "table" then
		return list
	end
	for _, entry in raw :: { unknown } do
		if type(entry) == "table" then
			local item = entry :: { [string]: unknown }
			local userId, name, reason, by, ends = item.userId, item.name, item.reason, item.by, item.ends
			if
				type(userId) == "number"
				and type(name) == "string"
				and type(reason) == "string"
				and type(by) == "string"
				and type(ends) == "number"
			then
				table.insert(list, { userId = userId, name = name, reason = reason, by = by, ends = ends })
			end
		end
	end
	return list
end

local function ago(seconds: number): string
	local minutes = math.max(1, math.floor(seconds / 60))
	return if minutes < 60 then `{minutes} min ago` else `{math.floor(minutes / 60)} h ago`
end

local function uptime(seconds: number): string
	local minutes = math.floor(seconds / 60)
	return if minutes < 60 then `{minutes} min` else `{math.floor(minutes / 60)} h {minutes % 60} min`
end

-- The bar at the top of everyone's screen that shows an admin's announcement.
local function startBanner(player: Player)
	local event = ReplicatedStorage:WaitForChild("AdminAnnounce", math.huge)
	if not event or not event:IsA("RemoteEvent") then
		return
	end
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "AdminAnnouncement"
	gui.DisplayOrder = 5
	gui.ResetOnSpawn = false
	local label = Ui.label(gui, "", 20, Ui.fonts.strong)
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Position = UDim2.new(0.5, 0, 0, 12)
	label.Size = UDim2.new(1, -40, 0, 0)
	label.BackgroundTransparency = 0
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.Visible = false
	label.BackgroundColor3 = Ui.colors.plate
	Ui.corner(label, 14)
	Ui.stroke(label)
	Ui.pad(label, 18, 12)
	Ui.fitText(label)
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(760, math.huge)
	limit.Parent = label
	gui.Parent = player:WaitForChild("PlayerGui")
	local shownAt = 0
	event.OnClientEvent:Connect(function(from: unknown, text: unknown)
		if type(from) ~= "string" or type(text) ~= "string" then
			return
		end
		-- Plain text, so a message can't change how the banner looks.
		label.Text = `{from}: {text}`
		label.Visible = true
		Ui.pop(label)
		GameSounds.play("Announce")
		local at = os.clock()
		shownAt = at
		task.delay(BANNER_FOR, function()
			if shownAt == at then
				label.Visible = false
			end
		end)
	end)
end

local shownFrame: Frame? = nil

-- Whether the window is open.
function AdminScreen.isOpen(): boolean
	return shownFrame ~= nil and shownFrame.Visible
end

function AdminScreen.start()
	local player = Players.LocalPlayer
	task.spawn(startBanner, player)
	-- The server marks admins as they join. Nobody else gets the panel built at all.
	while player:GetAttribute("Admin") ~= true do
		player:GetAttributeChangedSignal("Admin"):Wait()
	end
	local remote = ReplicatedStorage:WaitForChild("Admin", math.huge)
	if not remote or not remote:IsA("RemoteFunction") then
		return
	end
	local admin: RemoteFunction = remote
	task.spawn(MoveTest.start, admin)

	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "Admin"
	-- In front of every other window, because admins use it during a match too.
	gui.DisplayOrder = 4
	gui.ResetOnSpawn = false
	-- So a question stands in front of the dark cover it lies on.
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	local open = Ui.button(gui, "ADMIN")
	open:AddTag(Ui.CONTROL)
	open.Size = UDim2.fromOffset(96, 44)
	open.TextSize = Ui.text(16)
	Ui.flat(open)
	open.BackgroundColor3 = PURPLE
	open.TextColor3 = Ui.colors.ink
	-- On foot in the hangar it is the last button in the menu instead, because Justin wants only three at the left edge.
	local folded = HangarMenu.edgeButton(gui, "ADMIN")
	local setFolded = HangarMenu.addEdge(folded, MENU_ORDER)
	local isFolded = false
	-- The builder and the crate scene turn prompts off while they are up, and the button would cover the builder's bar.
	-- It would also cover the heading of a hangar window, the leaderboard or the match results.
	RunService.PreRender:Connect(function()
		if isFolded ~= HangarMenu.isOnFoot() then
			isFolded = not isFolded
			setFolded(isFolded)
		end
		open.Visible = ProximityPromptService.Enabled
			and not HangarMenu.isOpen()
			and not HangarMenu.showsResults()
			and not Tablet.isOpen()
			and not isFolded
	end)

	local stage = Instance.new("Frame")
	stage.BackgroundTransparency = 1
	stage.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Parent = stage
	local window = Ui.window(stage, "Admin")
	local frame = window.frame
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.new(1, -24, 1, -24)
	frame.Visible = false
	shownFrame = frame
	local most = Instance.new("UISizeConstraint")
	most.MaxSize = Vector2.new(1220, 660)
	most.Parent = frame
	-- What each piece of the window does when it turns narrow or wide.
	local arranges: { (isNarrow: boolean) -> () } = {}
	local wasNarrow: boolean? = nil
	local function fit()
		local size = TvScale.size(gui)
		local shrink = if size.Y < COMPACT_BELOW then COMPACT_SCALE else 1
		scale.Scale = shrink
		stage.Size = UDim2.fromScale(1 / shrink, 1 / shrink)
		local isNarrow = size.X < NARROW
		if isNarrow ~= wasNarrow then
			wasNarrow = isNarrow
			for _, arrange in arranges do
				arrange(isNarrow)
			end
		end
	end
	-- A row for a button with a note in front of it, `height` pixels tall. On a narrow screen the note stands above.
	local function noteRow(parent: Instance, text: string, order: number, height: number): (Frame, TextLabel)
		local row = buttonRow(parent, order)
		local words = note(row, text, 1)
		table.insert(arranges, function(isNarrow)
			words.Size = if isNarrow then UDim2.fromScale(1, 0) else UDim2.fromOffset(NOTE_WIDTH, height)
		end)
		flex(words)
		return row, words
	end
	gui.Parent = player:WaitForChild("PlayerGui")

	-- The heading: the title, who can see it, the tabs and the close button.
	window.title.Size = UDim2.new(0, 110, 1, -4)
	local only = Ui.label(window.header, "ONLY YOU AND DANNY", 12, Ui.fonts.number)
	only.AnchorPoint = Vector2.new(0, 0.5)
	only.Position = UDim2.new(0, 136, 0.5, -2)
	only.Size = UDim2.fromOffset(0, 26)
	only.AutomaticSize = Enum.AutomaticSize.X
	only.BackgroundTransparency = 0
	only.BackgroundColor3 = PURPLE
	only.TextColor3 = Ui.colors.ink
	only.TextWrapped = false
	Ui.pad(only, 12, 0)
	Ui.corner(only, 2)
	Ui.stroke(only)
	local tabRow, tabLayout = holder(window.header, 0, true)
	tabRow.AnchorPoint = Vector2.new(1, 0.5)
	tabRow.Position = UDim2.new(1, -66, 0.5, -2)
	tabRow.Size = UDim2.new(1, -360, 0, 48)
	tabLayout.HorizontalAlignment = Enum.HorizontalAlignment.Right
	local pages: { [string]: Frame } = {}
	local tabs: { [string]: TextButton } = {}
	table.insert(arranges, function(isNarrow)
		window.title.Visible, only.Visible = not isNarrow, not isNarrow
		tabRow.Size = UDim2.new(1, if isNarrow then -74 else -360, 0, 48)
		tabLayout.Padding = UDim.new(0, if isNarrow then 4 else 10)
	end)
	for index, name in TABS do
		local tab = button(tabRow, name, "Plain", 0, index)
		table.insert(arranges, function(isNarrow)
			tab.Size = UDim2.fromOffset(if isNarrow then 24 + 8 * #name else 40 + 11 * #name, 44)
			tab.TextSize = Ui.text(if isNarrow then 15 else 18)
		end)
		tabs[name] = tab
		local page = Instance.new("Frame")
		page.Name = name
		page.BackgroundTransparency = 1
		page.Size = UDim2.fromScale(1, 1)
		page.Visible = false
		page.Parent = window.body
		pages[name] = page
	end

	-- The message after each press, at the bottom left.
	local toast = Ui.label(window.body, "", 15, Ui.fonts.strong)
	toast.AnchorPoint = Vector2.new(0, 1)
	toast.Position = UDim2.new(0, 16, 1, -12)
	toast.Size = UDim2.fromOffset(0, 36)
	toast.AutomaticSize = Enum.AutomaticSize.X
	toast.BackgroundTransparency = 0
	toast.BackgroundColor3 = Ui.colors.well
	toast.TextWrapped = false
	toast.ZIndex = 5
	toast.Visible = false
	Ui.pad(toast, 14, 0)
	Ui.corner(toast, 2)
	local toastEdge = Ui.stroke(toast)
	local toastAt = 0
	local function say(ok: boolean, message: string)
		if message == "" then
			return
		end
		toast.Text = if ok then `✓ {message}` else `✕ {message}`
		toast.TextColor3 = if ok then Ui.colors.bone else Ui.colors.short
		toastEdge.Color = if ok then Ui.colors.good else Ui.colors.bad
		toast.Visible = true
		Ui.pop(toast)
		local at = os.clock()
		toastAt = at
		task.delay(TOAST_FOR, function()
			if toastAt == at then
				toast.Visible = false
			end
		end)
	end

	-- Asks the server and says how it went. Returns whether it worked, and what came back.
	local function ask(request: AdminActions.Request, quiet: boolean?): (boolean, unknown)
		local done, answer = pcall(function(): unknown
			return admin:InvokeServer(request)
		end)
		if not done or type(answer) ~= "table" then
			say(false, "The server didn't answer")
			return false, nil
		end
		local reply = answer :: { [string]: unknown }
		local ok, message = reply.ok == true, reply.message
		if not quiet or not ok then
			say(ok, if type(message) == "string" then message else "")
		end
		return ok, reply.data
	end
	local function run(request: AdminActions.Request)
		task.spawn(ask, request, false)
	end

	-- Covers the window: the list of parts or crates to pick from, and the second question before a ban.
	local cover = Instance.new("TextButton")
	cover.Text = ""
	cover.AutoButtonColor = false
	cover.BackgroundColor3 = Ui.colors.ink
	cover.BackgroundTransparency = 0.35
	cover.Size = UDim2.fromScale(1, 1)
	cover.ZIndex = 10
	cover.Visible = false
	cover.Parent = frame
	local coverCard = Ui.panel(cover)
	coverCard.AnchorPoint = Vector2.new(0.5, 0.5)
	coverCard.Position = UDim2.fromScale(0.5, 0.5)
	coverCard.Size = UDim2.fromScale(0.9, 0.86)
	coverCard.Active = true
	Ui.stroke(coverCard)
	local coverLimit = Instance.new("UISizeConstraint")
	coverLimit.MaxSize = Vector2.new(560, 520)
	coverLimit.Parent = coverCard
	local function closeCover()
		cover.Visible = false
		coverCard:ClearAllChildren()
		Ui.corner(coverCard, 14)
		Ui.stroke(coverCard)
	end
	cover.Activated:Connect(closeCover)

	-- Asks once more before something that can't be taken back.
	local function confirm(question: string, yes: string, act: () -> ())
		closeCover()
		coverCard.Size = UDim2.fromScale(0.9, 0)
		Ui.pad(coverCard, 22, 18)
		Ui.hug(coverCard, Ui.list(coverCard, 14), Enum.AutomaticSize.Y)
		local words = Ui.label(coverCard, question, 18, Ui.fonts.strong)
		words.Size = UDim2.fromScale(1, 0)
		Ui.fitText(words)
		local row, layout = holder(coverCard, 2, true)
		Ui.hug(row, layout, Enum.AutomaticSize.Y)
		layout.HorizontalAlignment = Enum.HorizontalAlignment.Right
		local cancel = button(row, "CANCEL", "Plain", 100, 1)
		local go = button(row, yes, "Danger", 40 + 11 * #yes, 2)
		cancel.Activated:Connect(closeCover)
		go.Activated:Connect(function()
			closeCover()
			act()
		end)
		cover.Visible = true
		Ui.pop(coverCard)
	end

	-- A button that shows the picked option. Pressing it lists every option with a search box.
	local function picker(parent: Instance, options: { Option }, order: number): () -> string
		local picked = options[1]
		local shown = button(parent, `{picked.name}  ▼`, "Plain", PICK_WIDTH, order)
		flex(shown)
		shown.TextXAlignment = Enum.TextXAlignment.Left
		shown.TextWrapped = false
		shown.TextTruncate = Enum.TextTruncate.AtEnd
		shown.FontFace = Ui.fonts.strong
		shown.TextSize = Ui.text(16)
		Ui.flat(shown)
		shown.BackgroundColor3 = Ui.colors.well
		Ui.pad(shown, 14, 0)
		shown.Activated:Connect(function()
			closeCover()
			coverCard.Size = UDim2.fromScale(0.9, 0.86)
			local search = input(coverCard, "Search", 0)
			search.Position = UDim2.fromOffset(14, 14)
			search.Size = UDim2.new(1, -28, 0, 40)
			local list = Ui.scroll(coverCard, 6, 4)
			list.Position = UDim2.fromOffset(10, 62)
			list.Size = UDim2.new(1, -20, 1, -72)
			local rows: { [TextButton]: Option } = {}
			for index, option in options do
				local row = button(list, option.name, "Plain", 0, index)
				row.Size = UDim2.new(1, -4, 0, 36)
				row.TextSize = Ui.text(15)
				row.FontFace = Ui.fonts.strong
				row.TextXAlignment = Enum.TextXAlignment.Left
				row.TextWrapped = false
				row.TextTruncate = Enum.TextTruncate.AtEnd
				Ui.pad(row, 12, 0)
				Ui.pickTab(row, option == picked)
				rows[row] = option
				row.Activated:Connect(function()
					picked = option
					shown.Text = `{option.name}  ▼`
					closeCover()
				end)
			end
			search:GetPropertyChangedSignal("Text"):Connect(function()
				local wanted = string.lower(search.Text)
				for row, option in rows do
					row.Visible = string.find(string.lower(option.name), wanted, 1, true) ~= nil
				end
			end)
			cover.Visible = true
			Ui.pop(coverCard)
		end)
		return function()
			return picked.id
		end
	end

	---------------------------------------------------------------- Players
	local playersPage = pages.Players
	local find = input(playersPage, "Find a player", 0)
	find.Position = UDim2.fromOffset(16, 16)
	local people = Ui.scroll(playersPage, 8, 4)
	people.Position = UDim2.fromOffset(12, 64)
	local detail = Ui.scroll(playersPage, 14, 4)
	table.insert(arranges, function(isNarrow)
		find.Size = if isNarrow then UDim2.new(1, -32, 0, 40) else UDim2.fromOffset(LIST_WIDTH, 40)
		-- Leaves room at the bottom for the message after a press.
		people.Size = if isNarrow then UDim2.new(1, -24, LIST_SHARE, -64) else UDim2.new(0, LIST_WIDTH + 8, 1, -124)
		detail.Position = if isNarrow then UDim2.new(0, 12, LIST_SHARE, 8) else UDim2.fromOffset(LIST_WIDTH + 28, 12)
		detail.Size = if isNarrow
			then UDim2.new(1, -24, 1 - LIST_SHARE, -12)
			else UDim2.new(1, -(LIST_WIDTH + 40), 1, -16)
	end)

	local seen: { Seen } = {}
	local target: Seen? = nil
	local frozen: { [number]: boolean } = {}

	local who = card(detail, "", 1)
	local whoRow = line(who, 1, 52)
	local whoFace = face(whoRow, "?", 48, 1)
	local whoText, whoTextLayout = holder(whoRow, 2, false, 2)
	whoTextLayout.VerticalAlignment = Enum.VerticalAlignment.Center
	whoText.Size = UDim2.fromScale(0, 1)
	flex(whoText)
	local whoName = Ui.label(whoText, "Pick a player", 22, Ui.fonts.title)
	whoName.Size = UDim2.new(1, 0, 0, 26)
	whoName.TextWrapped = false
	whoName.TextTruncate = Enum.TextTruncate.AtEnd
	local whoDetail = caption(whoText, "", 2, 14)
	table.insert(arranges, function(isNarrow)
		whoRow.Size = UDim2.new(1, 0, 0, if isNarrow then 64 else 52)
		whoDetail.Size = UDim2.new(1, 0, 0, if isNarrow then 34 else 18)
		whoDetail.TextWrapped = isNarrow
	end)
	local whoAdmin = Ui.label(whoRow, "ADMIN", 12, Ui.fonts.number)
	whoAdmin.LayoutOrder = 3
	whoAdmin.Size = UDim2.fromOffset(66, 24)
	whoAdmin.TextXAlignment = Enum.TextXAlignment.Center
	whoAdmin.BackgroundTransparency = 0
	whoAdmin.BackgroundColor3 = PURPLE
	whoAdmin.TextColor3 = Ui.colors.ink
	Ui.corner(whoAdmin, 2)
	Ui.stroke(whoAdmin)

	local pair, pairLayout = holder(detail, 2, true, 14)
	pairLayout.VerticalAlignment = Enum.VerticalAlignment.Top
	Ui.hug(pair, pairLayout, Enum.AutomaticSize.Y)
	local give = card(pair, "GIVE", 1)
	local move = card(pair, "MOVE AND HEAL", 2)
	pair:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		local wide = TvScale.size(pair).X / scale.Scale >= SIDE_BY_SIDE
		pairLayout.FillDirection = if wide then Enum.FillDirection.Horizontal else Enum.FillDirection.Vertical
		give.Size = UDim2.new(if wide then UDim.new(0.6, -7) else UDim.new(1, 0), give.Size.Y)
		move.Size = UDim2.new(if wide then UDim.new(0.4, -7) else UDim.new(1, 0), move.Size.Y)
	end)

	local function targetId(): number?
		local picked = target
		if not picked then
			say(false, "Pick a player first")
			return nil
		end
		return picked.userId
	end

	local function giveLine(
		order: number,
		name: string,
		options: { Option },
		kind: AdminActions.GiveKind,
		start: number
	)
		local heads = line(give, order, 16)
		local head = caption(heads, name, 1)
		head.Size = UDim2.fromScale(0, 1)
		flex(head)
		local howMany = caption(heads, "HOW MANY", 2)
		howMany.Size = UDim2.fromOffset(124, 16)
		table.insert(arranges, function(isNarrow)
			-- The number and GIVE are on a line of their own then.
			howMany.Visible = not isNarrow
		end)
		local gap = Instance.new("Frame")
		gap.BackgroundTransparency = 1
		gap.Size = UDim2.fromOffset(96, 16)
		gap.LayoutOrder = 3
		gap.Parent = heads
		local row = buttonRow(give, order + 1)
		local pick = picker(row, options, 1)
		local count = stepper(row, start, 1, AdminActions.MOST[kind], 2)
		button(row, "GIVE", "Main", 96, 3).Activated:Connect(function()
			local userId = targetId()
			if userId then
				run({ action = "give", target = userId, kind = kind, id = pick(), count = count() })
			end
		end)
	end
	giveLine(1, "PART", partOptions(), "Part", 1)
	giveLine(3, "CRATE", crateOptions(), "Crate", 5)
	local moneyHeads = line(give, 5, 16)
	for index, name in { "SCRAP", "XP" } do
		flex(caption(moneyHeads, name, index))
	end
	local moneyGap = Instance.new("Frame")
	moneyGap.BackgroundTransparency = 1
	moneyGap.Size = UDim2.fromOffset(96, 16)
	moneyGap.LayoutOrder = 3
	moneyGap.Parent = moneyHeads
	local money = line(give, 6)
	local scrapBox = input(money, "10,000", 1)
	local xpBox = input(money, "1,000", 2)
	flex(scrapBox)
	flex(xpBox)
	button(money, "GIVE", "Main", 96, 3).Activated:Connect(function()
		local userId = targetId()
		if not userId then
			return
		end
		local scrap = tonumber((string.gsub(scrapBox.Text, ",", "")))
		local xp = tonumber((string.gsub(xpBox.Text, ",", "")))
		if not scrap and not xp then
			say(false, "Type how much Scrap or XP")
			return
		end
		task.spawn(function()
			if scrap then
				ask({ action = "give", target = userId, kind = "Scrap", id = "", count = math.floor(scrap) })
			end
			if scrap and xp then
				-- The server takes one request at a time.
				task.wait(0.3)
			end
			if xp then
				ask({ action = "give", target = userId, kind = "XP", id = "", count = math.floor(xp) })
			end
		end)
	end)

	local moves = buttonRow(move, 1)
	for index, step in { "GO TO", "BRING", "HEAL MECH" } do
		button(moves, step, "Plain", 40 + 10 * #step, index).Activated:Connect(function()
			local userId = targetId()
			if userId then
				run(
					if step == "GO TO"
						then { action = "goto", target = userId }
						elseif step == "BRING" then { action = "bring", target = userId }
						else { action = "heal", target = userId }
				)
			end
		end)
	end
	local showGod = switch(move, "God mode for this player", 2, function(on)
		local userId = targetId()
		if userId then
			run({ action = "god", target = userId, on = on })
		end
	end)
	local showFreeze = switch(move, "Freeze", 3, function(on)
		local userId = targetId()
		if userId then
			frozen[userId] = on or nil
			run({ action = "freeze", target = userId, on = on })
		end
	end)

	local moderate = card(detail, "MODERATE", 3)
	caption(moderate, "REASON (THE PLAYER SEES IT)", 1)
	local reason = input(moderate, "Exploiting a bug", 2)
	local acts = buttonRow(moderate, 3)
	local kick = button(acts, "KICK", "Danger", 84, 1)
	local banFor = caption(acts, "BAN FOR", 2)
	banFor.Size = UDim2.fromOffset(70, 16)
	table.insert(arranges, function(isNarrow)
		banFor.TextXAlignment = if isNarrow then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
	end)
	local days = choice(acts, BAN_NAMES, 2, 2)
	local ban = button(acts, "BAN", "Danger", 72, 10)
	local actsGap = Instance.new("Frame")
	actsGap.BackgroundTransparency = 1
	actsGap.Size = UDim2.fromOffset(0, 1)
	actsGap.LayoutOrder = 11
	actsGap.Parent = acts
	flex(actsGap)
	local wipe = button(acts, "WIPE SAVE", "Danger", 140, 12)
	note(
		moderate,
		"Ban, Kick and Wipe save ask once more before they act. A ban covers every server and the player's other accounts.",
		4
	)

	local function reasonText(): string
		return if reason.Text ~= "" then reason.Text else reason.PlaceholderText
	end
	kick.Activated:Connect(function()
		local picked = target
		if picked then
			confirm(`Kick {picked.name}? They see: "{reasonText()}"`, "KICK", function()
				run({ action = "kick", target = picked.userId, reason = reasonText() })
			end)
		else
			say(false, "Pick a player first")
		end
	end)
	ban.Activated:Connect(function()
		local picked = target
		if picked then
			local length = BAN_NAMES[days()]
			confirm(`Ban {picked.name} for {string.lower(length)}? They see: "{reasonText()}"`, "BAN", function()
				run({
					action = "ban",
					target = picked.userId,
					days = AdminActions.BAN_DAYS[days()],
					reason = reasonText(),
				})
			end)
		else
			say(false, "Pick a player first")
		end
	end)
	wipe.Activated:Connect(function()
		local picked = target
		if picked then
			confirm(
				`Wipe {picked.name}'s save? They lose every part, crate and level, and leave the server.`,
				"WIPE SAVE",
				function()
					run({ action = "wipe", target = picked.userId })
				end
			)
		else
			say(false, "Pick a player first")
		end
	end)

	local function showTarget()
		local picked = target
		whoAdmin.Visible = false
		if not picked then
			return
		end
		local online = Players:GetPlayerByUserId(picked.userId)
		whoFace.Text = string.upper(string.sub(picked.name, 1, 1))
		whoName.Text = picked.name
		whoDetail.Text = if picked.left
			then `ID {picked.userId} · Left {ago(os.time() - picked.left)}`
			else `ID {picked.userId} · Level {picked.level} · {UiText.number(picked.scrap)} Scrap · Clone #{picked.clone}`
		whoAdmin.Visible = online ~= nil and online:GetAttribute("Admin") == true
		showGod(online ~= nil and online:GetAttribute("AdminGod") == true)
		showFreeze(frozen[picked.userId] == true)
	end

	local function showPeople()
		for _, child in people:GetChildren() do
			if child:IsA("GuiObject") then
				child:Destroy()
			end
		end
		local wanted = string.lower(find.Text)
		local here, gone = 0, 0
		for _, entry in seen do
			if entry.left then
				gone += 1
			else
				here += 1
			end
		end
		caption(people, `IN THIS SERVER · {here}`, 0)
		if gone > 0 then
			caption(people, `LEFT IN THE LAST HOUR · {gone}`, 1000)
		end
		for index, entry in seen do
			if string.find(string.lower(entry.name), wanted, 1, true) then
				local chosen = target
				local picked = chosen ~= nil and chosen.userId == entry.userId
				local row = Instance.new("TextButton")
				row.Text = ""
				row.AutoButtonColor = true
				row.Size = UDim2.new(1, -4, 0, 58)
				row.LayoutOrder = index + (if entry.left then 1000 else 0)
				Ui.corner(row, 12)
				Ui.stroke(row)
				if picked then
					row.BackgroundColor3 = Ui.colors.on
				else
					row.BackgroundColor3 = Ui.colors.plate
				end
				if entry.left then
					row.BackgroundTransparency = 0.4
				end
				Ui.pad(row, 10, 0)
				local inside = Ui.list(row, 10, true)
				inside.VerticalAlignment = Enum.VerticalAlignment.Center
				row.Parent = people
				face(row, entry.name, 36, 1, entry.left ~= nil)
				local words, wordsLayout = holder(row, 2, false, 0)
				wordsLayout.VerticalAlignment = Enum.VerticalAlignment.Center
				words.Size = UDim2.fromScale(0, 1)
				flex(words)
				local name = Ui.label(words, entry.name, 17, Ui.fonts.title)
				name.Size = UDim2.new(1, 0, 0, 22)
				name.TextWrapped = false
				name.TextTruncate = Enum.TextTruncate.AtEnd
				local status = Ui.label(
					words,
					if entry.left then `Left {ago(os.time() - entry.left)}` else `Level {entry.level} · {entry.status}`,
					14
				)
				status.Size = UDim2.new(1, 0, 0, 18)
				status.TextWrapped = false
				status.TextTruncate = Enum.TextTruncate.AtEnd
				status.LayoutOrder = 2
				local dark = Ui.colors.ink
				name.TextColor3 = if picked then dark else Ui.colors.bone
				status.TextColor3 = if picked then dark else Ui.colors.dim
				row.Activated:Connect(function()
					target = entry
					showTarget()
					showPeople()
				end)
			end
		end
	end
	find:GetPropertyChangedSignal("Text"):Connect(showPeople)

	local function reload()
		local ok, data = ask({ action = "players" }, true)
		if not ok then
			return
		end
		seen = readSeen(data)
		local picked = target
		local still: Seen? = nil
		for _, entry in seen do
			if picked and entry.userId == picked.userId then
				still = entry
			end
		end
		target = still or seen[1]
		showTarget()
		showPeople()
	end

	---------------------------------------------------------------- Match & me
	local matchPage = pages["Match & me"]
	local left = Ui.scroll(matchPage, 14, 4)
	left.Position = UDim2.fromOffset(12, 12)
	local right = Ui.scroll(matchPage, 14, 4)
	right.Position = UDim2.new(0.5, 6, 0, 12)
	right.Size = UDim2.new(0.5, -18, 1, -16)
	table.insert(arranges, function(isNarrow)
		left.Size = if isNarrow then UDim2.new(1, -24, 1, -16) else UDim2.new(0.5, -18, 1, -16)
		right.Visible = not isNarrow
	end)

	local thisMatch = card(left, "THIS MATCH", 1)
	local phaseText = Ui.label(thisMatch, "", 22, Ui.fonts.title)
	phaseText.Size = UDim2.new(1, 0, 0, 28)
	phaseText.LayoutOrder = 1
	local readyText = note(thisMatch, "", 2)
	local steps = buttonRow(thisMatch, 3)
	for index, step in { "START NOW", "SKIP BREAK", "END MATCH" } do
		local look: Ui.Look = if index == 1 then "Main" elseif index == 3 then "Danger" else "Plain"
		local request: AdminActions.Request = {
			action = "match",
			step = if index == 1 then "start" elseif index == 2 then "skip" else "end",
		}
		button(steps, step, look, 40 + 10 * #step, index).Activated:Connect(function()
			run(request)
		end)
	end

	local bots = card(left, "BOTS", 2)
	caption(bots, "SQUADS OF BOTS IN EACH MATCH", 1)
	local botRow = line(bots, 2)
	local botCount = stepper(botRow, 2, 1, AdminActions.MOST_BOT_SQUADS, 1)
	local botGap = Instance.new("Frame")
	botGap.BackgroundTransparency = 1
	botGap.Size = UDim2.fromOffset(0, 1)
	botGap.LayoutOrder = 2
	botGap.Parent = botRow
	flex(botGap)
	button(botRow, "ADD BOTS", "Main", 130, 3).Activated:Connect(function()
		run({ action = "bots", squads = botCount() })
	end)
	local botEnd, botText = noteRow(bots, AdminActions.botsLine(nil), 3, 40)
	button(botEnd, "REMOVE ALL", "Danger", 140, 2).Activated:Connect(function()
		run({ action = "bots", squads = 0 })
	end)

	local server = card(left, "THIS SERVER", 3)
	local serverText = Ui.label(server, "", 16, Ui.fonts.strong)
	serverText.Size = UDim2.new(1, 0, 0, 22)
	serverText.RichText = true
	serverText.LayoutOrder = 1
	local serverEnd =
		noteRow(server, "Shut down sends everyone out with a message, so they come back on the newest version.", 2, 48)
	button(serverEnd, "SHUT DOWN", "Danger", 140, 2).Activated:Connect(function()
		confirm("Shut down this server? Everyone in it is sent out, you too.", "SHUT DOWN", function()
			run({ action = "shutdown" })
		end)
	end)

	local moveEnd = noteRow(
		server,
		"Moves you to a new server and back ten times and shows how long it took. Takes about five minutes.",
		3,
		48
	)
	button(moveEnd, "TEST MOVING", "Main", 170, 2).Activated:Connect(function()
		confirm("Start the test? Keep the game open for about five minutes.", "TEST MOVING", function()
			frame.Visible = false
			MoveTest.begin()
		end)
	end)

	local announce = card(right, "ANNOUNCE TO THIS SERVER", 4)
	caption(announce, "MESSAGE", 1)
	local sendRow = line(announce, 2)
	local message = input(sendRow, "Patch test in 5 minutes, stay in the hangar", 1)
	message.Size = UDim2.fromScale(0, 1)
	flex(message)
	local everywhere = false
	local send = button(sendRow, "SEND", "Main", 90, 2)
	switch(announce, "Send to every server", 3, function(on)
		everywhere = on
	end)
	send.Activated:Connect(function()
		if message.Text == "" then
			say(false, "Type a message first")
			return
		end
		run({ action = "announce", text = message.Text, everywhere = everywhere })
		message.Text = ""
	end)

	local me = card(right, "ME", 5)
	table.insert(arranges, function(isNarrow)
		local column = if isNarrow then left else right
		announce.Parent, me.Parent = column, column
	end)
	local showMyGod = switch(me, "God mode for my mech", 1, function(on)
		run({ action = "god", target = player.UserId, on = on })
	end)
	local showHidden = switch(me, "Hide me from other players", 2, function(on)
		run({ action = "hide", on = on })
	end)
	local mine = buttonRow(me, 3)
	button(mine, "REFILL MY TESTER KIT", "Main", 220, 1).Activated:Connect(function()
		run({ action = "refill" })
	end)
	button(mine, "MAKE ME A NEW PLAYER", "Danger", 230, 2).Activated:Connect(function()
		confirm(
			"Play one visit as a new player? You leave the server. Join again to start at the first fight. Nothing you do in that visit is kept, and your own save is back the time after.",
			"MAKE ME NEW",
			function()
				run({ action = "newPlayer" })
			end
		)
	end)
	note(me, "One visit as a new player. Your own save is back the time after.", 4)

	local function showMatch()
		local state = ReplicatedStorage:FindFirstChild("MatchState")
		local phase = state and state:GetAttribute("Phase")
		local timeLeft = state and state:GetAttribute("TimeLeft")
		local players = state and state:GetAttribute("Players")
		local joining = state and state:GetAttribute("Bots")
		local clock = if typeof(timeLeft) == "number" then UiText.clock(timeLeft) else ""
		phaseText.Text = if phase == "Break"
			then if timeLeft == 0 then "Break · no match starting yet" else `Break · next fight in {clock}`
			elseif phase == "Fight" then `Fighting · {clock} left`
			elseif typeof(phase) == "string" then `{phase} · {clock}`
			else "No match yet"
		readyText.Text = if typeof(players) == "number" and typeof(joining) == "number"
			then `{players} players waiting, {joining} bots`
			else ""
		local set = state and state:GetAttribute("AdminBots")
		botText.Text = AdminActions.botsLine(if typeof(set) == "number" then set else nil)
		serverText.Text =
			`Place version <b>{game.PlaceVersion}</b> · <b>{#Players:GetPlayers()}</b> of {Players.MaxPlayers} players · up <b>{uptime(
				workspace.DistributedGameTime
			)}</b>`
		showMyGod(player:GetAttribute("AdminGod") == true)
		showHidden(player:GetAttribute("AdminHidden") == true)
	end

	---------------------------------------------------------------- Bans
	local bansPage = pages.Bans
	local banList = Ui.scroll(bansPage, 14, 4)
	banList.Position = UDim2.fromOffset(12, 12)
	banList.Size = UDim2.new(1, -24, 1, -16)
	local away = card(banList, "BAN SOMEONE WHO ISN'T HERE", 1)
	local awayHeads = line(away, 1, 16)
	flex(caption(awayHeads, "USERNAME OR USER ID", 1))
	flex(caption(awayHeads, "REASON", 2))
	local awayRow = line(away, 2)
	local awayName = input(awayRow, "HexWalker", 1)
	local awayReason = input(awayRow, "Teaming in Solo", 2)
	flex(awayName)
	flex(awayReason)
	local awayEnd = buttonRow(away, 3)
	local forLabel = caption(awayEnd, "FOR", 0)
	forLabel.Size = UDim2.fromOffset(34, 16)
	local awayDays = choice(awayEnd, BAN_NAMES, 3, 0)
	local awayGap = Instance.new("Frame")
	awayGap.BackgroundTransparency = 1
	awayGap.Size = UDim2.fromOffset(0, 1)
	awayGap.LayoutOrder = 10
	awayGap.Parent = awayEnd
	flex(awayGap)
	local awayBan = button(awayEnd, "BAN", "Danger", 72, 11)

	local banned = card(banList, "BANNED", 2)
	local bannedTitle = banned:FindFirstChildOfClass("TextLabel")

	local function showBans()
		task.spawn(function()
			local ok, data = ask({ action = "bans" }, true)
			if not ok then
				return
			end
			for _, child in banned:GetChildren() do
				if child:IsA("TextButton") or (child:IsA("Frame") and child.Name == "Ban") then
					child:Destroy()
				end
			end
			local list = readBans(data)
			if bannedTitle then
				bannedTitle.Text = `BANNED · {#list}`
			end
			for index, entry in list do
				local row = Instance.new("Frame")
				row.Name = "Ban"
				row.Size = UDim2.new(1, 0, 0, 58)
				row.LayoutOrder = index
				row.BackgroundColor3 = Ui.colors.plate
				Ui.corner(row, 12)
				Ui.stroke(row)
				Ui.pad(row, 12, 0)
				Ui.list(row, 12, true).VerticalAlignment = Enum.VerticalAlignment.Center
				row.Parent = banned
				face(row, entry.name, 36, 1, true)
				local words = holder(row, 2, false, 0)
				words.Size = UDim2.fromScale(0, 1)
				flex(words)
				local name = Ui.label(words, entry.name, 17, Ui.fonts.title)
				name.Size = UDim2.new(1, 0, 0, 22)
				name.TextWrapped = false
				local why = Ui.label(words, `{entry.reason} · by {entry.by}`, 14)
				why.Size = UDim2.new(1, 0, 0, 18)
				why.TextColor3 = Ui.colors.dim
				why.TextWrapped = false
				why.TextTruncate = Enum.TextTruncate.AtEnd
				why.LayoutOrder = 2
				local untilText = if entry.ends < 0
					then "Forever"
					else DateTime.fromUnixTimestamp(entry.ends):FormatLocalTime("MMM D", "en-us")
				local ends = Ui.label(row, `UNTIL\n{untilText}`, 15, Ui.fonts.number)
				ends.Size = UDim2.fromOffset(90, 40)
				ends.TextXAlignment = Enum.TextXAlignment.Right
				ends.LayoutOrder = 3
				button(row, "UNBAN", "Plain", 100, 4).Activated:Connect(function()
					task.spawn(function()
						if ask({ action = "unban", target = entry.userId }) then
							showBans()
						end
					end)
				end)
			end
		end)
	end

	awayBan.Activated:Connect(function()
		local typed = string.gsub(awayName.Text, "%s", "")
		local named: number | string = tonumber(typed) or typed
		local why = if awayReason.Text ~= "" then awayReason.Text else "Broke the rules"
		if typed == "" then
			say(false, "Type a username or user ID")
			return
		end
		confirm(`Ban {typed} for {string.lower(BAN_NAMES[awayDays()])}? They see: "{why}"`, "BAN", function()
			task.spawn(function()
				if ask({ action = "ban", target = named, days = AdminActions.BAN_DAYS[awayDays()], reason = why }) then
					awayName.Text = ""
					showBans()
				end
			end)
		end)
	end)

	---------------------------------------------------------------- Tabs
	local current = "Players"
	local function pick(name: string)
		current = name
		for other, tab in tabs do
			Ui.pickTab(tab, other == name)
			pages[other].Visible = other == name
		end
		closeCover()
		if name == "Players" then
			task.spawn(reload)
		elseif name == "Bans" then
			showBans()
		else
			showMatch()
		end
	end
	for name, tab in tabs do
		tab.Activated:Connect(function()
			pick(name)
		end)
	end
	-- ADMIN keeps clear of the match lines, the squads, invites and the other buttons, wherever they are on this screen.
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	RunService.PreRender:Connect(function()
		if not open.Visible then
			return
		end
		local blockers: { ScreenFit.Box } = {}
		local function avoid(piece: Instance?)
			if piece and piece ~= open and piece:IsA("GuiObject") and isShown(piece) and piece.AbsoluteSize.X > 0 then
				local at = TvScale.at(piece.AbsolutePosition - gui.AbsolutePosition)
				local size = TvScale.size(piece)
				table.insert(blockers, { x = at.X, y = at.Y, width = size.X, height = size.Y })
			end
		end
		local hud = playerGui:FindFirstChild("MatchHud")
		for _, name in { "MatchPlate", "SquadScores", "NextMatch", "LevelAndScrap", "Skip" } do
			avoid(hud and hud:FindFirstChild(name, true))
		end
		local weapons = playerGui:FindFirstChild("WeaponBar")
		avoid(weapons and weapons:FindFirstChild("Kinds"))
		for _, name in { "SquadAlert", "ClanAlert" } do
			local alert = playerGui:FindFirstChild(name)
			avoid(alert and alert:FindFirstChild("Card"))
		end
		for _, control in CollectionService:GetTagged(Ui.CONTROL) do
			avoid(control)
		end
		local screen = TvScale.size(gui)
		local x, y = EdgeColumn.admin(screen.X, screen.Y)
		local home: ScreenFit.Box = { x = x, y = y, width = 96, height = 44 }
		open.Position = UDim2.fromOffset(ScreenFit.free(home, blockers, screen.X, screen.Y - THUMB, 8))
	end)
	local function toggle()
		frame.Visible = not frame.Visible
		if frame.Visible then
			Ui.pop(frame)
			pick(current)
		end
	end
	open.Activated:Connect(toggle)
	folded.Activated:Connect(toggle)
	Pad.onBack(window.close, function()
		frame.Visible = false
		closeCover()
	end)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()

	while true do
		task.wait(RELOAD_EVERY)
		if frame.Visible and current == "Players" and not cover.Visible then
			reload()
		elseif frame.Visible and current == "Match & me" then
			showMatch()
		end
	end
end

return AdminScreen
