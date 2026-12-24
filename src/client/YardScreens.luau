--!strict
-- Draws the big screens on the yard's stage: the mechs of the lobby's top performers, one at a time, turning, with a name beside it, and below it
-- when the next match starts. The frames are mechs.jpg and strip.jpg in docs/screens/yard, and their sizes are twice the ones
-- here. Each device builds the mech itself, and only for screens that it can see. src/server/YardShow.luau says whose turn it is.
local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local YardShow = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("YardShow"))

local YardScreens = {}

-- The canvas, and how many pixels each of its units gets.
local CANVAS, SHARP = Vector2.new(780, 438), 2
local STRIP = Vector2.new(920, 68)
-- From further away than this, or from flatter than this to the side, a screen shows no mech. In studs, and as a cosine.
local REACH, FLATTEST = 3200, 0.2
-- How many parts a device makes in one frame, how often the mech turns a little in a second, and how fast a new one fades
-- in. It turns around once while it is shown.
local AT_ONCE, STEPS, FADE = 8, 30, 0.3
-- The text's column, and the dashes that count the turns.
local COLUMN, DASH, DASH_GAP = 318, 22, 7

local WHITE, SOFT, DIM = Color3.fromHex("#f4f6f8"), Color3.fromHex("#c9d0d8"), Color3.fromHex("#6d747e")
local INK, PLATE, STRIP_COLOR = Color3.fromHex("#10141a"), Color3.fromHex("#1b1e22"), Color3.fromHex("#101214")
local WALL, WALL_LIT, FLOOR = Color3.fromHex("#2b3036"), Color3.fromHex("#59626b"), Color3.fromHex("#33393f")
local BOLD = Font.new(Ui.fonts.title.Family, Enum.FontWeight.Bold)

type Screen = {
	part: BasePart,
	gui: SurfaceGui,
	view: ViewportFrame,
	write: (YardShow.Turn?) -> (),
	-- The turn that the text is about, the one whose mech stands in the window since `from`, and the one being built.
	written: YardShow.Turn?,
	shown: YardShow.Turn?,
	building: YardShow.Turn?,
	from: number,
	seen: boolean,
}

local screens: { [Instance]: Screen } = {}
local turn: YardShow.Turn? = nil

local function box(parent: Instance, x: number, y: number, width: number, height: number, color: Color3): Frame
	local frame = Instance.new("Frame")
	frame.Position, frame.Size = UDim2.fromOffset(x, y), UDim2.fromOffset(width, height)
	frame.BackgroundColor3, frame.BorderSizePixel = color, 0
	frame.Parent = parent
	return frame
end

local function label(parent: Instance, y: number, height: number, size: number, font: Font, color: Color3): TextLabel
	local text = Ui.label(parent, "", size, font)
	text.Position, text.Size = UDim2.fromOffset(32, y), UDim2.fromOffset(COLUMN, height)
	text.TextXAlignment, text.TextTruncate = Enum.TextXAlignment.Left, Enum.TextTruncate.AtEnd
	text.TextColor3 = color
	return text
end

-- Two rings on the floor under the mech: light discs with dark ones on them, as wide as the mech is when it turns.
local function ringUnder(view: ViewportFrame)
	local model = view:FindFirstChildOfClass("Model")
	if not model then
		return
	end
	local frame, size = model:GetBoundingBox()
	local wide = math.sqrt(size.X ^ 2 + size.Z ^ 2)
	local thick = wide * 0.004
	local folder = Instance.new("Folder")
	-- PartPreview.clear takes it out with the mech.
	folder.Name = "Pad"
	for layer, disc in
		{
			{ share = 1, color = SOFT },
			{ share = 0.98, color = FLOOR },
			{ share = 0.86, color = DIM },
			{ share = 0.85, color = FLOOR },
		}
	do
		local part = Instance.new("Part")
		part.Shape, part.Anchored = Enum.PartType.Cylinder, true
		part.Material, part.Color = Enum.Material.SmoothPlastic, disc.color
		part.Size = Vector3.new(thick, wide * disc.share, wide * disc.share)
		part.CFrame = CFrame.new(frame.Position - Vector3.yAxis * (size.Y / 2 + thick * (5 - layer)))
			* CFrame.Angles(0, 0, math.pi / 2)
		part.Parent = folder
	end
	folder.Parent = view
end

-- A lit surface on the front of a part, and the plate that covers all of it.
local function surface(part: BasePart, canvas: Vector2, color: Color3): (SurfaceGui, Frame)
	local gui = Instance.new("SurfaceGui")
	gui.Name = part.Name
	gui.ResetOnSpawn = false
	gui.Adornee, gui.Face = part, Enum.NormalId.Front
	gui.SizingMode, gui.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, canvas * SHARP
	gui.LightInfluence, gui.MaxDistance = 0, 0
	gui.ClipsDescendants = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	local wall = box(gui, 0, 0, canvas.X, canvas.Y, color)
	wall.ClipsDescendants = true
	local sharp = Instance.new("UIScale")
	sharp.Scale = SHARP
	sharp.Parent = wall
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui, wall
end

local function draw(part: BasePart): Screen
	local gui, wall = surface(part, CANVAS, Color3.new(1, 1, 1))
	local shade = Instance.new("UIGradient")
	shade.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, WALL),
		ColorSequenceKeypoint.new(0.68, WALL_LIT),
		ColorSequenceKeypoint.new(1, WALL),
	})
	shade.Parent = wall
	box(wall, 0, CANVAS.Y - 95, CANVAS.X, 95, FLOOR)

	-- Roblox draws no letters over 100 pixels, so the number gets a scale of its own.
	local number = Ui.label(wall, "", 100, BOLD)
	number.AnchorPoint = Vector2.new(1, 0)
	number.Position, number.Size = UDim2.fromOffset(CANVAS.X - 13, -36), UDim2.fromOffset(140, 116)
	number.TextXAlignment = Enum.TextXAlignment.Right
	number.TextColor3, number.TextTransparency = WHITE, 0.91
	local big = Instance.new("UIScale")
	big.Scale = 2.8
	big.Parent = number

	local view = Ui.view(wall)
	view.BackgroundTransparency = 1
	view.Position, view.Size = UDim2.fromOffset(CANVAS.X - 500, 0), UDim2.fromOffset(500, CANVAS.Y)

	local plate = box(wall, 0, 0, 350, CANVAS.Y, PLATE)
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.05),
		NumberSequenceKeypoint.new(0.62, 0.12),
		NumberSequenceKeypoint.new(1, 1),
	})
	fade.Parent = plate

	local tag = box(wall, 32, 31, 126, 40, WHITE)
	local tagText = Ui.label(tag, "TOP PILOTS", 23, Ui.fonts.title)
	tagText.Size, tagText.TextColor3 = UDim2.fromScale(1, 1), INK
	tagText.TextXAlignment = Enum.TextXAlignment.Center

	-- As tall as letters of 66 pixels, which only a long name gets smaller than.
	local name = label(wall, 150, 98, 66, BOLD, WHITE)
	name.TextScaled = true
	local notes = { label(wall, 248, 40, 31, Ui.fonts.title, SOFT), label(wall, 290, 40, 31, Ui.fonts.title, SOFT) }
	local dashes = box(wall, 32, 404, COLUMN, 5, WHITE)
	dashes.BackgroundTransparency = 1

	return {
		part = part,
		gui = gui,
		view = view,
		from = 0,
		seen = false,
		write = function(now)
			number.Text = if now then tostring(now.place) else ""
			name.Text = if now then string.upper(now.name) else "NOBODY YET"
			for index, note in notes do
				note.Text = if now then now.notes[index] or "" else ""
			end
			dashes:ClearAllChildren()
			if not now then
				return
			end
			for at = 1, if now.count > 1 then now.count else 0 do
				box(dashes, (at - 1) * (DASH + DASH_GAP), 0, DASH, 5, if at == now.place then WHITE else DIM)
			end
		end,
	}
end

-- The strip below a screen. Returns what sets its texts.
local function drawStrip(part: BasePart): (SurfaceGui, ({ string }) -> ())
	local gui, wall = surface(part, STRIP, STRIP_COLOR)
	local texts: { TextLabel } = {}
	for index, side in { Enum.TextXAlignment.Left, Enum.TextXAlignment.Center, Enum.TextXAlignment.Right } do
		local text = Ui.label(wall, "", 42, BOLD)
		text.Position, text.Size = UDim2.fromOffset(24, 0), UDim2.new(1, -48, 1, -4)
		text.TextXAlignment, text.TextColor3 = side, if index == 3 then SOFT else WHITE
		texts[index] = text
	end
	return gui,
		function(says)
			-- A single text goes in the middle.
			local first = if #says == 1 then 1 else 0
			for index, text in texts do
				text.Text = says[index - first] or ""
			end
		end
end

-- Whether the player could see what stands on the screen.
local function canSee(screen: Screen): boolean
	local camera = workspace.CurrentCamera
	if not camera then
		return false
	end
	local away = camera.CFrame.Position - screen.part.Position
	return away.Magnitude < REACH and screen.part.CFrame.LookVector:Dot(away.Unit) > FLATTEST
end

-- Name and mech change together, so the old turn stays until the new mech is built.
local function change(screen: Screen, now: YardShow.Turn)
	screen.building = now
	local model = PartPreview.mech(now.build, AT_ONCE)
	if screen.building ~= now then
		model:Destroy()
		return
	end
	screen.building = nil
	screen.write(now)
	PartPreview.putMech(screen.view, tostring(now.id), model)
	ringUnder(screen.view)
	screen.written, screen.shown, screen.from = now, now, os.clock()
	screen.view.ImageTransparency = 1
	TweenService:Create(screen.view, TweenInfo.new(FADE), { ImageTransparency = 0 }):Play()
end

local function check(screen: Screen)
	local now = turn
	screen.seen = canSee(screen)
	if not now or screen.shown == now or screen.building == now then
		return
	end
	if screen.seen then
		task.spawn(change, screen, now)
	elseif screen.written ~= now then
		screen.building, screen.shown = nil, nil
		PartPreview.clear(screen.view)
		screen.write(now)
		screen.written = now
	end
end

local function checkAll()
	for _, screen in screens do
		check(screen)
	end
end

-- A mech that nobody changed since stays as it stands, such as when only one pilot is good enough.
local function receive(new: YardShow.Turn?)
	local old = turn
	if not new then
		turn = nil
		for _, screen in screens do
			screen.building, screen.shown, screen.written = nil, nil, nil
			PartPreview.clear(screen.view)
			screen.write(nil)
		end
		return
	end
	if old and old.id == new.id and HttpService:JSONEncode(old.build) == HttpService:JSONEncode(new.build) then
		old.name, old.place, old.count, old.notes = new.name, new.place, new.count, new.notes
		for _, screen in screens do
			if screen.written == old then
				screen.write(old)
			end
		end
		return
	end
	turn = new
	checkAll()
end

-- Calls `add` for each part with the tag, now and later, and `remove` when one goes.
local function follow(tag: string, add: (BasePart) -> (), remove: (Instance) -> ())
	local function came(part: Instance)
		if part:IsA("BasePart") then
			add(part)
		end
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(came)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(remove)
	for _, part in CollectionService:GetTagged(tag) do
		came(part)
	end
end

-- What the server publishes about the next match. `Players` is how many are queued for it.
local function nextMatch(): { string }
	local state = ReplicatedStorage:FindFirstChild("MatchState")
	local queued = state and state:GetAttribute("Players")
	local timeLeft = state and state:GetAttribute("TimeLeft")
	local isWaiting = state ~= nil and state:GetAttribute("Phase") == "Break"
	return YardShow.strip(
		if typeof(queued) == "number" then queued else 0,
		if isWaiting and typeof(timeLeft) == "number" then timeLeft else nil
	)
end

function YardScreens.start()
	follow(YardShow.SCREEN, function(part)
		if not screens[part] then
			screens[part] = draw(part)
			check(screens[part])
		end
	end, function(part)
		local screen = screens[part]
		if screen then
			screen.building = nil
			screen.gui:Destroy()
			screens[part] = nil
		end
	end)
	local strips: { [Instance]: { gui: SurfaceGui, say: ({ string }) -> () } } = {}
	follow(YardShow.STRIP, function(part)
		if not strips[part] then
			local gui, say = drawStrip(part)
			strips[part] = { gui = gui, say = say }
			say(nextMatch())
		end
	end, function(part)
		local strip = strips[part]
		if strip then
			strip.gui:Destroy()
			strips[part] = nil
		end
	end)

	local waited, checked = 0, 0
	RunService.RenderStepped:Connect(function(passed)
		waited, checked = waited + passed, checked + passed
		if checked > 0.25 then
			checked = 0
			checkAll()
			local says = nextMatch()
			for _, strip in strips do
				strip.say(says)
			end
		end
		if waited < 1 / STEPS or GuiService.ReducedMotionEnabled then
			return
		end
		waited = 0
		for _, screen in screens do
			if screen.seen and screen.shown then
				local round = (os.clock() - screen.from) / YardShow.SECONDS
				PartPreview.aim(screen.view, PartPreview.TURN + round * 2 * math.pi)
			end
		end
	end)

	local remote = ReplicatedStorage:WaitForChild("YardShow", math.huge)
	assert(remote and remote:IsA("RemoteEvent"), "The yard has no show")
	remote.OnClientEvent:Connect(receive)
end

return YardScreens
