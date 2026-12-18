--!strict
-- What a player sees from a spectator seat: the mech the server picked, its pilot's name, and buttons to switch.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local MechCamera = require(script.Parent:WaitForChild("MechCamera"))

local Spectator = {}

local REFRESH_EVERY = 0.1

local function button(parent: Instance, text: string, width: number, pressed: () -> ()): TextButton
	local made = Instance.new("TextButton")
	made.Size = UDim2.fromOffset(width, 44)
	made.BackgroundColor3 = Color3.fromRGB(25, 25, 30)
	made.TextColor3 = Color3.new(1, 1, 1)
	made.Font = Enum.Font.GothamBold
	made.TextSize = 16
	made.TextTruncate = Enum.TextTruncate.AtEnd
	made.Text = text
	made.Activated:Connect(function()
		pressed()
	end)
	made.Parent = parent
	return made
end

local function bindKeys(ask: (step: number) -> ())
	local function bind(name: string, step: number, ...: Enum.KeyCode)
		ContextActionService:BindAction(name, function(_, state)
			if state == Enum.UserInputState.Begin then
				ask(step)
			end
			return Enum.ContextActionResult.Sink
		end, false, ...)
	end
	bind("WatchPrevious", -1, Enum.KeyCode.Q, Enum.KeyCode.ButtonL1)
	bind("WatchNext", 1, Enum.KeyCode.E, Enum.KeyCode.ButtonR1)
end

function Spectator.start()
	local player = Players.LocalPlayer
	local remote = assert(ReplicatedStorage:WaitForChild("Watch", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	if not remote:IsA("RemoteEvent") then
		return
	end
	local function ask(step: number)
		remote:FireServer(step)
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "Spectator"
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local row = Instance.new("Frame")
	row.AnchorPoint = Vector2.new(0.5, 1)
	row.Position = UDim2.new(0.5, 0, 1, -10)
	row.AutomaticSize = Enum.AutomaticSize.XY
	row.BackgroundTransparency = 1
	row.Parent = gui
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0, 6)
	layout.Parent = row
	local previous = button(row, "<", 44, function()
		ask(-1)
	end)
	-- Pressing the name takes the headset off.
	local name = button(row, "", 220, function()
		ask(0)
	end)
	local following = button(row, ">", 44, function()
		ask(1)
	end)
	for order, item in { previous, name, following } do
		item.LayoutOrder = order
	end
	gui.Parent = player:WaitForChild("PlayerGui")

	UserInputService.JumpRequest:Connect(function()
		if gui.Enabled then
			ask(0)
		end
	end)

	local shown: BasePart? = nil
	while true do
		local watching = player:GetAttribute("Watching")
		local isSeated = typeof(watching) == "string"
		if isSeated ~= gui.Enabled then
			gui.Enabled = isSeated
			if isSeated then
				bindKeys(ask)
			else
				ContextActionService:UnbindAction("WatchPrevious")
				ContextActionService:UnbindAction("WatchNext")
			end
		end
		-- A mech far away takes a moment to load.
		local mech = if typeof(watching) == "string" and watching ~= "" then mechs:FindFirstChild(watching) else nil
		local root = if mech and mech:IsA("Model") then mech.PrimaryPart else nil
		if root ~= shown then
			shown = root
			if root and mech and mech:IsA("Model") then
				MechCamera.follow(mech, root)
			else
				MechCamera.release()
			end
		end
		local pilot = if mech then Players:GetPlayerByUserId(tonumber(mech.Name) or 0) else nil
		name.Text = `{if pilot then pilot.DisplayName else "Waiting for a fight"} (leave)`
		task.wait(REFRESH_EVERY)
	end
end

return Spectator
