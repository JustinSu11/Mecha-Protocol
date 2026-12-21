--!strict
-- Drops a crate into the player's dock and breaks it open. The server has already decided what is inside, and the
-- light in the cracks always shows the true grade. The best part's name appears when the crate splits.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local CrateScene = {}

-- Seconds for each step. What is left of Crates.OPENING_TIME shows the open crate.
local FALL, WAIT, SPLIT = 0.6, 0.9, 0.6
local FALL_FROM = 120
-- How far each shell of an old two-shell model moves to the side, in studs.
local SPREAD = 16
-- The crate models are built at their size in the shop. In the dock they grow to mech scale, about half a mech tall
-- (Claude's choice).
local DOCK_SCALE = 5
-- How far below the mech to look for the dock's deck.
local DECK_BELOW = 20
-- The dark bars at the top and bottom of the screen, in pixels, and the tape along their inner edges.
local BAR, TAPE = 46, 5
-- How long the flash of the grade's color takes to fade, in seconds.
local FLASH = 0.5
-- On a short screen the camera stands this much farther back and looks down by this angle, in radians. That keeps the
-- crate above the name of the part.
local SHORT_BACK, SHORT_DOWN = 1.2, 0.16

local playing = false

-- One of the two dark bars, with its words in the middle.
local function addBar(parent: Instance, atTop: boolean, words: string, size: number): TextLabel
	local bar = Instance.new("Frame")
	bar.AnchorPoint = Vector2.new(0, if atTop then 0 else 1)
	bar.Position = UDim2.fromScale(0, if atTop then 0 else 1)
	bar.Size = UDim2.new(1, 0, 0, BAR)
	bar.BackgroundColor3 = Ui.colors.ink
	bar.BorderSizePixel = 0
	bar.Parent = parent
	local tape = Ui.tape(bar, TAPE)
	tape.AnchorPoint = Vector2.new(0, if atTop then 0 else 1)
	tape.Position = UDim2.fromScale(0, if atTop then 1 else 0)
	local label = Ui.label(bar, words, size, Ui.fonts.title)
	label.Size = UDim2.fromScale(1, 1)
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextWrapped = false
	return label
end

-- Big words over the scene, with a dark outline so they read against anything.
local function addWords(parent: Instance, height: number, size: number, color: Color3): TextLabel
	local label = Ui.label(parent, "", size, Ui.fonts.title)
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.Position = UDim2.fromScale(0.5, height)
	label.Size = UDim2.new(1, -20, 0, size + 8)
	label.TextColor3 = color
	label.TextStrokeColor3 = Ui.colors.ink
	label.TextStrokeTransparency = 0
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	label.Visible = false
	return label
end

-- The pieces that move when a crate opens: its lid, or the two shells of an old model. Nothing if the model isn't complete.
local function movingOf(crate: Model): { Model }?
	local lid = crate:FindFirstChild("Lid")
	if lid and lid:IsA("Model") and crate:FindFirstChild("Body") then
		return { lid }
	end
	local left, right = crate:FindFirstChild("Left"), crate:FindFirstChild("Right")
	if left and left:IsA("Model") and right and right:IsA("Model") then
		return { left, right }
	end
	return nil
end

-- Where a lid is when the crate is `open` of the way open (0 to 1), from where it sits when closed. Its pivot is its hinge.
function CrateScene.lidMotion(crate: Model, open: number): CFrame
	local axis, angle, slide =
		crate:GetAttribute("OpenAxis"), crate:GetAttribute("OpenAngle"), crate:GetAttribute("OpenSlide")
	if typeof(axis) == "Vector3" and type(angle) == "number" and axis.Magnitude > 0 then
		return CFrame.fromAxisAngle(axis.Unit, math.rad(angle) * open)
	elseif typeof(slide) == "Vector3" then
		return CFrame.new(slide * crate:GetScale() * open)
	end
	return CFrame.new()
end

local function hide(mech: Model, hidden: boolean)
	for _, piece in mech:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.LocalTransparencyModifier = if hidden then 1 else 0
		end
	end
end

-- Whether a crate is being opened right now. Nothing else should be on the screen then.
function CrateScene.isPlaying(): boolean
	return playing
end

-- Plays the opening and returns when it is over, skipped or interrupted. `best` is the ID of the best part inside.
-- Shows nothing if the mech isn't in its dock or the crate's model isn't there.
function CrateScene.play(id: string, best: string)
	local grade = Parts.list[best].grade
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	local mechs, models = workspace:FindFirstChild("Mechs"), ReplicatedStorage:FindFirstChild("CrateModels")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local source = models and models:FindFirstChild(id)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not camera or not mech or not mech:IsA("Model") or not source or not source:IsA("Model") then
		return
	end
	if not character or not humanoid or mech:GetAttribute("Piloted") == true then
		return
	end
	local crate = source:Clone()
	local moving = movingOf(crate)
	if not moving then
		crate:Destroy()
		return
	end
	if crate:FindFirstChild("Lid") then
		crate:ScaleTo(DOCK_SCALE)
	end
	local color = Ui.gradeColor(grade)
	for _, piece in crate:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.Anchored = true
			piece.CanCollide = false
			-- The light that leaks out is the grade's color: the old model's cracks, or the glowing pieces of the new ones.
			local parent = piece.Parent
			if piece.Name == "Cracks" or (parent and parent.Name == "Glow") then
				piece.Color = color
			end
		end
	end

	-- The crate takes the mech's place, with its front toward the player.
	local box, size = mech:GetBoundingBox()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { mech, character }
	params.RespectCanCollide = true
	local deck = workspace:Raycast(box.Position, -Vector3.yAxis * (size.Y / 2 + DECK_BELOW), params)
	local floor = if deck then deck.Position else box.Position - Vector3.yAxis * size.Y / 2
	local toPlayer = (character:GetPivot().Position - floor) * Vector3.new(1, 0, 1)
	local front = if toPlayer.Magnitude > 1 then toPlayer.Unit else Vector3.zAxis
	local landed = CFrame.lookAlong(floor, front)
	local offsets = {}
	for i, piece in moving do
		offsets[i] = crate:GetPivot():ToObjectSpace(piece:GetPivot())
	end
	local crateSize = crate:GetExtentsSize()
	local middle = floor + Vector3.yAxis * crateSize.Y / 2

	local gui = Instance.new("ScreenGui")
	gui.Name = "CrateScene"
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	local skip = Instance.new("TextButton")
	skip.Size = UDim2.fromScale(1, 1)
	skip.BackgroundTransparency = 1
	skip.Text = ""
	skip.Parent = gui
	local crateName = if Crates.list[id] then Crates.list[id].name else "Crate"
	addBar(skip, true, string.upper(crateName), 24)
	addBar(skip, false, "TAP ANYWHERE TO SKIP", 18).TextColor3 = Ui.colors.dim
	local partName = addWords(skip, 0.7, 38, color)
	partName.Text = string.upper(Parts.list[best].name)
	local gradeName = addWords(skip, 0.7, 22, Ui.colors.bone)
	gradeName.Position = UDim2.new(0.5, 0, 0.7, 36)
	gradeName.Text = string.upper(`{Grades.names[grade]}-Grade`)
	local flash = Instance.new("Frame")
	flash.Size = UDim2.fromScale(1, 1)
	flash.BackgroundColor3 = color
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.Parent = skip
	local revealed = false
	local skipped = false
	skip.Activated:Connect(function()
		skipped = true
	end)

	-- This also closes the hangar windows, and keeps the builder and the rig from taking the camera.
	ProximityPromptService.Enabled = false
	camera.CameraType = Enum.CameraType.Scriptable
	local away = front * (crateSize.Magnitude + SPREAD) + Vector3.yAxis * crateSize.Y * 0.4
	if camera.ViewportSize.Y < AlertLayout.SMALL then
		local from = CFrame.lookAt(middle + away * SHORT_BACK, middle)
		camera.CFrame = from * CFrame.Angles(-SHORT_DOWN, 0, 0)
	else
		camera.CFrame = CFrame.lookAt(middle + away, middle)
	end
	hide(mech, true)
	crate:PivotTo(landed + Vector3.yAxis * FALL_FROM)
	crate.Parent = workspace
	gui.Parent = player:WaitForChild("PlayerGui")

	playing = true
	local started = os.clock()
	while not skipped and mech.Parent and mech:GetAttribute("Piloted") ~= true and humanoid.Health > 0 do
		local now = os.clock() - started
		if now >= Crates.OPENING_TIME then
			break
		end
		local fallen = math.min(now / FALL, 1)
		crate:PivotTo(landed + Vector3.yAxis * FALL_FROM * (1 - fallen * fallen))
		local open = math.clamp((now - FALL - WAIT) / SPLIT, 0, 1)
		if open > 0 and not revealed then
			revealed = true
			partName.Visible, gradeName.Visible = true, true
			flash.BackgroundTransparency = 0.5
			TweenService:Create(flash, TweenInfo.new(FLASH), { BackgroundTransparency = 1 }):Play()
		end
		if open > 0 then
			-- Fast at first, then slower.
			local eased = 1 - (1 - open) ^ 3
			if #moving == 1 then
				moving[1]:PivotTo(landed * offsets[1] * CrateScene.lidMotion(crate, eased))
			else
				moving[1]:PivotTo(landed * CFrame.new(-SPREAD * eased, 0, 0) * offsets[1])
				moving[2]:PivotTo(landed * CFrame.new(SPREAD * eased, 0, 0) * offsets[2])
			end
		end
		RunService.PreRender:Wait()
	end

	playing = false
	crate:Destroy()
	gui:Destroy()
	hide(mech, false)
	camera.CameraType = Enum.CameraType.Custom
	ProximityPromptService.Enabled = true
end

return CrateScene
