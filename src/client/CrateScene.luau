--!strict
-- Drops a crate onto a lit pad in the player's dock, where it rattles and bursts open. The server has already decided
-- what is inside, and the light always shows the true grade. The name of the best part appears when the lid opens. The
-- hangar stays visible the whole time, as Justin asked on 2026-12-21.
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local Celebration = require(Shared:WaitForChild("Celebration"))
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local CrateScene = {}

-- How high it falls from, in studs. It is out of sight there.
local FALL_FROM = 46
local Aura = require(script.Parent:WaitForChild("CrateAura"))
local Burst = require(script.Parent:WaitForChild("CrateBurst"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))
-- How far below the mech to look for the dock's deck.
local DECK_BELOW = 20
-- The plates behind the words at the top and bottom edge: how high they are and how far from the edge, in pixels.
local PLATE, EDGE = 40, 12
-- How far the camera moves in while the crate rattles, in studs.
local PUSH_IN = 1.6
-- On a short screen the camera stands this much farther back and looks down by this angle, in radians. That keeps the
-- crate above the name of the part.
local SHORT_BACK, SHORT_DOWN = 1.2, 0.16

local playing = false

-- Words on a small plate at the top or bottom edge.
local function addPlate(parent: Instance, atTop: boolean, words: string, size: number): TextLabel
	local label = Ui.label(parent, words, size, Ui.fonts.title)
	label.AnchorPoint = Vector2.new(0.5, if atTop then 0 else 1)
	label.Position = UDim2.new(0.5, 0, if atTop then 0 else 1, if atTop then EDGE else -EDGE)
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, PLATE)
	label.BackgroundColor3 = Ui.colors.steel
	label.BackgroundTransparency = Ui.PANEL_FADE
	label.TextWrapped = false
	Ui.pad(label, 16, 0)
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
-- Shows nothing if the mech isn't in its dock or the crate ID is unknown.
function CrateScene.play(id: string, best: string)
	local grade = Parts.list[best].grade
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not camera or not mech or not mech:IsA("Model") or not Crates.list[id] then
		return
	end
	if not character or not humanoid or mech:GetAttribute("Piloted") == true then
		return
	end
	local crate, lid = Cases.create(id)
	local color = Ui.gradeColor(grade)
	for _, piece in crate:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.Anchored = true
			piece.CanCollide = false
			if piece.Name == "Cracks" then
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
	local deckFrame = CFrame.lookAlong(floor, -front)
	local landed = deckFrame + Vector3.yAxis * Burst.PAD_HIGH
	local crateSize = crate:GetExtentsSize()
	local middle = landed.Position + Vector3.yAxis * crateSize.Y / 2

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
	addPlate(skip, true, string.upper(crateName), 24)
	addPlate(skip, false, "TAP ANYWHERE TO SKIP", 18).TextColor3 = Ui.colors.dim
	-- On a short screen the words move up, clear of the plate below them.
	local isShort = camera.ViewportSize.Y < AlertLayout.SMALL
	local wordsAt = if isShort then 0.66 else 0.76
	-- The grade is the big news, and the part's own name stands below it.
	local gradeName = addWords(skip, wordsAt, 54, Color3.new(1, 1, 1))
	gradeName.Text = string.upper(Grades.names[grade])
	gradeName.TextStrokeTransparency = 1
	local edge = Instance.new("UIStroke")
	edge.Color = color:Lerp(Color3.new(), 0.65)
	edge.Thickness = 4
	edge.Parent = gradeName
	local partName = addWords(skip, wordsAt, 24, Ui.colors.bone)
	partName.Position = UDim2.new(0.5, 0, wordsAt, 42)
	partName.Text = Parts.list[best].name
	local revealed = false
	local skipped = false
	skip.Activated:Connect(function()
		skipped = true
	end)

	-- This also closes the hangar windows, and keeps the builder and the rig from taking the camera.
	ProximityPromptService.Enabled = false
	camera.CameraType = Enum.CameraType.Scriptable
	local away = front * (crateSize.Magnitude * 1.12) + Vector3.yAxis * crateSize.Y * 0.72 + landed.RightVector * 3.5
	if isShort then
		away *= SHORT_BACK
	end
	local view = CFrame.lookAt(middle + away, middle)
	if isShort then
		view *= CFrame.Angles(-SHORT_DOWN, 0, 0)
	end
	camera.CFrame = view
	hide(mech, true)
	crate:PivotTo(landed + Vector3.yAxis * FALL_FROM)
	crate.Parent = workspace
	local aura = Aura.build(crate, id, true)
	local burst = Burst.build(deckFrame, Burst.PAD_HIGH + crateSize.Y * 0.8, grade, color)
	gui.Parent = player:WaitForChild("PlayerGui")

	playing = true
	local started = os.clock()
	while not skipped and mech.Parent and mech:GetAttribute("Piloted") ~= true and humanoid.Health > 0 do
		local now = os.clock() - started
		if now >= Crates.OPENING_TIME then
			break
		end
		local isStill = GuiService.ReducedMotionEnabled
		local charge = Celebration.charge(now)
		-- The crate strains against its lid. The view itself never shakes.
		local rattle = if isStill then 0 else charge * charge
		crate:PivotTo(
			landed
				* CFrame.new(
					math.sin(now * 71) * 0.13 * rattle,
					FALL_FROM * Celebration.height(now) + math.abs(math.sin(now * 39)) * 0.18 * rattle,
					0
				)
				* CFrame.Angles(math.cos(now * 49) * 0.018 * rattle, 0, math.sin(now * 57) * 0.028 * rattle)
		)
		lid:PivotTo(crate:GetPivot() * Cases.motion(id, Celebration.lid(now)))
		if not isStill then
			camera.CFrame = view * CFrame.new(0, 0, -PUSH_IN * charge)
		end
		burst.update(now)
		if aura then
			local since = now - Celebration.LAND
			local contact = if since < 0 then 0 else math.max(0.4, 1 - since * 2)
			local open = math.clamp((now - Celebration.BURST) * 2, 0, 1)
			aura(crate:GetPivot(), if isStill then 0 else now, contact, open)
		end
		if now >= Celebration.BURST and not revealed then
			revealed = true
			partName.Visible, gradeName.Visible = true, true
			Ui.pop(gradeName)
		end
		RunService.PreRender:Wait()
	end

	playing = false
	burst.destroy()
	crate:Destroy()
	gui:Destroy()
	hide(mech, false)
	camera.CameraType = Enum.CameraType.Custom
	ProximityPromptService.Enabled = true
end

return CrateScene
