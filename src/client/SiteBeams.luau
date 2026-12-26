--!strict
-- Keeps the lights over the places of the arena narrow and clear, whether a player looks at them from next to the mast or from
-- across the map, and puts a sign with the place's name on each. models/map/wrecks.luau makes them and gives each layer a width.
-- The rules are in `Shared.SiteBeams`.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Rules = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SiteBeams"))

local SiteBeams = {}

local TAG = "SiteBeam"
-- Seconds between two looks. A mech needs longer to change its distance by a pixel's worth.
local EVERY = 0.1
-- A width that is off by less than this share stays as it is.
local SAME = 0.06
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
}

local function sign(foot: BasePart, color: Color3): BillboardGui?
	local place = foot.Parent and foot.Parent:GetAttribute("ModuleId")
	local name = if typeof(place) == "string" then NAMES[place] else nil
	if not name then
		return nil
	end
	local board = Instance.new("BillboardGui")
	board.Name = "PlaceSign"
	board.LightInfluence = 0
	-- Or its own light is drawn over the text, and cliffs cut it in half.
	board.AlwaysOnTop = true
	board:SetAttribute("Wide", #name * LETTER + 24)
	local plate = Instance.new("TextLabel")
	plate.Size = UDim2.fromScale(1, 1)
	plate.BackgroundColor3 = Color3.new(Rules.edge(color.R, color.G, color.B))
	plate.BorderSizePixel = 0
	plate.Font = Enum.Font.Oswald
	plate.Text = name
	plate.TextColor3 = Color3.new(1, 1, 1)
	plate.TextScaled = true
	plate.Parent = board
	local padding = Instance.new("UIPadding")
	padding.PaddingTop, padding.PaddingBottom = UDim.new(0.08, 0), UDim.new(0.08, 0)
	padding.PaddingLeft, padding.PaddingRight = UDim.new(0, 6), UDim.new(0, 6)
	padding.Parent = plate
	-- The rim in the place's own color.
	local rim = Instance.new("UIStroke")
	rim.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	rim.Color = color
	rim.Thickness = 3
	rim.Parent = plate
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
		sign = sign(foot, color),
		width = 0,
		strength = -1,
		isNext = false,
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
		local size = math.max(screen / 900, SMALLEST) * (if isNext then NEXT_SIGN else 1)
		local wide = board:GetAttribute("Wide") :: number
		board.Enabled = strength > 0 and isInside
		board.Size = UDim2.fromOffset(math.round(wide * size), math.round(SIGN * size))
		board.StudsOffsetWorldSpace = Vector3.new(0, Rules.signHeight(distance), 0)
	end
end

-- `light` is where the sign's light is on the screen, from left to right.
type Shown = { board: BillboardGui, far: number, light: number, spot: Rules.Sign }

-- Keeps the signs apart and on the screen. The next place's sign comes first, then the closest ones.
local function arrange(lights: { [Instance]: Light }, camera: Camera)
	local screen = camera.ViewportSize
	local signs: { Shown } = {}
	for _, light in lights do
		local board = light.sign
		if board and board.Enabled then
			local at = camera:WorldToViewportPoint(light.foot.Position + board.StudsOffsetWorldSpace)
			local wide, high = board.Size.X.Offset, board.Size.Y.Offset
			local x = if at.Z > 0 then Rules.column(at.X, wide, screen.X) else nil
			-- Not `Enabled`, which `show` sets: the two would switch it back and forth.
			local plate = board:FindFirstChildOfClass("TextLabel")
			if plate then
				plate.Visible = x ~= nil
			end
			if x then
				local spot = { x = x, y = at.Y, wide = wide, high = high }
				table.insert(
					signs,
					{ board = board, far = if light.isNext then 0 else at.Z, light = at.X, spot = spot }
				)
			end
		end
	end
	table.sort(signs, function(a: Shown, b: Shown)
		return a.far < b.far
	end)
	local spots: { Rules.Sign } = {}
	for index, sign in signs do
		spots[index] = sign.spot
	end
	for index, y in Rules.rows(spots, screen.Y) do
		local spot = spots[index]
		signs[index].board.SizeOffset = Vector2.new((spot.x - signs[index].light) / spot.wide, (spot.y - y) / spot.high)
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
	RunService.PreRender:Connect(function()
		local camera = workspace.CurrentCamera
		if camera then
			arrange(lights, camera)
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
			for foot, light in lights do
				show(light, distances[foot], foot == nextOne, Rules.isInside(nearest), camera.ViewportSize.Y)
			end
		end
		task.wait(EVERY)
	end
end

return SiteBeams
