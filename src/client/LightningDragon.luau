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
-- The ring of light around the core: how far out its middle is, how wide it is, and how it is tilted.
local RING_OUT, RING_WIDE, RING_TILT = 1.45, 1.7, CFrame.Angles(0.15, 0, 0.12)
-- How bright the cracks in the scales are, and how much more right after a charge.
local CRACKS, CRACKS_BURST = 3.2, 3
-- A soft dot that every Roblox client has. Stretched over a beam, it takes away the hard edges.
local SOFT = "rbxasset://textures/particles/sparkles_main.dds"
-- A thin ring that every client has too, and how big it has to be to lie on the edge of the ball.
local EDGE, EDGE_WIDE = "rbxasset://textures/particles/explosion01_shockwave_main.dds", 2.4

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

-- A ring of light that turns around the core, and a glow behind its black ball.
local function ring(holder: Part)
	-- Two half circles. Each end points along the circle, and this much of a curve makes it round.
	local ends: { Attachment } = {}
	for i, side in { 1, -1 } do
		local at = Instance.new("Attachment")
		at.CFrame = RING_TILT * CFrame.new(side * RING_OUT, 0, 0) * CFrame.Angles(0, -side * math.pi / 2, 0)
		at.Parent = holder
		ends[i] = at
	end
	for i = 1, 2 do
		local half = soft(ends[i], ends[3 - i], Motion.COLORS.core, RING_WIDE, 0.1)
		half.CurveSize0, half.CurveSize1 = RING_OUT * 4 / 3, RING_OUT * 4 / 3
		half.Brightness = 3
		half.Segments = 16
		half.FaceCamera = false
		half.TextureSpeed = 0.5
		half.Enabled = true
		half.Parent = holder
	end
	-- A glow behind the ball, and a bright edge around it that always faces the camera.
	local middle = Instance.new("Attachment")
	middle.Parent = holder
	for _, each in { { texture = SOFT, size = 4.6, near = -0.8 }, { texture = EDGE, size = EDGE_WIDE, near = 1 } } do
		local glow = Instance.new("ParticleEmitter")
		glow.Texture = each.texture
		glow.Color = ColorSequence.new(rgb(Motion.COLORS.core))
		glow.Rate, glow.Lifetime, glow.Speed = 4, NumberRange.new(1), NumberRange.new(0)
		glow.Size = NumberSequence.new(each.size)
		glow.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0.4),
			NumberSequenceKeypoint.new(1, 1),
		})
		glow.LightEmission, glow.LightInfluence, glow.Brightness = 1, 0, 2
		glow.ZOffset = each.near
		glow.LockedToPart = true
		glow.Parent = middle
	end
end

local function spark(holder: Part): Spark
	local corners: { Attachment }, beams: { Beam } = {}, {}
	for i = 1, PIECES + 1 do
		local corner = Instance.new("Attachment")
		corner.Parent = holder
		corners[i] = corner
		if i > 1 then
			for _, each in
				{
					soft(corners[i - 1], corner, Motion.COLORS.halo, HALO_WIDE, 0.35),
					beam(corners[i - 1], corner, Motion.COLORS.spark, SPARK_WIDE, 0),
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
local function dust(): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Texture = SOFT
	made.Color = ColorSequence.new(rgb(Motion.COLORS.dust))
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

local function add(block: BasePart, mech: Model, skin: Instance, isLight: boolean)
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
		table.insert(sparks, spark(holder))
	end
	ring(holder)
	local along: { Attachment }, glows: { Beam } = {}, {}
	for i = 1, GLOWS + 1 do
		along[i] = Instance.new("Attachment")
		along[i].Parent = holder
		if i > 1 then
			local wide = GLOW_WIDE * math.sin((i - 1.5) / GLOWS * math.pi)
			local glow = soft(along[i - 1], along[i], Motion.COLORS.cracks, wide, 0)
			-- In front of the body, so that the cracks light up under it.
			glow.ZOffset = 1
			glow.Parent = holder
			table.insert(glows, glow)
		end
	end
	local cracks: { SurfaceAppearance } = {}
	for _, item in skin:GetDescendants() do
		if item:IsA("SurfaceAppearance") then
			table.insert(cracks, item)
		end
	end
	local coreLight: PointLight?, flash: PointLight? = nil, nil
	if not isLight then
		dust().Parent = holder
		coreLight = lamp(Motion.COLORS.core, 18, 2.4, holder)
		flash = lamp(Motion.COLORS.halo, 24, 0, holder)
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
			-- A cloak can't wait for the next look, and neither can a part that breaks off.
			if block.Parent ~= dragon.mech or not dragon.mech.Parent or dragon.mech:GetAttribute("Cloaked") == true then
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
