--!strict
-- Makes pilots on foot react to what is around them: their feet stand on uneven ground, their head turns to whoever is
-- near, and a hand goes to the control they use. Roblox's IKControl bends the limbs on top of the normal animations.
-- Looks only, on this player's device. A pilot plugged into a rig is moved by PilotBody instead.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")

local PilotReach = {}

-- Pilots further from the camera than this are left alone, in studs.
local VISIBLE = 80
-- Anything with this tag draws looks, besides other pilots. How close it has to be, in studs, and how far to the side
-- it may be, where 1 is straight ahead and 0 is right beside.
local LOOK_TAG, LOOK_REACH, LOOK_FRONT = "LookTarget", 15, 0.2
-- Feet follow the ground while a pilot walks slower than this, in studs per second. Faster steps would drag.
local SLOW = 3
-- How far a foot looks for ground above and below the level the pilot stands on, and how far the hips drop so the lower
-- foot gets there, in studs.
local FOOT_REACH, MOST_DROP = 1.2, 0.9
-- How quickly feet, head and hand take over from the animation and give back. Per second.
local FADE = 10
-- How close a control has to be for the hand to touch it, in studs, and how long the hand stays, in seconds.
local HAND_REACH, HAND_TIME = 4, 0.5

type Limb = { ik: IKControl, target: Attachment, weight: number }
type Hips = { joint: Motor6D | Attachment, rest: CFrame }
type Body = {
	-- `aside` is how far to the right of the pilot's middle the hip of each foot is, in studs.
	feet: { { limb: Limb, foot: BasePart, aside: number } },
	head: Limb,
	hand: Limb,
	shoulder: BasePart,
	hips: Hips?,
	drop: number,
	touchUntil: number,
}

local bodies: { [Model]: Body } = {}
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local function limb(humanoid: Humanoid, name: string, kind: Enum.IKControlType, from: BasePart, to: BasePart): Limb
	local target = Instance.new("Attachment")
	target.Name = `{name}Target`
	target.Parent = workspace.Terrain
	local ik = Instance.new("IKControl")
	ik.Name = name
	ik.Type = kind
	ik.ChainRoot = from
	ik.EndEffector = to
	ik.Target = target
	ik.Weight = 0
	ik.Enabled = false
	ik.Parent = humanoid
	return { ik = ik, target = target, weight = 0 }
end

-- Fades a limb to or from its target. One that has faded out is off, because a weight of 0 can still bend it.
local function fade(item: Limb, goal: number, seconds: number)
	item.weight = goal + (item.weight - goal) * math.exp(-FADE * seconds)
	if goal == 0 and item.weight < 0.01 then
		item.weight = 0
	end
	item.ik.Weight = item.weight
	item.ik.Enabled = item.weight > 0
end

-- What carries the hips. Newer avatars hang them on attachments instead of a motor.
local function hipsOf(root: BasePart, lower: BasePart): Hips?
	local motor = lower:FindFirstChild("Root")
	if motor and motor:IsA("Motor6D") then
		return { joint = motor, rest = motor.C0 }
	end
	local socket = root:FindFirstChild("RootRigAttachment")
	return if socket and socket:IsA("Attachment") then { joint = socket, rest = socket.CFrame } else nil
end

local function setHips(hips: Hips, drop: number)
	local at = CFrame.new(0, -drop, 0) * hips.rest
	local joint = hips.joint
	if joint:IsA("Motor6D") then
		joint.C0 = at
	else
		joint.CFrame = at
	end
end

local function forget(character: Model)
	local body = bodies[character]
	bodies[character] = nil
	if not body then
		return
	end
	for _, item in { body.feet[1].limb, body.feet[2].limb, body.head, body.hand } do
		item.ik:Destroy()
		item.target:Destroy()
	end
	-- Only if they are dropped: other clothes can have moved the hips since.
	if body.hips and body.drop > 0 then
		setHips(body.hips, 0)
	end
end

-- Whether the pilot still has the limbs this was made for. Roblox swaps them when the pilot changes clothes.
local function isWhole(character: Model, body: Body): boolean
	for _, item in { body.feet[1].limb, body.feet[2].limb, body.head, body.hand } do
		local from, to = item.ik.ChainRoot, item.ik.EndEffector
		if not from or not to or from.Parent ~= character or to.Parent ~= character then
			return false
		end
	end
	return not body.hips or body.hips.joint:IsDescendantOf(character)
end

local function make(character: Model, humanoid: Humanoid, root: BasePart): Body?
	local found: { [string]: BasePart } = {}
	for _, name in
		{
			"LeftUpperLeg",
			"RightUpperLeg",
			"LeftFoot",
			"RightFoot",
			"LowerTorso",
			"UpperTorso",
			"Head",
			"RightUpperArm",
			"RightHand",
		}
	do
		local part = character:FindFirstChild(name)
		-- An avatar that isn't R15, or hasn't loaded yet.
		if not part or not part:IsA("BasePart") then
			return nil
		end
		found[name] = part
	end
	local feet = {}
	for _, side in { "Left", "Right" } do
		local foot = found[`{side}Foot`]
		local kind = Enum.IKControlType.Transform
		local hip = found.LowerTorso:FindFirstChild(`{side}HipRigAttachment`)
		local half = found.LowerTorso.Size.X / 4
		local aside = if hip and hip:IsA("Attachment") then hip.Position.X elseif side == "Left" then -half else half
		local step = limb(humanoid, `{side}Step`, kind, found[`{side}UpperLeg`], foot)
		table.insert(feet, { limb = step, foot = foot, aside = aside })
	end
	local head = limb(humanoid, "Look", Enum.IKControlType.LookAt, found.UpperTorso, found.Head)
	head.ik.SmoothTime = 0.2
	local body: Body = {
		feet = feet,
		head = head,
		hand = limb(humanoid, "Touch", Enum.IKControlType.Position, found.RightUpperArm, found.RightHand),
		shoulder = found.RightUpperArm,
		hips = hipsOf(root, found.LowerTorso),
		drop = 0,
		touchUntil = 0,
	}
	bodies[character] = body
	character.Destroying:Once(function()
		forget(character)
	end)
	return body
end

-- Whether an emote or a tool moves the whole body now, so the feet belong to it.
local function isActing(humanoid: Humanoid): boolean
	local animator = humanoid:FindFirstChildOfClass("Animator")
	for _, track in if animator then animator:GetPlayingAnimationTracks() else {} do
		if
			track.Priority.Value >= Enum.AnimationPriority.Action.Value
			and track.Priority ~= Enum.AnimationPriority.Core
		then
			return true
		end
	end
	return false
end

local function stand(body: Body, humanoid: Humanoid, root: BasePart, seconds: number)
	local speed = (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude
	local grounded = root.Anchored or humanoid.FloorMaterial ~= Enum.Material.Air
	local planted = grounded and speed < SLOW and not humanoid.Sit and not isActing(humanoid)
	local floor = root.Position.Y - root.Size.Y / 2 - humanoid.HipHeight
	local lowest = 0
	for _, item in body.feet do
		local foot = item.foot
		local hit: RaycastResult? = nil
		if planted then
			-- Under the hip, not where the foot is now: this moves the foot, so following it would push the legs apart.
			local under = root.CFrame * Vector3.new(item.aside, 0, 0)
			local from = Vector3.new(under.X, floor + FOOT_REACH, under.Z)
			hit = workspace:Raycast(from, Vector3.yAxis * -2 * FOOT_REACH, params)
		end
		if hit then
			lowest = math.min(lowest, hit.Position.Y - floor)
			local look = root.CFrame.LookVector
			local along = look - hit.Normal * look:Dot(hit.Normal)
			local sole = hit.Position + hit.Normal * foot.Size.Y / 2
			item.limb.target.WorldCFrame = CFrame.lookAlong(sole, along, hit.Normal)
		end
		fade(item.limb, if hit then 1 else 0, seconds)
	end
	if body.hips then
		local goal = math.min(-lowest, MOST_DROP)
		local drop = goal + (body.drop - goal) * math.exp(-FADE * seconds)
		drop = if drop < 0.005 then 0 else drop
		if drop ~= body.drop then
			body.drop = drop
			setHips(body.hips, drop)
		end
	end
end

-- The closest thing in front of a pilot that is worth a look: another pilot's face, or anything tagged for it.
local function attraction(character: Model, root: BasePart, heads: { BasePart }): Vector3?
	local eyes, best, nearest = root.Position + Vector3.yAxis * 1.5, nil :: Vector3?, LOOK_REACH
	local function consider(at: Vector3)
		local way = at - eyes
		local far = way.Magnitude
		if far > 0.5 and far < nearest and way.Unit:Dot(root.CFrame.LookVector) > LOOK_FRONT then
			best, nearest = at, far
		end
	end
	for _, head in heads do
		if not head:IsDescendantOf(character) then
			consider(head.Position)
		end
	end
	for _, item in CollectionService:GetTagged(LOOK_TAG) do
		if item:IsA("BasePart") then
			consider(item.Position)
		end
	end
	return best
end

local function update(character: Model, heads: { BasePart }, eye: Vector3, seconds: number)
	local root, humanoid = character:FindFirstChild("HumanoidRootPart"), character:FindFirstChildOfClass("Humanoid")
	local isFree = root ~= nil
		and root:IsA("BasePart")
		and humanoid ~= nil
		and humanoid.Health > 0
		and typeof(character:GetAttribute("SyncSpeed")) ~= "number"
		and (root.Position - eye).Magnitude < VISIBLE
	if not isFree or not root or not root:IsA("BasePart") or not humanoid then
		forget(character)
		return
	end
	local old = bodies[character]
	if old and not isWhole(character, old) then
		forget(character)
	end
	local body = bodies[character] or make(character, humanoid, root)
	if not body then
		return
	end
	stand(body, humanoid, root, seconds)
	local seen = attraction(character, root, heads)
	if seen then
		body.head.target.WorldPosition = seen
	end
	fade(body.head, if seen then 1 else 0, seconds)
	fade(body.hand, if os.clock() < body.touchUntil then 1 else 0, seconds)
end

-- Sends a pilot's hand to a control, if it is in reach.
function PilotReach.touch(character: Model, control: BasePart)
	local body = bodies[character]
	if not body then
		return
	end
	local at = control:GetClosestPointOnSurface(body.shoulder.Position)
	if (at - body.shoulder.Position).Magnitude < HAND_REACH then
		body.hand.target.WorldPosition = at
		body.touchUntil = os.clock() + HAND_TIME
	end
end

function PilotReach.start()
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		local control = prompt.Parent
		if player.Character and control and control:IsA("BasePart") then
			PilotReach.touch(player.Character, control)
		end
	end)
	-- Before the animations of this frame, which the controls then bend.
	RunService.PreAnimation:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local characters: { Model } = {}
		local ignored: { Instance } = {}
		for _, player in Players:GetPlayers() do
			if player.Character then
				table.insert(characters, player.Character)
			end
		end
		local others = workspace:FindFirstChild("Pilots")
		for _, pilot in if others then others:GetChildren() else {} do
			if pilot:IsA("Model") then
				table.insert(characters, pilot)
			end
		end
		local heads: { BasePart } = {}
		for _, character in characters do
			table.insert(ignored, character)
			local head = character:FindFirstChild("Head")
			if head and head:IsA("BasePart") then
				table.insert(heads, head)
			end
		end
		params.FilterDescendantsInstances = ignored
		for _, character in characters do
			update(character, heads, camera.CFrame.Position, seconds)
		end
	end)
end

return PilotReach
