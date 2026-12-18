--!strict
-- A plain tablet until the real screen is designed: the weekly leaderboard and the build archive.
-- Opens on foot or from the builder. Leaderboard builds are view only; copying only works through the archive.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Archive = require(Shared:WaitForChild("Archive"))
local Brackets = require(Shared:WaitForChild("Brackets"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Parts = require(Shared:WaitForChild("Parts"))
local Draft = require(script.Parent:WaitForChild("Draft"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local Tablet = {}

-- Both are set once the tablet is ready.
local openForBuilder: ((copied: (BuildRules.Build) -> ()) -> ())? = nil
local closePanel: (() -> ())? = nil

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

local DARK = Color3.fromRGB(25, 25, 30)
local PICKED = Color3.fromRGB(190, 120, 40)
local REPORT = "Report the name or shape"
local REPORT_AGAIN = "Tap again to report it"
-- An open list is read again after this many seconds, unless the player is looking at a row.
local REFRESH_AFTER = 300
-- Below this width, in pixels, the open button joins the menu at the left.
local NARROW = 500
local MOVEMENT_NAMES = { Leg = "legs", Wheel = "wheels", Track = "tracks", HoverPad = "hover pads" }

-- One line in the list, from the leaderboard or the archive.
type Item = {
	title: string,
	owner: number,
	ownerName: string,
	build: BuildRules.Build?,
	-- Where it can be copied from. Leaderboard rows only have this if the same build is in the archive.
	slot: number?,
	id: string,
	uploads: number,
	fromBoard: boolean,
}

local function button(parent: Instance, text: string): TextButton
	local made = Instance.new("TextButton")
	made.Size = UDim2.new(1, 0, 0, 40)
	made.BackgroundColor3 = DARK
	made.TextColor3 = Color3.new(1, 1, 1)
	made.Font = Enum.Font.GothamBold
	made.TextSize = 15
	made.TextWrapped = true
	made.Text = text
	made.Parent = parent
	return made
end

local function list(parent: Instance, horizontal: boolean): UIListLayout
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = if horizontal then Enum.FillDirection.Horizontal else Enum.FillDirection.Vertical
	layout.Padding = UDim.new(0, 6)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = parent
	return layout
end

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
		local note = if entry.hidden == true then "  Hidden after reports" else ""
		table.insert(items, {
			title = if fromBoard
				then `#{field(entry, "rank")}  {ownerName}  {field(entry, "score")}`
				else `{text(entry, "name")} by {ownerName}  ({field(entry, "copies")} copies){note}`,
			id = text(entry, "id"),
			owner = field(entry, "owner"),
			ownerName = ownerName,
			build = BuildRules.read(entry.build),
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
		table.insert(lines, `{count} x {if part then part.name else id}`)
	end
	table.sort(lines)
	local power = BuildRules.power(build)
	return `Power {power}, {Brackets.of(power)} bracket\n` .. table.concat(lines, "\n")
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
	gui.Name = "Tablet"
	-- In front of the builder, and behind the alerts.
	gui.DisplayOrder = 3
	gui.ResetOnSpawn = false
	gui.Parent = player:WaitForChild("PlayerGui")

	local function ask(...: unknown): (boolean, unknown)
		local args = table.pack(...)
		local sent, worked, answer = pcall(function()
			return remote:InvokeServer(table.unpack(args, 1, args.n))
		end)
		if not sent then
			return false, "Couldn't reach the server. Try again."
		end
		return worked == true, answer
	end

	local openButton = button(gui, "Tablet")
	-- On an upright phone, the match timer needs the whole width at the top. This is the row below the menu.
	local function placeButton()
		local isNarrow = gui.AbsoluteSize.X < NARROW
		openButton.AnchorPoint = if isNarrow then Vector2.new(0, 0.5) else Vector2.new(1, 0)
		openButton.Position = if isNarrow then UDim2.new(0, 10, 0.5, 100) else UDim2.new(1, -10, 0, 10)
		openButton.Size = if isNarrow then UDim2.fromOffset(150, 44) else UDim2.fromOffset(110, 40)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeButton)
	placeButton()

	local panel = Instance.new("Frame")
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromScale(0.95, 0.9)
	panel.BackgroundColor3 = Color3.fromRGB(12, 12, 16)
	panel.Visible = false
	-- Taps that miss a button never reach the builder behind it.
	panel.Active = true
	panel.Parent = gui
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(900, 560)
	limit.Parent = panel
	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0, 8)
	padding.PaddingBottom = UDim.new(0, 8)
	padding.PaddingLeft = UDim.new(0, 8)
	padding.PaddingRight = UDim.new(0, 8)
	padding.Parent = panel

	local tabs = Instance.new("Frame")
	tabs.Size = UDim2.new(1, 0, 0, 40)
	tabs.BackgroundTransparency = 1
	tabs.Parent = panel
	list(tabs, true)

	local rows = Instance.new("ScrollingFrame")
	rows.Position = UDim2.fromOffset(0, 48)
	rows.Size = UDim2.new(0.55, -6, 1, -48)
	rows.BackgroundTransparency = 1
	rows.AutomaticCanvasSize = Enum.AutomaticSize.Y
	rows.CanvasSize = UDim2.new()
	rows.Parent = panel
	list(rows, false)

	local filterButton = button(panel, "")
	filterButton.Position = UDim2.fromOffset(0, 48)
	filterButton.Size = UDim2.new(0.55, -6, 0, 40)

	local side = Instance.new("ScrollingFrame")
	side.AnchorPoint = Vector2.new(1, 0)
	side.Position = UDim2.new(1, 0, 0, 48)
	side.Size = UDim2.new(0.45, 0, 1, -48)
	side.BackgroundTransparency = 1
	side.AutomaticCanvasSize = Enum.AutomaticSize.Y
	side.CanvasSize = UDim2.new()
	side.Parent = panel
	list(side, false)
	local view = Instance.new("ViewportFrame")
	view.Size = UDim2.new(1, 0, 0, 200)
	view.BackgroundColor3 = DARK
	view.LayoutOrder = 1
	view.Parent = side
	local status = Instance.new("TextLabel")
	status.Size = UDim2.fromScale(1, 0)
	status.AutomaticSize = Enum.AutomaticSize.Y
	status.BackgroundTransparency = 1
	status.TextColor3 = Color3.new(1, 1, 1)
	status.Font = Enum.Font.Gotham
	status.TextSize = 14
	status.TextWrapped = true
	status.TextXAlignment = Enum.TextXAlignment.Left
	status.TextYAlignment = Enum.TextYAlignment.Top
	status.Text = ""
	status.LayoutOrder = 2
	status.Parent = side
	local action = button(side, "")
	action.LayoutOrder = 3
	local reportButton = button(side, "")
	reportButton.LayoutOrder = 6
	local nameBox = Instance.new("TextBox")
	nameBox.Size = UDim2.new(1, 0, 0, 40)
	nameBox.BackgroundColor3 = Color3.fromRGB(40, 40, 48)
	nameBox.TextColor3 = Color3.new(1, 1, 1)
	nameBox.PlaceholderText = `Name your build (up to {Archive.NAME_LENGTH} letters)`
	nameBox.Text = ""
	nameBox.ClearTextOnFocus = false
	nameBox.LayoutOrder = 4
	nameBox.Parent = side
	local uploadButton = button(side, "Upload my saved build")
	uploadButton.LayoutOrder = 5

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
		panel.Visible = false
		giveBuilder = nil
		session += 1
	end

	-- Only the two archive lists have a filter. The rows move up where there is none.
	local function showFilter(visible: boolean)
		filterButton.Visible = visible
		filterButton.Text = `Moves on: {if movement then MOVEMENT_NAMES[movement] else "anything"}`
		local top = if visible then 92 else 48
		rows.Position = UDim2.fromOffset(0, top)
		rows.Size = UDim2.new(0.55, -6, 1, -top)
	end

	local function pick(item: Item?)
		picked = item
		model = show(view, item and item.build)
		action.Visible = false
		reportButton.Visible = item ~= nil and item.slot ~= nil and not item.fromBoard and item.owner ~= player.UserId
		reportButton.Text = REPORT
		if not item then
			status.Text = if listed == 0 then "Nothing here yet." else "Pick a row to see the build."
			return
		end
		local lines = { item.title }
		table.insert(lines, if item.build then partList(item.build) else "No ranked build this week.")
		status.Text = table.concat(lines, "\n")
		if item.owner == player.UserId and not item.fromBoard and item.slot then
			action.Text, action.Visible = "Remove from the archive", true
		elseif item.slot then
			action.Text, action.Visible = if item.fromBoard then "Copy from archive" else "Copy", true
		elseif item.fromBoard and item.uploads > 0 then
			action.Text, action.Visible = "See their archive", true
		end
	end

	local function fill(newItems: { Item })
		items = newItems
		for _, child in rows:GetChildren() do
			if child:IsA("TextButton") then
				child:Destroy()
			end
		end
		listed = 0
		local wanted = if filterButton.Visible then movement else nil
		for order, item in items do
			if wanted and not (item.build and Archive.movesBy(item.build, wanted)) then
				continue
			end
			listed += 1
			local row = button(rows, item.title)
			row.LayoutOrder = order
			row.TextXAlignment = Enum.TextXAlignment.Left
			row.Activated:Connect(function()
				for _, other in rows:GetChildren() do
					if other:IsA("TextButton") then
						other.BackgroundColor3 = DARK
					end
				end
				row.BackgroundColor3 = PICKED
				pick(item)
			end)
		end
		pick(nil)
	end

	local function load(...: unknown)
		if busy then
			return
		end
		busy = true
		status.Text = "Loading..."
		fill({})
		status.Text = "Loading..."
		local worked, answer = ask(...)
		busy = false
		-- Counted from here, so the server's own copy of the list is older than this and gets read again too.
		loadedAt = os.clock()
		if not worked then
			status.Text = if type(answer) == "string" then answer else "Something went wrong."
			return
		end
		local first = ...
		fill(readItems(answer, first == "board"))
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
		if not worked then
			status.Text = if type(answer) == "string" then answer else failed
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
		for other, item in tabButtons do
			item.BackgroundColor3 = if other == name then PICKED else DARK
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
	for order, entry in
		{
			{ "board", "This week" },
			{ "copies", "Most copied" },
			{ "newest", "Newest" },
			{ "mine", "My uploads" },
		}
	do
		local item = button(tabs, entry[2])
		item.Size = UDim2.fromScale(0.18, 1)
		item.LayoutOrder = order
		tabButtons[entry[1]] = item
		item.Activated:Connect(function()
			openTab(entry[1])
		end)
	end
	local closeButton = button(tabs, "Close")
	closeButton.Size = UDim2.fromScale(0.18, 1)
	closeButton.LayoutOrder = 10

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
			local build = if worked then BuildRules.read(answer) else nil
			if asked ~= session then
				return
			end
			-- The check below only runs a few times a second, and the answer can come first.
			if not give and not isOnFoot() then
				close()
				return
			end
			if build and give then
				close()
				give(build)
			elseif build then
				Draft.set(build)
				status.Text = "Copied. Open the builder at your dock to finish it. "
					.. "Gray parts are ones you don't own yet."
			else
				status.Text = if type(answer) == "string" then answer else "Couldn't copy it."
			end
		elseif item.fromBoard then
			tab, theirs = "theirs", item.owner
			showFilter(false)
			for _, other in tabButtons do
				other.BackgroundColor3 = DARK
			end
			load("uploads", item.owner)
		end
	end)
	reportButton.Activated:Connect(function()
		local item = picked
		if not item or busy then
			return
		end
		if reportButton.Text ~= REPORT_AGAIN then
			reportButton.Text = REPORT_AGAIN
			return
		end
		busy = true
		local worked, answer = ask("report", item.owner, item.slot, item.id)
		busy = false
		if worked then
			drop(item)
			status.Text = "Thanks, your report was sent."
		else
			status.Text = if type(answer) == "string" then answer else "Couldn't send the report."
		end
	end)
	uploadButton.Activated:Connect(function()
		local name = Archive.readName(nameBox.Text)
		if not name then
			status.Text = `Give it a name of 1 to {Archive.NAME_LENGTH} letters first.`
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
	openButton.Activated:Connect(function()
		panel.Visible = true
		openTab(if tab == "theirs" then "board" else tab)
	end)
	closeButton.Activated:Connect(close)
	closePanel = close
	openForBuilder = function(copied)
		giveBuilder = copied
		session += 1
		panel.Visible = true
		openTab("copies")
	end

	-- Only on foot, or over the builder when it asked for the archive.
	-- The preview turns slowly so every side can be seen.
	local turn = 0
	while true do
		local step = task.wait(0.05)
		local onFoot = isOnFoot()
		openButton.Visible = onFoot and not panel.Visible and not HangarMenu.isOpen()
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
