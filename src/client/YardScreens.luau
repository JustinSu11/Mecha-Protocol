--!strict
-- Draws the big screens on the yard's stage: the mechs of the lobby's top performers, one at a time, turning, with a name
-- beside it, or the scores while a fight is on. The strip below says when the next match starts or how the fight stands. The
-- frames are mechs.jpg, scores.jpg and strip.jpg in docs/screens/yard, and their sizes are twice the ones here. Each device
-- builds the mech itself, and only for screens that it can see. src/server/YardShow.luau says whose turn it is.
local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Scoreboard = require(Shared:WaitForChild("Scoreboard"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local YardShow = require(Shared:WaitForChild("YardShow"))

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
-- The table of scores: where its first row starts, how high a row is and how far apart they are, and how much of a row the
-- line below the best squad fills.
local ROWS_TOP, ROW, ROW_STEP, LONGEST = 82, 62, 68, 0.92

local WHITE, SOFT, DIM = Color3.fromHex("#f4f6f8"), Color3.fromHex("#c9d0d8"), Color3.fromHex("#6d747e")
local INK, PLATE, STRIP_COLOR = Color3.fromHex("#10141a"), Color3.fromHex("#1b1e22"), Color3.fromHex("#101214")
local WALL, WALL_LIT, FLOOR = Color3.fromHex("#2b3036"), Color3.fromHex("#59626b"), Color3.fromHex("#33393f")
local PLACE, OUT, ROW_COLOR = Color3.fromHex("#b4bdc7"), Color3.fromHex("#8d959f"), Color3.fromHex("#24272c")
local BOLD = Font.new(Ui.fonts.title.Family, Enum.FontWeight.Bold)

-- The scores of the fight that is on, or of the one that just ended.
type Fight = { text: string, isOver: boolean, alive: number, scores: { YardShow.Score } }

type Screen = {
	part: BasePart,
	gui: SurfaceGui,
	view: ViewportFrame,
	write: (YardShow.Turn?) -> (),
	-- Shows the table of scores over everything else, or takes it away.
	list: (Fight?) -> (),
	listed: Fight?,
	-- The turn that the text is about, the one whose mech stands in the window since `from`, and the one being built.
	written: YardShow.Turn?,
	shown: YardShow.Turn?,
	building: YardShow.Turn?,
	from: number,
	seen: boolean,
}

local screens: { [Instance]: Screen } = {}
local turn: YardShow.Turn? = nil
local fight: Fight? = nil

local function box(parent: Instance, x: number, y: number, width: number, height: number, color: Color3): Frame
	local frame = Instance.new("Frame")
	frame.Position, frame.Size = UDim2.fromOffset(x, y), UDim2.fromOffset(width, height)
	frame.BackgroundColor3, frame.BorderSizePixel = color, 0
	frame.Parent = parent
	return frame
end

-- A line of the column with letters of `size` pixels, which only a line that is too long for it gets smaller than.
local function label(parent: Instance, y: number, size: number, font: Font, color: Color3): TextLabel
	local text = Ui.label(parent, "", size, font)
	text.Position, text.Size = UDim2.fromOffset(32, y), UDim2.fromOffset(COLUMN, math.round(size * TextPx.LINE))
	text.TextXAlignment, text.TextScaled = Enum.TextXAlignment.Left, true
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

-- A white tag in the top left corner. Its text is as wide as `width`.
local function tagOn(parent: Instance, text: string, width: number): (Frame, TextLabel)
	local tag = box(parent, 32, 31, width, 40, WHITE)
	local words = Ui.label(tag, text, 23, Ui.fonts.title)
	words.Size, words.TextColor3 = UDim2.fromScale(1, 1), INK
	words.TextXAlignment = Enum.TextXAlignment.Center
	return tag, words
end

-- The table of scores. Returns the plate it stands on and what fills it.
local function drawScores(wall: Frame): (Frame, (Fight) -> ())
	local plate = box(wall, 0, 0, CANVAS.X, CANVAS.Y, Color3.new(1, 1, 1))
	plate.Visible = false
	plate.ZIndex = 2
	local shade = Instance.new("UIGradient")
	shade.Rotation = 30
	shade.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromHex("#3b434b")),
		ColorSequenceKeypoint.new(0.7, ROW_COLOR),
		ColorSequenceKeypoint.new(1, ROW_COLOR),
	})
	shade.Parent = plate
	local tag, words = tagOn(plate, "", 65)

	type Row = { frame: Frame, place: TextLabel, names: TextLabel, score: TextLabel, line: Frame }
	local rows: { Row } = {}
	local wide = CANVAS.X - 64
	for index = 1, YardShow.ROWS do
		local frame = box(plate, 32, ROWS_TOP + (index - 1) * ROW_STEP, wide, ROW, ROW_COLOR)
		local function text(x: number, width: number, font: Font): TextLabel
			local new = Ui.label(frame, "", 32, font)
			new.Position, new.Size = UDim2.fromOffset(x, 0), UDim2.fromOffset(width, ROW - 4)
			return new
		end
		local place, names = text(17, 35, Ui.fonts.title), text(67, 500, Ui.fonts.title)
		place.TextColor3 = PLACE
		-- As tall as letters of 32 pixels, which only the names of a big squad get smaller than.
		names.Position, names.Size = UDim2.fromOffset(67, (ROW - 4 - 47) / 2), UDim2.fromOffset(500, 47)
		names.TextScaled, names.RichText = true, true
		local score = text(wide - 17 - 124, 124, BOLD)
		score.TextXAlignment = Enum.TextXAlignment.Right
		rows[index] =
			{ frame = frame, place = place, names = names, score = score, line = box(frame, 0, ROW - 4, 0, 4, WHITE) }
	end

	return plate,
		function(now)
			words.Text = if now.isOver then "FINAL" else "LIVE"
			tag.Size = UDim2.fromOffset(if now.isOver then 80 else 65, 40)
			for index, row in rows do
				local entry = now.scores[index]
				row.frame.Visible = entry ~= nil
				if entry then
					local names = UiText.escape(string.upper(entry.names))
					row.place.Text, row.score.Text = tostring(entry.place), UiText.number(entry.score)
					row.names.Text = if entry.alive then names else `<s>{names}</s>`
					row.names.TextColor3 = if entry.alive then WHITE else OUT
					row.score.TextColor3 = if entry.alive then WHITE else OUT
					row.frame.BackgroundTransparency = if entry.alive then 0.12 else 0.4
					-- A destroyed squad can't win anymore, so nothing measures it.
					row.line.Visible = entry.alive
					row.line.Size = UDim2.new(entry.share * LONGEST, 0, 0, 4)
				end
			end
		end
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

	tagOn(wall, "TOP PILOTS", 126)

	local name = label(wall, 150, 66, BOLD, WHITE)
	local notes = { label(wall, 245, 31, Ui.fonts.title, SOFT), label(wall, 287, 31, Ui.fonts.title, SOFT) }
	local dashes = box(wall, 32, 404, COLUMN, 5, WHITE)
	dashes.BackgroundTransparency = 1
	local scores, fill = drawScores(wall)

	return {
		part = part,
		gui = gui,
		view = view,
		from = 0,
		seen = false,
		list = function(now)
			scores.Visible = now ~= nil
			-- A mech that nobody sees costs nothing.
			view.Visible = now == nil
			if now then
				fill(now)
			end
		end,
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
	-- The scores change all the time, so a screen that nobody sees only gets them once somebody looks.
	if screen.listed ~= fight and (screen.seen or not fight) then
		screen.listed = fight
		screen.list(fight)
	end
	if fight then
		return
	end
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

-- The scores the server publishes during a fight, and until the results close.
local function readFight(state: Instance?): Fight?
	local phase = state and state:GetAttribute("Phase")
	local text = state and state:GetAttribute("Scoreboard")
	if (phase ~= "Fight" and phase ~= "End") or typeof(text) ~= "string" or text == "" then
		return nil
	end
	local isOver = phase == "End"
	if fight and fight.text == text and fight.isOver == isOver then
		return fight
	end
	local rows = Scoreboard.decode(text)
	local alive = 0
	for _, row in rows do
		alive += if row.alive then 1 else 0
	end
	return { text = text, isOver = isOver, alive = alive, scores = YardShow.scores(rows) }
end

-- What the server publishes about the fight that is on, or about the next one. `Players` is how many are queued for it.
local function news(state: Instance?): { string }
	local left = state and state:GetAttribute("TimeLeft")
	if fight and not fight.isOver and typeof(left) == "number" then
		return YardShow.fightStrip(left, fight.alive)
	end
	local queued = state and state:GetAttribute("Players")
	local isWaiting = state ~= nil and state:GetAttribute("Phase") == "Break"
	return YardShow.strip(
		if typeof(queued) == "number" then queued else 0,
		if isWaiting and typeof(left) == "number" then left else nil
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
			say(news(ReplicatedStorage:FindFirstChild("MatchState")))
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
			local state = ReplicatedStorage:FindFirstChild("MatchState")
			fight = readFight(state)
			checkAll()
			local says = news(state)
			for _, strip in strips do
				strip.say(says)
			end
		end
		if waited < 1 / STEPS or GuiService.ReducedMotionEnabled then
			return
		end
		waited = 0
		for _, screen in screens do
			if screen.seen and screen.shown and not fight then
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
