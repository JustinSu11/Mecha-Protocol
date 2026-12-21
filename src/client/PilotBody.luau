--!strict
-- Moves the bodies of pilots in their rigs along with their mechs, and shows the rig overload when one dies.
-- A pilot braces into the rig with a flash when they plug in, is thrown back when their mech takes a hit, and leans
-- into a boost.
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
-- The head goes back this much further than the body in a flinch, and the arms fly up this far, in radians.
local HEAD_SNAP, ARMS_UP = 0.6, math.rad(30)
-- Plugging in shows a flash only this soon after it happened, in seconds, so someone who walks by later sees none.
local FRESH = 1
local WIRE_COLOR, SPARK_COLOR = Color3.fromRGB(150, 200, 255), Color3.fromRGB(255, 220, 130)

type Body = {
	walked: number,
	speed: number,
	rise: number,
	turn: number,
	punches: number,
	punchedAt: number,
	hits: number,
	hitAt: number,
	lean: number,
	overloaded: boolean,
}

local bodies: { [Model]: Body } = {}

local function bend(character: Model, limb: string, name: string, transform: CFrame)
	local part = character:FindFirstChild(limb)
	local joint = part and part:FindFirstChild(name)
	-- Newer avatars have the second kind.
	if joint and (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint")) then
		joint.Transform = transform
	end
end

-- One flash and a burst of sparks. `sparks` is how many.
local function flash(position: Vector3, color: Color3, count: number)
	local spot = Instance.new("Attachment")
	spot.Position = position
	local light = Instance.new("PointLight")
	light.Color = color
	light.Brightness = 8
	light.Range = 30
	light.Parent = spot
	local sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Color = ColorSequence.new(SPARK_COLOR)
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.4, 0)
	sparks.Lifetime = NumberRange.new(0.4, 1)
	sparks.Speed = NumberRange.new(10, 25)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Acceleration = Vector3.new(0, -50, 0)
	sparks.Parent = spot
	spot.Parent = workspace.Terrain
	sparks:Emit(count)
	TweenService:Create(light, TweenInfo.new(FLASH_TIME), { Brightness = 0 }):Play()
	Debris:AddItem(spot, 2)
end

local function pose(character: Model, body: Body, speed: number, seconds: number)
	local blend = 1 - math.exp(-FOLLOW_RATE * seconds)
	local since = character:GetAttribute("SyncSince")
	local braced = if typeof(since) == "number" then PilotPose.braced(workspace:GetServerTimeNow() - since) else 1
	local hits = character:GetAttribute("SyncHits")
	if typeof(hits) == "number" and hits > body.hits then
		body.hitAt = os.clock()
	end
	body.hits = if typeof(hits) == "number" then hits else 0
	local flinch = PilotPose.flinch(os.clock() - body.hitAt)
	local thrust = if character:GetAttribute("SyncThrust") == true then PilotPose.BOOST_LEAN else 0
	body.lean += (thrust - body.lean) * blend
	-- Leaning forward is a negative turn of the waist.
	local back = PilotPose.FLINCH_BACK * flinch - body.lean
	bend(character, "UpperTorso", "Waist", CFrame.Angles(back * braced, 0, 0))
	bend(character, "Head", "Neck", CFrame.Angles(PilotPose.FLINCH_BACK * flinch * HEAD_SNAP * braced, 0, 0))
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
		hip, knee = hip * braced, knee * braced
		bend(character, `{side}UpperLeg`, `{side}Hip`, CFrame.Angles(hip, 0, 0))
		bend(character, `{side}LowerLeg`, `{side}Knee`, CFrame.Angles(knee, 0, 0))
		-- The arms swing against the legs until the pilot aims. Punches take turns.
		local raise = if body.rise > 0.1 then body.rise else -hip
		local stretch = if body.punches % 2 == order - 1 then punch else 0
		local shoulder = (raise + (math.pi / 2 - raise) * stretch + ARMS_UP * flinch) * braced
		local elbow = if punch > 0 then GUARD * (1 - stretch) else 0
		local reach = CFrame.Angles(0, body.turn * braced, 0) * CFrame.Angles(shoulder, 0, 0)
		bend(character, `{side}UpperArm`, `{side}Shoulder`, reach)
		bend(character, `{side}LowerArm`, `{side}Elbow`, CFrame.Angles(elbow, 0, 0))
	end
end

local function update(character: Model, eye: Vector3, seconds: number)
	local speed = character:GetAttribute("SyncSpeed")
	if typeof(speed) ~= "number" then
		bodies[character] = nil
		return
	end
	local root, humanoid = character:FindFirstChild("HumanoidRootPart"), character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or (root.Position - eye).Magnitude > VISIBLE then
		return
	end
	local body = bodies[character]
	if not body then
		local punches = character:GetAttribute("SyncPunches")
		local hits = character:GetAttribute("SyncHits")
		body = {
			walked = 0,
			speed = 0,
			rise = 0,
			turn = 0,
			punches = if typeof(punches) == "number" then punches else 0,
			punchedAt = 0,
			hits = if typeof(hits) == "number" then hits else 0,
			hitAt = -math.huge,
			lean = 0,
			-- Whoever comes near a pilot that is already dead has missed the flash.
			overloaded = humanoid.Health <= 0,
		}
		bodies[character] = body
		character.Destroying:Once(function()
			bodies[character] = nil
		end)
		-- The rig wires them up with a flash, if they plugged in just now.
		local since = character:GetAttribute("SyncSince")
		if humanoid.Health > 0 and typeof(since) == "number" and workspace:GetServerTimeNow() - since < FRESH then
			flash(root.Position, WIRE_COLOR, 12)
		end
	end
	if humanoid.Health > 0 then
		pose(character, body, speed, seconds)
	elseif not body.overloaded then
		body.overloaded = true
		flash(root.Position, WIRE_COLOR, 50)
	end
end

function PilotBody.start()
	-- This runs after the avatar's own animations, so it wins over them.
	RunService.PreSimulation:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		for _, player in Players:GetPlayers() do
			if player.Character then
				update(player.Character, camera.CFrame.Position, seconds)
			end
		end
		-- The pilots of bots.
		local others = workspace:FindFirstChild("Pilots")
		for _, pilot in if others then others:GetChildren() else {} do
			if pilot:IsA("Model") then
				update(pilot, camera.CFrame.Position, seconds)
			end
		end
	end)
end

return PilotBody
