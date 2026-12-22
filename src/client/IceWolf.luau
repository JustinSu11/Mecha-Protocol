--!strict
-- Brings the ice wolf on the second Forbidden blink to life: it breathes, looks around and sways its tail, snow turns in the ring
-- behind it, and cold air sinks over the foot. `Shared.IceWolf` has the movement and all colors, and `Showpieces` picks the
-- closest ones. Everywhere else, and for players who asked for less motion, the model rests in the same pose.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Motion = require(Shared:WaitForChild("IceWolf"))
local Showpieces = require(script.Parent:WaitForChild("Showpieces"))

local IceWolf = {}

-- Two soft pictures that every Roblox client has.
local PUFF = "rbxasset://textures/particles/smoke_main.dds"
local DOT = "rbxasset://textures/particles/sparkles_main.dds"
-- The ring that the wolf comes through: its middle is the Gate bone, and this is how far it reaches.
local RING = 3
local FOOT = Vector3.new(0, -4.6, 0)
local CORE_LIGHT, GATE_LIGHT = 0.7, 1.6

type Colors = { [string]: { number } }
type Shown = {
	mech: Model,
	skin: Instance,
	isLight: boolean,
	holder: Part,
	bones: { [string]: { Bone } },
	-- The meshes that glow, with the color each had before.
	glowing: { [BasePart]: Color3 },
	breath: ParticleEmitter,
	mouth: Attachment,
	core: PointLight?,
	colors: Colors,
	drawn: number,
}
local shown: { [BasePart]: Shown } = {}

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
end
local function vector(at: { number }): Vector3
	return Vector3.new(at[1], at[2], at[3])
end

-- Something soft that fades in and out again, `clear` at its thickest.
local function air(name: string, picture: string, color: { number }, clear: number): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = name
	made.Texture = picture
	made.Color = ColorSequence.new(rgb(color))
	made.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.25, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	made.LightInfluence = 0.6
	made.LockedToPart = true
	return made
end

local function lamp(color: { number }, reach: number, bright: number, parent: Instance): PointLight
	local made = Instance.new("PointLight")
	made.Color, made.Range, made.Brightness = rgb(color), reach, bright
	made.Parent = parent
	return made
end

local function spot(name: string, at: CFrame, parent: Instance): Attachment
	local made = Instance.new("Attachment")
	made.Name, made.CFrame, made.Parent = name, at, parent
	return made
end

-- Cold air that sinks over the edge of the foot, and snow that blows out of the ring.
local function weather(holder: Part, colors: Colors)
	local cold = air("Cold", PUFF, colors.air, 0.75)
	cold.Rate, cold.Lifetime = 7, NumberRange.new(2.2, 3)
	cold.Size = NumberSequence.new(1.6, 4)
	cold.Speed, cold.SpreadAngle = NumberRange.new(1, 1.6), Vector2.new(180, 180)
	cold.Rotation, cold.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-15, 15)
	cold.Acceleration = Vector3.new(0, -0.7, 0)
	cold.Parent = spot("Foot", CFrame.new(FOOT), holder)
	local snow = air("Snow", DOT, colors.snow, 0.1)
	snow.Rate, snow.Lifetime = 24, NumberRange.new(2, 3)
	snow.Size = NumberSequence.new(0.22)
	snow.Speed, snow.SpreadAngle = NumberRange.new(1.5, 2.6), Vector2.new(50, 50)
	snow.Acceleration, snow.LightEmission = Vector3.new(0, -0.6, 0), 0.6
	snow.EmissionDirection = Enum.NormalId.Front
	snow.Parent = spot("Ring", CFrame.new(vector(Motion.bones.Gate.at)), holder)
end

local function breathOf(mouth: Attachment, colors: Colors): ParticleEmitter
	local made = air("Breath", PUFF, colors.air, 0.55)
	made.Rate, made.Lifetime, made.Enabled = 16, NumberRange.new(0.6, 0.9), false
	made.Size = NumberSequence.new(0.35, 1.5)
	made.Speed, made.Drag, made.SpreadAngle = NumberRange.new(2.4, 3), 1.5, Vector2.new(12, 12)
	made.Rotation = NumberRange.new(0, 360)
	made.EmissionDirection = Enum.NormalId.Front
	made.Parent = mouth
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

local function add(block: BasePart, near: Showpieces.Near)
	local colors = colorsOf(block)
	local holder = Instance.new("Part")
	holder.Name = "IceWolf"
	holder.Size = Vector3.one
	holder.Transparency = 1
	holder.Massless = true
	holder.CanCollide, holder.CanTouch, holder.CanQuery, holder.CastShadow = false, false, false, false
	holder.CFrame = block.CFrame
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1 = block, holder
	weld.Parent = holder
	local glowing: { [BasePart]: Color3 } = {}
	local folder = near.skin:FindFirstChild("Glow")
	for _, item in if folder then folder:GetDescendants() else {} do
		if item:IsA("BasePart") then
			glowing[item] = item.Color
		end
	end
	local mouth = spot("Mouth", CFrame.new(vector(Motion.MOUTH)), holder)
	local core: PointLight? = nil
	if not near.isLight then
		weather(holder, colors)
		-- In its chest, and too short to turn the blizzard pink.
		core = lamp(colors.core, 5, CORE_LIGHT, spot("Core", CFrame.new(0, 0.8, -2.2), holder))
		lamp(colors.gate, 12, GATE_LIGHT, spot("Gate", CFrame.new(0, 0, RING / 2), holder))
	end
	holder.Parent = block
	shown[block] = {
		mech = near.mech,
		skin = near.skin,
		isLight = near.isLight,
		holder = holder,
		bones = bonesOf(near.skin),
		glowing = glowing,
		breath = breathOf(mouth, colors),
		mouth = mouth,
		core = core,
		colors = colors,
		drawn = 0,
	}
end

local function remove(block: BasePart)
	local wolf = shown[block]
	if not wolf then
		return
	end
	shown[block] = nil
	wolf.holder:Destroy()
	for _, list in wolf.bones do
		for _, bone in list do
			bone.Transform = CFrame.identity
		end
	end
	for item, color in wolf.glowing do
		item.Color = color
	end
end

-- How far a bone moved everything that hangs on it, in the part's own space. The bones of the mesh have no parents, so what
-- carries this one is added here.
local function moved(name: string, now: number): CFrame
	local bone = Motion.bones[name]
	local lift, x, y, z = Motion.move(name, now)
	local at = vector(bone.at)
	local own = CFrame.new(at + Vector3.new(0, lift, 0)) * CFrame.Angles(x, y, z) * CFrame.new(-at)
	return if bone.on then moved(bone.on, now) * own else own
end

local function pose(wolf: Shown, now: number)
	for name, bone in Motion.bones do
		local at = CFrame.new(vector(bone.at))
		local change = at:Inverse() * moved(name, now) * at
		for _, item in wolf.bones[name] or {} do
			item.Transform = change
		end
	end
	wolf.mouth.CFrame = moved("Jaw", now) * CFrame.new(vector(Motion.MOUTH))
	wolf.breath.Enabled = Motion.isOut(now)
	local glow = Motion.glow(now)
	for item, color in wolf.glowing do
		item.Color = Color3.new(color.R * glow, color.G * glow, color.B * glow)
	end
	if wolf.core then
		wolf.core.Brightness = CORE_LIGHT * glow
	end
end

local function refresh(mechs: Instance)
	local wanted = Showpieces.near(mechs)
	for block, wolf in table.clone(shown) do
		local want = wanted[block]
		if not want or want.isLight ~= wolf.isLight or want.skin ~= wolf.skin then
			remove(block)
		end
	end
	for block, want in wanted do
		if block.Name == Motion.ID and not shown[block] then
			add(block, want)
		end
	end
end

function IceWolf.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local waited = 0
	RunService.PreRender:Connect(function(passed)
		waited += passed
		if waited >= Showpieces.CHECK_EVERY then
			waited = 0
			refresh(mechs)
		end
		local clock = os.clock()
		local now = clock % Motion.SECONDS
		for block, wolf in table.clone(shown) do
			-- A cloak can't wait for the next look, and neither can a part that breaks off. A new color starts over.
			local isGone = block.Parent ~= wolf.mech or not wolf.mech.Parent
			if isGone or wolf.mech:GetAttribute("Cloaked") == true or colorsOf(block) ~= wolf.colors then
				remove(block)
			elseif not wolf.isLight or clock - wolf.drawn >= Showpieces.LIGHT_EVERY then
				wolf.drawn = clock
				pose(wolf, now)
			end
		end
	end)
end

return IceWolf
