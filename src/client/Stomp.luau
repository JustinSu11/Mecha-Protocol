--!strict
-- What a mech's foot does to the ground when it lands: a cloud of dust and a thud. It never shakes the view.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MechSize = require(Shared:WaitForChild("MechSize"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))

local Stomp = {}

-- Further away than this, a step shows and sounds like nothing, in studs.
local FARTHEST = 700
-- Puffs of dust from a walking step, and the most from a hard landing.
local PUFFS, MOST_PUFFS = 10, 30
-- Plays until our own steps are uploaded: Roblox's own landing sound, slowed down until it is deep.
local STAND_IN, STAND_IN_SPEED = "rbxasset://sounds/action_jump_land.mp3", 0.4
local VOLUME, LOUDEST = 0.7, 2
-- Full volume up to this many studs away.
local NEAR = 80
-- Seconds until a thud has certainly finished.
local THUD_TIME = 4

-- Hears about every step that is close enough to show.
local listener: ((block: BasePart, sole: Vector3) -> ())? = nil

local spot: Attachment? = nil
local dust: ParticleEmitter? = nil

local function point(when: number, value: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(when, value)
end

-- One emitter serves every mech: it jumps to each foot and leaves its puffs behind.
local function dustAt(): (Attachment, ParticleEmitter)
	if spot and dust then
		return spot, dust
	end
	local at = Instance.new("Attachment")
	at.Name = "StepDust"
	local made = Instance.new("ParticleEmitter")
	made.Enabled = false
	made.Texture = "rbxasset://textures/particles/smoke_main.dds"
	made.Color = ColorSequence.new(Color3.fromRGB(150, 135, 115))
	made.Transparency = NumberSequence.new({ point(0, 0.5), point(0.6, 0.75), point(1, 1) })
	made.Size = NumberSequence.new({ point(0, 5), point(1, 24) })
	made.Lifetime = NumberRange.new(1.2, 2.4)
	made.Speed = NumberRange.new(12, 34)
	-- Out along the ground more than up.
	made.SpreadAngle = Vector2.new(85, 85)
	made.Drag = 3
	made.Acceleration = Vector3.new(0, 3, 0)
	made.Rotation = NumberRange.new(0, 360)
	made.RotSpeed = NumberRange.new(-25, 25)
	made.Parent = at
	at.Parent = workspace.Terrain
	spot, dust = at, made
	return at, made
end

local function thud(position: Vector3, force: number)
	if GameSounds.has("Step") then
		-- A harder one is a landing, which `MechSounds` plays once for all feet.
		if force <= 1 then
			GameSounds.play("Step", position, force)
		end
		return
	end
	local own = ReplicatedStorage:FindFirstChild("Footstep")
	local sound: Sound
	if own and own:IsA("Sound") then
		sound = own:Clone()
	else
		sound = Instance.new("Sound")
		sound.SoundId = STAND_IN
		sound.PlaybackSpeed = STAND_IN_SPEED
	end
	sound.Volume = math.min(VOLUME * force, LOUDEST)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = NEAR
	sound.RollOffMaxDistance = FARTHEST
	local at = Instance.new("Attachment")
	at.Name = "StepThud"
	at.Parent = workspace.Terrain
	at.WorldPosition = position
	sound.Parent = at
	sound:Play()
	task.delay(THUD_TIME, function()
		at:Destroy()
	end)
end

-- Calls `run` with the leg and the place of its sole whenever a foot lands.
function Stomp.listen(run: (block: BasePart, sole: Vector3) -> ())
	listener = run
end

-- Call when the foot of the leg `block` lands at `position`. `force` is 1 for a walking step, less for a shuffle and more
-- for a landing.
function Stomp.land(position: Vector3, force: number, block: BasePart)
	local camera = workspace.CurrentCamera
	local mech = block.Parent
	if not camera or not mech then
		return
	end
	-- A giant mech looks nearer than it is, and its own pilot's camera is more than `FARTHEST` behind it.
	if MechSize.looksAway(mech, (position - camera.CFrame.Position).Magnitude) > FARTHEST then
		return
	end
	local at, puffs = dustAt()
	at.WorldPosition = position
	puffs:Emit(math.min(math.round(PUFFS * force), MOST_PUFFS))
	thud(position, force)
	if listener then
		listener(block, position)
	end
end

return Stomp
