--!strict
-- Keeps the lights over the places of the arena narrow and clear, whether a player looks at them from next to the mast or from
-- across the map, and puts a sign with the place's name on each. models/map/wrecks.luau makes them and gives each layer a width.
-- The rules are in `Shared.SiteBeams`.
local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Rules = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SiteBeams"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local SiteBeams = {}

local TAG = "SiteBeam"
-- Seconds between two looks. A mech needs longer to change its distance by a pixel's worth.
local EVERY = 0.1
-- A width that is off by less than this share stays as it is.
local SAME = 0.06
-- What no sign may lie behind, besides the buttons: the pieces of the fight screen, by the name of their screen. On a phone they
-- are in the same part of the picture as the signs.
local PIECES: { [string]: { string } } = {
	MatchHud = { "MatchPlate", "SquadScores", "LevelAndScrap", "Skip", "PowerPanel" },
	WeaponBar = { "Kinds" },
	AbilityDials = { "Dials" },
	Crosshair = { "Energy" },
}
-- Screens that hold only small plates: no sign may lie behind any of them, such as a line of the kill list or a warning.
local PLATES = {
	"KillFeed",
	"CloseWarning",
	"TipPrompt",
	"Spectator",
	"WreckPlate",
	"ClanAlert",
	"SquadAlert",
	"AdminAnnouncement",
}
-- What the signs say, by the module of the place.
local NAMES: { [string]: string? } = {
	ContainerYard = "CONTAINERS",
	PowerPlant = "POWER PLANT",
	TankFarm = "TANK FARM",
	CrushedCars = "CAR STACKS",
	Quarry = "QUARRY",
	Town = "TOWN",
	Harbor = "HARBOR",
	BuildingSite = "BUILD SITE",
	Refinery = "REFINERY",
	Antennas = "ANTENNAS",
	RobotWreck = "DEAD MECH",
	TrainWreck = "TRAINS",
}
-- A sign is this high in pixels on a screen 900 high, and each letter takes this much of its width. The next place's is larger.
local SIGN, LETTER, NEXT_SIGN, SMALLEST = 40, 14, 1.2, 0.6
-- Its icon takes a square at the left, with this share of the sign's height left free around it.
local FREE = 0.17
-- The icons, drawn from plain frames, so none of them is a picture that has to be uploaded. Each shape: the middle, the width and
-- the height as shares of the icon, how far it is turned, how round its corners are (0.5 is a circle), and whether it is a hole in
-- the shapes before it.
type Shape = { x: number, y: number, wide: number, high: number, turn: number?, round: number?, isHole: boolean? }
local ICONS: { [string]: { Shape }? } = {
	-- Three containers, one on top of two.
	ContainerYard = {
		{ x = 0.24, y = 0.76, wide = 0.46, high = 0.34 },
		{ x = 0.76, y = 0.76, wide = 0.46, high = 0.34 },
		{ x = 0.5, y = 0.34, wide = 0.46, high = 0.34 },
	},
	-- A flash.
	PowerPlant = {
		{ x = 0.47, y = 0.29, wide = 0.2, high = 0.6, turn = 28 },
		{ x = 0.5, y = 0.5, wide = 0.62, high = 0.16, turn = -12 },
		{ x = 0.53, y = 0.71, wide = 0.2, high = 0.6, turn = 28 },
	},
	-- Two round tanks and the pipe between them.
	TankFarm = {
		{ x = 0.27, y = 0.5, wide = 0.42, high = 0.84, round = 0.3 },
		{ x = 0.76, y = 0.62, wide = 0.4, high = 0.6, round = 0.3 },
		{ x = 0.5, y = 0.88, wide = 1, high = 0.12 },
		{ x = 0.27, y = 0.36, wide = 0.42, high = 0.07, isHole = true },
		{ x = 0.76, y = 0.52, wide = 0.4, high = 0.07, isHole = true },
	},
	-- Two flat cars on each other.
	CrushedCars = {
		{ x = 0.5, y = 0.7, wide = 1, high = 0.24, round = 0.25 },
		{ x = 0.5, y = 0.52, wide = 0.56, high = 0.2, round = 0.25 },
		{ x = 0.22, y = 0.86, wide = 0.24, high = 0.24, round = 0.5 },
		{ x = 0.78, y = 0.86, wide = 0.24, high = 0.24, round = 0.5 },
		{ x = 0.5, y = 0.28, wide = 0.94, high = 0.18, turn = -7, round = 0.25 },
		{ x = 0.47, y = 0.13, wide = 0.5, high = 0.16, turn = -7, round = 0.25 },
	},
	-- The steps of the pit.
	Quarry = {
		{ x = 0.16, y = 0.5, wide = 0.32, high = 0.9 },
		{ x = 0.46, y = 0.66, wide = 0.32, high = 0.58 },
		{ x = 0.79, y = 0.82, wide = 0.36, high = 0.26 },
	},
	-- A house.
	Town = {
		{ x = 0.5, y = 0.47, wide = 0.62, high = 0.62, turn = 45 },
		{ x = 0.5, y = 0.92, wide = 1, high = 0.36, isHole = true },
		{ x = 0.5, y = 0.72, wide = 0.64, high = 0.5 },
		{ x = 0.5, y = 0.8, wide = 0.2, high = 0.34, isHole = true },
	},
	-- An anchor.
	Harbor = {
		{ x = 0.5, y = 0.15, wide = 0.3, high = 0.3, round = 0.5 },
		{ x = 0.5, y = 0.15, wide = 0.12, high = 0.12, round = 0.5, isHole = true },
		{ x = 0.5, y = 0.6, wide = 0.14, high = 0.72 },
		{ x = 0.5, y = 0.4, wide = 0.5, high = 0.12 },
		{ x = 0.28, y = 0.8, wide = 0.56, high = 0.15, turn = 38 },
		{ x = 0.72, y = 0.8, wide = 0.56, high = 0.15, turn = -38 },
	},
	-- A crane with its load.
	BuildingSite = {
		{ x = 0.32, y = 0.55, wide = 0.15, high = 0.9 },
		{ x = 0.5, y = 0.2, wide = 1, high = 0.14 },
		{ x = 0.84, y = 0.38, wide = 0.07, high = 0.3 },
		{ x = 0.82, y = 0.62, wide = 0.3, high = 0.24 },
		{ x = 0.32, y = 0.94, wide = 0.5, high = 0.12 },
	},
	-- Three chimneys, and one of them burns.
	Refinery = {
		{ x = 0.18, y = 0.64, wide = 0.2, high = 0.7 },
		{ x = 0.5, y = 0.52, wide = 0.2, high = 0.94 },
		{ x = 0.82, y = 0.7, wide = 0.2, high = 0.58 },
		{ x = 0.5, y = 0.92, wide = 1, high = 0.16 },
		{ x = 0.82, y = 0.22, wide = 0.25, high = 0.25, turn = 45, round = 0.2 },
	},
	-- A mast that sends to both sides.
	Antennas = {
		{ x = 0.5, y = 0.26, wide = 0.24, high = 0.24, round = 0.5 },
		{ x = 0.4, y = 0.68, wide = 0.11, high = 0.64, turn = 17 },
		{ x = 0.6, y = 0.68, wide = 0.11, high = 0.64, turn = -17 },
		{ x = 0.23, y = 0.26, wide = 0.1, high = 0.3, round = 0.5 },
		{ x = 0.77, y = 0.26, wide = 0.1, high = 0.3, round = 0.5 },
		{ x = 0.05, y = 0.26, wide = 0.1, high = 0.52, round = 0.5 },
		{ x = 0.95, y = 0.26, wide = 0.1, high = 0.52, round = 0.5 },
	},
	-- The head of a robot.
	RobotWreck = {
		{ x = 0.5, y = 0.56, wide = 0.84, high = 0.68, round = 0.16 },
		{ x = 0.5, y = 0.13, wide = 0.12, high = 0.26 },
		{ x = 0.31, y = 0.5, wide = 0.2, high = 0.2, isHole = true },
		{ x = 0.69, y = 0.5, wide = 0.2, high = 0.2, isHole = true },
		{ x = 0.5, y = 0.76, wide = 0.5, high = 0.08, isHole = true },
	},
	-- The front of a train on its rails.
	TrainWreck = {
		{ x = 0.5, y = 0.42, wide = 0.68, high = 0.76, round = 0.2 },
		{ x = 0.5, y = 0.3, wide = 0.46, high = 0.24, isHole = true },
		{ x = 0.34, y = 0.62, wide = 0.12, high = 0.12, round = 0.5, isHole = true },
		{ x = 0.66, y = 0.62, wide = 0.12, high = 0.12, round = 0.5, isHole = true },
		{ x = 0.2, y = 0.9, wide = 0.12, high = 0.24, turn = 30 },
		{ x = 0.8, y = 0.9, wide = 0.12, high = 0.24, turn = -30 },
		{ x = 0.5, y = 0.92, wide = 0.7, high = 0.09 },
	},
}

type Layer = { beam: Beam, isCore: boolean, clear: NumberSequence, most: number }
-- The ring on the ground under a light: it shows only where the next place is, also right under the mast.
type Light = {
	foot: BasePart,
	layers: { Layer },
	ring: { Beam },
	color: Color3,
	sign: BillboardGui?,
	width: number,
	strength: number,
	isNext: boolean,
	-- How much larger or smaller than on a screen 900 high its sign is, and whether the name shows beside the icon.
	size: number,
	isNamed: boolean?,
	-- Whether its name had room on the fight screen the last time, and whether the sign stood on its light.
	isNameClear: boolean,
	isHome: boolean,
	-- When it last had no free spot for its sign.
	lost: number?,
}

-- A plate in the color of the place with its icon and its name.
local function makeSign(foot: BasePart, color: Color3): BillboardGui?
	local place = foot.Parent and foot.Parent:GetAttribute("ModuleId")
	local id = if typeof(place) == "string" then place else ""
	local name = NAMES[id]
	if not name then
		return nil
	end
	local board = Instance.new("BillboardGui")
	board.Name = "PlaceSign"
	board.LightInfluence = 0
	-- Or its own light is drawn over the text, and cliffs cut it in half.
	board.AlwaysOnTop = true
	board.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	board:SetAttribute("Wide", SIGN + #name * LETTER + 14)
	local ink = Color3.new(Rules.letters(color.R, color.G, color.B))
	local plate = Instance.new("Frame")
	plate.Name = "Plate"
	plate.Size = UDim2.fromScale(1, 1)
	plate.BackgroundColor3 = color
	plate.BorderSizePixel = 0
	plate.Parent = board
	-- A dark rim in the same color, or a bright plate runs into the bright sky.
	local rim = Instance.new("UIStroke")
	rim.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	rim.Color = Color3.new(Rules.edge(color.R, color.G, color.B))
	rim.Thickness = 3
	rim.Parent = plate
	local icon = Instance.new("Frame")
	icon.Name = "Icon"
	icon.BackgroundTransparency = 1
	icon.SizeConstraint = Enum.SizeConstraint.RelativeYY
	icon.Size = UDim2.fromScale(1 - 2 * FREE, 1 - 2 * FREE)
	icon.Position = UDim2.new(0, 8, FREE, 0)
	icon.Parent = plate
	for order, shape in ICONS[id] or {} do
		local piece = Instance.new("Frame")
		piece.AnchorPoint = Vector2.new(0.5, 0.5)
		piece.Position = UDim2.fromScale(shape.x, shape.y)
		piece.Size = UDim2.fromScale(shape.wide, shape.high)
		piece.Rotation = shape.turn or 0
		piece.BackgroundColor3 = if shape.isHole then color else ink
		piece.BorderSizePixel = 0
		piece.ZIndex = order + 1
		if shape.round then
			local corner = Instance.new("UICorner")
			corner.CornerRadius = UDim.new(shape.round, 0)
			corner.Parent = piece
		end
		piece.Parent = icon
	end
	-- The name has the rest of the plate.
	local left = SIGN / board:GetAttribute("Wide") :: number
	local label = Instance.new("TextLabel")
	label.Name = "PlaceName"
	label.BackgroundTransparency = 1
	label.Position = UDim2.fromScale(left, 0.08)
	label.Size = UDim2.new(1 - left, -8, 0.84, 0)
	label.Font = Enum.Font.Oswald
	label.Text = name
	label.TextColor3 = ink
	label.TextScaled = true
	label.Parent = plate
	board.Parent = foot
	return board
end

local function read(foot: BasePart): Light
	local layers: { Layer } = {}
	local ring: { Beam } = {}
	local color = Color3.new(1, 1, 1)
	local whole = 0
	for _, beam in foot:GetChildren() do
		if beam:IsA("Beam") and beam.Name == "Ring" then
			table.insert(ring, beam)
			color = beam.Color.Keypoints[1].Value
		elseif beam:IsA("Beam") then
			whole = math.max(whole, beam.Width0)
		end
	end
	for _, beam in foot:GetChildren() do
		if beam:IsA("Beam") and beam.Name ~= "Ring" then
			-- The most that the layer covers where it was built. What is less than that is its fade.
			local most = 0
			for _, point in beam.Transparency.Keypoints do
				most = math.max(most, 1 - point.Value)
			end
			table.insert(
				layers,
				{ beam = beam, isCore = beam.Width0 < whole * 0.9, clear = beam.Transparency, most = most }
			)
		end
	end
	return {
		foot = foot,
		layers = layers,
		ring = ring,
		color = color,
		sign = makeSign(foot, color),
		width = 0,
		strength = -1,
		isNext = false,
		size = 1,
		isNameClear = true,
		isHome = true,
	}
end

local function away(light: Light, eye: Vector3): number
	local off = light.foot.Position - eye
	return Vector3.new(off.X, 0, off.Z).Magnitude
end

local function show(light: Light, distance: number, isNext: boolean, isInside: boolean, screen: number)
	local width, strength = Rules.width(distance, isNext), Rules.strength(distance)
	for _, part in light.ring do
		part.Enabled = isNext
	end
	local changed = isNext ~= light.isNext or strength ~= light.strength
	if isNext ~= light.isNext or math.abs(width - light.width) > light.width * SAME then
		light.width = width
		for _, layer in light.layers do
			local wide = width * (if layer.isCore then Rules.core(isNext) else 1)
			layer.beam.Width0, layer.beam.Width1 = wide, wide
		end
	end
	if changed then
		light.isNext, light.strength = isNext, strength
		local r, g, b = light.color.R, light.color.G, light.color.B
		for _, layer in light.layers do
			layer.beam.Enabled = strength > 0
			layer.beam.Color = ColorSequence.new(
				if layer.isCore then Color3.new(Rules.middle(r, g, b, isNext)) else Color3.new(Rules.edge(r, g, b))
			)
			local share = Rules.opacity(layer.isCore, isNext) * strength / layer.most
			local points = {}
			for _, point in layer.clear.Keypoints do
				table.insert(points, NumberSequenceKeypoint.new(point.Time, 1 - (1 - point.Value) * share))
			end
			layer.beam.Transparency = NumberSequence.new(points)
		end
	end
	local board = light.sign
	if board then
		light.size = math.max(screen / 900, SMALLEST) * (if isNext then NEXT_SIGN else 1)
		board.Enabled = strength > 0 and isInside
		board.StudsOffsetWorldSpace = Vector3.new(0, Rules.signHeight(distance), 0)
	end
end

-- The sign with its name, or only its icon.
local function setNamed(board: BillboardGui, isNamed: boolean)
	local plate = board:FindFirstChild("Plate") :: Frame
	local label, icon = plate:FindFirstChild("PlaceName") :: TextLabel, plate:FindFirstChild("Icon") :: Frame
	label.Visible = isNamed
	icon.Position = if isNamed then UDim2.new(0, 8, FREE, 0) else UDim2.fromScale(FREE, FREE)
end

-- Whether a player sees it, with everything it is in.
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

-- Where the pieces of the fight screen and its buttons are now, counted from the top left corner of the 3D view, as signs are.
local function readScreen(playerGui: Instance, camera: Camera): { Rules.Box }
	local boxes: { Rules.Box } = {}
	local corner = GuiService:GetGuiInset()
	local function add(item: Instance?)
		if not item or not item:IsA("GuiObject") or item.AbsoluteSize.X <= 0 or not isShown(item) then
			return
		end
		local low = item.AbsolutePosition + corner
		local high = low + item.AbsoluteSize
		local box: Rules.Box = { left = low.X, right = high.X, top = low.Y, bottom = high.Y }
		local isMark = item:HasTag(Ui.CONTROL) and item:FindFirstAncestor("Crosshair") ~= nil
		table.insert(boxes, if isMark then Rules.aim(box, camera.ViewportSize.Y) else box)
	end
	for screen, names in PIECES do
		local gui = playerGui:FindFirstChild(screen)
		for _, name in names do
			add(gui and gui:FindFirstChild(name, true))
		end
	end
	for _, name in PLATES do
		local gui = playerGui:FindFirstChild(name)
		for _, plate in if gui then gui:GetChildren() else {} do
			add(plate)
		end
	end
	-- The alerts stack up below their corner, which has no height of its own.
	local alerts = playerGui:FindFirstChild("Alerts")
	local stack = alerts and alerts:FindFirstChild("Alerts")
	for _, alert in if stack then stack:GetChildren() else {} do
		add(alert)
	end
	for _, control in CollectionService:GetTagged(Ui.CONTROL) do
		add(control)
	end
	local free = GuiService.TopbarInset
	table.insert(boxes, Rules.buttons({ left = free.Min.X, right = free.Max.X, top = free.Min.Y, bottom = free.Max.Y }))
	return boxes
end

-- `x` and `y` are where the foot of a sign is on the screen.
type Shown = { light: Light, board: BillboardGui, far: number, x: number, y: number }

-- Keeps the signs apart, on the screen and clear of the fight screen, whose pieces are `pieces`. The next place's sign comes first,
-- then the closest ones. Only the first few have a name, and only where it has room. Without a free spot close by a sign goes away, and
-- its light stays.
local function arrange(lights: { [Instance]: Light }, camera: Camera, pieces: { Rules.Box })
	local screen = camera.ViewportSize
	local signs: { Shown } = {}
	for _, light in lights do
		local board = light.sign
		if board and board.Enabled then
			local at = camera:WorldToViewportPoint(light.foot.Position + board.StudsOffsetWorldSpace)
			local isSeen = at.Z > 0 and at.X >= 0 and at.X <= screen.X
			-- Not `Enabled`, which `show` sets: the two would switch it back and forth.
			if not isSeen then
				(board:FindFirstChild("Plate") :: Frame).Visible = false
			else
				local far = if light.isNext then 0 else at.Z
				table.insert(signs, { light = light, board = board, far = far, x = at.X, y = at.Y })
			end
		end
	end
	table.sort(signs, function(a: Shown, b: Shown)
		return a.far < b.far
	end)
	local spots: { Rules.Sign }, wasHome: { boolean } = {}, {}
	for index, shown in signs do
		local light = shown.light
		local function spot(width: number): Rules.Sign
			local wide = math.round(width * light.size)
			local high = math.round(SIGN * light.size)
			return { x = Rules.column(shown.x, wide, screen.X), y = shown.y, wide = wide, high = high }
		end
		local whole = spot(shown.board:GetAttribute("Wide") :: number)
		light.isNameClear = Rules.isClear(whole, pieces, light.isNameClear)
		local isNamed = index <= Rules.NAMED and light.isNameClear
		if light.isNamed ~= isNamed then
			light.isNamed = isNamed
			setNamed(shown.board, isNamed)
		end
		spots[index], wasHome[index] = if isNamed then whole else spot(SIGN), light.isHome
	end
	local rows = Rules.rows(spots, screen.Y, pieces, wasHome)
	local now = os.clock()
	for index, shown in signs do
		local spot, y = spots[index], rows[index]
		local plate = shown.board:FindFirstChild("Plate") :: Frame
		shown.light.lost = if y then shown.light.lost else now
		plate.Visible = y ~= nil and Rules.isRested(shown.light.lost, now)
		shown.light.isHome = y == shown.y
		if y then
			shown.board.Size = UDim2.fromOffset(spot.wide, spot.high)
			shown.board.SizeOffset = Vector2.new((spot.x - shown.x) / spot.wide, (spot.y - y) / spot.high)
		end
	end
end

function SiteBeams.start()
	local lights: { [Instance]: Light } = {}
	local function add(foot: Instance)
		if foot:IsA("BasePart") and foot:IsDescendantOf(workspace) then
			lights[foot] = read(foot)
		end
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(foot)
		lights[foot] = nil
	end)
	for _, foot in CollectionService:GetTagged(TAG) do
		add(foot)
	end
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local pieces: { Rules.Box } = {}
	RunService.PreRender:Connect(function()
		local camera = workspace.CurrentCamera
		if camera then
			arrange(lights, camera, pieces)
		end
	end)
	local nextOne: Instance? = nil
	while true do
		local camera = workspace.CurrentCamera
		if camera then
			local distances: { [Instance]: number } = {}
			local nearest = math.huge
			for foot, light in lights do
				distances[foot] = away(light, camera.CFrame.Position)
				nearest = math.min(nearest, distances[foot])
			end
			nextOne = Rules.next(distances, nextOne)
			pieces = if Rules.isInside(nearest) then readScreen(playerGui, camera) else {}
			for foot, light in lights do
				show(light, distances[foot], foot == nextOne, Rules.isInside(nearest), camera.ViewportSize.Y)
			end
		end
		task.wait(EVERY)
	end
end

return SiteBeams
