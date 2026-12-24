--!strict
-- Plays the one-shot effects of `Shared.Vfx` on this player's device: hits, bursts, flashes at the barrel, blinks,
-- EMPs and exploding mechs. Everything is built here from Roblox's own particle pictures, so it needs no uploads.
-- An effect of the art director's in `ReplicatedStorage.GradeEffects` still wins where one exists.
local Debris = game:GetService("Debris")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Bubble = require(Shared:WaitForChild("Bubble"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local Round = require(script.Parent:WaitForChild("Round"))

local Bursts = {}

-- Further away than this, nothing shows, and from `LIGHT_FROM` only the light layers. Both in studs.
local FARTHEST, LIGHT_FROM = 1500, 500
-- How many copies of an effect that plays often show at once. Fast guns would fill the screen otherwise. The rare
-- ones, such as an EMP or an exploding mech, always play.
local MOST = 12
-- Seconds between two looks at how far away a trail of smoke is.
local SMOKE_EVERY = 0.1
-- Roblox lets a light reach this far, in studs.
local LIGHT_REACH = 60
local RING_LINE = 10
-- How far below an effect the ground may be, in studs, and how many loose things on it are looked through.
local FLOOR_REACH, MOST_DEBRIS = 400, 12
-- How much of its plane the circle fills.
local RING_FILLS = 0.9
-- The glow around a line: how many times wider and longer it is than the core, and how clear it starts.
local HALO_WIDE, HALO_STAYS, HALO_CLEAR = 4, 2, 0.35
local LINEAR = Enum.EasingStyle.Linear
local PICTURES: { [string]: string } = {
	Smoke = "rbxasset://textures/particles/smoke_main.dds",
	Fire = "rbxasset://textures/particles/fire_main.dds",
	Spark = "rbxasset://textures/particles/sparkles_main.dds",
}
local MATERIALS: { [string]: Enum.Material } = {
	Neon = Enum.Material.Neon,
	ForceField = Enum.Material.ForceField,
	Smoke = Enum.Material.SmoothPlastic,
}

local playing: { [string]: number } = {}

local function colorOf(layer: Vfx.Layer): Color3
	return Color3.fromRGB(layer.color[1], layer.color[2], layer.color[3])
end

local function plain(name: string): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	return part
end

local function ball(layer: Vfx.Layer, at: CFrame, scale: number)
	local part = plain("EffectBall")
	part.Shape = Enum.PartType.Ball
	part.Material = MATERIALS[layer.look or "Neon"]
	part.Color = colorOf(layer)
	-- A dull ball is the dark copy behind a see-through one, so it starts mostly clear.
	-- With fewer flashes, a glowing ball shows through.
	part.Transparency = if layer.look == "Smoke" then 0.7 elseif layer.look then 0 else 1 - PlayerSettings.flash(1)
	part.Size = Vector3.one * layer.from * scale
	part.CFrame = at
	part.Parent = workspace
	-- A see-through shell and a dull dark copy grow big enough for their flat faces to show at the edge.
	if layer.look then
		Round.keep(part, if layer.look == "Smoke" then "Solid" else "Shell")
	end
	-- Fast at first, like a blast.
	TweenService:Create(part, TweenInfo.new(layer.lasts, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * layer.to * scale,
	}):Play()
	TweenService:Create(part, TweenInfo.new(layer.lasts, LINEAR), { Transparency = 1 }):Play()
	Debris:AddItem(part, layer.lasts)
end

-- Spreads the plane of a ring over a bubble of the radius `dome`. Its circle goes from one radius to the other.
local function spread(part: Part, at: CFrame, dome: number, from: number, to: number, lasts: number)
	local middle = at.Position - at.LookVector * dome
	local start = os.clock()
	local age = 0
	repeat
		age = math.min((os.clock() - start) / lasts, 1)
		local share = if GuiService.ReducedMotionEnabled
			then 1
			else TweenService:GetValue(age, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		local wide, high = Bubble.wave(dome, from + (to - from) * share)
		part.Size = Vector3.new(wide * 2 / RING_FILLS, wide * 2 / RING_FILLS, 0.1)
		part.CFrame = at.Rotation + middle + at.LookVector * high
		RunService.PreRender:Wait()
	until age >= 1
end

-- A circle that spreads over the surface the effect sits on. `dome` is the radius of the bubble it runs over, if that
-- surface is one.
local function ring(layer: Vfx.Layer, at: CFrame, effectScale: number, dome: number?)
	local scale = if layer.fixed then 1 else effectScale
	local part = plain("EffectRing")
	part.Transparency = 1
	-- Just off the surface, facing away from it.
	part.CFrame = at + at.LookVector * 0.5
	part.Size = Vector3.new(layer.from * scale, layer.from * scale, 0.1)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.CanvasSize = Vector2.new(400, 400)
	gui.LightInfluence = 0
	gui.MaxDistance = FARTHEST
	gui.Parent = part
	local circle = Instance.new("Frame")
	circle.AnchorPoint = Vector2.new(0.5, 0.5)
	circle.Position = UDim2.fromScale(0.5, 0.5)
	circle.Size = UDim2.fromScale(RING_FILLS, RING_FILLS)
	circle.BackgroundTransparency = 1
	circle.Parent = gui
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = circle
	local line = Instance.new("UIStroke")
	line.Color = colorOf(layer)
	line.Thickness = RING_LINE
	line.Parent = circle
	part.Parent = workspace
	-- The plane is wider than the ring.
	local width = layer.to * scale / RING_FILLS
	if dome then
		task.spawn(spread, part, at, dome, layer.from * scale / 2, layer.to * scale / 2, layer.lasts)
	elseif GuiService.ReducedMotionEnabled then
		part.Size = Vector3.new(width, width, 0.1)
	else
		TweenService:Create(part, TweenInfo.new(layer.lasts, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(width, width, 0.1),
		}):Play()
	end
	TweenService:Create(line, TweenInfo.new(layer.lasts, LINEAR), { Transparency = 1 }):Play()
	Debris:AddItem(part, layer.lasts)
end

-- Two flat strips that face the camera, from the middle of a line to each of its ends, as wide as `width` in the middle
-- and pointed at the ends.
local function strips(from: Attachment, middle: Attachment, to: Attachment, color: Color3, glows: boolean): { Beam }
	local made = {}
	for _, finish in { from, to } do
		local strip = Instance.new("Beam")
		strip.Attachment0 = middle
		strip.Attachment1 = finish
		strip.FaceCamera = true
		strip.Segments = 1
		strip.Color = ColorSequence.new(color)
		strip.LightInfluence = 0
		-- The core adds its light to what is behind it. The glow around it keeps its color, also against the sky.
		strip.LightEmission = if glows then 1 else 0
		strip.Width1 = 0
		strip.Parent = middle
		table.insert(made, strip)
	end
	return made
end

-- A line from the effect to `to`, like a tear: a bright core that is widest in its middle and pointed at both ends,
-- inside a wider glow of `halo` that stays twice as long. Both thin out and fade.
local function line(layer: Vfx.Layer, from: Vector3, to: Vector3, scale: number)
	if (to - from).Magnitude < 0.05 then
		return
	end
	local spots = {}
	for _, position in { from, from:Lerp(to, 0.5), to } do
		local spot = Instance.new("Attachment")
		spot.Name = "EffectLine"
		-- The terrain sits at the middle of the world, so this is where the spot is in the world too.
		spot.Position = position
		spot.Parent = workspace.Terrain
		table.insert(spots, spot)
	end
	local core = strips(spots[1], spots[2], spots[3], colorOf(layer), true)
	local glow = layer.halo or layer.color
	local halo = strips(spots[1], spots[2], spots[3], Color3.fromRGB(glow[1], glow[2], glow[3]), false)
	local stays = layer.lasts * HALO_STAYS
	local start = os.clock()
	local age = 0
	repeat
		age = (os.clock() - start) / stays
		local coreAge = math.min(age * HALO_STAYS, 1)
		local width = (layer.from + (layer.to - layer.from) * coreAge) * scale
		for _, strip in core do
			strip.Width0 = width
			strip.Transparency = NumberSequence.new(coreAge ^ 2)
		end
		for _, strip in halo do
			strip.Width0 = layer.from * scale * HALO_WIDE * (1 - 0.5 * math.min(age, 1))
			strip.Transparency = NumberSequence.new(HALO_CLEAR + (1 - HALO_CLEAR) * math.min(age, 1))
		end
		RunService.PreRender:Wait()
	until age >= 1
	for _, spot in spots do
		spot:Destroy()
	end
end

local function point(when: number, value: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(when, value)
end

local function puffs(layer: Vfx.Layer, spot: Attachment, scale: number)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Texture = PICTURES[layer.puff or "Smoke"]
	emitter.Color = ColorSequence.new(colorOf(layer))
	local glow = layer.glow or 0
	emitter.LightEmission = glow
	-- Smoke starts half clear. Anything that glows starts solid, unless the layer says otherwise.
	local clear = layer.clear or (if glow > 0 then 0 else 0.45)
	emitter.Transparency = NumberSequence.new({ point(0, clear), point(0.7, math.max(clear, 0.75)), point(1, 1) })
	emitter.Size = NumberSequence.new(layer.from * scale, layer.to * scale)
	emitter.Lifetime = NumberRange.new(layer.lasts * 0.6, layer.lasts)
	local speed = (layer.speed or 0) * scale
	emitter.Speed = NumberRange.new(speed * 0.4, speed)
	emitter.SpreadAngle = Vector2.new(layer.spread or 0, layer.spread or 0)
	emitter.Acceleration = Vector3.new(0, -(layer.fall or 0) * scale, 0)
	emitter.Drag = layer.drag or 0
	-- The way the effect points.
	emitter.EmissionDirection = Enum.NormalId.Front
	if layer.streak then
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
	else
		emitter.Rotation = NumberRange.new(0, 360)
		emitter.RotSpeed = NumberRange.new(-30, 30)
	end
	-- The dark copy is drawn behind the rest, and the core's sparks in front.
	emitter.ZOffset = if layer.layer == 3 then -2 else if layer.layer == 4 then 1 else 0
	emitter.Parent = spot
	emitter:Emit(layer.count or 0)
end

local function light(layer: Vfx.Layer, spot: Attachment, scale: number)
	local lamp = Instance.new("PointLight")
	lamp.Color = colorOf(layer)
	lamp.Brightness = PlayerSettings.flash(layer.from)
	lamp.Range = math.min(layer.to * scale, LIGHT_REACH)
	lamp.Parent = spot
	TweenService:Create(lamp, TweenInfo.new(layer.lasts, LINEAR), { Brightness = 0 }):Play()
end

-- A place on a surface, looking away from it.
local function onSurface(position: Vector3, normal: Vector3): CFrame
	local up = if math.abs(normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	return CFrame.lookAlong(position, normal, up)
end

-- Whether a place is close enough to show an effect, and whether only its light layers show there.
local function seenFrom(position: Vector3): (boolean, boolean)
	local camera = workspace.CurrentCamera
	if not camera then
		return false, true
	end
	local distance = (position - camera.CFrame.Position).Magnitude
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	return distance <= FARTHEST, isPhone or GuiService.ReducedMotionEnabled or distance > LIGHT_FROM
end

-- Where the parts of an effect go that aren't at its middle: `to` is where its line ends, and `floor` is the ground
-- that its ring spreads over, looking away from it. `dome` is the radius of the bubble it sits on. With `only`, just that
-- kind of layer shows.
export type Places = { to: Vector3?, floor: CFrame?, dome: number?, only: Vfx.Kind? }

-- Plays an effect that isn't in `Vfx.effects`, such as one in the color of a grade. `at` looks away from the surface it
-- sits on, or the way it flies.
function Bursts.show(effect: Vfx.Effect, at: CFrame, scale: number, places: Places?)
	local _, isLight = seenFrom(at.Position)
	local spot = Instance.new("Attachment")
	spot.Name = "Burst"
	spot.CFrame = at
	spot.Parent = workspace.Terrain
	for _, layer in effect.layers do
		if isLight and not layer.light then
			continue
		end
		if places and places.only and places.only ~= layer.kind then
			continue
		end
		task.delay(layer.at, function()
			if layer.kind == "Ball" then
				ball(layer, at, scale)
			elseif layer.kind == "Ring" then
				ring(layer, (places and places.floor) or at, scale, places and places.dome)
			elseif layer.kind == "Line" then
				local to = places and places.to
				if to then
					line(layer, at.Position, to, scale)
				end
			elseif layer.kind == "Puffs" then
				puffs(layer, spot, scale)
			elseif layer.kind == "Light" then
				light(layer, spot, scale)
			end
		end)
	end
	task.delay(Vfx.length(effect), function()
		spot:Destroy()
	end)
end

-- Plays the effect `name`. Returns whether it played.
function Bursts.play(name: string, at: CFrame, scale: number, places: Places?): boolean
	local effect = Vfx.effects[name]
	local count = playing[name] or 0
	if not effect or not seenFrom(at.Position) or (effect.often and count >= MOST) then
		return false
	end
	playing[name] = count + 1
	Bursts.show(effect, at, scale, places)
	task.delay(Vfx.length(effect), function()
		playing[name] -= 1
	end)
	return true
end

-- The ground under a place, looking away from it, whatever stands or lies there. The arena never moves, so anything
-- loose is a mech, a part that broke off or other debris.
function Bursts.floor(position: Vector3): CFrame?
	local mechs = workspace:FindFirstChild("Mechs")
	local ignored: { Instance } = if mechs then { mechs } else {}
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	for _ = 1, MOST_DEBRIS do
		params.FilterDescendantsInstances = ignored
		local hit = workspace:Raycast(position, -Vector3.yAxis * FLOOR_REACH, params)
		if not hit then
			return nil
		elseif hit.Instance:IsA("Terrain") or hit.Instance.Anchored then
			return onSurface(hit.Position, hit.Normal)
		end
		table.insert(ignored, hit.Instance)
	end
	return nil
end

-- Leaves dark smoke behind a plain shell or missile while it flies, from its back end. Like the full look of every
-- other effect, only up close and not on phones. Call it before the body goes into the world.
function Bursts.smoke(body: BasePart)
	local back = Instance.new("Attachment")
	back.Position = Vector3.new(0, 0, body.Size.Z / 2)
	back.Parent = body
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Texture = PICTURES.Smoke
	emitter.Color = ColorSequence.new(Color3.fromRGB(70, 60, 52), Color3.fromRGB(28, 25, 23))
	emitter.Transparency = NumberSequence.new({ point(0, 0.4), point(0.6, 0.75), point(1, 1) })
	emitter.Size = NumberSequence.new(body.Size.X, body.Size.X * 4)
	emitter.Lifetime = NumberRange.new(0.8, 1.4)
	emitter.Rate = 30
	emitter.Speed = NumberRange.new(2, 6)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.Rotation = NumberRange.new(0, 360)
	emitter.RotSpeed = NumberRange.new(-30, 30)
	emitter.ZOffset = -2
	emitter.Parent = back
	task.defer(function()
		while body:IsDescendantOf(workspace) do
			local _, isLight = seenFrom(body.Position)
			emitter.Enabled = not isLight
			task.wait(SMOKE_EVERY)
		end
	end)
end

-- Plays an effect on a surface, pointing away from it.
function Bursts.on(name: string, position: Vector3, normal: Vector3, scale: number, places: Places?): boolean
	return Bursts.play(name, onSurface(position, normal), scale, places)
end

return Bursts
