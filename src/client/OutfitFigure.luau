--!strict
-- A pilot in an outfit, standing in a 3D window of a screen. The real pilot changes a moment later, once the server
-- agreed.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Outfit = require(Shared:WaitForChild("Outfit"))
local OutfitBody = require(Shared:WaitForChild("OutfitBody"))
local ViewFit = require(Shared:WaitForChild("ViewFit"))

local OutfitFigure = {}

-- A 3D window with a pilot in it. `show` returns whether it could be loaded.
export type Figure = {
	show: (outfit: Outfit.Outfit) -> boolean,
	aim: (view: ViewportFrame, turn: number) -> (),
	move: (isMoving: boolean) -> (),
}

-- A narrow lens keeps the body's shape, and the camera looks down on it a little. In degrees.
local FIELD, TILT = 25, math.rad(-6)
-- Big wings don't make the pilot tiny: the camera steps back for this many studs at most.
local MOST = Vector3.new(9, 10, 9)
local AMBIENT, LIGHT, LIGHT_FROM = Color3.fromHex("#a9b0b8"), Color3.new(1, 1, 1), Vector3.new(-0.4, -0.8, -1)
-- The moves of an animation pack by the names in Roblox's Animate script, in the order they show, and how many seconds
-- each one takes.
local MOVES, EACH = { "run", "walk", "idle", "jump", "climb", "swim", "fall" }, 2.5

local avatar: HumanoidDescription? = nil

-- The player's own Roblox avatar. Waits for Roblox.
function OutfitFigure.own(): HumanoidDescription?
	if avatar then
		return avatar
	end
	local player = Players.LocalPlayer
	local ok, found = pcall(function()
		return Players:GetHumanoidDescriptionFromUserIdAsync(player.UserId)
	end)
	if ok then
		avatar = found
		return found
	end
	-- A test player in Studio has no avatar on the website.
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return if humanoid then humanoid:GetAppliedDescription() else nil
end

-- The animations of a body, by name, from the script that Roblox puts into each one.
local function movesOf(model: Model): { [string]: Animation }
	local moves: { [string]: Animation } = {}
	local script = model:FindFirstChild("Animate")
	for _, name in MOVES do
		local folder = script and script:FindFirstChild(name)
		local animation = folder and folder:FindFirstChildOfClass("Animation")
		if animation then
			moves[name] = animation:Clone()
		end
	end
	return moves
end

-- Puts a pilot into `view`, who stands still without `isAlive`.
function OutfitFigure.create(view: ViewportFrame, isAlive: boolean): Figure
	view.Ambient, view.LightColor, view.LightDirection = AMBIENT, LIGHT, LIGHT_FROM
	-- Only what is inside a WorldModel follows an animation.
	local world = Instance.new("WorldModel")
	world.Parent = view
	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD
	camera.Parent = view
	view.CurrentCamera = camera

	local current: Model? = nil
	local moves: { [string]: Animation } = {}
	local track: AnimationTrack? = nil
	local middle, size = Vector3.zero, MOST
	local isMoving = false
	-- Counts what was asked for, so only the newest outfit and the newest moves show.
	local round, turnOf = 0, 0

	local function play(name: string)
		local humanoid = current and current:FindFirstChildOfClass("Humanoid")
		local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
		local animation = moves[name]
		if not animator or not animation then
			return
		end
		local old = track
		local new = animator:LoadAnimation(animation)
		new.Looped = true
		new:Play()
		track = new
		if old then
			old:Stop()
			old:Destroy()
		end
	end
	-- Stands around, or goes through every move of the pack.
	local function live()
		turnOf += 1
		local this = turnOf
		if not isAlive then
			return
		elseif not isMoving then
			play("idle")
			return
		end
		task.spawn(function()
			while this == turnOf and view:IsDescendantOf(game) do
				for _, name in MOVES do
					if this == turnOf and moves[name] then
						play(name)
						task.wait(EACH)
					end
				end
				-- Also when there are no moves at all.
				task.wait()
			end
		end)
	end

	local function aim(_: ViewportFrame, turn: number)
		local room = view.AbsoluteSize
		if room.X <= 0 or room.Y <= 0 then
			return
		end
		local distance = ViewFit.distance(size, TILT, math.rad(FIELD), room.X / room.Y)
		camera.CFrame = CFrame.new(middle)
			* CFrame.Angles(0, turn, 0)
			* CFrame.Angles(TILT, 0, 0)
			* CFrame.new(0, 0, distance)
	end
	view:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if not isAlive then
			aim(view, 0)
		end
	end)

	local function show(outfit: Outfit.Outfit): boolean
		round += 1
		local this = round
		local own = OutfitFigure.own()
		if not own then
			return false
		end
		local ok, made = pcall(function()
			return Players:CreateHumanoidModelFromDescriptionAsync(
				OutfitBody.dress(own, outfit),
				Enum.HumanoidRigType.R15,
				Enum.AssetTypeVerification.Always
			)
		end)
		if not ok then
			return false
		end
		if this ~= round or not view:IsDescendantOf(game) then
			made:Destroy()
			return true
		end
		local found = movesOf(made)
		for _, item in made:GetDescendants() do
			if item:IsA("LuaSourceContainer") then
				item:Destroy()
			end
		end
		local humanoid, root = made:FindFirstChildOfClass("Humanoid"), made.PrimaryPart
		if humanoid then
			humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			if not humanoid:FindFirstChildOfClass("Animator") then
				Instance.new("Animator").Parent = humanoid
			end
		end
		if root then
			root.Anchored = true
		end
		-- An avatar looks along -Z, and the camera starts on the other side.
		made:PivotTo(CFrame.Angles(0, math.pi, 0))
		if current then
			current:Destroy()
		end
		current, moves, track = made, found, nil
		made.Parent = world
		-- Measured once, so the picture doesn't bob with the moves.
		local box, full = made:GetBoundingBox()
		size = full:Min(MOST)
		middle = if size == full or not root then box.Position else root.Position
		if not isAlive then
			aim(view, 0)
		end
		live()
		return true
	end

	return {
		show = show,
		aim = aim,
		move = function(isOn: boolean)
			if isMoving ~= isOn then
				isMoving = isOn
				live()
			end
		end,
	}
end

return OutfitFigure
