--!strict
-- Shows the sparks of `SparkPlan` on a screen, with Roblox's particles for interfaces. Nothing shows for a player who
-- asked for less movement, and the bright parts stay away for one who asked for fewer flashes.
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FxImages = require(Shared:WaitForChild("FxImages"))
local SparkPlan = require(Shared:WaitForChild("SparkPlan"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))

local UiSparks = {}

UiSparks.USUAL, UiSparks.SPECIAL = SparkPlan.USUAL, SparkPlan.SPECIAL

-- Where something is inside its parent: its middle and its size, in offset.
export type Spot = { x: number, y: number, width: number, height: number }

-- How long a bar takes to fill behind its welding spark.
local WELD_TIME = 0.8
-- The pictures of smoke are 4 by 4 on a sheet, and each particle shows one of them.
local SHEETS: { [string]: boolean } = { Haze = true }

-- The first burst would be over before its pictures are there.
task.spawn(function()
	local pictures = {}
	for _, name in { "Ember", "Flare", "Glow", "Haze", "Needle" } do
		table.insert(pictures, FxImages[name])
	end
	ContentProvider:PreloadAsync(pictures)
end)

-- A curve as Roblox takes it. `differs` is how far a particle can be off, as a share.
local function sequence(curve: SparkPlan.Curve, by: number, differs: number): NumberSequence
	local points = {}
	for _, point in curve do
		local value = point[2] * by
		table.insert(points, NumberSequenceKeypoint.new(point[1], value, math.abs(value) * differs))
	end
	return NumberSequence.new(points)
end

local function emitter(parent: GuiObject, layer: SparkPlan.Layer): ParticleEmitter2D
	local made = Instance.new("ParticleEmitter2D")
	made.Name = layer.picture
	made.Enabled = false
	made.TextureContent = Content.fromUri(FxImages[layer.picture])
	if SHEETS[layer.picture] then
		made.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		made.FlipbookFramerate = NumberRange.new(0)
		made.FlipbookStartRandom = true
	end
	made.EmissionMode = if layer.isAnywhere
		then Enum.ParticleEmitter2DEmissionMode.BoundingBox
		else Enum.ParticleEmitter2DEmissionMode.Point
	made.EmissionOffset = Vector2.new(layer.x, layer.y)
	made.EmissionSpread = Vector2.zero
	made.EmissionAngle, made.SpreadAngle = layer.angle, layer.fan
	made.ZIndex = layer.order
	made.Blend = layer.shine
	made.Rate = layer.rate
	made.Lifetime = NumberRange.new(layer.life[1], layer.life[2])
	made.Speed = NumberRange.new(layer.speed[1], layer.speed[2])
	made.Drag = layer.drag
	made.Acceleration = Vector2.new(0, layer.fall)
	made.Rotation = NumberRange.new(layer.turn[1], layer.turn[2])
	made.RotSpeed = NumberRange.new(layer.spin[1], layer.spin[2])
	-- Roblox counts from the middle of a particle to its edge.
	made.Size = sequence(layer.size, 0.5, layer.differs)
	made.Squash = sequence(layer.squash, 1, 0)
	made.Transparency = sequence(layer.fade, 1, 0)
	local colors = {}
	for _, point in layer.colors do
		table.insert(colors, ColorSequenceKeypoint.new(point.at, Color3.fromHex(point.hex)))
	end
	made.Color = ColorSequence.new(colors)
	made.Parent = parent
	return made
end

-- A frame nobody sees, as big as `parent`, that a burst comes from. Make it after what the burst should be in front of
-- and before what should be in front of the burst: with the same ZIndex, Roblox draws things in the order they were made.
-- A ZIndex below the others doesn't work, because on most of our screens that is behind the whole window.
function UiSparks.bed(parent: GuiObject): Frame
	local bed = Instance.new("Frame")
	bed.Name = "SparkBed"
	bed.BackgroundTransparency = 1
	bed.Size = UDim2.fromScale(1, 1)
	bed.ZIndex = parent.ZIndex
	bed.Parent = parent
	return bed
end

-- A frame nobody sees that the particles come from, at a spot in `parent`. An earlier one under the same parent goes, so
-- presses don't pile up.
local function holder(parent: GuiObject, spot: Spot, order: number): Frame
	local old = parent:FindFirstChild("Sparks")
	if old then
		old:Destroy()
	end
	local frame = Instance.new("Frame")
	frame.Name = "Sparks"
	frame.BackgroundTransparency = 1
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromOffset(spot.x, spot.y)
	frame.Size = UDim2.fromOffset(spot.width, spot.height)
	frame.ZIndex = order
	frame.Parent = parent
	return frame
end

local function fill(frame: Frame, layers: { SparkPlan.Layer }): { { emitter: ParticleEmitter2D, count: number } }
	local isCalm = PlayerSettings.hasFewerFlashes()
	local made = {}
	for _, layer in layers do
		if not (isCalm and layer.isFlash) then
			table.insert(made, { emitter = emitter(frame, layer), count = layer.count })
		end
	end
	return made
end

-- Lets everything go at once, or so fast that it looks like it.
local function emit(frame: Frame, layers: { SparkPlan.Layer })
	local made = fill(frame, layers)
	task.spawn(function()
		-- The frame has no size before it was drawn once.
		RunService.PreRender:Wait()
		for _, one in made do
			one.emitter.Rate = SparkPlan.pulseRate(one.count)
			one.emitter.Enabled = true
		end
		local passed, last = 0, 0
		while passed + last / 2 < SparkPlan.PULSE do
			last = RunService.PreRender:Wait()
			passed += last
		end
		for _, one in made do
			one.emitter.Enabled = false
		end
	end)
	task.delay(SparkPlan.PULSE + SparkPlan.tail(layers) + 0.2, function()
		frame:Destroy()
	end)
end

-- A burst at `spot` in a bed.
function UiSparks.burst(bed: GuiObject, spot: Spot, strength: number)
	if GuiService.ReducedMotionEnabled then
		return
	end
	emit(holder(bed, spot, bed.ZIndex), SparkPlan.burst(strength, spot.width, spot.height))
end

-- A pressed button: the burst from the bed behind its plate, and the heat from the one on its face, with a rim that
-- glows and cools down to `rimColor`. The face has to clip what is in it.
function UiSparks.press(behind: GuiObject, onFace: GuiObject, rim: UIStroke, rimColor: Color3, size: Vector2)
	if GuiService.ReducedMotionEnabled then
		return
	end
	local spot = { x = size.X / 2, y = size.Y / 2, width = size.X, height = size.Y }
	UiSparks.burst(behind, spot, SparkPlan.USUAL)
	emit(holder(onFace, spot, onFace.ZIndex), SparkPlan.face(SparkPlan.USUAL, size.Y))
	if not PlayerSettings.hasFewerFlashes() then
		rim.Color = Color3.fromHex(SparkPlan.WHITE)
		TweenService:Create(rim, TweenInfo.new(0.4, Enum.EasingStyle.Linear), { Color = rimColor }):Play()
	end
end

-- Fills a bar with a welding spark at its tip, `wait` seconds from now. `show` draws the bar at that share of the way
-- and returns where its tip is, from 0 to 1. Without movement the bar stays as it is, which is full.
function UiSparks.weld(bar: GuiObject, wait: number, unit: number, show: (share: number) -> number)
	if GuiService.ReducedMotionEnabled then
		return
	end
	show(0)
	task.delay(wait, function()
		local layers = SparkPlan.weld(unit)
		local frame = holder(bar, { x = 0, y = 0, width = unit, height = unit }, 9)
		local made = fill(frame, layers)
		frame.Position = UDim2.fromScale(show(0), 0.5)
		for _, one in made do
			one.emitter.Enabled = true
		end
		local passed = 0
		while passed < WELD_TIME do
			passed += RunService.PreRender:Wait()
			local left = 1 - math.min(passed / WELD_TIME, 1)
			frame.Position = UDim2.fromScale(show(1 - left ^ 3), 0.5)
		end
		for _, one in made do
			one.emitter.Enabled = false
		end
		task.delay(SparkPlan.tail(layers) + 0.2, function()
			frame:Destroy()
		end)
	end)
end

return UiSparks
