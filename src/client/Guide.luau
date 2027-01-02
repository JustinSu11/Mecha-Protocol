--!strict
-- The prompts of a new player's first fight, the marker that shows where to go, and the mark on the red mech. The server
-- decides the step.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local FirstFight = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FirstFight"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local TargetMark = require(script.Parent:WaitForChild("TargetMark"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local Guide = {}

-- Set when the free Rustbox didn't open by itself, so the prompt says where to open it.
Guide.hasCrateFailed = false

-- The marker's size in pixels, and how far above the spot it floats, in studs. It is lower over the corners of the way,
-- which are close.
local SIZE, ABOVE, ABOVE_CORNER = 22, 70, 40
-- The crosshair is on the target when it points this close to the target's middle, in studs.
local ON_TARGET = 70

local hasAimed = false
local covered: FirstFight.Box? = nil

local function readStage(): FirstFight.Stage?
	local stage = Players.LocalPlayer:GetAttribute("Guide")
	if stage == "Walk" or stage == "Aim" or stage == "Break" or stage == "Crate" or stage == "Airlock" then
		return stage
	end
	return nil
end

local function readInput(): FirstFight.Input
	local input = UserInputService.PreferredInput
	if input == Enum.PreferredInput.KeyboardAndMouse then
		return "Keys"
	end
	return if input == Enum.PreferredInput.Touch then "Touch" else "Gamepad"
end

local function findMech(name: string): Model?
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(name)
	return if mech and mech:IsA("Model") then mech else nil
end

-- The step the player is at and what to tell them, or nothing outside of a first fight. Call it often.
function Guide.read(): (FirstFight.Stage?, string)
	local stage = readStage()
	if not stage then
		return nil, ""
	end
	local id = Players.LocalPlayer.UserId
	local match = ReplicatedStorage:FindFirstChild("MatchState")
	local own, target = findMech(tostring(id)), findMech(`Target{id}`)
	if stage ~= "Aim" then
		hasAimed = false
	elseif own and target and not hasAimed then
		local point = Trigger.aimPoint(own)
		hasAimed = point ~= nil and (point - target:GetPivot().Position).Magnitude < ON_TARGET
	end
	return stage,
		FirstFight.prompt(stage, {
			input = readInput(),
			-- From the server, because the mech itself can get here a moment later.
			isPiloting = Players.LocalPlayer:GetAttribute("GuideOnFoot") ~= true,
			hasAimed = hasAimed,
			hasCrateFailed = Guide.hasCrateFailed,
			isMatchOn = match ~= nil and FirstFight.isMatchOn(match:GetAttribute("Phase")),
			hasYard = match ~= nil and match:GetAttribute("HasYard") == true,
			pad = {
				open = KeyNames.pad(Enum.KeyCode.ButtonY),
				fire = KeyNames.pad(Enum.KeyCode.ButtonR2),
			},
		})
end

local function isShown(item: GuiObject): boolean
	local at: Instance? = item
	while at and at:IsA("GuiObject") do
		if not at.Visible then
			return false
		end
		at = at.Parent
	end
	return at ~= nil and at:IsA("ScreenGui") and at.Enabled
end

-- Everything on the screen that the marker stays out of, counted from the corner of its own gui.
local function readBoxes(corner: Vector2): { FirstFight.Box }
	local boxes: { FirstFight.Box } = {}
	if covered then
		local scale = TvScale.now()
		table.insert(boxes, {
			left = covered.left / scale,
			right = covered.right / scale,
			top = covered.top / scale,
			bottom = covered.bottom / scale,
		})
	end
	local items = CollectionService:GetTagged(Ui.CONTROL)
	-- Roblox's own thumbstick, as big as it looks. The area around it that takes touches is much bigger.
	local playerGui = Players.LocalPlayer:FindFirstChildWhichIsA("PlayerGui")
	local touch = playerGui and playerGui:FindFirstChild("TouchGui")
	local stick = touch and touch:FindFirstChild("ThumbstickStart", true)
	if stick then
		table.insert(items, stick)
	end
	for _, item in items do
		if item:IsA("GuiObject") and isShown(item) then
			local at, size = TvScale.at(item.AbsolutePosition - corner), TvScale.size(item)
			table.insert(boxes, { left = at.X, right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y })
		end
	end
	return boxes
end

-- The HUD says which part of the screen the prompt takes up, so the marker stays out of it.
function Guide.keepClear(area: FirstFight.Box?)
	covered = area
end

function Guide.skip()
	local ask = ReplicatedStorage:FindFirstChild("SkipFirstFight")
	if ask and ask:IsA("RemoteEvent") then
		ask:FireServer()
	end
end

function Guide.start()
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "GuideMarker"
	gui.ResetOnSpawn = false
	local marker = Instance.new("Frame")
	marker.AnchorPoint = Vector2.new(0.5, 0.5)
	marker.Size = UDim2.fromOffset(SIZE, SIZE)
	marker.Rotation = 45
	marker.BackgroundColor3 = Ui.colors.head
	marker.BorderSizePixel = 0
	marker.Visible = false
	Ui.stroke(marker, Ui.colors.ink, 3)
	marker.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	RunService.PreRender:Connect(function()
		local at, camera = player:GetAttribute("GuideAt"), workspace.CurrentCamera
		-- The builder and a crate's opening turn the prompts off. Their camera looks elsewhere, so the marker would point
		-- nowhere and lie over what they show.
		local isAway = HangarMenu.isOpen() or not ProximityPromptService.Enabled
		if typeof(at) ~= "Vector3" or not camera or isAway then
			marker.Visible = false
			TargetMark.hide()
			return
		end
		-- The red mech has a mark of its own. While the player looks elsewhere, the marker shows which side to turn to.
		local stage = readStage()
		local target = if stage == "Aim" or stage == "Break" then findMech(`Target{player.UserId}`) else nil
		if target then
			TargetMark.show(findMech(tostring(player.UserId)), target)
			local _, isInView = camera:WorldToViewportPoint(target:GetPivot().Position)
			if isInView then
				marker.Visible = false
				return
			end
		else
			TargetMark.hide()
		end
		local above = if stage == "Walk" then ABOVE_CORNER else ABOVE
		-- Both leave out the bar at the top of the screen.
		local seen, screen = camera:WorldToScreenPoint(at + Vector3.yAxis * above), TvScale.size(gui)
		local spot = TvScale.at(Vector2.new(seen.X, seen.Y))
		local x, y = FirstFight.markerAt(spot.X, spot.Y, seen.Z, screen.X, screen.Y, readBoxes(gui.AbsolutePosition))
		marker.Position = UDim2.fromOffset(x, y)
		marker.Visible = true
	end)
end

return Guide
