--!strict
-- What the closing arena says to a pilot in the fight (docs/DESIGN.md): that it is about to close, and, outside the
-- safe ground, how to get back, with red edges around the screen. One plate at the top, under the squads' scores.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ArenaClose = require(Shared:WaitForChild("ArenaClose"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local CloseWarning = {}

local pick = Ui.pick
-- The frame's numbers, on a PC and on a phone.
local ICON, ARROW = pick(26, 18), pick(34, 24)
local ROOM, ENDS = pick(12, 8), pick(7, 4)
-- Under the squads' scores, or this far down from the top of the screen without them.
local GAP, DOWN = pick(8, 4), pick(62, 40)
local STRIPE = 4
-- A screen narrower than this, in pixels, such as a small phone or an upright one.
local NARROW = 830
-- How wide its second line is there, in pixels, and at least where the plate only fits at the top with less.
local NARROW_LINE, LEAST_LINE = 160, 125
-- The room at its right end.
local LAST = pick(18, 11)
-- The crosshair with its marks and words, from the middle of the screen: to each side, to the right, and up and down.
local AIM_LEFT, AIM_RIGHT, AIM_TALL = 40, 72, 36
-- How red the edges are: steady with fewer flashes, or else rising and falling once in this many seconds.
local RED, RED_LOW, RED_HIGH, BEAT = 0.45, 0.35, 0.65, 1.6

-- A warning triangle or an arrow, drawn as lines so that it needs no picture. Points are shares of its square.
local function drawing(parent: Instance, size: number, strokes: number): (Frame, { Path2D })
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(size, size)
	holder.Parent = parent
	local made: { Path2D } = {}
	for at = 1, strokes do
		local path = Instance.new("Path2D")
		-- In real pixels, because the UIScale of a big screen leaves it alone.
		path.Thickness = math.max(2, math.round(size * 0.11)) * TvScale.now()
		path.Parent = holder
		made[at] = path
	end
	return holder, made
end

-- Sets a path through `points`, turned clockwise by `turn` degrees around the middle.
local function trace(path: Path2D, points: { Vector2 }, turn: number)
	local cos, sin = math.cos(math.rad(turn)), math.sin(math.rad(turn))
	local control: { Path2DControlPoint } = {}
	for at, point in points do
		local x, y = point.X - 0.5, point.Y - 0.5
		control[at] = Path2DControlPoint.new(UDim2.fromScale(0.5 + x * cos - y * sin, 0.5 + x * sin + y * cos))
	end
	path:SetControlPoints(control)
end

local TRIANGLE = {
	Vector2.new(0.5, 0.1),
	Vector2.new(0.95, 0.9),
	Vector2.new(0.05, 0.9),
	Vector2.new(0.5, 0.1),
}
local MARK, DOT = { Vector2.new(0.5, 0.42), Vector2.new(0.5, 0.64) }, { Vector2.new(0.5, 0.76), Vector2.new(0.5, 0.79) }
-- Up is ahead.
local AHEAD = {
	Vector2.new(0.5, 0.95),
	Vector2.new(0.5, 0.08),
	Vector2.new(0.14, 0.45),
	Vector2.new(0.5, 0.08),
	Vector2.new(0.86, 0.45),
}

local function label(parent: Instance, order: number, font: Font): TextLabel
	local made = Ui.label(parent, "", 14, font)
	made.TextWrapped = false
	made.AutomaticSize = Enum.AutomaticSize.XY
	made.Size = UDim2.new()
	made.LayoutOrder = order
	return made
end

local function redEdge(parent: Instance, size: UDim2, anchor: Vector2, turn: number): Frame
	local edge = Instance.new("Frame")
	edge.Name = "CloseEdge"
	edge.AnchorPoint = anchor
	edge.Position = UDim2.fromScale(anchor.X, anchor.Y)
	edge.Size = size
	edge.BackgroundColor3 = Ui.colors.bad
	edge.BorderSizePixel = 0
	edge.Visible = false
	local shade = Instance.new("UIGradient")
	shade.Transparency = NumberSequence.new(0, 1)
	shade.Rotation = turn
	shade.Parent = edge
	edge.Parent = parent
	return edge
end

function CloseWarning.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))
	local playerGui = player:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "CloseWarning"
	gui.ResetOnSpawn = false
	gui.Enabled = false

	-- The kill list finds it by this name to keep clear of it.
	local banner = Instance.new("Frame")
	banner.Name = "Banner"
	banner.AnchorPoint = Vector2.new(0.5, 0)
	banner.BorderSizePixel = 0
	Ui.corner(banner, 2)
	banner.Parent = gui
	local stripe = Instance.new("Frame")
	stripe.BorderSizePixel = 0
	stripe.BackgroundColor3 = Ui.colors.warn
	stripe.Size = UDim2.new(0, STRIPE, 1, 0)
	stripe.Parent = banner
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Parent = banner
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft, padding.PaddingRight = UDim.new(0, ROOM), UDim.new(0, LAST)
	padding.PaddingTop, padding.PaddingBottom = UDim.new(0, ENDS), UDim.new(0, ENDS)
	padding.Parent = row
	local inRow = Ui.list(row, ROOM, true)
	inRow.VerticalAlignment = Enum.VerticalAlignment.Center
	local function fitBanner()
		banner.Size = row.Size
	end
	row:GetPropertyChangedSignal("Size"):Connect(fitBanner)
	Ui.hug(row, inRow, Enum.AutomaticSize.XY)
	fitBanner()
	local icon, iconLines = drawing(row, ICON, 3)
	icon.LayoutOrder = 1
	local text = Instance.new("Frame")
	text.BackgroundTransparency = 1
	text.LayoutOrder = 2
	text.Parent = row
	Ui.hug(text, Ui.list(text, 0), Enum.AutomaticSize.XY)
	local head = label(text, 1, Ui.fonts.title)
	local under = label(text, 2, Ui.fonts.body)
	local arrow, arrowLines = drawing(row, ARROW, 1)
	arrow.LayoutOrder = 3
	arrowLines[1].Color3 = Ui.colors.head
	arrowLines[1].Thickness = math.round(ARROW * 0.16) * TvScale.now()

	for at, points in { TRIANGLE, MARK, DOT } do
		trace(iconLines[at], points, 0)
	end
	gui.Parent = playerGui

	-- The red edges go on the screen that reaches past a notch, over the ones of a hit.
	local edges: { Frame } = {}
	task.spawn(function()
		local glass = assert(playerGui:WaitForChild("DamageEdges", math.huge))
		edges = {
			redEdge(glass, UDim2.fromScale(1, 0.24), Vector2.new(0, 0), 90),
			redEdge(glass, UDim2.fromScale(1, 0.24), Vector2.new(0, 1), 270),
			redEdge(glass, UDim2.fromScale(0.16, 1), Vector2.new(0, 0), 0),
			redEdge(glass, UDim2.fromScale(0.16, 1), Vector2.new(1, 0), 180),
		}
	end)

	-- What the plate has to keep clear of, as the fight's other screens stand now.
	local function inTheWay(): { ArenaClose.Box }
		local boxes: { ArenaClose.Box } = {}
		local plates = { { "MatchHud", "MatchPlate" }, { "WeaponBar", "Kinds" }, { "TipPrompt", "KnockedOver" } }
		for _, each in plates do
			local screen = playerGui:FindFirstChild(each[1])
			local piece = screen and screen:FindFirstChild(each[2], true)
			if piece and piece:IsA("GuiObject") and piece.Visible and piece.AbsoluteSize.Y > 0 then
				local at, size = TvScale.at(piece.AbsolutePosition - gui.AbsolutePosition), TvScale.size(piece)
				local box = { left = at.X, right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y }
				local isTip = each[1] == "TipPrompt"
				table.insert(boxes, if isTip then ArenaClose.leftOf(box, TvScale.size(gui).X) else box)
			end
		end
		for _, box in TouchButtons.boxes(gui.AbsolutePosition) do
			table.insert(boxes, box)
		end
		-- The middle of the whole screen, which this one starts below the strip of.
		local screen, strip = TvScale.size(gui), TopStrip.height()
		local x, y = screen.X / 2, (screen.Y + strip) / 2 - strip
		table.insert(boxes, { left = x - AIM_LEFT, right = x + AIM_RIGHT, top = y - AIM_TALL, bottom = y + AIM_TALL })
		return boxes
	end

	local function place()
		local screen = TvScale.size(gui)
		-- The scores lie in the strip beside Roblox's buttons, above this screen.
		local top = DOWN - TopStrip.height()
		local hud = playerGui:FindFirstChild("MatchHud")
		local scores = hud and hud:FindFirstChild("SquadScores")
		if scores and scores:IsA("GuiObject") and scores.Visible and scores.AbsoluteSize.Y > 0 then
			top = TvScale.at(scores.AbsolutePosition - gui.AbsolutePosition).Y + TvScale.size(scores).Y + GAP
		end
		local boxes, tall, width = inTheWay(), TvScale.size(banner).Y, TvScale.size(banner).X
		-- On a narrow screen the lines break, so the plate fits beside the weapons and buttons. Where that isn't enough,
		-- it gets narrower and leaves out the triangle.
		local isNarrow, hasIcon = screen.X < NARROW, true
		if isNarrow then
			local sides = ROOM + LAST + if arrow.Visible then ARROW + ROOM else 0
			local free = ArenaClose.room(screen.X, tall, top, boxes, GAP) - sides
			local words = TvScale.size(head).X
			local wide = math.max(words, NARROW_LINE)
			if free < wide + ICON + ROOM and free >= math.max(words, LEAST_LINE) then
				wide, hasIcon = math.min(free, wide), false
			end
			under.Size = UDim2.fromOffset(wide, 0)
			width = sides + wide + if hasIcon then ICON + ROOM else 0
		else
			under.Size = UDim2.new()
		end
		icon.Visible = hasIcon
		under.TextWrapped = isNarrow
		under.AutomaticSize = if isNarrow then Enum.AutomaticSize.Y else Enum.AutomaticSize.XY
		-- A plate wider than the room between Roblox's buttons stays below them.
		local left, right = TopStrip.taken(gui)
		if (screen.X - width) / 2 < math.max(left, right) then
			top = math.max(top, GAP)
		end
		local x, y = ArenaClose.place(screen.X, width, tall, top, boxes, GAP)
		banner.Position = UDim2.fromOffset(x + width / 2, y)
	end

	local function write(isOutside: boolean, first: string, second: string)
		banner.BackgroundColor3 = if isOutside then Ui.colors.bad else Ui.colors.steel
		banner.BackgroundTransparency = if isOutside then 0 else Ui.PANEL_FADE
		stripe.Visible = not isOutside
		arrow.Visible = isOutside
		for _, path in iconLines do
			path.Color3 = if isOutside then Ui.colors.head else Ui.colors.warn
		end
		head.Text = string.upper(first)
		head.TextSize = if isOutside then Ui.text(21, 14) else Ui.text(19, 13)
		head.TextColor3 = Ui.colors.head
		under.Text = second
		under.TextSize = if isOutside then Ui.text(15, 11) else Ui.text(14, 11)
		under.TextColor3 = if isOutside then Ui.colors.head else Ui.colors.dim
	end

	RunService.PreRender:Connect(function()
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local at, movesAt = state:GetAttribute("CloseMiddle"), state:GetAttribute("CloseMovesAt")
		local start, final = state:GetAttribute("CloseStart"), state:GetAttribute("CloseFinal")
		local camera = workspace.CurrentCamera
		local isOutside = false
		local words: string? = nil
		if
			mech
			and mech:IsA("Model")
			and mech:GetAttribute("InMatch") == true
			and typeof(at) == "Vector3"
			and typeof(movesAt) == "number"
			and typeof(start) == "number"
			and typeof(final) == "number"
			and camera
		then
			local plan = { middle = { x = at.X, z = at.Z }, start = start, final = final }
			local now = workspace:GetServerTimeNow()
			local frame = mech:GetBoundingBox()
			local spot = { x = frame.Position.X, z = frame.Position.Z }
			local past = ArenaClose.out(plan, spot) - ArenaClose.radiusAt(plan, movesAt, now)
			-- The server says who is outside, and it is the one that drains them.
			isOutside = mech:GetAttribute("Outside") == true
			if isOutside then
				words = ArenaClose.outsideWords(past)
				local shown = if TvScale.size(gui).X < NARROW then (string.gsub(words, ", ", ",\n")) else words
				write(true, shown, ArenaClose.OUTSIDE_COSTS)
				local look = camera.CFrame.LookVector
				trace(arrowLines[1], AHEAD, ArenaClose.bearing(spot, plan.middle, look.X, look.Z))
			else
				words = ArenaClose.warning(movesAt, now)
				if words then
					write(false, words, ArenaClose.insideWords(-past))
				end
			end
		end
		gui.Enabled = words ~= nil and not HangarMenu.isOpen() and not Tablet.isOpen()
		if gui.Enabled then
			place()
		end
		local strength = 0
		if isOutside then
			local wave = (1 + math.sin(os.clock() / BEAT * 2 * math.pi)) / 2
			strength = if PlayerSettings.hasFewerFlashes() then RED else RED_LOW + (RED_HIGH - RED_LOW) * wave
		end
		for _, edge in edges do
			edge.Visible = gui.Enabled and strength > 0
			edge.BackgroundTransparency = 1 - strength
		end
	end)
end

return CloseWarning
