--!strict
-- Shows the auras of `Shared.Auras` on the rare parts of the mechs around this player. Everything is built here from
-- one white sheet of flames, tinted for each set, and Roblox's own particle pictures. A part's glow is in its model.
-- GradeEffects leaves the parts alone that have an aura here.
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Auras = require(Shared:WaitForChild("Auras"))
local Detail = require(Shared:WaitForChild("Detail"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Showpieces = require(script.Parent:WaitForChild("Showpieces"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local PartAuras = {}

local CHECK_EVERY = 0.25
-- Behind the part, in studs away from the camera, so an aura never hides the shape.
local BEHIND = -6
-- How far each half of the ring bends, as a share of its radius. It makes two curves look like one circle.
local BEND = 4 / 3
-- The inner line of the ring, as a share of the outer one.
local INNER = 0.72
-- How far a shard drifts up and down, in studs, and how many seconds one way takes.
local DRIFT, DRIFT_TIME = 0.8, 1.8
local PICTURES: { [string]: string } = {
	Smoke = "rbxasset://textures/particles/smoke_main.dds",
	-- One tongue of flame over its life, in 4 x 4 frames. models/fx/flame.py draws it.
	Fire = "rbxassetid://77291697056409",
	Spark = "rbxasset://textures/particles/sparkles_main.dds",
}

type Shown = {
	mech: Model,
	aura: Auras.Aura,
	isLight: boolean,
	parent: Instance,
	box: Part,
	-- How much of it shows now, from 0 to 1.
	share: number,
}
local shown: { [BasePart]: Shown } = {}

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
end

local function emitter(stream: Auras.Stream, isLight: boolean): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = `Layer{stream.layer}`
	made.Texture = PICTURES[stream.puff]
	made.Color = ColorSequence.new(rgb(stream.color))
	made.Rate = stream.rate * (if isLight then Auras.LIGHT_RATE else 1)
	made.Lifetime = NumberRange.new(stream.lasts * 0.6, stream.lasts)
	made.Size = NumberSequence.new(stream.from, stream.to)
	-- Fades in and out, so nothing pops.
	made.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.15, stream.clear),
		NumberSequenceKeypoint.new(0.6, math.max(stream.clear, 0.6)),
		NumberSequenceKeypoint.new(1, 1),
	})
	if stream.puff == "Fire" then
		-- Its picture grows and burns out on its own.
		made.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		made.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		made.Transparency = NumberSequence.new(stream.clear)
	end
	made.LightEmission = stream.shine
	made.LightInfluence = 1 - stream.shine
	made.Speed = NumberRange.new(0)
	-- Straight up in the world, however the leg turns.
	made.Acceleration = Vector3.new(0, stream.rise / stream.lasts * 2 - stream.fall, 0)
	-- Flames move with the part, or a walking mech leaves them behind as white wisps. Sparks and smoke trail.
	made.LockedToPart = stream.layer <= 3 or stream.puff == "Fire"
	made.VelocityInheritance = 0
	made.Rotation = NumberRange.new(-12, 12)
	local spin = stream.spin or 0
	made.RotSpeed = NumberRange.new(spin * 0.6, spin)
	made.Squash = NumberSequence.new(stream.tall or 0)
	made.Shape = Enum.ParticleEmitterShape.Box
	made.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	made.ZOffset = if stream.layer == 3 then BEHIND * 1.5 else BEHIND
	return made
end

-- One circle that lies flat around the middle of `base`, made of two curved strips.
local function circle(color: Color3, radius: number, base: Part)
	local ends: { Attachment } = {}
	for side = -1, 1, 2 do
		local spot = Instance.new("Attachment")
		-- A strip leaves along the red axis of its first end, here to the front of the leg.
		spot.CFrame = CFrame.new(side * radius, 0, 0) * CFrame.Angles(0, math.pi / 2, 0)
		spot.Parent = base
		table.insert(ends, spot)
	end
	for _, way in { 1, -1 } do
		local strip = Instance.new("Beam")
		strip.Attachment0, strip.Attachment1 = ends[1], ends[2]
		strip.CurveSize0, strip.CurveSize1 = way * radius * BEND, -way * radius * BEND
		strip.Segments = 16
		strip.Width0, strip.Width1 = 0.6, 0.6
		strip.FaceCamera = true
		strip.Color = ColorSequence.new(color)
		strip.LightEmission, strip.LightInfluence = 1, 0
		strip.Transparency = NumberSequence.new(0.55)
		strip.Parent = base
	end
end

local function join(part: BasePart, name: string, size: Vector3, at: CFrame, holder: BasePart): Weld
	part.Name = name
	part.Size = size
	part.Massless = true
	part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = false, false, false, false
	part.CFrame = holder.CFrame * at
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = holder, part, at
	weld.Parent = part
	return weld
end

local function invisible(name: string, size: Vector3, at: CFrame, holder: BasePart): Part
	local part = Instance.new("Part")
	part.Transparency = 1
	join(part, name, size, at, holder)
	return part
end

-- A long splinter in the color of the armor it broke off from: two wedges, back to back.
local function shard(spec: Auras.Shard, order: number, armor: BasePart, holder: BasePart, box: Part)
	local size = Vector3.new(spec.size[3], spec.size[2], spec.size[1] / 2)
	local middle = CFrame.new(spec.middle[1], spec.middle[2], spec.middle[3])
	for half = -1, 1, 2 do
		local wedge = Instance.new("WedgePart")
		wedge.Material, wedge.Color = armor.Material, armor.Color
		-- A wedge is highest at its back, so both backs meet in the middle.
		local at = middle
			* CFrame.Angles(0, 0, math.rad(spec.lean))
			* CFrame.Angles(0, half * math.pi / 2, 0)
			* CFrame.new(0, 0, -size.Z / 2)
		local weld = join(wedge, "PartAuraShard", size, at, holder)
		wedge.Parent = box
		local info =
			TweenInfo.new(DRIFT_TIME + order * 0.3, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
		TweenService:Create(weld, info, { C0 = CFrame.new(0, DRIFT, 0) * at }):Play()
		local painted = armor:GetPropertyChangedSignal("Color"):Connect(function()
			wedge.Color = armor.Color
		end)
		wedge.Destroying:Once(function()
			painted:Disconnect()
		end)
	end
end

-- A mesh in the main color of the part.
local function armorOf(block: BasePart): BasePart?
	local skin = block:FindFirstChild("Skin")
	local folder = skin and skin:FindFirstChild("Primary")
	-- The main mesh of some body parts is the block itself.
	return folder and folder:FindFirstChildWhichIsA("BasePart", true) or if block:IsA("MeshPart") then block else nil
end

-- The piece of the part's model that an aura follows. At rest it is exactly where the block is.
local function pieceOf(block: BasePart, name: string): BasePart?
	local piece = block:FindFirstChild(name)
	if piece and piece:IsA("BasePart") then
		return piece
	end
	local skin = block:FindFirstChild("Skin")
	return if skin and skin:IsA("Model") then skin.PrimaryPart or block else nil
end

local function remove(block: BasePart)
	local aura = shown[block]
	if aura then
		shown[block] = nil
		aura.box:Destroy()
	end
end

-- Lets the streaks and bits of an aura come in bursts. The body keeps burning, so the part never looks switched off.
local function flare(box: Part, beat: number)
	local streams: { ParticleEmitter } = {}
	for _, name in { "Layer4", "Layer6" } do
		local found = box:FindFirstChild(name)
		if found and found:IsA("ParticleEmitter") then
			table.insert(streams, found)
		end
	end
	while #streams > 0 and box.Parent do
		for _, each in streams do
			each.Enabled = not each.Enabled
		end
		task.wait(beat / 2)
	end
end

-- The aura of a part in the color that its owner gave it.
local function auraOf(block: BasePart): Auras.Aura?
	-- A part made together with its effect plays that one (src/client/ShowpiecePlayer.luau).
	if Showpieces.isReady(block.Name) then
		return nil
	end
	return Auras.of(block.Name, block:GetAttribute(EffectColor.ATTRIBUTE))
end

local function build(block: BasePart, aura: Auras.Aura, parent: BasePart, isLight: boolean): Part
	local at = CFrame.new(aura.middle[1], aura.middle[2], aura.middle[3]) * CFrame.Angles(0, 0, math.rad(aura.lean))
	local box = invisible("PartAura", Vector3.new(aura.size[1], aura.size[2], aura.size[3]), at, parent)
	for _, stream in aura.streams do
		if stream.light or not isLight then
			emitter(stream, isLight).Parent = box
		end
	end
	if not isLight then
		local lamp = Instance.new("PointLight")
		lamp.Color = rgb(aura.glow.color)
		lamp.Range, lamp.Brightness = aura.glow.reach, aura.glow.bright
		lamp.Parent = box
		local foot = pieceOf(block, "Foot")
		if aura.ring and foot then
			local spot = aura.ring.middle
			local base = invisible("PartAuraRing", Vector3.one * 0.05, CFrame.new(spot[1], spot[2], spot[3]), foot)
			circle(rgb(aura.ring.color), aura.ring.wide / 2, base)
			circle(rgb(aura.ring.color), aura.ring.wide / 2 * INNER, base)
			base.Parent = box
		end
		local armor = armorOf(block)
		if armor then
			for order, spec in aura.shards do
				shard(spec, order, armor, parent, box)
			end
		end
	end
	-- Next to the model, not inside it, like the pieces of a leg.
	box.Parent = block
	if aura.beat then
		task.spawn(flare, box, aura.beat)
	end
	return box
end

local function add(block: BasePart, mech: Model, isLight: boolean)
	local aura = auraOf(block)
	local parent = aura and pieceOf(block, aura.follow)
	if aura and parent then
		local box = build(block, aura, parent, isLight)
		shown[block] = { mech = mech, aura = aura, isLight = isLight, parent = parent, box = box, share = 1 }
	end
end

-- Puts the aura on a part that is in no fight, such as in the builder. It stays until the part goes. Returns whether the
-- part has one.
function PartAuras.dress(block: BasePart, isLight: boolean): boolean
	local aura = auraOf(block)
	local parent = aura and pieceOf(block, aura.follow)
	if aura and parent then
		build(block, aura, parent, isLight)
	end
	return aura ~= nil
end

-- Many rare parts on one mech burn less each, so together they don't hide the mech.
local function calm(block: BasePart, share: number)
	local now = shown[block]
	if not now or now.isLight or now.share == share then
		return
	end
	now.share = share
	local aura = now.aura
	for _, stream in aura.streams do
		local flames = now.box:FindFirstChild(`Layer{stream.layer}`)
		if flames and flames:IsA("ParticleEmitter") then
			flames.Rate = stream.rate * share
		end
	end
	local lamp = now.box:FindFirstChildOfClass("PointLight")
	if lamp then
		lamp.Brightness = aura.glow.bright * share
	end
end

local function candidates(mechs: Instance): { Auras.Candidate }
	local found: { Auras.Candidate } = {}
	local camera = workspace.CurrentCamera
	if not camera then
		return found
	end
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, mech in mechs:GetChildren() do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		if not root or mech:GetAttribute("Cloaked") == true then
			continue
		end
		local distance = (root.Position - camera.CFrame.Position).Magnitude
		for _, block in WorkingParts.of(mech) do
			if not Auras.list[block.Name] or Showpieces.isReady(block.Name) then
				continue
			end
			local now = shown[block]
			local was = if now then (if now.isLight then "Light" else "Full") else nil
			local strength =
				Detail.wake(MechSize.looksAway(mech, distance), isPhone, GuiService.ReducedMotionEnabled, was)
			if strength then
				table.insert(found, {
					id = block.Name,
					mech = mech,
					block = block,
					distance = distance,
					isLight = strength == "Light",
					shown = now ~= nil,
				})
			end
		end
	end
	return found
end

local function refresh(mechs: Instance)
	local wanted: { [BasePart]: Auras.Candidate } = {}
	local onMech: { [Model]: number } = {}
	for _, each in Auras.pick(candidates(mechs)) do
		wanted[each.block] = each
		onMech[each.mech] = (onMech[each.mech] or 0) + 1
	end
	for block, aura in table.clone(shown) do
		local want = wanted[block]
		-- A model can arrive later than its block, or be replaced.
		local isSame = want
			and want.isLight == aura.isLight
			and aura.box.Parent == block
			and auraOf(block) == aura.aura
			and pieceOf(block, aura.aura.follow) == aura.parent
		if not isSame then
			remove(block)
		end
	end
	for block, want in wanted do
		if not shown[block] then
			add(block, want.mech, want.isLight)
		end
		calm(block, Auras.share(onMech[want.mech]))
	end
end

function PartAuras.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local watches: { [Instance]: { RBXScriptConnection } } = {}
	local function clear(mech: Instance)
		for block, aura in table.clone(shown) do
			if aura.mech == mech then
				remove(block)
			end
		end
	end
	local function watch(mech: Instance)
		-- A cloak can't wait for the next look, and neither can a part that breaks off.
		watches[mech] = {
			mech:GetAttributeChangedSignal("Cloaked"):Connect(function()
				if mech:GetAttribute("Cloaked") == true then
					clear(mech)
				end
			end),
			mech.ChildRemoved:Connect(function(block)
				if block:IsA("BasePart") then
					remove(block)
				end
			end),
		}
	end
	mechs.ChildAdded:Connect(watch)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	mechs.ChildRemoved:Connect(function(mech)
		clear(mech)
		for _, connection in watches[mech] or {} do
			connection:Disconnect()
		end
		watches[mech] = nil
	end)
	-- Without this the first aura a player sees has no flames for several seconds.
	task.spawn(function()
		local flames = Instance.new("Decal")
		flames.Texture = PICTURES.Fire
		ContentProvider:PreloadAsync({ flames })
	end)
	local waited = 0
	RunService.Heartbeat:Connect(function(passed)
		waited += passed
		if waited >= CHECK_EVERY then
			waited = 0
			refresh(mechs)
		end
	end)
end

return PartAuras
