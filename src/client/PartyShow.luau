--!strict
-- The lights of the party on the dance car: a floor whose tiles change color, and lamps that sweep over the dancers. Calm
-- on purpose: one change a second, and nothing flashes. With reduced motion the lights stand still.
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")

local PartyShow = {}

-- Seconds between two changes of the floor, and how long a tile takes to change.
local BEAT, CHANGE = 1, 0.35
-- From further away than this nobody can see the lights move, in studs.
local SEEN_FROM = 1500
-- How far a lamp swings to each side, in radians, and the seconds for one swing there and back.
local SWING, SWING_TIME = math.rad(16), 7
local REACH, ANGLE, BRIGHTNESS = 60, 34, 6
-- The beam you can see in the air: how long it is, how wide at both ends, and how see-through.
local BEAM_LONG, BEAM_TOP, BEAM_END, BEAM_FADE = 38, 1.5, 17, 0.8
local FLOOR = {
	Color3.fromHex("#ffb02e"),
	Color3.fromHex("#8b3dff"),
	Color3.fromHex("#1d2024"),
	Color3.fromHex("#ff6a3d"),
	Color3.fromHex("#5fd0ff"),
	Color3.fromHex("#1d2024"),
}

type Tile = { part: BasePart, number: number }
type Lamp = { holder: Attachment, home: CFrame, number: number }

-- The color of a tile in one beat. Neighbors never share one for long.
local function colorOf(number: number, beat: number): Color3
	return FLOOR[(number * 5 + number // 6 * 2 + beat * (1 + number % 2)) % #FLOOR + 1]
end

local function light(holder: Attachment, isTouch: boolean): Lamp
	local color = holder:GetAttribute("Color")
	local tint = if typeof(color) == "Color3" then color else Color3.new(1, 1, 1)
	if not isTouch then
		local spot = Instance.new("SpotLight")
		spot.Face = Enum.NormalId.Front
		spot.Color, spot.Range, spot.Angle, spot.Brightness = tint, REACH, ANGLE, BRIGHTNESS
		spot.Parent = holder
	end
	local far = Instance.new("Attachment")
	far.Name = "SpotEnd"
	far.Parent = holder.Parent
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = holder, far
	beam.Width0, beam.Width1 = BEAM_TOP, BEAM_END
	beam.FaceCamera = true
	beam.Segments = 1
	beam.LightEmission = 0.6
	beam.Color = ColorSequence.new(tint)
	beam.Transparency = NumberSequence.new(BEAM_FADE, 1)
	beam.Parent = holder
	local number = holder:GetAttribute("Number")
	return { holder = holder, home = holder.CFrame, number = if type(number) == "number" then number else 1 }
end

local function run(car: Model, isTouch: boolean)
	local tiles: { Tile }, lamps: { Lamp }, ends: { Attachment } = {}, {}, {}
	for _, item in car:GetDescendants() do
		local number = item:GetAttribute("Number")
		if item.Name == "Tile" and item:IsA("BasePart") and type(number) == "number" then
			table.insert(tiles, { part = item, number = number })
		elseif item.Name == "Spot" and item:IsA("Attachment") then
			local lamp = light(item, isTouch)
			table.insert(lamps, lamp)
			local beam = item:FindFirstChildOfClass("Beam")
			local far = beam and beam.Attachment1
			if far then
				ends[#lamps] = far
			end
		end
	end
	local function step(time: number)
		local beat = time // BEAT
		local share = math.min(time % BEAT / CHANGE, 1)
		for _, tile in tiles do
			tile.part.Color = colorOf(tile.number, beat - 1):Lerp(colorOf(tile.number, beat), share)
		end
		for index, lamp in lamps do
			local turn = math.sin(time / SWING_TIME * 2 * math.pi + lamp.number * 1.7) * SWING
			local frame = lamp.home * CFrame.Angles(turn * 0.5, turn, 0)
			lamp.holder.CFrame = frame
			ends[index].CFrame = frame * CFrame.new(0, 0, -BEAM_LONG)
		end
	end
	step(0)
	if GuiService.ReducedMotionEnabled then
		return
	end
	local time = 0
	local moving: RBXScriptConnection? = nil
	moving = RunService.PreRender:Connect(function(passed)
		time += passed
		local camera = workspace.CurrentCamera
		if camera and (camera.CFrame.Position - car:GetPivot().Position).Magnitude < SEEN_FROM then
			step(time)
		end
	end)
	-- A car that the server destroys is only taken out of the world here.
	car.AncestryChanged:Connect(function()
		if moving and not car:IsDescendantOf(workspace) then
			moving:Disconnect()
			moving = nil
		end
	end)
end

function PartyShow.start()
	local isTouch = game:GetService("UserInputService").PreferredInput == Enum.PreferredInput.Touch
	local function added(item: Instance)
		if item.Name == "DanceCar" and item:IsA("Model") then
			run(item, isTouch)
		end
	end
	workspace.ChildAdded:Connect(added)
	for _, item in workspace:GetChildren() do
		added(item)
	end
end

return PartyShow
