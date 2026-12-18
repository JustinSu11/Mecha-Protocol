--!strict
-- Moves the bodies of pilots in their rigs along with their mechs, and shows the rig overload when one dies.
-- Only for looks. It needs R15 avatars, and others just stand there.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local PilotPose = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PilotPose"))

local PilotBody = {}

-- Pilots further from the camera than this are left alone, in studs.
local VISIBLE = 250
-- Higher follows the mech faster.
local FOLLOW_RATE = 6
-- How far the elbow of a resting fist is bent, in radians.
local GUARD = math.rad(100)
local FLASH_TIME = 0.6

type Body = {
	character: Model,
	walked: number,
	speed: number,
	rise: number,
	turn: number,
	punches: number,
	punchedAt: number,
	overloaded: boolean,
}

local bodies: { [Player]: Body } = {}

local function bend(character: Model, limb: string, name: string, transform: CFrame)
	local part = character:FindFirstChild(limb)
	local joint = part and part:FindFirstChild(name)
	if joint and joint:IsA("Motor6D") then
		joint.Transform = transform
	elseif joint and joint:IsA("AnimationConstraint") then
		joint.Transform = transform
	end
end

-- One flash and a burst of sparks.
local function overload(position: Vector3)
	local spot = Instance.new("Attachment")
	spot.Position = position
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(150, 200, 255)
	light.Brightness = 8
	light.Range = 30
	light.Parent = spot
	local sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 220, 130))
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.4, 0)
	sparks.Lifetime = NumberRange.new(0.4, 1)
	sparks.Speed = NumberRange.new(10, 25)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Acceleration = Vector3.new(0, -50, 0)
	sparks.Parent = spot
	spot.Parent = workspace.Terrain
	sparks:Emit(50)
	TweenService:Create(light, TweenInfo.new(FLASH_TIME), { Brightness = 0 }):Play()
	Debris:AddItem(spot, 2)
end

local function pose(body: Body, speed: number, seconds: number)
	local character = body.character
	local blend = 1 - math.exp(-FOLLOW_RATE * seconds)
	body.speed += (speed - body.speed) * blend
	body.walked += body.speed * seconds
	local aim = character:GetAttribute("SyncAim")
	local rise, turn = 0, 0
	if typeof(aim) == "Vector3" then
		rise, turn = PilotPose.aim(aim.X, aim.Y, aim.Z)
	end
	body.rise += (rise - body.rise) * blend
	body.turn += (turn - body.turn) * blend
	local punches = character:GetAttribute("SyncPunches")
	if typeof(punches) == "number" and punches ~= body.punches then
		body.punches = punches
		body.punchedAt = os.clock()
	end
	local punch = PilotPose.punch(os.clock() - body.punchedAt)

	for order, side in { "Right", "Left" } do
		local hip, knee = PilotPose.leg(body.walked, body.speed, order)
		bend(character, `{side}UpperLeg`, `{side}Hip`, CFrame.Angles(hip, 0, 0))
		bend(character, `{side}LowerLeg`, `{side}Knee`, CFrame.Angles(knee, 0, 0))
		-- The arms swing against the legs until the pilot aims. Punches take turns.
		local raise = if body.rise > 0.1 then body.rise else -hip
		local stretch = if body.punches % 2 == order - 1 then punch else 0
		local shoulder = raise + (math.pi / 2 - raise) * stretch
		local elbow = if punch > 0 then GUARD * (1 - stretch) else 0
		local reach = CFrame.Angles(0, body.turn, 0) * CFrame.Angles(shoulder, 0, 0)
		bend(character, `{side}UpperArm`, `{side}Shoulder`, reach)
		bend(character, `{side}LowerArm`, `{side}Elbow`, CFrame.Angles(elbow, 0, 0))
	end
end

local function update(player: Player, eye: Vector3, seconds: number)
	local character = player.Character
	local speed = character and character:GetAttribute("SyncSpeed")
	if not character or typeof(speed) ~= "number" then
		bodies[player] = nil
		return
	end
	local root, humanoid = character:FindFirstChild("HumanoidRootPart"), character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or (root.Position - eye).Magnitude > VISIBLE then
		return
	end
	local body = bodies[player]
	if not body or body.character ~= character then
		local punches = character:GetAttribute("SyncPunches")
		body = {
			character = character,
			walked = 0,
			speed = 0,
			rise = 0,
			turn = 0,
			punches = if typeof(punches) == "number" then punches else 0,
			punchedAt = 0,
			-- Whoever comes near a pilot that is already dead has missed the flash.
			overloaded = humanoid.Health <= 0,
		}
		bodies[player] = body
	end
	if humanoid.Health > 0 then
		pose(body, speed, seconds)
	elseif not body.overloaded then
		body.overloaded = true
		overload(root.Position)
	end
end

function PilotBody.start()
	Players.PlayerRemoving:Connect(function(player)
		bodies[player] = nil
	end)
	-- This runs after the avatar's own animations, so it wins over them.
	RunService.PreSimulation:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		for _, player in Players:GetPlayers() do
			update(player, camera.CFrame.Position, seconds)
		end
	end)
end

return PilotBody
