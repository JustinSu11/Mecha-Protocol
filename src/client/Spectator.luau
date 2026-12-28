--!strict
-- What a player sees from a spectator seat: the mech the server picked, its pilot's name between two buttons to switch,
-- and a way back at the top right. From the Watching frames in docs/screens/robocraft.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local MechCamera = require(script.Parent:WaitForChild("MechCamera"))
local StartView = require(script.Parent:WaitForChild("StartView"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Spectator = {}

local REFRESH_EVERY = 0.1
-- After this many seconds without the next mech, the plate says that it is still loading.
local SAYS_LOADING = 2
-- How long after leaving a seat the pilot is helped to stand up, in seconds.
local STAND_WITHIN = 5

-- In pixels: how tall the row is, how wide the plate with the name is, how far things sit from the edges, and the gap
-- between them.
local HEIGHT, NAME_WIDTH, EDGE, GAP = 48, 240, 14, 6
-- Below this width, such as on an upright phone, the way back has no room beside the time of the match.
local NARROW = 600

local function button(parent: Instance, text: string, width: number, pressed: () -> ()): TextButton
	local made = Ui.button(parent, text)
	made.Size = UDim2.fromOffset(width, HEIGHT)
	made.TextWrapped = false
	made.Activated:Connect(function()
		pressed()
	end)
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

-- The seat unloads on this device while the pilot watches something far away. Then nothing tells them that they left
-- it, and they stay seated on nothing, unable to walk until they jump.
local function standUp(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid:GetState() == Enum.HumanoidStateType.Seated and not humanoid.SeatPart then
		humanoid.Sit = false
		humanoid:ChangeState(Enum.HumanoidStateType.GettingUp)
	end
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
	TvScale.fit(gui)
	gui.Name = "Spectator"
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local row = Instance.new("Frame")
	row.AnchorPoint = Vector2.new(0.5, 1)
	row.Position = UDim2.new(0.5, 0, 1, -EDGE)
	row.BackgroundTransparency = 1
	row.Parent = gui
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0, GAP)
	layout.Parent = row
	Ui.hug(row, layout, Enum.AutomaticSize.XY)
	local previous = button(row, "<", HEIGHT, function()
		ask(-1)
	end)
	local plate = Ui.panel(row)
	plate.Size = UDim2.fromOffset(NAME_WIDTH, HEIGHT)
	local function line(size: number, font: Font, from: number, height: number): TextLabel
		local label = Ui.label(plate, "", size, font)
		label.Position = UDim2.fromOffset(6, from)
		label.Size = UDim2.new(1, -12, 0, height)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
		return label
	end
	local what = line(13, Ui.fonts.body, 0, 20)
	what.TextColor3 = Ui.colors.dim
	local name = line(20, Ui.fonts.title, 18, 30)
	-- Takes the headset off.
	local back = button(gui, "BACK TO HANGAR", 160, function()
		ask(0)
	end)
	-- At the top right, or above the row on a narrow screen.
	local function place()
		if TvScale.size(gui).X < NARROW then
			back.AnchorPoint = Vector2.new(0.5, 1)
			back.Position = UDim2.new(0.5, 0, 1, -EDGE - HEIGHT - GAP)
		else
			back.AnchorPoint = Vector2.new(1, 0)
			back.Position = UDim2.new(1, -EDGE, 0, EDGE)
		end
	end
	local following = button(row, ">", HEIGHT, function()
		ask(1)
	end)
	for order, item in { previous, plate, following } :: { GuiObject } do
		item.LayoutOrder = order
	end
	gui.Parent = player:WaitForChild("PlayerGui")

	UserInputService.JumpRequest:Connect(function()
		if gui.Enabled then
			ask(0)
		end
	end)

	local shown: BasePart? = nil
	local leftAt = -math.huge
	local loadingFor = 0
	while true do
		local watching = player:GetAttribute("Watching")
		local isSeated = typeof(watching) == "string"
		local isBack = false
		if isSeated ~= gui.Enabled then
			gui.Enabled = isSeated
			-- Nobody walks in a seat, and the thumbstick and the jump button cover the buttons on an upright phone.
			GuiService.TouchControlsEnabled = not isSeated
			if isSeated then
				bindKeys(ask)
			else
				ContextActionService:UnbindAction("WatchPrevious")
				ContextActionService:UnbindAction("WatchNext")
				leftAt = os.clock()
				-- Also for someone who gets up before the first mech has loaded. The server moves them home as well.
				isBack = true
			end
		end
		if isSeated then
			place()
		end
		-- The match results cover the screen, and these would lie over their buttons.
		local isFree = player:GetAttribute("ResultsUp") ~= true
		row.Visible, back.Visible = isFree, isFree
		if not isSeated and os.clock() - leftAt < STAND_WITHIN then
			standUp(player)
		end
		local mech = if typeof(watching) == "string" and watching ~= "" then mechs:FindFirstChild(watching) else nil
		local root = if mech and mech:IsA("Model") then mech.PrimaryPart else nil
		-- A mech far away takes a moment to load, and so does the server to pick the next one when a mech was destroyed.
		-- Until then the view stays where it is.
		local isLoading = isSeated and watching ~= "" and not root
		if root ~= shown and not isLoading then
			shown = root
			if root and mech and mech:IsA("Model") then
				MechCamera.follow(mech, root)
			else
				MechCamera.release()
				isBack = true
			end
		end
		if isBack then
			task.spawn(StartView.back)
		end
		loadingFor = if isLoading then loadingFor + REFRESH_EVERY else 0
		if loadingFor > SAYS_LOADING then
			what.Text, name.Text = "", "LOADING"
		elseif not isLoading then
			local pilot = mech and mech:GetAttribute("Pilot")
			what.Text = if typeof(pilot) == "string" then "Watching" else ""
			name.Text = if typeof(pilot) == "string" then string.upper(pilot) else "WAITING FOR A FIGHT"
		end
		task.wait(REFRESH_EVERY)
	end
end

return Spectator
