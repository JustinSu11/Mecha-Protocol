--!strict
-- Plays the one-shot effects of `Shared.Vfx` and `Shared.ShotFx` on this player's device: hits, bursts, flashes at the
-- barrel, blinks, EMPs and exploding mechs. Their pictures are Roblox's own particle pictures and ours from
-- `Shared.FxImages`. A part's own effect in `ReplicatedStorage.GradeEffects.Parts` still wins where one exists.
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MechSize = require(Shared:WaitForChild("MechSize"))
local Bubble = require(Shared:WaitForChild("Bubble"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local ShotFx = require(Shared:WaitForChild("ShotFx"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local Round = require(script.Parent:WaitForChild("Round"))

local Bursts = {}

-- Further away than this, only the player's own hits and exploding mechs show, and from `LIGHT_FROM` only the light
-- layers. Both in studs.
local FARTHEST, LIGHT_FROM = 1500, 500
-- With this many particles in the air, only the light layers of a new effect show. With `FULL` of them, one that plays
-- often doesn't show at all. A rare one, such as an EMP or an exploding mech, always does.
local MANY, FULL = 900, 1500
-- How many lights shine at once. Each one costs time to draw.
local MOST_LIGHTS = 6
-- Emitters are used again for effects of almost the same size. This is how close, as a share of scale 1.
local SAME_SIZE = 0.05
-- Seconds in which even a slow device draws what just started.
local ONE_PICTURE = 0.1
-- An effect touches the ground when it is this close above it at scale 1, in studs.
local TOUCHES = 60
-- How far in front of its place a puff of ours is drawn at least, in studs at scale 1. A blast is a ball, so it is drawn
-- in front by a bit more than its radius, as this share of its size. Without that, the surface that was hit hides all but
-- its edges, and shows through the rest.
local IN_FRONT, BLAST_FRONT = 8, 0.6
-- Roblox lays the picture of a streak sideways along its flight. This turns the top of ours forward, in degrees.
local FORWARD = -90
-- Emitters that nothing used for this long go away, and this is also the time between two looks at them, in seconds.
local IDLE = 10
-- Seconds between two looks at how far away a trail of smoke is.
local SMOKE_EVERY = 0.1
-- How many puffs of smoke and flames a flying missile leaves, a second.
local SMOKE_RATE, FLAME_RATE = 40, 30
-- Roblox lets a light reach this far, in studs.
local LIGHT_REACH = 60
local RING_LINE = 10
-- How far below an effect the ground may be, in studs, and how many loose things on it are looked through.
local FLOOR_REACH, MOST_DEBRIS = 400, 12
-- How much of its plane the circle fills.
local RING_FILLS = 0.9
-- The same for the picture of the ring of dust, and how see-through it starts.
local DUST_FILLS, DUST_CLEAR = 0.92, 0.15
-- The glow around a line: how many times wider and longer it is than the core, and how clear it starts.
local HALO_WIDE, HALO_STAYS, HALO_CLEAR = 4, 2, 0.35
local LINEAR, LATE = Enum.EasingStyle.Linear, Enum.EasingStyle.Exponential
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

local LAYOUTS: { [number]: Enum.ParticleFlipbookLayout } = {
	[1] = Enum.ParticleFlipbookLayout.None,
	[2] = Enum.ParticleFlipbookLayout.Grid2x2,
	[4] = Enum.ParticleFlipbookLayout.Grid4x4,
}

-- One layer that is ready to play.
type Made = {
	layer: Vfx.Layer,
	picture: Vfx.Picture?,
	spot: Attachment,
	emitter: ParticleEmitter?,
	lamp: PointLight?,
}
-- The emitters and lights of one effect at one size. They can play it again as soon as the last layer has started and
-- nothing sticks to them any more, because the particles stay where they were in the world.
type Rig = { Made }
-- The ones that wait to be used again, and since when. The one that waits longest is first.
type Waiting = { { rig: Rig, since: number } }

-- By effect and size.
local free: { [Vfx.Effect]: { [number]: Waiting } } = {}
-- Whether a look at them is on its way.
local isCleaning = false
-- How many particles and lights show right now.
local particles, lights = 0, 0
local random = Random.new()

local function puffOf(layer: Vfx.Layer): string
	return layer.puff or "Smoke"
end

-- How the puffs of a layer look, unless they have one of Roblox's own pictures.
local function pictureOf(layer: Vfx.Layer): Vfx.Picture?
	return Vfx.pictures[puffOf(layer)]
end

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
	part.Transparency = if layer.look == "Smoke" then 0.6 elseif layer.look then 0 else 1 - PlayerSettings.flash(1)
	part.Size = Vector3.one * layer.from * scale
	part.CFrame = at
	part.Parent = workspace
	-- A see-through shell and a dull dark copy grow big enough for their flat faces to show at the edge.
	if layer.look then
		Round.keep(part, if layer.look == "Smoke" then "Solid" else "Dome")
	end
	-- Fast at first, like a blast.
	TweenService:Create(part, TweenInfo.new(layer.lasts, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * layer.to * scale,
	}):Play()
	-- A shell shows how far something reaches, so it and its dark copy only fade once they are almost there.
	local fade = if layer.look then LATE else LINEAR
	TweenService:Create(part, TweenInfo.new(layer.lasts, fade, Enum.EasingDirection.In), { Transparency = 1 }):Play()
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
	-- The plane is wider than the ring.
	local fills = if layer.soft then DUST_FILLS else RING_FILLS
	part.Size = Vector3.new(layer.from * scale / fills, layer.from * scale / fills, 0.1)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.CanvasSize = Vector2.new(400, 400)
	gui.LightInfluence = 0
	-- No limit. Whether it is close enough to show was decided before.
	gui.MaxDistance = 0
	gui.Parent = part
	local fade = TweenInfo.new(layer.lasts, LINEAR)
	if layer.soft then
		local picture = Instance.new("ImageLabel")
		picture.Size = UDim2.fromScale(1, 1)
		picture.BackgroundTransparency = 1
		picture.Image = FxImages.Ring
		picture.ImageColor3 = colorOf(layer)
		picture.ImageTransparency = DUST_CLEAR
		picture.Parent = gui
		TweenService:Create(picture, fade, { ImageTransparency = 1 }):Play()
	else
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
		local late = TweenInfo.new(layer.lasts, LATE, Enum.EasingDirection.In)
		TweenService:Create(line, late, { Transparency = 1 }):Play()
	end
	part.Parent = workspace
	local width = layer.to * scale / fills
	if dome then
		task.spawn(spread, part, at, dome, layer.from * scale / 2, layer.to * scale / 2, layer.lasts)
	elseif GuiService.ReducedMotionEnabled then
		part.Size = Vector3.new(width, width, 0.1)
	else
		TweenService:Create(part, TweenInfo.new(layer.lasts, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(width, width, 0.1),
		}):Play()
	end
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

-- Everything about an emitter that has one of Roblox's own pictures and stays the same at every scale.
local function stock(emitter: ParticleEmitter, layer: Vfx.Layer)
	emitter.Texture = PICTURES[puffOf(layer)]
	local glow = layer.glow or 0
	emitter.LightEmission = glow
	-- Smoke starts half clear. Anything that glows starts solid, unless the layer says otherwise.
	local clear = layer.clear or (if glow > 0 then 0 else 0.45)
	emitter.Transparency = NumberSequence.new({ point(0, clear), point(0.7, math.max(clear, 0.75)), point(1, 1) })
	if layer.streak then
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
	else
		emitter.Rotation = NumberRange.new(0, 360)
		emitter.RotSpeed = NumberRange.new(-30, 30)
	end
end

-- The same for one of ours.
local function ours(emitter: ParticleEmitter, layer: Vfx.Layer, picture: Vfx.Picture, sheet: number)
	emitter.Texture = FxImages[picture.sheets[1 + sheet % #picture.sheets]]
	emitter.FlipbookLayout = LAYOUTS[picture.grid]
	if picture.still then
		emitter.FlipbookFramerate = NumberRange.new(0)
		emitter.FlipbookStartRandom = true
	elseif picture.grid > 1 then
		emitter.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	end
	emitter.LightEmission = picture.glow
	-- What burns shines by itself, as bright as the player wants it. Smoke, dust and metal are lit like everything around
	-- them.
	emitter.LightInfluence = if picture.glow > 0 then 0 else 1
	local clear = layer.clear or 0
	emitter.Transparency = NumberSequence.new({ point(0, clear), point(picture.fades, clear), point(1, 1) })
	if layer.cools then
		local cold = Color3.fromRGB(layer.cools[1], layer.cools[2], layer.cools[3])
		emitter.Color = ColorSequence.new(colorOf(layer), cold)
	end
	if picture.streak then
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
	elseif picture.flat then
		emitter.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	end
	if picture.streak then
		emitter.Rotation = NumberRange.new(FORWARD)
	elseif not (picture.level or picture.whole) then
		emitter.Rotation = NumberRange.new(0, 360)
	end
	local spin = picture.spin or 0
	emitter.RotSpeed = NumberRange.new(-spin, spin)
	emitter.LockedToPart = layer.sticks == true
end

-- Puffs of ours grow fast at first, like a blast.
local function grows(from: number, to: number): NumberSequence
	local points = {}
	for _, when in { 0, 0.15, 0.35, 0.6, 1 } do
		table.insert(points, point(when, from + (to - from) * (1 - (1 - when) ^ 3)))
	end
	return NumberSequence.new(points)
end

-- How far in front of its place an effect is drawn, in studs at scale 1. The flames of a gun stay at its barrel.
local function radius(effect: Vfx.Effect): number
	local widest = IN_FRONT
	for _, layer in effect.layers do
		if layer.kind == "Puffs" and (layer.layer == 2 or layer.layer == 3) and not layer.sticks then
			widest = math.max(widest, layer.to * BLAST_FRONT)
		end
	end
	return widest
end

-- An emitter for the puffs of a layer. `sheet` picks one of the pictures it can have, and `front` is how far in front of
-- its place it is drawn.
local function newEmitter(layer: Vfx.Layer, scale: number, sheet: number, front: number): ParticleEmitter
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Color = ColorSequence.new(colorOf(layer))
	-- A single puff lasts exactly as long as its layer.
	emitter.Lifetime = NumberRange.new(layer.lasts * (if layer.count == 1 then 1 else 0.6), layer.lasts)
	emitter.SpreadAngle = Vector2.new(layer.spread or 0, layer.spread or 0)
	emitter.Drag = layer.drag or 0
	-- The way the effect points.
	emitter.EmissionDirection = Enum.NormalId.Front
	local speed = (layer.speed or 0) * scale
	emitter.Speed = NumberRange.new(speed * 0.4, speed)
	emitter.Acceleration = Vector3.new(0, -(layer.fall or 0) * scale, 0)
	local picture = pictureOf(layer)
	if picture then
		ours(emitter, layer, picture, sheet)
		emitter.Size = grows(layer.from * scale, layer.to * scale)
		-- A dent lies on the surface itself.
		emitter.ZOffset = if picture.flat then 0.5 else (front + picture.order) * scale
	else
		stock(emitter, layer)
		emitter.Size = NumberSequence.new(layer.from * scale, layer.to * scale)
		-- The dark copy is drawn behind the rest, and the core's sparks in front.
		emitter.ZOffset = if layer.layer == 3 then -2 else if layer.layer == 4 then 1 else 0
	end
	return emitter
end

local function newSpot(): Attachment
	local spot = Instance.new("Attachment")
	spot.Name = "Burst"
	spot.Parent = workspace.Terrain
	return spot
end

local function newRig(effect: Vfx.Effect, scale: number): Rig
	local rig: Rig = {}
	-- The flames and the smoke of one blast are from the same sheet.
	local sheet, front = random:NextInteger(0, 1), radius(effect)
	for _, layer in effect.layers do
		if layer.kind == "Puffs" then
			local emitter, spot = newEmitter(layer, scale, sheet, front), newSpot()
			emitter.Parent = spot
			table.insert(rig, { layer = layer, picture = pictureOf(layer), spot = spot, emitter = emitter })
		elseif layer.kind == "Light" then
			local lamp, spot = Instance.new("PointLight"), newSpot()
			lamp.Enabled = false
			lamp.Color = colorOf(layer)
			lamp.Range = math.min(layer.to * scale, LIGHT_REACH)
			lamp.Parent = spot
			table.insert(rig, { layer = layer, spot = spot, lamp = lamp })
		end
	end
	return rig
end

local function removeRig(rig: Rig)
	for _, made in rig do
		made.spot:Destroy()
	end
end

-- Seconds until the emitters of an effect can play it again.
local function busyFor(effect: Vfx.Effect): number
	local seconds = 0
	for _, layer in effect.layers do
		local isBound = layer.sticks or layer.kind == "Light"
		seconds = math.max(seconds, layer.at + (if isBound then layer.lasts else 0))
	end
	return seconds + ONE_PICTURE
end

-- Removes the emitters that nothing used for a while, again and again until none are left. A fight leaves nothing behind.
local function clean()
	local now = os.clock()
	isCleaning = false
	for _, sizes in free do
		for _, waiting in sizes do
			while waiting[1] and now - waiting[1].since >= IDLE do
				removeRig(waiting[1].rig)
				table.remove(waiting, 1)
			end
			isCleaning = isCleaning or #waiting > 0
		end
	end
	if isCleaning then
		task.delay(IDLE, clean)
	end
end

-- Keeps the emitters for the next time, unless one stuck to a part that is gone, and it with that part.
local function giveBack(waiting: Waiting, rig: Rig)
	for _, made in rig do
		if not made.spot:IsDescendantOf(game) then
			removeRig(rig)
			return
		end
	end
	for _, made in rig do
		made.spot.Parent = workspace.Terrain
	end
	table.insert(waiting, { rig = rig, since = os.clock() })
	if not isCleaning then
		isCleaning = true
		task.delay(IDLE, clean)
	end
end

local function shine(made: Made, lamp: PointLight)
	if lights >= MOST_LIGHTS then
		return
	end
	lights += 1
	lamp.Brightness = PlayerSettings.flash(made.layer.from)
	lamp.Enabled = true
	TweenService:Create(lamp, TweenInfo.new(made.layer.lasts, LINEAR), { Brightness = 0 }):Play()
	task.delay(made.layer.lasts, function()
		lights -= 1
		lamp.Enabled = false
	end)
end

-- Loads the pictures, so that the first shot already has its flames. It waits until they are there.
function Bursts.preload()
	local pictures = {}
	for _, id in FxImages do
		local picture = Instance.new("Decal")
		picture.Texture = id
		table.insert(pictures, picture)
	end
	ContentProvider:PreloadAsync(pictures)
end

-- A place on a surface, looking away from it.
function Bursts.facing(position: Vector3, normal: Vector3): CFrame
	local up = if math.abs(normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	return CFrame.lookAlong(position, normal, up)
end

-- Whether a gun is on the player's own mech. Guns reach further than `FARTHEST`, and players see what their shots do.
function Bursts.isOwn(gun: BasePart?): boolean
	local mech = gun and gun.Parent
	return mech ~= nil and mech.Name == tostring(Players.LocalPlayer.UserId)
end

-- Whether a place is close enough to show an effect, and whether only its light layers show there. With `always`, it is
-- close enough however far away it is.
function Bursts.seen(position: Vector3, always: boolean?): (boolean, boolean)
	local camera = workspace.CurrentCamera
	if not camera then
		return false, true
	end
	local distance = (position - camera.CFrame.Position).Magnitude - MechSize.pulledBack(camera)
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	return always == true or distance <= FARTHEST, isPhone or GuiService.ReducedMotionEnabled or distance > LIGHT_FROM
end

-- Where the parts of an effect go that aren't at its middle: `to` is where its line ends, and `floor` is the ground
-- that its ring spreads over, looking away from it. `on` is the block that was hit or that fired, for the layers that
-- stick to it. `dome` is the radius of the bubble it sits on. With `only`, just that kind of layer shows. With `always`,
-- it shows however far away it is.
export type Places = {
	to: Vector3?,
	floor: CFrame?,
	on: BasePart?,
	dome: number?,
	only: Vfx.Kind?,
	always: boolean?,
}

-- Plays an effect. `at` looks away from the surface it sits on, or the way it flies. Returns whether it played.
function Bursts.show(effect: Vfx.Effect, at: CFrame, scale: number, places: Places?): boolean
	local isSeen, isLight = Bursts.seen(at.Position, places and places.always)
	if not isSeen or (effect.often and particles >= FULL) then
		return false
	end
	isLight = isLight or particles >= MANY
	local only = places and places.only
	local floor = (places and places.floor) or at
	local touches = (floor.Position - at.Position).Magnitude <= TOUCHES * scale
	local block = places and places.on
	local function shows(layer: Vfx.Layer): boolean
		if (layer.ground and not touches) or (layer.puff == "Molten" and not block) then
			-- There is no ground for its dust, or nothing to leave a dent in.
			return false
		end
		return (layer.light or not isLight) and (not only or only == layer.kind)
	end
	local sizes = free[effect] or {}
	local size = math.round(scale / SAME_SIZE)
	local waiting = sizes[size] or {}
	local last = table.remove(waiting)
	local rig = if last then last.rig else newRig(effect, scale)
	-- The flames of a blast and its smoke turn the same way.
	local turn = NumberRange.new(random:NextNumber(-40, 40))
	local count = 0
	local function play(layer: Vfx.Layer, run: () -> ())
		if layer.at > 0 then
			task.delay(layer.at, run)
		else
			run()
		end
	end
	for _, made in rig do
		local layer, emitter, lamp = made.layer, made.emitter, made.lamp
		if not shows(layer) then
			continue
		end
		if layer.sticks and block then
			made.spot.Parent = block
		end
		made.spot.WorldCFrame = (if layer.ground then floor else at) * CFrame.new(0, 0, -(layer.ahead or 0) * scale)
		if emitter then
			if made.picture and made.picture.whole then
				emitter.Rotation = turn
			end
			if made.picture and made.picture.glow > 0 then
				emitter.Brightness = PlayerSettings.flash(made.picture.bright)
			end
			count += layer.count or 0
			play(layer, function()
				emitter:Emit(layer.count or 0)
			end)
		elseif lamp then
			play(layer, function()
				shine(made, lamp)
			end)
		end
	end
	for _, layer in effect.layers do
		if not shows(layer) then
			continue
		elseif layer.kind == "Ball" then
			play(layer, function()
				ball(layer, at, scale)
			end)
		elseif layer.kind == "Ring" then
			play(layer, function()
				ring(layer, floor, scale, places and places.dome)
			end)
		elseif layer.kind == "Line" then
			local to = places and places.to
			if to then
				task.delay(layer.at, line, layer, at.Position, to, scale)
			end
		end
	end
	particles += count
	task.delay(Vfx.length(effect), function()
		particles -= count
		if not effect.kept then
			removeRig(rig)
		end
	end)
	if effect.kept then
		free[effect], sizes[size] = sizes, waiting
		task.delay(busyFor(effect), giveBack, waiting, rig)
	end
	return true
end

-- Plays the effect `name` of `Vfx.effects`.
function Bursts.play(name: string, at: CFrame, scale: number, places: Places?): boolean
	return Bursts.show(Vfx.effects[name], at, scale, places)
end

-- What the shots of a gun look like, in the color that its owner gave them.
function Bursts.look(gun: BasePart): ShotFx.Look?
	return ShotFx.of(gun.Name, gun:GetAttribute(EffectColor.ATTRIBUTE))
end

-- The flash of a gun that fires. `at` is the end of its barrel and looks the way the shot flies.
function Bursts.flash(gun: BasePart, at: CFrame)
	local look = Bursts.look(gun)
	if look and look.muzzle then
		Bursts.show(look.muzzle, at, look.strength, { on = gun })
	end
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
			return Bursts.facing(hit.Position, hit.Normal)
		end
		table.insert(ignored, hit.Instance)
	end
	return nil
end

-- What a plain shell or missile leaves behind while it flies, from its back end: smoke, and with `burns` the flame of
-- its motor. Like the full look of every other effect, the smoke only shows up close and not on phones. Call it before
-- the body goes into the world.
function Bursts.trail(body: BasePart, gun: BasePart, burns: boolean)
	local look = Bursts.look(gun)
	local back = Instance.new("Attachment")
	-- Its front looks backward.
	back.CFrame = CFrame.new(0, 0, body.Size.Z / 2) * CFrame.Angles(0, math.pi, 0)
	back.Parent = body
	local function stream(layer: Vfx.Layer, rate: number): ParticleEmitter
		local emitter = newEmitter(layer, 1, 0, IN_FRONT)
		emitter.Rate = rate
		emitter.Parent = back
		return emitter
	end
	local thick = body.Size.X
	local smoke = stream(ShotFx.trail(thick), SMOKE_RATE)
	if burns and look then
		stream(ShotFx.motor(thick, look.glow), FLAME_RATE).Enabled = true
	end
	task.defer(function()
		while body:IsDescendantOf(workspace) do
			local _, isLight = Bursts.seen(body.Position)
			smoke.Enabled = not isLight
			task.wait(SMOKE_EVERY)
		end
	end)
end

return Bursts
