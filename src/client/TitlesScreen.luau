--!strict
-- The window to pick which title to wear. The player's own pilot stays visible beside the list, with the title over
-- their head changing at once. Built to the frame in docs/screens/titles. Inventory opens it.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local PilotFrame = require(Shared:WaitForChild("PilotFrame"))
local PilotRanks = require(Shared:WaitForChild("PilotRanks"))
local Titles = require(Shared:WaitForChild("Titles"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local TitlesScreen = {}

local REFRESH_EVERY = 0.2
local WIDTH, GAP = 420, Ui.pick(16, 8)
local HEAD, ROW = 30, Ui.pick(46, 48)
local BUTTON_WIDTH, BUTTON_HEIGHT = 92, Ui.tall(38)
-- Below this width the list sits in this share at the bottom, so the pilot stays visible above it.
local NARROW, LOW_SHARE = 700, 0.5
-- How fast the view moves to the pilot, and how far it stays from walls, in studs.
local MOVE_RATE, WALL_GAP = 10, 0.5

type Line = { frame: Frame, name: TextLabel, source: TextLabel, button: TextButton }

local openNow: ((() -> ()) -> ())? = nil

-- `back` runs when the player closes the window.
function TitlesScreen.open(back: () -> ())
	local show = openNow
	if show then
		show(back)
	end
end

function TitlesScreen.start()
	local player = Players.LocalPlayer
	local wear = ReplicatedStorage:WaitForChild("WearTitle", math.huge)
	if not wear or not wear:IsA("RemoteEvent") then
		return
	end
	local menu = HangarMenu.create("Titles", 1, true, true)
	-- Inventory opens this window.
	menu.toggle:Destroy()
	menu.panel.Visible = false
	local body = menu.window.body
	-- The hangar stays clear, and the player can still look around in it.
	menu.window.frame.BackgroundTransparency = 1
	menu.window.frame.Active = false

	local panel = Ui.panel(body)
	panel.Active = true
	panel.ClipsDescendants = true
	local head = Ui.label(Ui.tape(panel, HEAD), "", 15, Ui.fonts.title)
	head.Position = UDim2.fromOffset(12, 0)
	head.Size = UDim2.new(1, -24, 1, 0)
	head.TextColor3 = Ui.colors.head
	head.TextWrapped = false
	local list = Ui.scroll(panel, 0, 0)
	list.Position = UDim2.fromOffset(0, HEAD)
	list.Size = UDim2.new(1, 0, 1, -HEAD)

	local lines: { [string]: Line } = {}
	for _, title in Titles.list do
		local frame = Instance.new("Frame")
		frame.Size = UDim2.new(1, 0, 0, ROW)
		frame.BorderSizePixel = 0
		frame.BackgroundColor3 = Ui.colors.picked
		frame.Parent = list
		local edge = Instance.new("Frame")
		edge.Size = UDim2.new(1, 0, 0, 1)
		edge.BorderSizePixel = 0
		edge.BackgroundColor3 = Ui.colors.line
		edge.Parent = frame
		local function words(text: string, size: number, font: Font, y: number, height: number): TextLabel
			local label = Ui.label(frame, text, size, font)
			label.Position = UDim2.fromOffset(12, y)
			label.Size = UDim2.new(1, -BUTTON_WIDTH - 36, 0, height)
			label.TextWrapped = false
			label.TextTruncate = Enum.TextTruncate.AtEnd
			return label
		end
		local name = words(string.upper(title.name), Ui.pick(15, 13), Ui.fonts.title, Ui.pick(3, 5), Ui.pick(23, 20))
		local source = words(Titles.source(title.id), Ui.pick(13, 11), Ui.fonts.body, Ui.pick(25, 26), Ui.pick(20, 17))
		source.TextColor3 = Ui.colors.dim
		local button = Ui.button(frame, "Wear")
		button.AnchorPoint = Vector2.new(1, 0.5)
		button.Position = UDim2.new(1, -12, 0.5, 0)
		button.Size = UDim2.fromOffset(BUTTON_WIDTH, BUTTON_HEIGHT)
		button.TextSize = Ui.text(15)
		button.Activated:Connect(function()
			-- The server checks that they have it, and the row changes once it answers.
			wear:FireServer(title.id)
		end)
		lines[title.id] = { frame = frame, name = name, source = source, button = button }
	end

	local function refresh()
		-- Each title they have is an attribute named after its key.
		local extras: { [string]: number } = {}
		for _, title in Titles.list do
			local key = Titles.key(title.id)
			if player:GetAttribute(key) ~= nil then
				extras[key] = 1
			end
		end
		local hasWeekly = player:GetAttribute("WeeklyTitle") == true
		local worn = player:GetAttribute("Title")
		local days = player:GetAttribute(PilotRanks.DAYS)
		for order, title in Titles.sorted(extras, hasWeekly) do
			local line = lines[title.id]
			local has = Titles.owns(extras, title.id, hasWeekly)
			local isWorn = has and worn == title.name
			line.frame.LayoutOrder = order
			line.source.Text = Titles.source(title.id, if typeof(days) == "number" then days else 0)
			line.frame.BackgroundTransparency = if isWorn then 0 else 1
			line.name.TextColor3 = if has then Ui.colors.bone else Ui.colors.dim
			line.button.Text = if isWorn then "Worn" elseif has then "Wear" else "Locked"
			line.button.Active = has and not isWorn
			line.button.AutoButtonColor = has and not isWorn
			Ui.tint(line.button, if isWorn then "Main" elseif has then "Plain" else "Off")
		end
		head.Text = `TITLES   {#Titles.owned(extras, hasWeekly)} of {#Titles.list}`

		local size = TvScale.size(body)
		local isNarrow = size.X < NARROW
		local room = if isNarrow then size.Y * LOW_SHARE else size.Y - 2 * GAP
		local tall = math.min(HEAD + #Titles.list * ROW, room)
		panel.AnchorPoint = Vector2.new(1, if isNarrow then 1 else 0)
		panel.Position = UDim2.new(1, -GAP, if isNarrow then 1 else 0, if isNarrow then -GAP else GAP)
		panel.Size = UDim2.fromOffset(math.min(WIDTH, size.X - 2 * GAP), tall)
		menu.update(true)
	end

	-- The part of the screen beside or above the list, in pixels of the whole screen.
	local function freePart(): PilotFrame.Box
		local inset = GuiService:GetGuiInset()
		local size, corner = body.AbsoluteSize, body.AbsolutePosition + inset
		local panelAt = panel.AbsolutePosition + inset
		if size.X / TvScale.now() < NARROW then
			return { x = corner.X, y = corner.Y, width = size.X, height = panelAt.Y - corner.Y }
		end
		return { x = corner.X, y = corner.Y, width = panelAt.X - corner.X, height = size.Y }
	end

	-- Moves the view so the pilot stands in the free part. It only moves it: Roblox's camera keeps its angle from one
	-- frame to the next, so turning it would add up.
	local solid = RaycastParams.new()
	solid.RespectCanCollide = true
	local near = 0
	RunService:BindToRenderStep("TitlesView", Enum.RenderPriority.Camera.Value + 1, function(step: number)
		local camera, character = workspace.CurrentCamera, player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if
			not menu.isShown()
			or not camera
			or not character
			or not root
			or not root:IsA("BasePart")
			or camera.CameraSubject ~= humanoid
			or camera.CameraType == Enum.CameraType.Scriptable
		then
			near = 0
			return
		end
		near += (1 - near) * (1 - math.exp(-MOVE_RATE * step))
		solid.FilterDescendantsInstances = { character }
		-- How far the view can go that way before something is in it.
		local function reach(from: Vector3, way: Vector3): Vector3
			local length = way.Magnitude
			if length < 0.01 then
				return from
			end
			local hit = workspace:Raycast(from, way.Unit * (length + WALL_GAP), solid)
			return from + way.Unit * (if hit then math.max(hit.Distance - WALL_GAP, 0) else length)
		end
		local screen, free = camera.ViewportSize, freePart()
		-- The height of the picture one stud away from the camera.
		local slope = 2 * math.tan(math.rad(camera.FieldOfView / 2))
		local look = camera.CFrame.Rotation
		local away = screen.Y / slope / PilotFrame.scale(free, screen.Y)
		local spot = reach(root.Position, -look.LookVector * away)
		local real = math.max((spot - root.Position).Magnitude, 1)
		local right, up = PilotFrame.shift(free, screen.X, screen.Y, screen.Y / slope / real)
		spot = reach(spot, look.RightVector * right)
		spot = reach(spot, look.UpVector * up)
		camera.CFrame = look + camera.CFrame.Position:Lerp(spot, near)
		-- Zoomed all the way in, Roblox hides the player's own pilot.
		for _, item in character:GetDescendants() do
			if item:IsA("BasePart") or item:IsA("Decal") then
				item.LocalTransparencyModifier = 0
			end
		end
	end)

	local goBack: (() -> ())? = nil
	Pad.onBack(menu.close, function()
		menu.hide()
		local back = goBack
		if back then
			back()
		end
	end)
	openNow = function(back)
		goBack = back
		menu.show()
		refresh()
	end
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return TitlesScreen
