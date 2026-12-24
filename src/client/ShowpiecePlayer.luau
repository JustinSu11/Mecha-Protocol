--!strict
-- Brings the calm showpieces to life ("Showpieces" in docs/DESIGN.md). Each one
-- has a module that says how its bones move, what soft things come out of it and what lights it up. `Shared.ShowpieceScenes` lists
-- them, and `Showpieces` picks the closest ones, which get their full model. Everywhere else, and for players who asked for less
-- motion, the light model rests in the same pose.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Fork = require(Shared:WaitForChild("Fork"))
local FullSkin = require(script.Parent:WaitForChild("FullSkin"))
local ShowpieceKit = require(Shared:WaitForChild("ShowpieceKit"))
local ShowpieceScenes = require(Shared:WaitForChild("ShowpieceScenes"))
local Showpieces = require(script.Parent:WaitForChild("Showpieces"))
local Upright = require(Shared:WaitForChild("Upright"))

local ShowpiecePlayer = {}

-- How quickly a scene goes down, and how quickly it is whole again.
local BREAKS, MENDS = 3.2, 2.4
-- How long what is in the air already may drift on after its effect started over, in seconds.
local LINGERS = 5
-- The smallest change of the glow that shows.
local GLOW_STEP = 0.02
-- Two soft pictures that every Roblox client has.
local PICTURES: { [string]: string } = {
	Puff = "rbxasset://textures/particles/smoke_main.dds",
	Dot = "rbxasset://textures/particles/sparkles_main.dds",
}
-- A bent beam that is this much longer than its radius at both ends draws half a circle.
local HALF_CIRCLE = 4 / 3
-- How much of a soft light adds up. The rest covers what is behind it, so that it also shows in front of a bright sky. At 0.4, red
-- light in front of the sky was still a pale pink.
local COVERS = 0.1
-- The dot has the rays of a star, and they look like dark lines in front of the sky if they cover it.
local DOT_COVERS = 0.4
local SIDES: { [string]: Enum.NormalId } = {
	Front = Enum.NormalId.Front,
	Back = Enum.NormalId.Back,
	Top = Enum.NormalId.Top,
	Bottom = Enum.NormalId.Bottom,
	Left = Enum.NormalId.Left,
	Right = Enum.NormalId.Right,
}

-- Something that sits on a spot, and follows the bone of that spot if it has one.
type Placed<Look, Made> = { look: Look, made: Made, spot: Attachment }
-- A mesh or another model that a bone moves by its joint. `rest` is where it sits while nothing moves, in the part's own space.
type Loose = { joint: Weld, rest: CFrame, on: string }
type Shown = {
	scene: ShowpieceKit.Scene,
	mech: Model,
	skin: Model,
	cover: FullSkin.Cover,
	isLight: boolean,
	holder: Part,
	bones: { [string]: { Bone } },
	-- The meshes that glow, with the color each had before.
	glowing: { [BasePart]: Color3 },
	-- The meshes that fade while the scene is down, and how far down it is, from 0 to 1.
	fading: { BasePart },
	down: number,
	air: { Placed<ShowpieceKit.Air, ParticleEmitter> },
	bands: { Band },
	lamps: { Placed<ShowpieceKit.Lamp, Light> },
	loose: { Loose },
	-- The rings and lines of light.
	beams: { Beam },
	colors: ShowpieceKit.Colors,
	drawn: number,
	-- How bright its glowing meshes and lamps are now.
	glow: number?,
	-- How see-through the part is on this device, from 0 to 1.
	hidden: number,
	-- How many small pieces the model had when this began.
	fine: number,
}
-- The two ends of a band, and where each is while nothing moves.
type Band = { look: ShowpieceKit.Band, made: Beam, ends: { Attachment }, rests: { CFrame } }
local shown: { [BasePart]: Shown } = {}

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
end
local function vector(at: { number }): Vector3
	return Vector3.new(at[1], at[2], at[3])
end

local function spotAt(at: { number }, holder: Part): Attachment
	local made = Instance.new("Attachment")
	made.CFrame = CFrame.new(vector(at))
	made.Parent = holder
	return made
end

-- An invisible ball around a spot, for things that fall in from all sides. Only a part can say how big it is.
local function ballAround(spot: Attachment, radius: number): Part
	local holder = spot.Parent
	assert(holder and holder:IsA("BasePart"), "A spot sits on a part")
	local made = Instance.new("Part")
	made.Name, made.Size, made.Transparency = "Ball", Vector3.one * 2 * radius, 1
	made.Massless, made.CastShadow = true, false
	made.CanCollide, made.CanTouch, made.CanQuery = false, false, false
	made.CFrame = holder.CFrame * spot.CFrame
	local joint = Instance.new("Weld")
	joint.Part0, joint.Part1, joint.C0 = holder, made, spot.CFrame
	joint.Parent = made
	made.Parent = holder
	return made
end

-- Something soft that fades in and out again, `clear` at its thickest.
local function airOf(look: ShowpieceKit.Air, colors: ShowpieceKit.Colors, spot: Attachment): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = look.name
	made.Texture = PICTURES[look.picture]
	made.Color = ColorSequence.new(rgb(colors[look.color]))
	made.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.25, look.clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	made.Rate, made.Lifetime = look.rate, NumberRange.new(look.lasts[1], look.lasts[2])
	made.Size = NumberSequence.new(look.size[1], look.size[2])
	made.Speed, made.SpreadAngle = NumberRange.new(look.speed[1], look.speed[2]), Vector2.new(look.spread, look.spread)
	made.Drag = look.drag or 0
	made.Acceleration = vector(look.pull or { 0, 0, 0 })
	made.EmissionDirection = SIDES[look.to or "Front"]
	if look.picture == "Puff" then
		made.Rotation, made.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-15, 15)
	end
	made.LightInfluence = if look.shines then 0 else 0.6
	made.LightEmission = if look.covers and look.picture == "Puff"
		then COVERS
		elseif look.covers then DOT_COVERS
		elseif look.shines then 1
		elseif look.picture == "Dot" then 0.6
		else 0
	made.LockedToPart = true
	made.Enabled = look.isOut == nil
	made.Parent = if look.falls then ballAround(spot, look.falls) else spot
	if look.falls then
		made.Shape, made.ShapeStyle = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Surface
		made.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	end
	return made
end

-- Turned so that its x axis points along `way`, which is where a beam leaves.
local function facing(at: { number }, way: { number }): CFrame
	local from, along = vector(at), vector(way)
	-- A straight band leaves along no way at all, and the unit of that is no number. Without a bend any way will do.
	along = if along.Magnitude > 0 then along.Unit else Vector3.xAxis
	local up = if math.abs(along.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis
	return CFrame.lookAt(from, from + along, up) * CFrame.Angles(0, math.pi / 2, 0)
end

local function bandOf(look: ShowpieceKit.Band, colors: ShowpieceKit.Colors, holder: Part): Band
	local rests = { facing(look.from, look.out), facing(look.to, look.into) }
	local ends = {}
	for i, rest in rests do
		local spot = Instance.new("Attachment")
		spot.CFrame = rest
		spot.Parent = holder
		ends[i] = spot
	end
	local made = Instance.new("Beam")
	made.Name = look.name
	made.Attachment0, made.Attachment1 = ends[1], ends[2]
	made.CurveSize0, made.CurveSize1 = vector(look.out).Magnitude, vector(look.into).Magnitude
	made.Width0, made.Width1 = look.wide[1], look.wide[2]
	made.Color = ColorSequence.new(rgb(colors[look.color]))
	made.Transparency = NumberSequence.new(look.clear[1], look.clear[2])
	made.Texture, made.TextureMode = if look.solid then "" else PICTURES.Dot, Enum.TextureMode.Stretch
	made.TextureLength, made.TextureSpeed = look.dots, look.runs
	made.Brightness, made.LightEmission, made.LightInfluence = look.bright, look.shines, 0
	made.Segments = 12
	made.FaceCamera = true
	made.Enabled = look.isOut == nil
	made.Parent = holder
	return { look = look, made = made, ends = ends, rests = rests }
end

local function lampOf(look: ShowpieceKit.Lamp, colors: ShowpieceKit.Colors, spot: Attachment): Light
	local made: Light
	if look.to then
		local cone = Instance.new("SpotLight")
		cone.Face, cone.Angle, cone.Range = SIDES[look.to], look.wide or 150, look.reach
		made = cone
	else
		local bulb = Instance.new("PointLight")
		bulb.Range = look.reach
		made = bulb
	end
	made.Color, made.Brightness = rgb(colors[look.color]), look.bright
	made.Parent = spot
	return made
end

local function beamOf(from: CFrame, to: CFrame, color: { number }, wide: number, bright: number, holder: Part): Beam
	local made = Instance.new("Beam")
	local first, last = Instance.new("Attachment"), Instance.new("Attachment")
	first.CFrame, last.CFrame = from, to
	first.Parent, last.Parent = holder, holder
	made.Attachment0, made.Attachment1 = first, last
	made.Width0, made.Width1 = wide, wide
	made.FaceCamera = true
	made.Color = ColorSequence.new(rgb(color))
	made.LightEmission, made.LightInfluence, made.Brightness = COVERS, 0, bright
	made.Texture = PICTURES.Dot
	made.Parent = holder
	return made
end

-- A ring is two half circles, each a bent beam.
local function addRing(look: ShowpieceKit.Ring, colors: ShowpieceKit.Colors, holder: Part, beams: { Beam })
	local middle = CFrame.new(vector(look.at)) * CFrame.Angles(look.lean[1], 0, look.lean[2])
	local right, up = Vector3.xAxis, Vector3.zAxis
	-- A beam that doesn't face the camera is as wide as the z axis of its attachments, so that one points away from the middle.
	local across = if look.flat then Vector3.yAxis else right
	local left = middle * CFrame.fromMatrix(right * -look.radius, up, across)
	local other = middle * CFrame.fromMatrix(right * look.radius, -up, if look.flat then across else -right)
	for half = 1, 2 do
		local from, to = if half == 1 then left else other, if half == 1 then other else left
		local made = beamOf(from, to, colors[look.color], look.wide, look.bright, holder)
		made.Name = "Ring"
		made.FaceCamera = not look.flat
		made.CurveSize0, made.CurveSize1 = look.radius * HALF_CIRCLE, look.radius * HALF_CIRCLE
		made.Segments = 16
		made.Transparency = NumberSequence.new(look.clear)
		made.TextureMode = Enum.TextureMode.Wrap
		made.TextureLength = 2 * math.pi * look.radius / look.streaks
		made.TextureSpeed = look.turns * look.streaks
		table.insert(beams, made)
	end
end

local function addLine(look: ShowpieceKit.Line, colors: ShowpieceKit.Colors, holder: Part, beams: { Beam })
	local from, to = vector(look.from), vector(look.to)
	local made = beamOf(CFrame.new(from), CFrame.new(to), colors[look.color], look.wide, look.bright, holder)
	made.Name = "Line"
	made.Segments = 1
	made.Width1 = look.spreads or look.wide
	made.Transparency = NumberSequence.new(look.clear[1], look.clear[2])
	made.Texture = PICTURES[look.picture or "Dot"]
	made.TextureMode = Enum.TextureMode.Wrap
	made.TextureLength = (to - from).Magnitude / look.streaks
	made.TextureSpeed = look.speed / made.TextureLength
	table.insert(beams, made)
end

-- The bones of every mesh of the model, by name. A bone that moves several meshes is in each of them.
local function bonesOf(skin: Model): { [string]: { Bone } }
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
local function colorsOf(scene: ShowpieceKit.Scene, block: BasePart): ShowpieceKit.Colors
	return scene.colors(block:GetAttribute(EffectColor.ATTRIBUTE))
end

-- Whether what this scene shows is gone from the mech, such as its shield. In the hangar everything is whole.
local function isDown(piece: Shown): boolean
	local name = piece.scene.breaksWithout
	return name ~= nil and piece.mech:GetAttribute("Armed") == true and piece.mech:GetAttribute(name) == 0
end

-- src/client/LightSkins.luau takes the small pieces off distant mechs, and puts them back when they come closer.
local function finePieces(skin: Model): number
	local folder = skin:FindFirstChild("Detail")
	return if folder then #folder:GetChildren() else 0
end

-- The meshes of a plain model that turn or slide. PartBlock gives each one a joint of its own.
local function looseOf(scene: ShowpieceKit.Scene, skin: Model): { Loose }
	local found: { Loose } = {}
	for _, item in if scene.meshes then skin:GetDescendants() else {} do
		local on = scene.meshes and scene.meshes[item.Name]
		local joint = if on then item:FindFirstChild("Hold") else nil
		if on and joint and joint:IsA("Weld") then
			table.insert(found, { joint = joint, rest = joint.C0, on = on })
		end
	end
	return found
end

-- Hangs another model on a bone. A place that doesn't have the whole model yet shows the part without it. An error here would
-- leave every part after this one without its effect.
local function addProp(prop: ShowpieceKit.Prop, skin: Model, holder: Part, loose: { Loose })
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local template = models and models:FindFirstChild(prop.model)
	if not template or not template:IsA("Model") then
		return
	end
	local root = template.PrimaryPart
	if not root then
		return
	end
	local made = template:Clone()
	FullSkin.paintLike(made, skin)
	local place = CFrame.new(vector(prop.at)) * CFrame.Angles(prop.lean[1], prop.lean[2], prop.lean[3])
	-- The root moves in the loop below too.
	local middle = root.CFrame
	for _, item in made:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	for _, item in made:GetDescendants() do
		if item:IsA("BasePart") then
			local rest = place * middle:ToObjectSpace(item.CFrame)
			item.Anchored, item.Massless = false, true
			item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
			item.CFrame = holder.CFrame * rest
			local joint = Instance.new("Weld")
			joint.Part0, joint.Part1, joint.C0 = holder, item, rest
			joint.Parent = item
			table.insert(loose, { joint = joint, rest = rest, on = prop.on })
		end
	end
	made.Parent = holder
end

local function addGlass(look: ShowpieceKit.Glass, colors: ShowpieceKit.Colors, holder: Part)
	local made = Instance.new("Part")
	made.Name = "Glass"
	made.Shape = Enum.PartType.Ball
	made.Size = Vector3.one * 2 * look.radius
	made.Color = rgb(colors[look.color])
	-- Roblox doesn't draw see-through things behind its own Glass, and the effect is inside this one.
	made.Material, made.Transparency, made.Reflectance = Enum.Material.SmoothPlastic, look.clear, 0.2
	made.Massless, made.CastShadow = true, false
	made.CanCollide, made.CanTouch, made.CanQuery = false, false, false
	made.CFrame = holder.CFrame * CFrame.new(vector(look.at))
	local joint = Instance.new("Weld")
	joint.Part0, joint.Part1, joint.C0 = holder, made, CFrame.new(vector(look.at))
	joint.Parent = made
	made.Parent = holder
end

-- The scene of this block. An arm on the left of a mech has the mirror image of the one on the right.
local function sceneOf(block: BasePart, skin: Model): ShowpieceKit.Scene?
	local scene = ShowpieceScenes[block.Name]
	return if scene and FullSkin.isLeft(block, skin) then ShowpieceKit.mirror(scene) else scene
end

-- Puts the scene on a part. It moves only while it is in `shown`.
local function build(
	block: BasePart,
	near: { mech: Model, skin: Model, isLight: boolean },
	scene: ShowpieceKit.Scene,
	cover: FullSkin.Cover
): Shown
	local colors = colorsOf(scene, block)
	local holder = Instance.new("Part")
	holder.Name = "Showpiece"
	holder.Size = Vector3.one
	holder.Transparency = 1
	holder.Massless = true
	holder.CanCollide, holder.CanTouch, holder.CanQuery, holder.CastShadow = false, false, false, false
	-- The model bounces and leans with the mech's body, and the block that gets hit doesn't. At rest, both are in the same place.
	local limb = if scene.hangs then block:FindFirstChild(scene.hangs) else nil
	local follows = if scene.rolls
		then Fork.carrier(block)
		elseif limb and limb:IsA("BasePart") then limb
		else near.skin.PrimaryPart or block
	-- On a wall the scene is turned, and the foot isn't.
	local turned = block:GetAttribute(Upright.ATTRIBUTE)
	-- What rolls sits on what carries the wheel, and the model of a wheel on the other side of the mech is turned around.
	local at = if typeof(turned) == "CFrame" then turned elseif scene.rolls then Fork.turn(block) else CFrame.identity
	holder.CFrame = follows.CFrame * at
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = follows, holder, at
	weld.Parent = holder
	-- Some of an arm's effects hang on another piece of it, so each piece gets a holder of its own.
	local holders: { [string]: Part } = {}
	local function holderFor(hangs: string?): Part
		if not hangs or hangs == scene.hangs then
			return holder
		end
		local known, piece = holders[hangs], block:FindFirstChild(hangs)
		local to = if piece and piece:IsA("BasePart") then piece else near.skin.PrimaryPart
		if known or not to then
			return known or holder
		end
		local made = holder:Clone()
		made:ClearAllChildren()
		made.CFrame = to.CFrame * at
		local joint = Instance.new("Weld")
		joint.Part0, joint.Part1, joint.C0 = to, made, at
		joint.Parent = made
		made.Parent = holder
		holders[hangs] = made
		return made
	end
	local glowing: { [BasePart]: Color3 } = {}
	local folder = cover.skin:FindFirstChild("Glow")
	for _, item in if folder then folder:GetDescendants() else {} do
		if item:IsA("BasePart") then
			glowing[item] = item.Color
		end
	end
	local air: { Placed<ShowpieceKit.Air, ParticleEmitter> } = {}
	for _, look in scene.air do
		if look.light or not near.isLight then
			local spot = spotAt(look.at, holderFor(look.hangs))
			table.insert(air, { look = look, made = airOf(look, colors, spot), spot = spot })
		end
	end
	local bands: { Band } = {}
	for _, look in scene.bands or {} do
		if look.light or not near.isLight then
			table.insert(bands, bandOf(look, colors, holderFor(look.hangs)))
		end
	end
	local lamps: { Placed<ShowpieceKit.Lamp, Light> } = {}
	for _, look in if near.isLight then {} else scene.lamps do
		local spot = spotAt(look.at, holderFor(look.hangs))
		table.insert(lamps, { look = look, made = lampOf(look, colors, spot), spot = spot })
	end
	local beams: { Beam } = {}
	for _, look in scene.rings or {} do
		if look.light or not near.isLight then
			addRing(look, colors, holderFor(look.hangs), beams)
		end
	end
	for _, look in scene.lines or {} do
		if look.light or not near.isLight then
			addLine(look, colors, holderFor(look.hangs), beams)
		end
	end
	local fading: { BasePart } = {}
	local fades = if scene.fades then cover.skin:FindFirstChild(scene.fades) else nil
	for _, item in if fades then fades:GetDescendants() else {} do
		if item:IsA("BasePart") then
			table.insert(fading, item)
		end
	end
	local loose = looseOf(scene, cover.skin)
	for _, prop in scene.props or {} do
		addProp(prop, cover.skin, holder, loose)
	end
	if scene.glass then
		addGlass(scene.glass, colors, holder)
	end
	holder.Parent = block
	return {
		scene = scene,
		mech = near.mech,
		skin = near.skin,
		cover = cover,
		isLight = near.isLight,
		holder = holder,
		bones = bonesOf(cover.skin),
		glowing = glowing,
		fading = fading,
		down = 0,
		air = air,
		bands = bands,
		lamps = lamps,
		loose = loose,
		beams = beams,
		colors = colors,
		drawn = 0,
		hidden = 0,
		fine = finePieces(near.skin),
	}
end

local function add(block: BasePart, near: Showpieces.Near, scene: ShowpieceKit.Scene)
	-- On a phone and further away, nobody sees the finer meshes well enough to pay for them.
	local cover: FullSkin.Cover? = if not scene.plain
		then FullSkin.put(block, near.skin)
		elseif near.isLight then { skin = near.skin, under = {}, over = {} }
		else FullSkin.lay(block, near.skin)
	if not cover then
		return
	end
	local piece = build(block, near, scene, cover)
	-- One that comes close while it is broken doesn't break again.
	piece.down = if isDown(piece) then 1 else 0
	shown[block] = piece
end

-- What drifts in the air goes out by itself if the effect only starts over, so that nobody sees it blink.
local function letGo(holder: Part)
	for _, item in holder:GetDescendants() do
		if item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Light") then
			item.Enabled = false
		elseif item:IsA("BasePart") then
			item.Transparency = 1
		end
	end
	holder.Name = "OldShowpiece"
	Debris:AddItem(holder, LINGERS)
end

local function remove(block: BasePart, startsOver: boolean?)
	local piece = shown[block]
	if not piece then
		return
	end
	shown[block] = nil
	if startsOver then
		letGo(piece.holder)
	else
		piece.holder:Destroy()
	end
	FullSkin.take(piece.cover)
	if not piece.scene.plain then
		return
	end
	-- The model stays, so everything goes back to where it was.
	for item, color in piece.glowing do
		item.Color = color
	end
	for _, each in piece.loose do
		each.joint.C0 = each.rest
	end
end

-- How far a bone moved everything that hangs on it, in the part's own space. The bones of the mesh have no parents, so what
-- carries this one is added here.
local function moved(scene: ShowpieceKit.Scene, name: string, now: number, down: number): CFrame
	local bone = scene.bones[name]
	local x, y, z, turnX, turnY, turnZ = scene.move(name, now, down)
	local at = vector(bone.at)
	local own = CFrame.new(at + Vector3.new(x, y, z)) * CFrame.Angles(turnX, turnY, turnZ) * CFrame.new(-at)
	return if bone.on then moved(scene, bone.on, now, down) * own else own
end

local function pose(piece: Shown, now: number)
	local scene, down = piece.scene, piece.down
	for name, bone in scene.bones do
		local at = CFrame.new(vector(bone.at))
		local change = at:Inverse() * moved(scene, name, now, down) * at
		for _, item in piece.bones[name] or {} do
			item.Transform = change
		end
	end
	for _, each in piece.air do
		local look = each.look
		if look.on then
			each.spot.CFrame = moved(scene, look.on, now, down) * CFrame.new(vector(look.at))
		end
		if look.isOut then
			each.made.Enabled = look.isOut(now)
		end
	end
	for _, each in piece.bands do
		if each.look.on then
			local change = moved(scene, each.look.on, now, down)
			for i, spot in each.ends do
				spot.CFrame = change * each.rests[i]
			end
		end
		if each.look.isOut then
			each.made.Enabled = each.look.isOut(now)
		end
	end
	for _, each in piece.loose do
		each.joint.C0 = moved(scene, each.on, now, down) * each.rest
	end
	local glow = scene.glow(now, down)
	for _, item in piece.fading do
		item.Transparency = math.clamp((down - 0.03) / 0.4, 0, 1)
	end
	-- A new color or brightness costs the renderer time, so a step that nobody sees is left out. A scene with a tint changes color without it.
	if not scene.tint and piece.glow and math.abs(piece.glow - glow) < GLOW_STEP then
		return
	end
	piece.glow = glow
	local tint = if scene.tint then scene.tint(now) else { 1, 1, 1 }
	for item, color in piece.glowing do
		item.Color = Color3.new(
			math.min(color.R * glow * tint[1], 1),
			math.min(color.G * glow * tint[2], 1),
			math.min(color.B * glow * tint[3], 1)
		)
	end
	for _, each in piece.lamps do
		if each.look.beats then
			each.made.Brightness = each.look.bright * glow
		end
	end
end

-- The player's own parts turn see-through when they are in the way of the aim (src/client/ClearAim.luau). What a scene adds goes
-- with them, also when it was added while the part was see-through already.
local function follow(piece: Shown)
	local root = piece.skin.PrimaryPart
	local hidden = if root then root.LocalTransparencyModifier else 0
	if hidden == piece.hidden then
		return
	end
	piece.hidden = hidden
	local own = if piece.scene.plain then piece.holder else piece.cover.skin
	for _, item in own:GetDescendants() do
		if item:IsA("BasePart") then
			item.LocalTransparencyModifier = hidden
		end
	end
	for _, item in piece.cover.over do
		item.LocalTransparencyModifier = hidden
	end
	for _, each in piece.air do
		each.made.LocalTransparencyModifier = hidden
	end
	for _, each in piece.beams do
		each.LocalTransparencyModifier = hidden
	end
	for _, each in piece.bands do
		each.made.LocalTransparencyModifier = hidden
	end
	for _, each in piece.lamps do
		each.made.Enabled = hidden < 0.5
	end
end

local function refresh(mechs: Instance)
	local wanted = Showpieces.near(mechs)
	for block, piece in table.clone(shown) do
		local want = wanted[block]
		-- Small pieces that came back stand still until the effect starts over with them.
		local isSame = want and want.isLight == piece.isLight and want.skin == piece.skin
		if not isSame or finePieces(piece.skin) ~= piece.fine then
			remove(block, isSame)
		end
	end
	for block, want in wanted do
		local scene = sceneOf(block, want.skin)
		if scene and not shown[block] then
			add(block, want, scene)
		end
	end
end

-- Puts the scene on a part that is in no fight, such as in the builder. It rests, and stays until the part goes. Returns whether
-- the part has one.
function ShowpiecePlayer.dress(block: BasePart, isLight: boolean): boolean
	local skin = block:FindFirstChild("Skin")
	local scene = if skin and skin:IsA("Model") then sceneOf(block, skin) else nil
	if not scene or not skin or not skin:IsA("Model") or not Showpieces.isReady(block.Name) then
		return false
	end
	local own = { mech = skin, skin = skin, isLight = isLight }
	pose(build(block, own, scene, { skin = skin, under = {}, over = {} }), 0)
	return true
end

-- The same with the full model, for a part that stands alone in front of the camera. Call what it returns every frame with the time in
-- seconds, and the scene plays. Returns nothing for a part without a scene.
function ShowpiecePlayer.perform(block: BasePart): ((now: number) -> ())?
	local skin = block:FindFirstChild("Skin")
	local scene = if skin and skin:IsA("Model") then sceneOf(block, skin) else nil
	if not scene or not skin or not skin:IsA("Model") or not Showpieces.isReady(block.Name) then
		return nil
	end
	local cover = if scene.plain then FullSkin.lay(block, skin) else FullSkin.put(block, skin)
	if not cover then
		return nil
	end
	local piece = build(block, { mech = skin, skin = skin, isLight = false }, scene, cover)
	return function(now)
		pose(piece, now % scene.SECONDS)
	end
end

function ShowpiecePlayer.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local waited = 0
	RunService.PreRender:Connect(function(passed)
		waited += passed
		if waited >= Showpieces.CHECK_EVERY then
			waited = 0
			refresh(mechs)
		end
		local clock = os.clock()
		for block, piece in table.clone(shown) do
			-- A cloak can't wait for the next look, and neither can a part that breaks off. A new color starts over.
			local isGone = block.Parent ~= piece.mech or not piece.mech.Parent
			if isGone or piece.mech:GetAttribute("Cloaked") == true or colorsOf(piece.scene, block) ~= piece.colors then
				remove(block)
				continue
			end
			follow(piece)
			-- The calm ones move so slowly that every third frame is enough. Moving a joint costs physics time.
			local isCalm = piece.isLight or piece.scene.plain == true
			if not isCalm or clock - piece.drawn >= Showpieces.LIGHT_EVERY then
				local since = math.min(clock - piece.drawn, 0.1)
				local to = if isDown(piece) then 1 else 0
				piece.down += (to - piece.down) * (1 - math.exp(-since * if to == 1 then BREAKS else MENDS))
				-- The first step comes at any time, so that they don't all move in the same frame.
				piece.drawn = if piece.drawn == 0 then clock - math.random() * Showpieces.LIGHT_EVERY else clock
				pose(piece, clock % piece.scene.SECONDS)
			end
		end
	end)
end

return ShowpiecePlayer
