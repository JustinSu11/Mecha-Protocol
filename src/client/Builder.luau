--!strict
-- A plain builder until the real screen is designed: pick a part, then tap a glowing ball to attach it.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local Archive = require(Shared:WaitForChild("Archive"))
local Brackets = require(Shared:WaitForChild("Brackets"))
local BuildEdit = require(Shared:WaitForChild("BuildEdit"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local ColorLocks = require(Shared:WaitForChild("ColorLocks"))
local Levels = require(Shared:WaitForChild("Levels"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local MechStats = require(Shared:WaitForChild("MechStats"))
local Paint = require(Shared:WaitForChild("Paint"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local PartSources = require(Shared:WaitForChild("PartSources"))
local Parts = require(Shared:WaitForChild("Parts"))
local Passives = require(Shared:WaitForChild("Passives"))
local Draft = require(script.Parent:WaitForChild("Draft"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))

local Builder = {}

-- The preview only exists on this player's device, high above the map.
local STAGE = Vector3.new(0, 4000, 0)
local DARK = Color3.fromRGB(25, 25, 30)
local PICKED = Color3.fromRGB(190, 120, 40)
local GHOST = Color3.fromRGB(150, 150, 155)
-- Moving further than this while pressing turns the camera instead of tapping, in pixels.
local TAP_SLOP = 10
-- On screens narrower than this, in pixels, the lists go below the mech instead of next to it.
local NARROW = 560
local COPIED = "Copied from the archive. Gray parts are ones you don't own yet: get them or remove them, then Save. "
	.. "Colors you don't have yet are left off. Close without saving to keep your old build."

local function button(parent: Instance, text: string, height: number): TextButton
	local made = Instance.new("TextButton")
	made.Size = UDim2.new(1, 0, 0, height)
	made.BackgroundColor3 = DARK
	made.TextColor3 = Color3.new(1, 1, 1)
	made.Font = Enum.Font.GothamBold
	made.TextSize = 16
	made.TextWrapped = true
	made.Text = text
	made.Parent = parent
	return made
end

-- Keeps a label as tall as its text, whenever the text or the width changes. AutomaticSize cuts long wrapped text off.
-- `least` keeps short ones big enough to tap.
local function fitHeight(label: TextButton, least: number?)
	local latest, width = 0, 0
	local function measure()
		latest += 1
		local this = latest
		width = label.AbsoluteSize.X
		if width <= 0 then
			return
		end
		local params = Instance.new("GetTextBoundsParams")
		params.Text = label.Text
		params.Font = label.FontFace
		params.Size = label.TextSize
		params.Width = width
		local ok, bounds = pcall(function()
			return TextService:GetTextBoundsAsync(params)
		end)
		-- Measuring takes a moment, and the text may have changed since.
		if ok and this == latest then
			label.Size = UDim2.new(1, 0, 0, math.max(math.ceil(bounds.Y) + 4, least or 0))
		end
	end
	label:GetPropertyChangedSignal("Text"):Connect(measure)
	label:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if label.AbsoluteSize.X ~= width then
			measure()
		end
	end)
end

-- What the thrusters will do, so nobody spins by accident.
local function describeThrust(build: BuildRules.Build): string?
	local stats = MechStats.of(build)
	local x, z = math.round(stats.push.x), math.round(stats.push.z)
	local effects: { string } = {}
	if z ~= 0 then
		table.insert(effects, `push {if z < 0 then "forward" else "back"} {math.abs(z)}`)
	end
	if x ~= 0 then
		table.insert(effects, `push {if x > 0 then "right" else "left"} {math.abs(x)}`)
	end
	if stats.jump > 0 then
		table.insert(effects, `jump {math.round(stats.jump ^ 2 / (2 * workspace.Gravity))} studs`)
	end
	if stats.spin ~= 0 then
		table.insert(effects, `spin {if stats.spin < 0 then "clockwise" else "counterclockwise"}`)
	end
	return if #effects > 0 then "Thrusters " .. table.concat(effects, ", ") else nil
end

-- The player's level and feats, as the server shows them.
local function readProgress(): ColorLocks.Progress
	local player = Players.LocalPlayer
	local function count(name: string): number
		local value = player:GetAttribute(name)
		return if typeof(value) == "number" then value else 0
	end
	local feats: { [string]: number } = {}
	for feat in Achievements.FEATS do
		feats[feat] = count(`Feat{feat}`)
	end
	return { level = Levels.at(count("XP")), feats = feats }
end

local function describeScheme(coat: Paint.Coat): string
	local names: { string } = {}
	for at, color in coat do
		names[at] = if color == 0 then "none" else Paint.palette[color].name
	end
	return table.concat(names, " / ")
end

type Remotes = { load: RemoteFunction, save: RemoteFunction, saveSchemes: RemoteFunction }

local function open(gui: ScreenGui, remotes: Remotes, closed: () -> ())
	local camera = workspace.CurrentCamera
	local ok, rawOwned, rawBuild, rawSchemes = pcall(function()
		return remotes.load:InvokeServer()
	end)
	local firstBuild = if ok then BuildRules.read(rawBuild) else nil
	if not camera or not firstBuild or type(rawOwned) ~= "table" then
		closed()
		return
	end
	local copied = Draft.take()
	local progress = readProgress()
	local build: BuildRules.Build = if copied then ColorLocks.strip(copied, progress) else firstBuild
	local owned: { [string]: number } = rawOwned
	local picked: string? = nil
	local removing = false
	local painting = false
	local channel, color = 1, 1
	-- While copying colors, the first part tapped gives its three colors to the brush, and later taps paint with it.
	-- Picking a saved scheme fills the brush too.
	local copying = false
	local brush: Paint.Coat? = nil
	-- The finish that taps give, instead of a color.
	local finishing: number? = nil
	local schemes: { Paint.Coat } = Paint.readSchemes(rawSchemes) or {}
	local pickedScheme: number? = nil
	local savingSchemes = false
	local function dropBrush()
		copying, brush, pickedScheme, finishing = false, nil, nil, nil
	end
	local message = if copied then COPIED else ""

	local stage = Instance.new("Model")
	stage.Name = "BuilderStage"
	stage.Parent = workspace
	local screen = Instance.new("Frame")
	screen.Size = UDim2.fromScale(1, 1)
	screen.BackgroundTransparency = 1
	screen.Parent = gui

	-- The left side shows the parts, or the colors while painting.
	local function leftList(): ScrollingFrame
		local made = Instance.new("ScrollingFrame")
		made.BackgroundTransparency = 1
		made.AutomaticCanvasSize = Enum.AutomaticSize.Y
		made.CanvasSize = UDim2.new()
		made.Parent = screen
		local layout = Instance.new("UIListLayout")
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.Parent = made
		return made
	end
	local list, colorList = leftList(), leftList()
	local copyButton = button(colorList, "", 44)
	local keepButton = button(colorList, "Save these colors", 44)
	local dropButton = button(colorList, "Delete this scheme", 44)
	local side = Instance.new("ScrollingFrame")
	side.AnchorPoint = Vector2.new(1, 0)
	side.BackgroundTransparency = 1
	side.AutomaticCanvasSize = Enum.AutomaticSize.Y
	side.CanvasSize = UDim2.new()
	-- Keeps the text clear of the scroll bar.
	side.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	side.Parent = screen
	local sideLayout = Instance.new("UIListLayout")
	sideLayout.Padding = UDim.new(0, 6)
	sideLayout.SortOrder = Enum.SortOrder.LayoutOrder
	sideLayout.Parent = side
	local status = button(side, "", 0)
	fitHeight(status)
	status.AutoButtonColor = false
	status.TextYAlignment = Enum.TextYAlignment.Top
	local removeButton = button(side, "Remove a part", 44)
	local paintButton = button(side, "Paint", 44)
	local saveButton = button(side, "Save", 44)
	local archiveButton = button(side, "Archive", 44)
	local closeButton = button(side, "Close", 44)
	-- The text goes last, so a long list of problems never pushes the buttons off a phone.
	for order, item in { saveButton, removeButton, paintButton, archiveButton, closeButton, status } do
		item.LayoutOrder = order
	end

	local yaw, pitch, distance = math.rad(35), math.rad(-15), 220
	-- How far the camera sits below the mech, as a share of the distance, so the mech shows above the lists.
	local lower = 0
	local function aimCamera()
		local middle = CFrame.new(STAGE) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
		camera.CFrame = middle * CFrame.new(0, -distance * lower, distance)
	end
	local function arrange()
		local narrow = screen.AbsoluteSize.X < NARROW
		for _, item in { list, colorList } do
			item.Size = if narrow then UDim2.new(0.5, -15, 0.45, -10) else UDim2.new(0, 210, 1, -20)
			item.Position = if narrow then UDim2.new(0, 10, 0.55, 0) else UDim2.fromOffset(10, 10)
		end
		side.Size = if narrow then UDim2.new(0.5, -15, 0.45, -10) else UDim2.new(0, 230, 1, -20)
		side.Position = if narrow then UDim2.new(1, -10, 0.55, 0) else UDim2.new(1, -10, 0, 10)
		lower = if narrow then 0.3 else 0
		aimCamera()
	end
	screen:GetPropertyChangedSignal("AbsoluteSize"):Connect(arrange)

	local partButtons: { [string]: TextButton } = {}
	local channelButtons: { TextButton } = {}
	local colorButtons: { [number]: TextButton } = {}
	local schemeButtons: { TextButton } = {}
	local finishButtons: { [number]: TextButton } = {}
	local function refresh()
		stage:ClearAllChildren()
		local spots = MechLayout.place(build)
		local ghosts = Archive.ghosts(build, owned)
		for index, spot in spots do
			local placed = build[index]
			local frame = CFrame.new(STAGE) * PartBlock.frame(spot)
			local block = PartBlock.create(placed.id, index, frame, placed.paint, placed.finish)
			block.Anchored = true
			block.CanCollide = false
			if ghosts[index] then
				for _, item in block:GetDescendants() do
					if item:IsA("BasePart") then
						item.Color, item.Material, item.Transparency = GHOST, Enum.Material.SmoothPlastic, 0.6
					end
				end
				if block.Transparency < 1 then
					block.Color, block.Material, block.Transparency = GHOST, Enum.Material.SmoothPlastic, 0.6
				end
			end
			block.Parent = stage
		end
		if picked then
			for _, free in BuildEdit.freeSnaps(build) do
				local point = MechLayout.snapPoint(build, spots, free.parent, free.snap)
				local ball = Instance.new("Part")
				ball.Shape = Enum.PartType.Ball
				ball.Size = Vector3.one * 6
				ball.Position = STAGE + Vector3.new(point.x, point.y, point.z)
				ball.Anchored = true
				ball.CanCollide = false
				ball.Material = Enum.Material.Neon
				ball.Color = Color3.fromRGB(90, 255, 140)
				ball:SetAttribute("Parent", free.parent)
				ball:SetAttribute("Snap", free.snap)
				ball.Parent = stage
			end
		end

		local used: { [string]: number } = {}
		for _, placed in build do
			used[placed.id] = (used[placed.id] or 0) + 1
		end
		for id, item in partButtons do
			item.Text = `{Parts.list[id].name} ({math.max(0, (owned[id] or 0) - (used[id] or 0))} left)`
			item.BackgroundColor3 = if id == picked then PICKED else DARK
		end
		removeButton.BackgroundColor3 = if removing then PICKED else DARK
		paintButton.BackgroundColor3 = if painting then PICKED else DARK
		list.Visible = not painting
		colorList.Visible = painting
		copyButton.BackgroundColor3 = if copying then PICKED else DARK
		copyButton.Text = if not copying
			then "Copy a part's colors"
			elseif brush then "Now tap parts to paint"
			else "Tap the part to copy"
		keepButton.Visible = brush ~= nil and not pickedScheme and #schemes < Paint.MAX_SCHEMES
		dropButton.Visible = pickedScheme ~= nil
		for at, item in schemeButtons do
			local coat = schemes[at]
			item.Visible = coat ~= nil
			if coat then
				local entry = Paint.palette[coat[1]]
				item.Text = if at == pickedScheme then `> {describeScheme(coat)} <` else describeScheme(coat)
				item.BackgroundColor3 = if entry then Color3.fromRGB(entry.rgb[1], entry.rgb[2], entry.rgb[3]) else DARK
			end
		end
		for at, item in channelButtons do
			item.BackgroundColor3 = if at == channel and not finishing then PICKED else DARK
		end
		for at, item in finishButtons do
			item.BackgroundColor3 = if at == finishing then PICKED else DARK
		end
		for at, item in colorButtons do
			local source = if ColorLocks.isOpen(at, progress) then nil else ColorLocks.describe(at)
			local name = if at == color and not finishing then `> {item.Name} <` else item.Name
			item.Text = if source then `{item.Name}\n{source}` else name
			item.BackgroundTransparency = if source then 0.6 else 0
		end

		local problems = BuildRules.problems(build, owned)
		if #problems == 0 then
			problems = MechLayout.problems(build)
		end
		local power = BuildRules.power(build)
		local lines = { `Power {power}, {Brackets.of(power)} bracket`, `Parts {#build} of {BuildRules.MAX_PARTS}` }
		table.insert(lines, if #problems == 0 then "Ready to fight" else table.concat(problems, "\n"))
		local missing = PartSources.missing(build, owned, progress.level)
		if #missing > 0 then
			table.insert(lines, "Where to get the gray parts:\n" .. table.concat(missing, "\n"))
		end
		local thrust = describeThrust(build)
		if thrust then
			table.insert(lines, thrust)
		end
		table.move(Passives.describe(build), 1, #Passives.list, #lines + 1, lines)
		table.insert(lines, message)
		status.Text = table.concat(lines, "\n")
	end

	local function tap(at: Vector2)
		local ray = camera:ViewportPointToRay(at.X, at.Y)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { stage }
		local hit = workspace:Raycast(ray.Origin, ray.Direction * 2000, params)
		if not hit then
			return
		end
		local parent, snap = hit.Instance:GetAttribute("Parent"), hit.Instance:GetAttribute("Snap")
		local index = hit.Instance:GetAttribute("Index")
		message = ""
		if removing and typeof(index) == "number" then
			build = BuildEdit.remove(build, index)
		elseif copying and typeof(index) == "number" then
			if brush then
				build = BuildEdit.coat(build, index, brush)
			else
				brush = build[index].paint or { 0, 0, 0 }
			end
		elseif painting and typeof(index) == "number" then
			build = if finishing
				then BuildEdit.finish(build, index, finishing)
				else BuildEdit.paint(build, index, channel, color)
		elseif picked and typeof(parent) == "number" and typeof(snap) == "number" then
			build = BuildEdit.add(build, picked, { parent = parent, snap = snap })
		end
		refresh()
	end

	local ids: { string } = {}
	for id, part in Parts.list do
		-- A build always has its one CPU already.
		if (owned[id] or 0) > 0 and part.kind ~= "Cpu" then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	for _, id in ids do
		local item = button(list, "", 44)
		partButtons[id] = item
		item.Activated:Connect(function()
			picked = if picked == id then nil else id
			removing = false
			refresh()
		end)
	end

	for at, name in Paint.CHANNELS do
		local item = button(colorList, name, 36)
		item.LayoutOrder = at
		channelButtons[at] = item
		item.Activated:Connect(function()
			channel = at
			dropBrush()
			refresh()
		end)
	end
	-- 0 gives the part its own look back.
	for at = 0, #Paint.FINISHES do
		local item = button(colorList, if at == 0 then "Original finish" else `{Paint.FINISHES[at]} finish`, 36)
		item.LayoutOrder = 4 + at
		finishButtons[at] = item
		item.Activated:Connect(function()
			dropBrush()
			finishing = at
			refresh()
		end)
	end
	local allButton = button(colorList, "Paint every part", 44)
	allButton.LayoutOrder = 10
	allButton.Activated:Connect(function()
		if brush then
			build = BuildEdit.coatAll(build, brush)
		elseif finishing then
			build = BuildEdit.finishAll(build, finishing)
		else
			build = BuildEdit.paintAll(build, channel, color)
		end
		refresh()
	end)
	copyButton.LayoutOrder = 11
	copyButton.Activated:Connect(function()
		local start = not copying
		dropBrush()
		copying = start
		refresh()
	end)
	-- Stores a changed list of schemes, and picks one of them if it worked.
	local function storeSchemes(changed: { Paint.Coat }, pick: number?)
		if savingSchemes then
			return
		end
		savingSchemes = true
		local sent, worked = pcall(function()
			return remotes.saveSchemes:InvokeServer(changed)
		end)
		savingSchemes = false
		if not screen.Parent then
			return
		end
		if sent and worked == true then
			schemes = changed
			dropBrush()
			if pick then
				copying, brush, pickedScheme = true, changed[pick], pick
			end
			message = ""
		else
			message = "Couldn't save the colors. Try again."
		end
		refresh()
	end
	keepButton.LayoutOrder = 12
	keepButton.Activated:Connect(function()
		if brush then
			local changed = table.clone(schemes)
			table.insert(changed, table.clone(brush))
			storeSchemes(changed, #changed)
		end
	end)
	dropButton.LayoutOrder = 12
	dropButton.Activated:Connect(function()
		if pickedScheme then
			local changed = table.clone(schemes)
			table.remove(changed, pickedScheme)
			storeSchemes(changed, nil)
		end
	end)
	for at = 1, Paint.MAX_SCHEMES do
		local item = button(colorList, "", 44)
		item.LayoutOrder = 12 + at
		item.TextSize = 14
		item.TextStrokeTransparency = 0
		schemeButtons[at] = item
		item.Activated:Connect(function()
			dropBrush()
			copying, brush, pickedScheme = true, schemes[at], at
			refresh()
		end)
	end
	-- 0 takes the paint off.
	local function addColor(at: number)
		local entry = Paint.palette[at]
		local item = button(colorList, "", 36)
		item.Name = if entry then entry.name else "No paint"
		item.LayoutOrder = 30 + at
		item.TextSize = 14
		if entry then
			item.BackgroundColor3 = Color3.fromRGB(entry.rgb[1], entry.rgb[2], entry.rgb[3])
			-- Keeps the name readable on light colors.
			item.TextStrokeTransparency = 0
		end
		colorButtons[at] = item
		fitHeight(item, 36)
		item.Activated:Connect(function()
			if not ColorLocks.isOpen(at, progress) then
				return
			end
			color = at
			dropBrush()
			refresh()
		end)
	end
	addColor(0)
	for at in Paint.palette do
		addColor(at)
	end

	local pressedAt: Vector2? = nil
	local lastAt = Vector2.zero
	local turned = false
	ContextActionService:BindActionAtPriority(
		"BuilderView",
		function(_, state, input)
			local at = Vector2.new(input.Position.X, input.Position.Y)
			if input.UserInputType == Enum.UserInputType.MouseWheel then
				distance = math.clamp(distance - input.Position.Z * 20, 80, 400)
				aimCamera()
			elseif state == Enum.UserInputState.Begin then
				pressedAt, lastAt, turned = at, at, false
			elseif state == Enum.UserInputState.Change and pressedAt then
				turned = turned or (at - pressedAt).Magnitude > TAP_SLOP
				if turned then
					yaw -= (at.X - lastAt.X) * 0.008
					pitch = math.clamp(pitch - (at.Y - lastAt.Y) * 0.008, -1.4, 1.4)
					aimCamera()
				end
				lastAt = at
			elseif state == Enum.UserInputState.End then
				if pressedAt and not turned then
					-- Input positions leave out the top bar, and the camera's don't.
					tap(at + GuiService:GetGuiInset())
				end
				pressedAt = nil
			end
			return Enum.ContextActionResult.Sink
		end,
		false,
		Enum.ContextActionPriority.High.Value,
		Enum.UserInputType.MouseButton1,
		Enum.UserInputType.MouseMovement,
		Enum.UserInputType.MouseWheel,
		Enum.UserInputType.Touch
	)

	removeButton.Activated:Connect(function()
		removing = not removing
		painting = false
		dropBrush()
		picked = nil
		refresh()
	end)
	paintButton.Activated:Connect(function()
		painting = not painting
		dropBrush()
		removing = false
		picked = nil
		refresh()
	end)
	saveButton.Activated:Connect(function()
		local sent, answer = pcall(function()
			return remotes.save:InvokeServer(build)
		end)
		if not sent or type(answer) ~= "table" then
			message = "Couldn't reach the server. Try again."
		else
			message = if #answer == 0 then "Saved" else "Not saved: " .. table.concat(answer, "\n")
		end
		if screen.Parent then
			refresh()
		end
	end)
	archiveButton.Activated:Connect(function()
		Tablet.browse(function(found)
			build = ColorLocks.strip(found, progress)
			picked, removing = nil, false
			dropBrush()
			message = COPIED
			refresh()
		end)
	end)
	closeButton.Activated:Once(function()
		Tablet.close()
		ContextActionService:UnbindAction("BuilderView")
		camera.CameraType = Enum.CameraType.Custom
		stage:Destroy()
		screen:Destroy()
		GuiService.TouchControlsEnabled = true
		closed()
	end)

	camera.CameraType = Enum.CameraType.Scriptable
	-- Nobody walks while building, and the jump button would cover the panel.
	GuiService.TouchControlsEnabled = false
	arrange()
	refresh()
end

function Builder.start()
	local load = assert(ReplicatedStorage:WaitForChild("LoadBuild", math.huge))
	local save = assert(ReplicatedStorage:WaitForChild("SaveBuild", math.huge))
	local saveSchemes = assert(ReplicatedStorage:WaitForChild("SaveSchemes", math.huge))
	if not load:IsA("RemoteFunction") or not save:IsA("RemoteFunction") or not saveSchemes:IsA("RemoteFunction") then
		return
	end
	local remotes: Remotes = { load = load, save = save, saveSchemes = saveSchemes }
	local gui = Instance.new("ScreenGui")
	gui.Name = "Builder"
	gui.ResetOnSpawn = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	ProximityPromptService.PromptTriggered:Connect(function(prompt)
		if prompt.Name ~= "BuildPrompt" or prompt:GetAttribute("Owner") ~= Players.LocalPlayer.UserId then
			return
		end
		-- Hides every prompt, so nobody plugs in with the builder open.
		ProximityPromptService.Enabled = false
		open(gui, remotes, function()
			ProximityPromptService.Enabled = true
		end)
	end)
end

return Builder
