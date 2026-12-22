--!strict
-- Brings the lightning dragon on the second Forbidden EMP to life: it breathes, looks around and sways its tail, the boulders
-- hover, static jumps between close ones, and a charge runs up its body and goes off. `Shared.LightningDragon` has the
-- movement and all colors. Only the closest ones move. Everywhere else, and for players who asked for less motion, the
-- model rests in the same pose.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Motion = require(Shared:WaitForChild("LightningDragon"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local LightningDragon = {}

local CHECK_EVERY = 0.25
-- The most that move at once, on a computer and on a phone or further away.
local MOST, MOST_LIGHT = 3, 1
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
-- The pulse after a charge: how long it takes and how wide it gets.
local WAVE_LASTS, WAVE_WIDE = 0.6, 20
-- How bright the cracks in the scales are, and how much more right after a charge.
local CRACKS, CRACKS_BURST = 3.2, 3
-- A soft dot that every Roblox client has. Stretched over a beam, it takes away the hard edges.
local SOFT = "rbxasset://textures/particles/sparkles_main.dds"
-- A thin ring that every client has too.
local EDGE = "rbxasset://textures/particles/explosion01_shockwave_main.dds"

type Colors = { [string]: { number } }
type Spark = { corners: { Attachment }, beams: { Beam }, gap: Motion.Gap?, ends: number, starts: number, jumps: number }
type Shown = {
	mech: Model,
	skin: Instance,
	isLight: boolean,
	holder: Part,
	bones: { [string]: { Bone } },
	sparks: { Spark },
	along: { Attachment },
	glows: { Beam },
	cracks: { SurfaceAppearance },
	core: PointLight?,
	flash: PointLight?,
	wave: ParticleEmitter,
	colors: Colors,
	wasBurst: boolean,
	drawn: number,
}
local shown: { [BasePart]: Shown } = {}
local random = Random.new()

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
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

-- The black hole: a disk of gas that winds inward, and its light bent around the ball. `Motion.LAYERS` has every layer.
local function hole(holder: Part, isLight: boolean, colors: Colors)
	local disk, facing = Instance.new("Attachment"), Instance.new("Attachment")
	disk.CFrame = CFrame.Angles(Motion.LEAN[1], 0, Motion.LEAN[2])
	disk.Parent, facing.Parent = holder, holder
	for _, layer in Motion.LAYERS do
		if layer.extra and isLight then
			continue
		end
		local made = Instance.new("ParticleEmitter")
		made.Name = "Layer"
		made.Texture = Motion.PICTURES[layer.picture]
		made.Color = ColorSequence.new(rgb(colors[layer.color]))
		made.Rate, made.Lifetime = layer.copies / layer.lasts, NumberRange.new(layer.lasts)
		made.Size = NumberSequence.new(layer.from, layer.to)
		-- One fades in while another fades out, so the brightness stays the same.
		made.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, layer.clear),
			NumberSequenceKeypoint.new(1, 1),
		})
		made.LightEmission, made.LightInfluence, made.Brightness = 1, 0, layer.bright
		made.LockedToPart = true
		if layer.flat then
			-- It lies flat across the way it flies, so it needs a speed that nobody can see.
			made.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
			made.Speed = NumberRange.new(0.01)
			made.Rotation, made.RotSpeed = NumberRange.new(0, 360), NumberRange.new(layer.turn)
		else
			made.Speed = NumberRange.new(0)
		end
		made.SpreadAngle = Vector2.zero
		made.Parent = if layer.flat then disk else facing
	end
end

-- Dust that a boulder loses to the core. It flies along the disk and bends around the ball before it falls in.
local function stream(holder: Part, rock: string, colors: Colors)
	local out = vector(Motion.bones[rock].at) - vector(Motion.CORE)
	local side = Vector3.yAxis:Cross(out).Unit
	local from, to = Instance.new("Attachment"), Instance.new("Attachment")
	local start = out * 0.86
	from.CFrame = CFrame.lookAt(start, start + side - out.Unit * 0.5) * CFrame.Angles(0, math.pi / 2, 0)
	-- It arrives on the other side of the ball.
	local finish = (side - out.Unit * Vector3.new(1, 0, 1)).Unit * STREAM_ENDS
	to.CFrame = CFrame.lookAt(finish, finish + Vector3.yAxis:Cross(finish)) * CFrame.Angles(0, math.pi / 2, 0)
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
local function wave(holder: Part, colors: Colors): ParticleEmitter
	local at = Instance.new("Attachment")
	at.CFrame = CFrame.Angles(Motion.LEAN[1], 0, Motion.LEAN[2])
	at.Parent = holder
	local made = Instance.new("ParticleEmitter")
	made.Name = "Wave"
	made.Texture = EDGE
	made.Color = ColorSequence.new(rgb(colors.hot), rgb(colors.halo))
	made.Lifetime, made.Speed, made.Enabled = NumberRange.new(WAVE_LASTS), NumberRange.new(0.01), false
	made.Size = NumberSequence.new(2, WAVE_WIDE)
	made.Transparency = NumberSequence.new(0, 1)
	made.LightEmission, made.LightInfluence, made.Brightness = 1, 0, 3
	made.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	made.LockedToPart = true
	made.Parent = at
	return made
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

local function add(block: BasePart, mech: Model, skin: Instance, isLight: boolean)
	local colors = colorsOf(block)
	local holder = Instance.new("Part")
	holder.Name = "LightningDragon"
	-- As big as the ball that the dust falls from.
	holder.Size = Vector3.one * 11
	holder.Transparency = 1
	holder.Massless = true
	holder.CanCollide, holder.CanTouch, holder.CanQuery, holder.CastShadow = false, false, false, false
	local core = CFrame.new(vector(Motion.CORE))
	holder.CFrame = block.CFrame * core
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = block, holder, core
	weld.Parent = holder
	local sparks: { Spark } = {}
	for _ = 1, if isLight then FEW else BURST do
		table.insert(sparks, spark(holder, colors))
	end
	hole(holder, isLight, colors)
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
	local cracks: { SurfaceAppearance } = {}
	for _, item in skin:GetDescendants() do
		-- Only the dragon's skin has cracks that glow.
		if item:IsA("SurfaceAppearance") and item.Parent and item.Parent.Name == "Body_Primary" then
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
		isLight = isLight,
		holder = holder,
		bones = bonesOf(skin),
		sparks = sparks,
		along = along,
		glows = glows,
		cracks = cracks,
		core = coreLight,
		flash = flash,
		wave = wave(holder, colors),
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
	for _, list in dragon.bones do
		for _, bone in list do
			bone.Transform = CFrame.identity
		end
	end
	for _, item in dragon.cracks do
		item.EmissiveStrength = CRACKS
	end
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
	return vector(a):Lerp(vector(b), at - i) + Vector3.yAxis * thick * up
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
	for _, item in dragon.cracks do
		-- They flicker a little all the time.
		item.EmissiveStrength = CRACKS + 0.5 * math.sin(clock * 23) * math.sin(clock * 7.1) + burst * CRACKS_BURST
	end
	if burst > 0 and not dragon.wasBurst then
		dragon.wave:Emit(1)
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
	type Near = { block: BasePart, mech: Model, skin: Instance, distance: number, isLight: boolean }
	local near: { Near } = {}
	local camera = workspace.CurrentCamera
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, mech in if camera then mechs:GetChildren() else {} do
		if not mech:IsA("Model") or mech:GetAttribute("Cloaked") == true then
			continue
		end
		for _, block in WorkingParts.of(mech) do
			-- Until its own model is in the place, the part borrows the one of the first design, which has no bones.
			local skin = if block.Name == Motion.ID then block:FindFirstChild("Skin") else nil
			if not skin or not skin:FindFirstChildWhichIsA("Bone", true) then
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

function LightningDragon.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local waited = 0
	RunService.PreRender:Connect(function(passed)
		waited += passed
		if waited >= CHECK_EVERY then
			waited = 0
			refresh(mechs)
		end
		local clock = os.clock()
		local now = clock % Motion.SECONDS
		for block, dragon in table.clone(shown) do
			-- A cloak can't wait for the next look, and neither can a part that breaks off. A new color starts over.
			local isGone = block.Parent ~= dragon.mech or not dragon.mech.Parent
			if isGone or dragon.mech:GetAttribute("Cloaked") == true or colorsOf(block) ~= dragon.colors then
				remove(block)
			elseif not dragon.isLight or clock - dragon.drawn >= LIGHT_EVERY then
				dragon.drawn = clock
				pose(dragon, now)
				crackle(dragon, now, clock)
			end
		end
	end)
end

return LightningDragon
