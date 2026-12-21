--!strict
-- A gray 3D figure that does an emote inside a screen, as on the emote wheel of RIVALS. Justin asked for models in
-- place of flat icons on 2026-12-21.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Emotes = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Emotes"))

local EmoteFigure = {}

local GRAY = Color3.fromHex("#d6dce3")
local AMBIENT, LIGHT, LIGHT_FROM = Color3.fromHex("#8d97a3"), Color3.new(1, 1, 1), Vector3.new(0.5, -1, 0.8)
-- The camera: how wide it looks in degrees, how many studs high the picture is, and where it stands: a little to the
-- side and above, in degrees.
local FIELD, TALL, SIDE, ABOVE = 25, 7.4, 14, 8
local ARM = { "RightUpperArm", "RightLowerArm", "RightHand" }
-- Seconds before Roblox is asked again for the plain body.
local TRY_AGAIN = 10

local template: Model? = nil

local function gray(model: Model)
	for _, item in model:GetDescendants() do
		if item:IsA("MeshPart") then
			item.TextureID = ""
		end
		if item:IsA("BasePart") then
			item.Color = GRAY
			item.Material = Enum.Material.SmoothPlastic
		elseif
			item:IsA("BodyColors")
			or item:IsA("Accessory")
			or item:IsA("Clothing")
			or item:IsA("ShirtGraphic")
			or item:IsA("Decal")
			or item:IsA("SurfaceAppearance")
			or item:IsA("LuaSourceContainer")
		then
			item:Destroy()
		end
	end
end

-- Swings the figure's right arm up. The figure doesn't move, so its joints can go.
local function raiseArm(model: Model)
	local shoulder = model:FindFirstChild("RightShoulderRigAttachment", true)
	local root = model.PrimaryPart
	if not shoulder or not shoulder:IsA("Attachment") or not root then
		return
	end
	local pivot = root.CFrame.Rotation + shoulder.WorldPosition
	local swing = pivot * CFrame.Angles(0, 0, Emotes.RAISE) * pivot:Inverse()
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = true
		elseif item:IsA("JointInstance") or item:IsA("Constraint") then
			item:Destroy()
		end
	end
	for _, name in ARM do
		local part = model:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			part.CFrame = swing * part.CFrame
		end
	end
end

-- Loads the plain body and the animations. Until they are here, the wheel shows only names.
function EmoteFigure.load()
	local animations: { Instance } = {}
	for _, emote in Emotes.list do
		if emote.animation then
			local animation = Instance.new("Animation")
			animation.AnimationId = emote.animation
			table.insert(animations, animation)
		end
	end
	task.spawn(function()
		ContentProvider:PreloadAsync(animations)
	end)
	while not template do
		local ok, made = pcall(function()
			local plain = Instance.new("HumanoidDescription")
			return Players:CreateHumanoidModelFromDescriptionAsync(plain, Enum.HumanoidRigType.R15)
		end)
		if ok then
			gray(made)
			template = made
		else
			task.wait(TRY_AGAIN)
		end
	end
end

-- Fills `slot` with a figure that does the emote over and over. It goes away with the slot.
function EmoteFigure.draw(slot: GuiObject, emote: Emotes.Emote)
	if not template then
		return
	end
	local view = Instance.new("ViewportFrame")
	view.BackgroundTransparency = 1
	view.Size = UDim2.fromScale(1, 1)
	view.Ambient = AMBIENT
	view.LightColor = LIGHT
	view.LightDirection = LIGHT_FROM
	-- Only parts inside a WorldModel follow an animation.
	local world = Instance.new("WorldModel")
	world.Parent = view
	local figure = template:Clone()
	local root = figure.PrimaryPart
	local humanoid = figure:FindFirstChildOfClass("Humanoid")
	if not root or not humanoid then
		figure:Destroy()
		view:Destroy()
		return
	end
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	root.Anchored = true
	figure:PivotTo(CFrame.identity)
	figure.Parent = world
	view.Parent = slot

	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD
	local away = TALL / 2 / math.tan(math.rad(FIELD / 2))
	-- Avatars look along -Z, so the camera stands there and looks back.
	camera.CFrame = CFrame.Angles(0, math.rad(180 + SIDE), 0)
		* CFrame.Angles(math.rad(-ABOVE), 0, 0)
		* CFrame.new(0, 0.2, away)
	camera.Parent = view
	view.CurrentCamera = camera

	if not emote.animation then
		raiseArm(figure)
		return
	end
	local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator")
	animator.Parent = humanoid
	local animation = Instance.new("Animation")
	animation.AnimationId = emote.animation
	local track = animator:LoadAnimation(animation)
	track.Looped = true
	track:Play()
end

return EmoteFigure
