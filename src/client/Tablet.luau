--!strict
-- The yard tablet: the weekly leaderboard and the build archive.
-- Opens on foot with the LEADERBOARD button or its key, or from the builder. Leaderboard builds are view only; copying only works through the archive.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Archive = require(Shared:WaitForChild("Archive"))
local Brackets = require(Shared:WaitForChild("Brackets"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Parts = require(Shared:WaitForChild("Parts"))
local ReadyBuilds = require(Shared:WaitForChild("ReadyBuilds"))
local UiText = require(Shared:WaitForChild("UiText"))
local Draft = require(script.Parent:WaitForChild("Draft"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local StatsLink = require(script.Parent:WaitForChild("StatsLink"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Tablet = {}

-- Both are set once the tablet is ready.
local openForBuilder: ((copied: (BuildRules.Build) -> ()) -> ())? = nil
local closePanel: (() -> ())? = nil
local isShown = false

-- Whether the tablet is on the screen.
function Tablet.isOpen(): boolean
	return isShown
end

-- Opens the archive over the builder. A copied build goes straight to `copied`.
function Tablet.browse(copied: (BuildRules.Build) -> ())
	if openForBuilder then
		openForBuilder(copied)
	end
end

function Tablet.close()
	if closePanel then
		closePanel()
	end
end

-- The key that opens and closes the tablet, and the letter the button shows for it.
local OPEN_KEY, OPEN_KEY_NAME = Enum.KeyCode.L, "L"
local REPORT = "REPORT THE NAME OR SHAPE"
-- What follows "TAP" on the report button while it waits for the second press.
local REPORT_AGAIN = "AGAIN TO REPORT IT"
-- How tall the row of tabs is, and the gap under it, in pixels.
local TABS_HEIGHT, GAP = Ui.tall(36), 8
-- An open list is read again after this many seconds, unless the player is looking at a row.
local REFRESH_AFTER = 300
-- Below this width, in pixels, the open button joins the menu at the left.
local NARROW = 500
local MOVEMENT_NAMES = { Leg = "legs", Wheel = "wheels", Track = "tracks", HoverPad = "hover pads" }

-- One line in the list, from the leaderboard or the archive. `detail` and `value` are the smaller texts of its row.
type Item = {
	title: string,
	detail: string,
	value: string,
	owner: number,
	ownerName: string,
	build: BuildRules.Build?,
	-- Where it can be copied from. Leaderboard rows only have this if the same build is in the archive.
	slot: number?,
	id: string,
	uploads: number,
	fromBoard: boolean,
}

local function field(data: { [string]: unknown }, name: string): number
	local value = data[name]
	return if type(value) == "number" then value else 0
end

local function text(data: { [string]: unknown }, name: string): string
	local value = data[name]
	return if type(value) == "string" then value else ""
end

-- Turns what the server sent into list items. Anything that doesn't fit is left out.
local function readItems(raw: unknown, fromBoard: boolean): { Item }
	local items: { Item } = {}
	if type(raw) ~= "table" then
		return items
	end
	for _, item in raw :: { unknown } do
		if type(item) ~= "table" then
			continue
		end
		local entry = item :: { [string]: unknown }
		local ownerName = text(entry, "ownerName")
		local slot = if fromBoard then entry.archived else entry.slot
		local copies = field(entry, "copies")
		table.insert(items, {
			title = if fromBoard then `#{field(entry, "rank")}  {ownerName}` else text(entry, "name"),
			detail = if fromBoard
				then "Score this week"
				elseif entry.hidden == true then `by {ownerName}. Hidden after reports`
				else `by {ownerName}`,
			value = if fromBoard
				then UiText.number(field(entry, "score"))
				else `{UiText.number(copies)} {if copies == 1 then "copy" else "copies"}`,
			id = text(entry, "id"),
			owner = field(entry, "owner"),
			ownerName = ownerName,
			build = MechLayout.read(entry.build),
			slot = if type(slot) == "number" then slot else nil,
			uploads = field(entry, "uploads"),
			fromBoard = fromBoard,
		})
	end
	return items
end

local function partList(build: BuildRules.Build): string
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	local lines: { string } = {}
	for id, count in counts do
		local part = Parts.list[id]
		table.insert(lines, UiText.escape(`{count} x {if part then part.name else id}`))
	end
	table.sort(lines)
	local power = BuildRules.power(build)
	return `<b>Power {UiText.number(power)}, {Brackets.of(power)} bracket</b>\n` .. table.concat(lines, "\n")
end

local function show(view: ViewportFrame, build: BuildRules.Build?): Model?
	view:ClearAllChildren()
	if not build or #MechLayout.problems(build) > 0 then
		return nil
	end
	local model = Instance.new("Model")
	for index, spot in MechLayout.place(build) do
		local placed = build[index]
		local block = PartBlock.create(placed.id, index, PartBlock.frame(spot), placed.paint, placed.finish)
		block.Anchored = true
		block.Parent = model
	end
	model.Parent = view
	local camera = Instance.new("Camera")
	camera.Parent = view
	view.CurrentCamera = camera
	return model
end

function Tablet.start()
	local remote = assert(ReplicatedStorage:WaitForChild("Tablet", math.huge))
	if not remote:IsA("RemoteFunction") then
		return
	end
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "Tablet"
	-- In front of the builder, and behind the alerts.
	gui.DisplayOrder = 3
	gui.ResetOnSpawn = false
	gui.Parent = player:WaitForChild("PlayerGui")

	-- Returns whether it worked, then the answer or a problem to show, and with the board a line about the player.
	local function ask(...: unknown): (boolean, unknown, unknown)
		local args = table.pack(...)
		local sent, worked, answer, own = pcall(function()
			return remote:InvokeServer(table.unpack(args, 1, args.n))
		end)
		if not sent then
			return false, "Couldn't reach the server. Try again.", nil
		end
		return worked == true, answer, own
	end

	-- Only a keyboard has a key for it.
	local openButton = HangarMenu.edgeButton(gui, "LEADERBOARD")
	KeyNames.follow(openButton, function()
		HangarMenu.note(openButton, if KeyNames.onKeys() then OPEN_KEY_NAME else "", Ui.colors.dim)
	end)
	local canOpen = false
	local setWanted = HangarMenu.addEdge(openButton, 5, function()
		HangarMenu.place(openButton, 5)
	end)

	-- Taps that miss a button never reach the builder behind it, because a window takes them.
	local window = Ui.window(gui, "Leaderboard")
	local panel = window.frame
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromScale(0.95, 0.9)
	panel.Visible = false
	panel:GetPropertyChangedSignal("Visible"):Connect(function()
		isShown = panel.Visible
		HangarMenu.cover(isShown)
	end)
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(900, 560)
	limit.Parent = panel
	Ui.pad(window.body, GAP)

	local tabs = Instance.new("Frame")
	tabs.Size = UDim2.new(1, 0, 0, TABS_HEIGHT)
	tabs.BackgroundTransparency = 1
	tabs.Parent = window.body

	local top = TABS_HEIGHT + GAP
	local rows = Ui.scroll(window.body, 6, 1)
	rows.Position = UDim2.fromOffset(0, top)
	rows.Size = UDim2.new(0.55, -GAP, 1, -top)

	local filterButton = Ui.button(window.body, "")
	filterButton.Position = UDim2.fromOffset(0, top)
	filterButton.Size = UDim2.new(0.55, -GAP, 0, TABS_HEIGHT)
	filterButton.TextSize = Ui.text(15)

	-- The player's own place or score, above this week's board where the archive lists have their filter.
	local you = Ui.label(window.body, "", 14, Ui.fonts.strong)
	you.Position = UDim2.fromOffset(0, top)
	you.Size = UDim2.new(0.55, -GAP, 0, 36)
	you.Visible = false

	local side = Ui.scroll(window.body, 6, 1)
	side.AnchorPoint = Vector2.new(1, 0)
	side.Position = UDim2.new(1, 0, 0, top)
	side.Size = UDim2.new(0.45, 0, 1, -top)
	local view = Instance.new("ViewportFrame")
	view.Size = UDim2.new(1, 0, 0, Ui.pick(200, 120))
	view.BackgroundColor3 = Ui.colors.well
	view.BorderSizePixel = 0
	view.LayoutOrder = 1
	Ui.stroke(view)
	view.Parent = side
	-- What the tablet says about the picked build. It reads tags, so players' own words are made safe first.
	local status = Ui.card(side, 3)
	-- Right below the picture, because the list of a big mech's parts would push it out of the window.
	local action = Ui.button(side, "", 2)
	Ui.tint(action, "Main")
	local statsButton = Ui.button(side, "SEE STATS", 4)
	local reportButton = Ui.button(side, "", 6)
	reportButton.TextSize = Ui.text(15)
	local function askAgain()
		local press = if KeyNames.onPad() then `PRESS {string.upper(KeyNames.pad(Enum.KeyCode.ButtonA))}` else "TAP"
		reportButton.Text = `{press} {REPORT_AGAIN}`
	end
	local function isAsking(): boolean
		return string.find(reportButton.Text, REPORT_AGAIN, 1, true) ~= nil
	end
	KeyNames.follow(reportButton, function()
		if isAsking() then
			askAgain()
		end
	end)
	local nameBox = Instance.new("TextBox")
	nameBox.Size = UDim2.new(1, 0, 0, 40)
	nameBox.BackgroundColor3 = Ui.colors.well
	nameBox.BorderSizePixel = 0
	nameBox.FontFace = Ui.fonts.strong
	nameBox.TextSize = Ui.text(16)
	nameBox.TextColor3 = Ui.colors.bone
	nameBox.PlaceholderColor3 = Ui.colors.dim
	nameBox.PlaceholderText = `Name your build (up to {Archive.NAME_LENGTH} letters)`
	nameBox.Text = ""
	nameBox.ClearTextOnFocus = false
	nameBox.LayoutOrder = 4
	Ui.stroke(nameBox, Ui.colors.raised)
	nameBox.Parent = side
	local uploadButton = Ui.button(side, "UPLOAD MY SAVED BUILD", 5)

	-- What a press led to. A short phone scrolls to it, because the picture and the button fill its window.
	local function say(text: string)
		status.Text = text
		side.CanvasPosition = Vector2.new(0, view.Size.Y.Offset)
	end

	local tab = "board"
	local items: { Item } = {}
	local picked: Item? = nil
	local model: Model? = nil
	local busy = false
	-- The type of movement the archive is filtered by, or nothing for all of them.
	local movement: string? = nil
	local listed = 0
	-- When the last answer arrived, and whose uploads "See their archive" shows.
	local loadedAt = 0
	local theirs = 0
	-- Goes up each time the tablet opens over the builder or closes, so a late answer knows it is too late.
	local session = 0
	-- Takes copied builds while the tablet is open over the builder.
	local giveBuilder: ((BuildRules.Build) -> ())? = nil
	local function isOnFoot(): boolean
		local camera, character = workspace.CurrentCamera, player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		return camera ~= nil
			and humanoid ~= nil
			and camera.CameraSubject == humanoid
			and camera.CameraType ~= Enum.CameraType.Scriptable
	end
	local function close()
		if panel.Visible then
			UiSounds.play("Close")
		end
		panel.Visible = false
		giveBuilder = nil
		session += 1
	end

	-- Only the two archive lists have a filter. The rows move up where there is none.
	local function showFilter(visible: boolean)
		filterButton.Visible = visible
		filterButton.Text = string.upper(`Moves on: {if movement then MOVEMENT_NAMES[movement] else "anything"}`)
		local listTop = if visible then top + TABS_HEIGHT + GAP else top
		rows.Position = UDim2.fromOffset(0, listTop)
		rows.Size = UDim2.new(0.55, -GAP, 1, -listTop)
	end

	local function pick(item: Item?)
		picked = item
		model = show(view, item and item.build)
		side.CanvasPosition = Vector2.zero
		action.Visible = false
		-- The Stats window belongs to the hangar, so not while the builder is behind this.
		statsButton.Visible = item ~= nil and item.fromBoard and giveBuilder == nil
		reportButton.Visible = item ~= nil
			and item.slot ~= nil
			and not item.fromBoard
			and item.owner ~= player.UserId
			and item.owner ~= ReadyBuilds.OWNER
		reportButton.Text = REPORT
		Ui.tint(reportButton, "Plain")
		if not item then
			status.Text = if listed == 0 then "Nothing here yet." else "Pick a row to see the build."
			return
		end
		local heading = `<font size="{Ui.text(15)}"><b>{UiText.escape(item.title)}</b></font>`
		local lines = { heading, UiText.escape(`{item.detail}{if item.fromBoard then ":" else ","} {item.value}`) }
		table.insert(lines, if item.build then partList(item.build) else "No ranked build this week.")
		status.Text = table.concat(lines, "\n")
		if item.owner == player.UserId and not item.fromBoard and item.slot then
			action.Text, action.Visible = "REMOVE FROM THE ARCHIVE", true
		elseif item.slot then
			action.Text, action.Visible = if item.fromBoard then "COPY FROM ARCHIVE" else "COPY THIS BUILD", true
		elseif item.fromBoard and item.uploads > 0 then
			action.Text, action.Visible = "SEE THEIR ARCHIVE", true
		end
	end

	-- The rows on screen, by their button.
	local shown: { [TextButton]: Ui.Row } = {}
	local function fill(newItems: { Item })
		items = newItems
		for made in shown do
			made:Destroy()
		end
		table.clear(shown)
		listed = 0
		local wanted = if filterButton.Visible then movement else nil
		for order, item in items do
			if wanted and not (item.build and Archive.movesBy(item.build, wanted)) then
				continue
			end
			listed += 1
			local row = Ui.row(rows, order)
			Ui.fillRow(row, item.title, item.detail, item.value, TvScale.size(gui).X < NARROW)
			-- The top three of the week stand out.
			local isTop = item.fromBoard and order <= 3
			row.stripe.BackgroundColor3 = if isTop then Ui.colors.scrap else Ui.colors.line
			row.title.TextColor3 = if isTop then Ui.colors.scrap else Ui.colors.bone
			shown[row.button] = row
			row.button.Activated:Connect(function()
				for _, other in shown do
					Ui.pickRow(other, false)
				end
				Ui.pickRow(row, true)
				pick(item)
			end)
		end
		pick(nil)
	end

	-- A turned phone gets the other kind of row.
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		for _, row in shown do
			Ui.fillRow(row, row.title.Text, row.detail.Text, row.value.Text, TvScale.size(gui).X < NARROW)
		end
	end)

	local function load(...: unknown)
		if busy then
			return
		end
		busy = true
		you.Visible = false
		showFilter(filterButton.Visible)
		status.Text = "Loading..."
		fill({})
		status.Text = "Loading..."
		local worked, answer, own = ask(...)
		busy = false
		-- Counted from here, so the server's own copy of the list is older than this and gets read again too.
		loadedAt = os.clock()
		local first = ...
		local entries = if worked then answer else nil
		-- The two archive lists start with the ready-made builds, also when the archive can't be reached.
		if first == "browse" then
			entries = ReadyBuilds.listed(entries)
		end
		if type(own) == "string" then
			you.Text, you.Visible = own, true
			-- The list starts below it. `showFilter` moves it back up for the next list.
			local below = top + you.Size.Y.Offset + GAP
			rows.Position, rows.Size = UDim2.fromOffset(0, below), UDim2.new(0.55, -GAP, 1, -below)
		end
		fill(readItems(entries, first == "board"))
		if not worked then
			status.Text = if type(answer) == "string" then UiText.escape(answer) else "Something went wrong."
		end
	end

	-- Takes a row away without asking for the whole list again.
	local function drop(item: Item)
		local left: { Item } = {}
		for _, other in items do
			if other ~= item then
				table.insert(left, other)
			end
		end
		fill(left)
	end

	-- Sends a change to the player's own uploads. The answer is the new list, so it needs no second request.
	local function change(failed: string, ...: unknown): boolean
		busy = true
		local worked, answer = ask(...)
		busy = false
		UiSounds.result(worked)
		if not worked then
			say(if type(answer) == "string" then UiText.escape(answer) else failed)
		elseif tab == "mine" then
			fill(readItems(answer, false))
		end
		return worked
	end

	local tabButtons: { [string]: TextButton } = {}
	local function openTab(name: string)
		if busy then
			return
		end
		tab = name
		-- The other lists are the archive, also when the builder opened them.
		window.title.Text = if name == "board" then "LEADERBOARD" else "BUILD ARCHIVE"
		for other, item in tabButtons do
			Ui.tint(item, if other == name then "Picked" else "Plain")
		end
		showFilter(name == "copies" or name == "newest")
		nameBox.Visible = name == "mine"
		uploadButton.Visible = name == "mine"
		if name == "board" then
			load("board")
		elseif name == "mine" then
			load("uploads", player.UserId)
		else
			load("browse", name)
		end
	end
	local tabNames = {
		{ "board", "THIS WEEK" },
		{ "copies", "MOST COPIED" },
		{ "newest", "NEWEST" },
		{ "mine", "MY UPLOADS" },
	}
	for order, entry in tabNames do
		local item = Ui.button(tabs, entry[2])
		item.Position = UDim2.new((order - 1) / #tabNames, 1, 0, 0)
		item.Size = UDim2.new(1 / #tabNames, -2, 1, 0)
		item.TextSize = Ui.text(14)
		tabButtons[entry[1]] = item
		item.Activated:Connect(function()
			openTab(entry[1])
		end)
	end
	Pad.tabs(panel, function(step)
		local at = 1
		for order, entry in tabNames do
			at = if entry[1] == tab then order else at
		end
		openTab(tabNames[PadPick.step(at, step, #tabNames)][1])
	end)
	local closeButton = window.close

	action.Activated:Connect(function()
		local item = picked
		if not item or busy then
			return
		end
		if item.owner == player.UserId and not item.fromBoard and item.slot then
			if change("Couldn't remove it.", "remove", item.slot, item.id) and tab ~= "mine" then
				-- It is gone now, or was already. "My uploads" gets a whole new list instead.
				drop(item)
			end
		elseif item.slot then
			local give, asked = giveBuilder, session
			local worked, answer = ask("copy", item.owner, item.slot, item.id)
			local build = if worked then MechLayout.read(answer) else nil
			if asked ~= session then
				return
			end
			-- The check below only runs a few times a second, and the answer can come first.
			if not give and not isOnFoot() then
				close()
				return
			end
			UiSounds.result(build ~= nil)
			if build and give then
				close()
				give(build)
			elseif build then
				Draft.set(build)
				say("Copied. Open the builder at your dock to finish it. Gray parts are ones you don't own yet.")
			else
				say(if type(answer) == "string" then UiText.escape(answer) else "Couldn't copy it.")
			end
		elseif item.fromBoard then
			tab, theirs = "theirs", item.owner
			window.title.Text = "BUILD ARCHIVE"
			showFilter(false)
			for _, other in tabButtons do
				Ui.tint(other, "Plain")
			end
			load("uploads", item.owner)
		end
	end)
	statsButton.Activated:Connect(function()
		local item = picked
		if item then
			close()
			StatsLink.see(item.owner)
		end
	end)
	reportButton.Activated:Connect(function()
		local item = picked
		if not item or busy then
			return
		end
		if not isAsking() then
			askAgain()
			Ui.tint(reportButton, "Danger")
			return
		end
		busy = true
		local worked, answer = ask("report", item.owner, item.slot, item.id)
		busy = false
		UiSounds.result(worked)
		if worked then
			drop(item)
			say("Thanks, your report was sent.")
		else
			say(if type(answer) == "string" then UiText.escape(answer) else "Couldn't send the report.")
		end
	end)
	uploadButton.Activated:Connect(function()
		local name = Archive.readName(nameBox.Text)
		if not name then
			UiSounds.play("Failure")
			say(`Give it a name of 1 to {Archive.NAME_LENGTH} letters first.`)
			return
		end
		if not busy and change("Couldn't upload it.", "upload", name) then
			nameBox.Text = ""
		end
	end)

	filterButton.Activated:Connect(function()
		if busy then
			return
		end
		local at = if movement then table.find(Archive.MOVEMENT, movement) or 0 else 0
		movement = Archive.MOVEMENT[at + 1]
		showFilter(true)
		fill(items)
	end)
	local function open()
		panel.Visible = true
		Ui.pop(panel)
		UiSounds.play("Open")
		Track.screen("Tablet")
		openTab("board")
	end
	openButton.Activated:Connect(open)
	Pad.onBack(closeButton, close)
	-- The key does what the buttons do, and only when one of them could be pressed. Typing a build's name never
	-- gets here, because a text box keeps its keys.
	ContextActionService:BindAction("Leaderboard", function(_, state)
		if state ~= Enum.UserInputState.Begin then
			return Enum.ContextActionResult.Pass
		end
		if panel.Visible and not giveBuilder then
			close()
		elseif canOpen then
			open()
		else
			return Enum.ContextActionResult.Pass
		end
		return Enum.ContextActionResult.Sink
	end, false, OPEN_KEY)
	closePanel = close
	HangarMenu.beforeShow(close)
	openForBuilder = function(copied)
		giveBuilder = copied
		session += 1
		panel.Visible = true
		Ui.pop(panel)
		UiSounds.play("Open")
		openTab("copies")
	end

	-- Only on foot, or over the builder when it asked for the archive.
	-- The preview turns slowly so every side can be seen.
	local turn = 0
	while true do
		local step = task.wait(0.05)
		local onFoot = isOnFoot()
		-- It sat on top of MATCH OVER on a small window, so it hides while the results are up, like the menu buttons.
		-- A crate that opens has the screen for itself, and in a spectator seat BACK TO HANGAR is in this corner.
		local isWatching = player:GetAttribute("Watching") ~= nil
		-- Prompts are off while a screen such as the new parts from a crate has the hangar for itself.
		local isAlone = CrateScene.isPlaying() or not ProximityPromptService.Enabled
		local isCovered = HangarMenu.isOpen() or HangarMenu.showsResults() or isAlone or isWatching
		canOpen = onFoot and not panel.Visible and not isCovered
		setWanted(canOpen)
		if panel.Visible and not onFoot and not giveBuilder then
			close()
		end
		local old = os.clock() - loadedAt > REFRESH_AFTER
		if panel.Visible and old and not picked and not busy then
			if tab == "theirs" then
				task.spawn(load, "uploads", theirs)
			else
				task.spawn(openTab, tab)
			end
		end
		if panel.Visible and model and view.CurrentCamera then
			turn += step * 0.6
			local frame, size = model:GetBoundingBox()
			local distance = size.Magnitude * 1.1
			local around = CFrame.Angles(0, turn, 0) * CFrame.Angles(math.rad(-15), 0, 0)
			view.CurrentCamera.CFrame = CFrame.new(frame.Position) * around * CFrame.new(0, 0, distance)
		end
	end
end

return Tablet
