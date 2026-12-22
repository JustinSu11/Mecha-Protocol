--!strict
-- Brings the lightning dragon on the second Forbidden EMP to life: it breathes, looks around and sways its tail, the boulders
-- hover, static jumps between close ones, and a charge runs up its body and goes off. `Shared.LightningDragon` has the
-- movement and all colors. Only the closest ones move, with their full model. Everywhere else, and for players who asked for
-- less motion, the light model rests in the same pose, with a still disk around its black hole.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local FullSkin = require(script.Parent:WaitForChild("FullSkin"))
local Motion = require(Shared:WaitForChild("LightningDragon"))
local Upright = require(Shared:WaitForChild("Upright"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local LightningDragon = {}

local UP = Vector3.new(0, 1, 0)
local CHECK_EVERY = 0.25
-- The most that move at once, on a computer and on a phone or further away.
local MOST, MOST_LIGHT = 3, 1
-- The rings of the disk of one that rests, out of `Shared.LightningDragon`, and how much brighter it all is to make up for the
-- lamps and the other rings.
local REST, REST_BRIGHT = { 1, 2, 3, 5 }, 2
-- A glow on the foot stands in for the lamp. This is how wide it is.
local REST_LAMP = 13
-- Seconds between two frames of one that is light.
local LIGHT_EVERY = 1 / 20
-- Sparks at once: always, in the burst after a charge, and when it is light.
local CALM, BURST, FEW = 3, 7, 2
-- Pieces of one spark, how far each corner strays as a share of its length, and seconds until it jumps to a new shape.
local PIECES, STRAY, JUMPS = 7, 0.13, 1 / 18
-- Seconds one spark stays, and the longest wait until the next in its place.
local LASTS, WAITS = 0.3, 0.45
-- How wide a spark and the light around it are, in studs.
local SPARK_WIDE, HALO_WIDE = 0.1, 1.1
-- The glow that runs along the body with a charge: its pieces, how much of the body each covers, and how wide they are.
local GLOWS, GLOW_LONG, GLOW_WIDE = 6, 0.045, 3
-- The streams of dust: how wide they are at the boulder, and how far from the middle of the core they end.
local STREAM_WIDE, STREAM_ENDS = 0.4, 1.25
-- The pulse after a charge: how long it takes, how far from the core it starts and ends, and how wide its light is.
local WAVE_LASTS, WAVE_FROM, WAVE_TO, WAVE_WIDE = 0.6, 1.4, 11, 1.4
-- It is made of this many soft arcs. A plain line had hard edges, and looked like a cut-off bar from the side.
local WAVE_ARCS = 4
-- How much darker the glowing cracks get when they flicker, and how close they come to the color of a spark after a charge.
local FLICKER, CRACKS_BURST = 0.2, 0.75
-- A curve with its two handles this far out, for each stud of its radius, is half a circle.
local HALF_CIRCLE = 4 / 3
-- A soft dot that every Roblox client has. Stretched over a beam, it takes away the hard edges.
local SOFT = "rbxasset://textures/particles/sparkles_main.dds"

type Colors = { [string]: { number } }
-- Two ends of a circle of light that turns to the camera, and how far they are from its middle.
type Lens = { left: Attachment, right: Attachment, radius: number, halves: { Beam } }
type Spark = { corners: { Attachment }, beams: { Beam }, gap: Motion.Gap?, ends: number, starts: number, jumps: number }
type Shown = {
	mech: Model,
	skin: Model,
	cover: FullSkin.Cover,
	isLight: boolean,
	holder: Part,
	bones: { [string]: { Bone } },
	sparks: { Spark },
	along: { Attachment },
	glows: { Beam },
	cracks: { BasePart },
	lenses: { Lens },
	core: PointLight?,
	flash: PointLight?,
	wave: Lens,
	-- When the last pulse started.
	pulsed: number,
	colors: Colors,
	wasBurst: boolean,
	drawn: number,
}
local shown: { [BasePart]: Shown } = {}
type Resting = { holder: Part, skin: Model, colors: Colors }
local resting: { [BasePart]: Resting } = {}
local random = Random.new()

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
end
-- Nothing of the effect may show on a mech that is cloaked, or on a part that ClearAim fades because it is in the way of the aim.
-- Both only hide parts, not beams, dust or lamps.
local function isHidden(block: BasePart, mech: Instance): boolean
	return mech:GetAttribute("Cloaked") == true or block.LocalTransparencyModifier > 0
end
local function vector(at: { number }): Vector3
	return Vector3.new(at[1], at[2], at[3])
end

local function beam(from: Attachment, to: Attachment, color: { number }, wide: number, clear: number): Beam
	local made = Instance.new("Beam")
	made.Attachment0, made.Attachment1 = from, to
	made.Width0, made.Width1 = wide, wide
	made.Segments = 1
	made.FaceCamera = true
	made.Color = ColorSequence.new(rgb(color))
	made.Transparency = NumberSequence.new(clear)
	made.LightEmission, made.LightInfluence = 1, 0
	made.Enabled = false
	return made
end

local function soft(from: Attachment, to: Attachment, color: { number }, wide: number, clear: number): Beam
	local made = beam(from, to, color, wide, clear)
	made.Texture, made.TextureMode, made.TextureLength = SOFT, Enum.TextureMode.Stretch, 1
	return made
end

-- A glow with no edge that stays where it is.
local function softLight(
	at: Attachment,
	color: { number },
	wide: number,
	bright: number,
	clear: number
): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = "Glow"
	made.Texture = SOFT
	made.Color = ColorSequence.new(rgb(color))
	made.Rate, made.Lifetime = 2, NumberRange.new(1)
	made.Size = NumberSequence.new(wide)
	-- One fades in while another fades out, so the brightness stays the same.
	made.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	made.LightEmission, made.LightInfluence, made.Brightness = 1, 0, bright
	made.LockedToPart = true
	made.Speed, made.SpreadAngle = NumberRange.new(0), Vector2.zero
	made.Parent = at
	return made
end

-- Puts the two ends of a ring in place. It lies across `up`, and starts to the left of its middle.
local function place(ring: Lens, right: Vector3, up: Vector3)
	ring.left.CFrame = CFrame.fromMatrix(right * -ring.radius, up, right)
	ring.right.CFrame = CFrame.fromMatrix(right * ring.radius, -up, -right)
end

-- A ring of light: two half circles, each a bent beam.
local function ring(holder: Part, look: Motion.Ring, colors: Colors): Lens
	local left, right = Instance.new("Attachment"), Instance.new("Attachment")
	left.Parent, right.Parent = holder, holder
	local halves = {}
	for half = 1, 2 do
		local from, to = if half == 1 then left else right, if half == 1 then right else left
		local made = beam(from, to, colors[look.color], look.wide, look.clear)
		made.Name = "Ring"
		made.CurveSize0, made.CurveSize1 = look.radius * HALF_CIRCLE, look.radius * HALF_CIRCLE
		made.Segments = 16
		made.Brightness = look.bright
		if look.streaks > 0 then
			made.Texture, made.TextureMode = SOFT, Enum.TextureMode.Wrap
			made.TextureLength = 2 * math.pi * look.radius / look.streaks
			made.TextureSpeed = look.turns * look.streaks
		end
		made.Enabled = true
		made.Parent = holder
		table.insert(halves, made)
	end
	return { left = left, right = right, radius = look.radius, halves = halves }
end

local function lean(): CFrame
	return CFrame.Angles(Motion.LEAN[1], 0, Motion.LEAN[2])
end

-- A glow that lies flat.
local function flatLight(at: Attachment, color: { number }, wide: number)
	local flat = softLight(at, color, wide, 1.4, 0.7)
	-- It lies across the way it flies, so it needs a speed that nobody can see.
	flat.Orientation, flat.Speed = Enum.ParticleOrientation.VelocityPerpendicular, NumberRange.new(0.01)
end

-- The soft glows of the black hole: behind it, in its disk and on the foot. Returns the foot.
local function glowsOf(holder: Part, footAt: CFrame, colors: Colors): Attachment
	local disk, facing, foot = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Attachment")
	disk.CFrame, foot.CFrame = lean(), footAt
	foot.Name = "Foot"
	disk.Parent, facing.Parent, foot.Parent = holder, holder, holder
	softLight(facing, colors.core, Motion.GLOWS.behind, 1, 0.75)
	softLight(facing, colors.warm, Motion.GLOWS.band, 2, 0.35)
	flatLight(disk, colors.core, Motion.GLOWS.disk)
	flatLight(foot, colors.core, Motion.GLOWS.foot)
	return foot
end

-- One ring of the leaning disk.
local function gas(holder: Part, i: number, colors: Colors): Lens
	local made = ring(holder, Motion.DISK[i], colors)
	-- Each starts somewhere else, so that no seam runs through all of them.
	local turned = lean() * CFrame.Angles(0, i * 2.4, 0)
	place(made, turned.RightVector, turned.LookVector)
	return made
end

-- The black hole: a leaning disk of gas, and the light that the hole bends around itself. Returns what has to face the camera.
local function hole(holder: Part, footAt: CFrame, isLight: boolean, colors: Colors): { Lens }
	glowsOf(holder, footAt, colors)
	for i, look in Motion.DISK do
		if not (look.extra and isLight) then
			gas(holder, i, colors)
		end
	end
	local lenses = {}
	for _, look in Motion.LENS do
		if not (look.extra and isLight) then
			table.insert(lenses, ring(holder, look, colors))
		end
	end
	return lenses
end

-- Dust that a boulder loses to the core. It flies along the disk and bends around the ball before it falls in.
local function stream(holder: Part, rock: string, colors: Colors)
	local out = vector(Motion.bones[rock].at) - vector(Motion.CORE)
	local side = UP:Cross(out).Unit
	local from, to = Instance.new("Attachment"), Instance.new("Attachment")
	local start = out * 0.86
	from.CFrame = CFrame.lookAt(start, start + side - out.Unit * 0.5) * CFrame.Angles(0, math.pi / 2, 0)
	-- It arrives on the other side of the ball.
	local finish = (side - out.Unit * Vector3.new(1, 0, 1)).Unit * STREAM_ENDS
	to.CFrame = CFrame.lookAt(finish, finish + UP:Cross(finish)) * CFrame.Angles(0, math.pi / 2, 0)
	from.Parent, to.Parent = holder, holder
	local made = soft(from, to, colors.dust, STREAM_WIDE, 0.25)
	made.Name = "Stream"
	made.Width1 = STREAM_WIDE / 4
	made.Color = ColorSequence.new(rgb(colors.dust), rgb(colors.hot))
	made.TextureMode, made.TextureLength, made.TextureSpeed = Enum.TextureMode.Wrap, 2.6, 0.9
	made.CurveSize0, made.CurveSize1 = out.Magnitude * 0.45, out.Magnitude * 0.3
	made.Brightness = 2
	made.Segments = 14
	made.Enabled = true
	made.Parent = holder
end

-- The pulse of the EMP: a ring that races outward along the disk.
local function wave(holder: Part, colors: Colors): Lens
	local made = ring(holder, {
		color = "warm",
		radius = WAVE_FROM,
		wide = WAVE_WIDE,
		streaks = WAVE_ARCS,
		turns = 0,
		bright = 3,
		clear = 0,
		extra = false,
	}, colors)
	for _, half in made.halves do
		half.Name, half.Enabled = "Wave", false
	end
	return made
end

-- Moves the pulse to where it is `share` of its way out.
local function race(pulse: Lens, share: number)
	local leaning = lean()
	-- Fast at first, then slower.
	pulse.radius = WAVE_FROM + (WAVE_TO - WAVE_FROM) * (1 - (1 - share) ^ 2)
	place(pulse, leaning.RightVector, leaning.LookVector)
	for _, half in pulse.halves do
		half.Enabled = share < 1
		half.CurveSize0, half.CurveSize1 = pulse.radius * HALF_CIRCLE, pulse.radius * HALF_CIRCLE
		half.Transparency = NumberSequence.new(share)
		half.TextureLength = 2 * math.pi * pulse.radius / WAVE_ARCS
	end
end

local function spark(holder: Part, colors: Colors): Spark
	local corners: { Attachment }, beams: { Beam } = {}, {}
	for i = 1, PIECES + 1 do
		local corner = Instance.new("Attachment")
		corner.Parent = holder
		corners[i] = corner
		if i > 1 then
			for _, each in
				{
					soft(corners[i - 1], corner, colors.halo, HALO_WIDE, 0.35),
					beam(corners[i - 1], corner, colors.spark, SPARK_WIDE, 0),
				}
			do
				each.Parent = holder
				table.insert(beams, each)
			end
		end
	end
	return { corners = corners, beams = beams, gap = nil, ends = 0, starts = 0, jumps = 0 }
end

-- Dust that falls into the core from all sides.
local function dust(colors: Colors): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Texture = SOFT
	made.Color = ColorSequence.new(rgb(colors.dust))
	made.Rate, made.Lifetime = 24, NumberRange.new(1.4, 2)
	made.Size = NumberSequence.new(0.35, 0.1)
	made.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.2),
		NumberSequenceKeypoint.new(0.85, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	made.LightEmission, made.LightInfluence = 1, 0
	made.Shape = Enum.ParticleEmitterShape.Sphere
	made.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	made.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	made.Speed = NumberRange.new(3, 3.6)
	made.LockedToPart = true
	return made
end

local function lamp(color: { number }, reach: number, bright: number, parent: Instance): PointLight
	local made = Instance.new("PointLight")
	made.Color, made.Range, made.Brightness = rgb(color), reach, bright
	made.Parent = parent
	return made
end

-- The bones of every mesh of the model, by name. A bone that moves several meshes is in each of them.
local function bonesOf(skin: Instance): { [string]: { Bone } }
	local found: { [string]: { Bone } } = {}
	for _, item in skin:GetDescendants() do
		if item:IsA("Bone") then
			local list = found[item.Name] or {}
			table.insert(list, item)
			found[item.Name] = list
		end
	end
	return found
end

-- The colors that the owner of the part gave its effects.
local function colorsOf(block: BasePart): Colors
	return Motion.colors(block:GetAttribute(EffectColor.ATTRIBUTE))
end

-- An invisible part around the core that goes where the model goes, and where the top of the foot is from there.
local function holderFor(block: BasePart, skin: Model): (Part, CFrame)
	local holder = Instance.new("Part")
	holder.Name = "LightningDragon"
	-- As big as the ball that the dust falls from.
	holder.Size = Vector3.one * 11
	holder.Transparency = 1
	holder.Massless = true
	holder.CanCollide, holder.CanTouch, holder.CanQuery, holder.CastShadow = false, false, false, false
	-- On a wall and underneath, the scene is turned upright, and the foot isn't.
	local turned = block:GetAttribute(Upright.ATTRIBUTE)
	local upright = CFrame.new(vector(Motion.CORE))
	local core = if typeof(turned) == "CFrame" then turned * upright else upright
	-- The model bounces and leans with the mech's body, and the block that gets hit doesn't. At rest, both are in the same place.
	local follows = skin.PrimaryPart or block
	holder.CFrame = follows.CFrame * core
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = follows, holder, core
	weld.Parent = holder
	return holder, core:Inverse() * upright * CFrame.new(0, Motion.FOOT, 0)
end

local function add(block: BasePart, mech: Model, skin: Model, isLight: boolean)
	local cover = FullSkin.put(block, skin)
	if not cover then
		return
	end
	local colors = colorsOf(block)
	local holder, footAt = holderFor(block, skin)
	local sparks: { Spark } = {}
	for _ = 1, if isLight then FEW else BURST do
		table.insert(sparks, spark(holder, colors))
	end
	local lenses = hole(holder, footAt, isLight, colors)
	local along: { Attachment }, glows: { Beam } = {}, {}
	for i = 1, GLOWS + 1 do
		along[i] = Instance.new("Attachment")
		along[i].Parent = holder
		if i > 1 then
			local wide = GLOW_WIDE * math.sin((i - 1.5) / GLOWS * math.pi)
			local glow = soft(along[i - 1], along[i], colors.cracks, wide, 0)
			-- In front of the body, so that the cracks light up under it.
			glow.ZOffset = 1
			glow.Parent = holder
			table.insert(glows, glow)
		end
	end
	local cracks: { BasePart } = {}
	local folder = cover.skin:FindFirstChild("Glow")
	for _, item in if folder then folder:GetDescendants() else {} do
		if item:IsA("BasePart") then
			table.insert(cracks, item)
		end
	end
	local coreLight: PointLight?, flash: PointLight? = nil, nil
	if not isLight then
		dust(colors).Parent = holder
		for _, rock in Motion.STREAMS do
			stream(holder, rock, colors)
		end
		coreLight = lamp(colors.core, 18, 2.4, holder)
		flash = lamp(colors.halo, 24, 0, holder)
	end
	holder.Parent = block
	shown[block] = {
		mech = mech,
		skin = skin,
		cover = cover,
		isLight = isLight,
		holder = holder,
		bones = bonesOf(cover.skin),
		sparks = sparks,
		along = along,
		glows = glows,
		cracks = cracks,
		lenses = lenses,
		core = coreLight,
		flash = flash,
		wave = wave(holder, colors),
		pulsed = -math.huge,
		colors = colors,
		wasBurst = false,
		drawn = 0,
	}
end

local function remove(block: BasePart)
	local dragon = shown[block]
	if not dragon then
		return
	end
	shown[block] = nil
	dragon.holder:Destroy()
	FullSkin.take(dragon.cover)
end

-- How far a bone moved everything that hangs on it, in the part's own space.
local function moved(name: string, now: number): CFrame
	local bone = Motion.bones[name]
	local x, y, z, a, b, c = Motion.sway(bone, now)
	local at, turn = vector(bone.at), Vector3.new(a, b, c)
	local turned = if turn.Magnitude > 1e-5 then CFrame.fromAxisAngle(turn.Unit, turn.Magnitude) else CFrame.identity
	return CFrame.new(at + Vector3.new(x, y, z)) * turned * CFrame.new(-at)
end

local function pose(dragon: Shown, now: number)
	for name in Motion.bones do
		local list = dragon.bones[name]
		if list then
			local at = CFrame.new(vector(Motion.bones[name].at))
			local change = at:Inverse() * moved(name, now) * at
			for _, bone in list do
				bone.Transform = change
			end
		end
	end
	local at = CFrame.new(vector(Motion.jaw.at))
	local bite = CFrame.fromAxisAngle(vector(Motion.jaw.axis), Motion.bite(now))
	local jaw = at:Inverse() * moved("Spine1", now) * at * bite
	for _, bone in dragon.bones.Jaw or {} do
		bone.Transform = jaw
	end
	-- The gravel goes around the core once in each loop.
	local around = CFrame.Angles(0, now / Motion.SECONDS * 2 * math.pi, 0)
	for _, bone in dragon.bones.Orbit or {} do
		bone.Transform = around
	end
end

local function show(each: Spark, isOn: boolean)
	for _, piece in each.beams do
		piece.Enabled = isOn
	end
end

-- A new jagged line between two places, seen from the middle of the part.
local function draw(each: Spark, from: Vector3, to: Vector3)
	local far = (to - from).Magnitude * STRAY
	for i, corner in each.corners do
		local at = from:Lerp(to, (i - 1) / PIECES)
		if i > 1 and i <= PIECES then
			at += random:NextUnitVector() * far
		end
		corner.Position = at - vector(Motion.CORE)
	end
end

-- A place on the body, `share` of the way from the head to the tail: 0 up is its middle, and 1 is the skin on its back.
local function onBody(share: number, up: number): Vector3
	local line = Motion.body
	local at = 1 + math.clamp(share, 0, 1) * (#line - 1)
	local i = math.min(math.floor(at), #line - 1)
	local a, b = line[i], line[i + 1]
	local thick = a[4] + (b[4] - a[4]) * (at - i)
	return vector(a):Lerp(vector(b), at - i) + UP * thick * up
end

local function crackle(dragon: Shown, now: number, clock: number)
	local charge, burst = Motion.charge(now), Motion.burst(now)
	local strong = 0
	for i, each in dragon.sparks do
		local from: Vector3?, to: Vector3? = nil, nil
		if i == 1 and charge then
			-- The first one runs up the body.
			each.ends = 0
			from, to = onBody(charge, 1.15), onBody(charge - 0.08, 1.15)
		else
			if clock >= each.ends then
				if each.gap then
					each.gap = nil
					each.starts = clock + random:NextNumber(0, WAITS)
				end
				if burst > 0 or (i <= CALM and clock >= each.starts) then
					each.gap = Motion.gaps[random:NextInteger(1, #Motion.gaps)]
					each.ends = clock + LASTS * random:NextNumber(0.6, 1.2)
				end
			end
			local gap = each.gap
			if gap then
				from, to = moved(gap.rock, now) * vector(gap.at), moved(gap.other, now) * vector(gap.to)
			end
		end
		show(each, from ~= nil)
		if from and to then
			if clock >= each.jumps then
				each.jumps = clock + JUMPS
				draw(each, from, to)
			end
			strong += 1
		end
	end
	for i, at in dragon.along do
		at.Position = onBody((charge or 0) + (i - 1 - GLOWS / 2) * GLOW_LONG, 0) - vector(Motion.CORE)
	end
	for _, glow in dragon.glows do
		glow.Enabled = charge ~= nil
	end
	-- The cracks flicker a little all the time.
	local flicker = FLICKER * (0.5 + 0.5 * math.sin(clock * 23) * math.sin(clock * 7.1))
	local lit =
		rgb(dragon.colors.cracks):Lerp(Color3.new(), flicker):Lerp(rgb(dragon.colors.spark), burst * CRACKS_BURST)
	for _, item in dragon.cracks do
		item.Color = lit
	end
	if burst > 0 and not dragon.wasBurst then
		dragon.pulsed = clock
	end
	if clock - dragon.pulsed < WAVE_LASTS * 2 then
		race(dragon.wave, math.min((clock - dragon.pulsed) / WAVE_LASTS, 1))
	end
	dragon.wasBurst = burst > 0
	if dragon.flash then
		dragon.flash.Brightness = math.min(strong, 3) * 0.8 + burst * 1.5
	end
	if dragon.core then
		dragon.core.Brightness = 2.4 + burst * 2
	end
end

local function refresh(mechs: Instance)
	type Near = { block: BasePart, mech: Model, skin: Model, distance: number, isLight: boolean }
	local near: { Near } = {}
	local camera, hasFull = workspace.CurrentCamera, FullSkin.has(Motion.ID)
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, mech in if camera then mechs:GetChildren() else {} do
		if not mech:IsA("Model") then
			continue
		end
		for _, block in WorkingParts.of(mech) do
			-- Until its own models are in the place, the part borrows the one of the first design.
			local skin = if hasFull
					and block.Name == Motion.ID
					and not isHidden(block, mech)
				then block:FindFirstChild("Skin")
				else nil
			if not skin or not skin:IsA("Model") then
				continue
			end
			local distance = (block.Position - camera.CFrame.Position).Magnitude
			local now = shown[block]
			local was = if now then (if now.isLight then "Light" else "Full") else nil
			local strength = Detail.wake(distance, isPhone, GuiService.ReducedMotionEnabled, was)
			if strength then
				table.insert(near, {
					block = block,
					mech = mech,
					skin = skin,
					distance = distance,
					isLight = strength == "Light",
				})
			end
		end
	end
	table.sort(near, function(a: Near, b: Near): boolean
		return a.distance < b.distance
	end)
	local wanted: { [BasePart]: Near } = {}
	local full, light = 0, 0
	for _, each in near do
		if each.isLight and light < MOST_LIGHT then
			light += 1
			wanted[each.block] = each
		elseif not each.isLight and full < MOST then
			full += 1
			wanted[each.block] = each
		end
	end
	for block, dragon in table.clone(shown) do
		local want = wanted[block]
		if not want or want.isLight ~= dragon.isLight or want.skin ~= dragon.skin then
			remove(block)
		end
	end
	for block, want in wanted do
		if not shown[block] then
			add(block, want.mech, want.skin, want.isLight)
		end
	end
end

local function wake(block: BasePart)
	local still = resting[block]
	resting[block] = nil
	still.holder:Destroy()
end

-- The light models get the disk and its glow in the same colors, so that nothing changes color when someone walks up to one.
-- Nothing in it moves.
local function rest(mechs: Instance)
	local camera = workspace.CurrentCamera
	local wanted: { [BasePart]: Model } = {}
	for _, mech in if camera and FullSkin.has(Motion.ID) then mechs:GetChildren() else {} do
		if not mech:IsA("Model") then
			continue
		end
		for _, block in WorkingParts.of(mech) do
			local skin = if block.Name == Motion.ID
					and not shown[block]
					and not isHidden(block, mech)
				then block:FindFirstChild("Skin")
				else nil
			local distance = (block.Position - camera.CFrame.Position).Magnitude
			local was = if resting[block] then "Light" else nil
			if skin and skin:IsA("Model") and Detail.wake(distance, true, false, was) then
				wanted[block] = skin
			end
		end
	end
	for block, still in table.clone(resting) do
		if wanted[block] ~= still.skin or colorsOf(block) ~= still.colors then
			wake(block)
		end
	end
	for block, skin in wanted do
		if not resting[block] then
			local colors = colorsOf(block)
			local holder, footAt = holderFor(block, skin)
			holder.Name = "RestingDragon"
			local foot = glowsOf(holder, footAt, colors)
			flatLight(foot, colors.core, REST_LAMP)
			for _, i in REST do
				for _, half in gas(holder, i, colors).halves do
					half.TextureSpeed = 0
				end
			end
			for _, item in holder:GetDescendants() do
				if item:IsA("Beam") or item:IsA("ParticleEmitter") then
					item.Brightness *= REST_BRIGHT
				end
			end
			holder.Parent = block
			resting[block] = { holder = holder, skin = skin, colors = colors }
		end
	end
end

function LightningDragon.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local waited = 0
	RunService.PreRender:Connect(function(passed)
		waited += passed
		if waited >= CHECK_EVERY then
			waited = 0
			refresh(mechs)
			rest(mechs)
		end
		for block in table.clone(resting) do
			-- These hide right away too.
			local mech = block.Parent
			if not mech or mech.Parent ~= mechs or isHidden(block, mech) then
				wake(block)
			end
		end
		local clock = os.clock()
		local now = clock % Motion.SECONDS
		for block, dragon in table.clone(shown) do
			-- A cloak can't wait for the next look, and neither can a part that breaks off. A new color starts over.
			local isGone = block.Parent ~= dragon.mech or not dragon.mech.Parent
			if isGone or isHidden(block, dragon.mech) or colorsOf(block) ~= dragon.colors then
				remove(block)
			elseif not dragon.isLight or clock - dragon.drawn >= LIGHT_EVERY then
				dragon.drawn = clock
				pose(dragon, now)
				crackle(dragon, now, clock)
				local view = dragon.holder.CFrame:ToObjectSpace(workspace.CurrentCamera.CFrame)
				for _, lens in dragon.lenses do
					place(lens, view.RightVector, view.UpVector)
				end
			end
		end
	end)
end

return LightningDragon
