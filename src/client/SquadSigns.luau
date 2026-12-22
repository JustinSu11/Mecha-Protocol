--!strict
-- What a pilot who looks for a squad looks like to everyone: one arm up, under a sign with the places in their squad.
-- Also the "Team up" slice of the wheel around them, and the countdown when two Solo pilots ride to Duo together.
-- Built to frames 2, 3 and 5 in docs/screens/emotes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local Emotes = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Emotes"))
local SignPlace = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SignPlace"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PlayerMenu = require(script.Parent:WaitForChild("PlayerMenu"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local SquadSigns = {}

-- Screens lower than this get the phone's sizes, in pixels.
local PHONE_HEIGHT = 500
-- The sign, in pixels on a PC and on a phone, and how many studs over the middle of the
-- head the name tag starts and the head ends.
local PC_SIGN, PHONE_SIGN = Vector2.new(270, 74), Vector2.new(172, 50)
local OVER_HEAD, HEAD_TOP = 3, 1
-- How far away the sign can be read, in studs. The name tag stops at 100.
local FAR = 160
-- Seconds a message stays, such as why a ride was called off.
local NOTE_TIME = 4
-- As long as SquadRides.WAIT on the server, only for the case that the clocks differ.
local LONGEST_WAIT = 10
local FAILED = "That didn't work. Try again"

local note: (text: string) -> () = function() end

local function ask(action: string, id: number?): (boolean, string?)
	local sent, worked, problem = pcall(function(): (boolean, string?)
		local remote = ReplicatedStorage:WaitForChild("SquadSign", 10)
		assert(remote and remote:IsA("RemoteFunction"), "This server has no squad signs")
		return remote:InvokeServer(action, id)
	end)
	if sent and worked then
		return true, nil
	end
	return false, if sent and type(problem) == "string" then problem else FAILED
end

-- Puts the player's own sign up.
function SquadSigns.look()
	task.spawn(function()
		local worked, problem = ask("look")
		UiSounds.result(worked == true)
		if not worked then
			note(problem or FAILED)
		end
	end)
end

function SquadSigns.stop()
	task.spawn(ask, "stop", nil)
end

local function bend(character: Model, limb: string, name: string, transform: CFrame)
	local part = character:FindFirstChild(limb)
	local joint = part and part:FindFirstChild(name)
	-- Newer avatars have the second kind.
	if joint and (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint")) then
		joint.Transform = transform
	end
end

-- A small person: orange for a taken place, an outline for an open one.
local function pip(parent: Instance, size: number, isTaken: boolean, order: number)
	local box = Instance.new("Frame")
	box.BackgroundTransparency = 1
	box.Size = UDim2.fromOffset(size, size)
	box.LayoutOrder = order
	box.Parent = parent
	for _, piece in
		{
			{ at = UDim2.fromScale(0.5, 0.24), size = UDim2.fromScale(0.42, 0.42) },
			{ at = UDim2.fromScale(0.5, 0.74), size = UDim2.fromScale(0.8, 0.4) },
		}
	do
		local shape = Instance.new("Frame")
		shape.AnchorPoint = Vector2.new(0.5, 0.5)
		shape.Position = piece.at
		shape.Size = piece.size
		shape.BorderSizePixel = 0
		shape.BackgroundColor3 = Ui.colors.rust
		shape.BackgroundTransparency = if isTaken then 0 else 1
		Ui.corner(shape, 999)
		Ui.stroke(shape, if isTaken then Ui.colors.rust else Ui.colors.dim, 1)
		shape.Parent = box
	end
end

local function makeSign(have: number, places: number, isPhone: boolean): BillboardGui
	local size = if isPhone then PHONE_SIGN else PC_SIGN
	local gui = Instance.new("BillboardGui")
	gui.Name = "SquadSign"
	gui.Size = UDim2.fromOffset(size.X, size.Y)
	gui.MaxDistance = FAR
	gui.LightInfluence = 0
	gui.ResetOnSpawn = false
	local panel = Instance.new("Frame")
	panel.Size = UDim2.fromScale(1, 1)
	panel.BackgroundColor3 = Ui.colors.well
	panel.BackgroundTransparency = Ui.PANEL_FADE
	panel.BorderSizePixel = 0
	Ui.stroke(panel, Ui.colors.rust, 2)
	panel.Parent = gui
	local title = Ui.label(panel, "LOOKING FOR SQUAD", if isPhone then 14 else 20, Ui.fonts.title)
	title.Size = UDim2.fromScale(1, 0.46)
	title.BackgroundTransparency = 0
	title.BackgroundColor3 = Ui.colors.rust
	title.TextColor3 = Ui.colors.ink
	title.TextXAlignment = Enum.TextXAlignment.Center
	title.TextWrapped = false
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Position = UDim2.fromScale(0, 0.46)
	row.Size = UDim2.fromScale(1, 0.54)
	row.Parent = panel
	local layout = Ui.list(row, 6, true)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	for index = 1, places do
		pip(row, if isPhone then 16 else 24, index <= have, index)
	end
	local count = Ui.label(row, `{have} of {places}`, if isPhone then 13 else 17, Ui.fonts.number)
	count.AutomaticSize = Enum.AutomaticSize.XY
	count.Size = UDim2.new()
	count.TextWrapped = false
	count.LayoutOrder = places + 1
	return gui
end

-- Where the match lines at the top of the screen end, or Roblox's bar if there are none. They would cover the sign.
local function belowHud(playerGui: Instance): number
	local inset = GuiService:GetGuiInset().Y
	local lowest = inset
	local hud = playerGui:FindFirstChild("MatchHud")
	for _, name in { "MatchPlate", "NextMatch" } do
		local piece = hud and hud:FindFirstChild(name, true)
		if piece and piece:IsA("GuiObject") and piece.Visible then
			lowest = math.max(lowest, inset + piece.AbsolutePosition.Y + piece.AbsoluteSize.Y)
		end
	end
	return lowest
end

-- The bar at the bottom: a countdown with a button to stay, or only a message. Returns what to call to change it.
local function makeBar(playerGui: Instance): (name: string?, ends: number?, message: string?) -> ()
	local gui = Instance.new("ScreenGui")
	gui.Name = "SquadRide"
	gui.ResetOnSpawn = false
	-- In front of an open wheel, which catches every click below it. Nobody could press Stay otherwise.
	gui.DisplayOrder = 6
	local bar = Ui.panel(gui)
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Visible = false
	bar.Active = true
	local ring = Instance.new("Frame")
	ring.AnchorPoint = Vector2.new(0, 0.5)
	ring.BackgroundTransparency = 1
	Ui.corner(ring, 999)
	Ui.stroke(ring, Ui.colors.rust, 3)
	ring.Parent = bar
	local count = Ui.label(ring, "", 24, Ui.fonts.number)
	count.Size = UDim2.fromScale(1, 1)
	count.TextXAlignment = Enum.TextXAlignment.Center
	local title = Ui.label(bar, "", 21, Ui.fonts.title)
	title.TextWrapped = false
	title.TextTruncate = Enum.TextTruncate.AtEnd
	local detail = Ui.label(bar, "Solo has no squads, so you two ride up together", 15)
	detail.TextColor3 = Ui.colors.dim
	detail.TextWrapped = false
	detail.TextTruncate = Enum.TextTruncate.AtEnd
	local stay = Ui.button(bar, "Stay")
	stay:AddTag(Ui.CONTROL)
	stay.AnchorPoint = Vector2.new(1, 0.5)
	gui.Parent = playerGui

	local endsAt: number? = nil
	local hideAt = math.huge
	stay.Activated:Connect(function()
		task.spawn(ask, "stay", nil)
	end)

	local function place()
		local isPhone = gui.AbsoluteSize.Y < PHONE_HEIGHT
		local isRide = endsAt ~= nil
		local round, edge = if isPhone then 40 else 54, if isPhone then 8 else 14
		local left = if isRide then edge * 2 + round else edge
		local right = if isRide then (if isPhone then 76 else 92) + edge * 2 else edge
		local below, tall = if isPhone then 8 else 18, if isRide then round + edge * 2 else 48
		bar.Position = UDim2.new(0.5, 0, 1, -below)
		bar.Size = UDim2.fromOffset(if isPhone then 360 else 520, tall)
		-- An open window ends above the countdown. A message goes away by itself.
		HangarMenu.setFoot(if isRide then below + tall else 0)
		ring.Visible, detail.Visible, stay.Visible = isRide, isRide, isRide
		ring.Position, ring.Size = UDim2.new(0, edge, 0.5, 0), UDim2.fromOffset(round, round)
		count.TextSize = if isPhone then 17 else 24
		title.TextSize, detail.TextSize = if isPhone then 15 else 21, if isPhone then 12 else 15
		title.TextXAlignment = if isRide then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center
		title.Position = UDim2.new(0, left, if isRide then 0.14 else 0, 0)
		title.Size = UDim2.new(1, -left - right, if isRide then 0.4 else 1, 0)
		detail.Position = UDim2.new(0, left, 0.54, 0)
		detail.Size = UDim2.new(1, -left - right, 0.32, 0)
		stay.Position = UDim2.new(1, -edge, 0.5, 0)
		stay.Size = UDim2.fromOffset(if isPhone then 76 else 92, 44)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)

	task.spawn(function()
		while true do
			local ends = endsAt
			if ends then
				local left = math.clamp(math.ceil(ends - workspace:GetServerTimeNow()), 0, LONGEST_WAIT)
				count.Text = tostring(left)
				-- The two are on their way, and nothing can be called off any more.
				stay.Visible = left > 0
			elseif os.clock() >= hideAt then
				bar.Visible = false
				hideAt = math.huge
			end
			task.wait(0.1)
		end
	end)

	return function(name, ends, message)
		endsAt = ends
		hideAt = if ends then math.huge else os.clock() + NOTE_TIME
		title.Text = string.upper(if name then `Going to Duo with {name}` else message or "")
		place()
		local wasShown = bar.Visible
		bar.Visible = name ~= nil or message ~= nil
		if bar.Visible and not wasShown then
			Ui.pop(bar)
		end
	end
end

function SquadSigns.start()
	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")
	local setBar = makeBar(playerGui)
	note = function(text)
		setBar(nil, nil, text)
	end
	task.spawn(function()
		local ride = ReplicatedStorage:WaitForChild("SquadRide", math.huge)
		if ride and ride:IsA("RemoteEvent") then
			ride.OnClientEvent:Connect(function(going: { name: string, ends: number }?, message: string?)
				setBar(going and going.name, going and going.ends, message)
			end)
		end
	end)
	PlayerMenu.add({
		name = "TeamUp",
		label = "Team up",
		icon = "Invite",
		look = "Main",
		order = 10,
		wanted = function(target)
			return target:GetAttribute("LookingForGroup") == true
		end,
		act = function(target)
			local _, problem = ask("join", target.UserId)
			return problem
		end,
	})

	-- Each sign, and what it showed when it was made.
	local signs: { [Player]: { gui: BillboardGui, shows: string } } = {}
	local function clear(other: Player)
		local sign = signs[other]
		if sign then
			sign.gui:Destroy()
			signs[other] = nil
		end
	end
	Players.PlayerRemoving:Connect(clear)
	-- This runs after the avatar's own animations, so the arm wins over them.
	RunService.PreSimulation:Connect(function()
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local isPhone = camera.ViewportSize.Y < PHONE_HEIGHT
		for _, other in Players:GetPlayers() do
			local character = other.Character
			local found = character and character:FindFirstChild("Head")
			local head = if found and found:IsA("BasePart") then found else nil
			local have, places = other:GetAttribute("SquadHave"), other:GetAttribute("SquadSize")
			local isLooking = other:GetAttribute("LookingForGroup") == true
			if not isLooking or not character or not head or type(have) ~= "number" or type(places) ~= "number" then
				clear(other)
				continue
			end
			bend(character, "RightUpperArm", "RightShoulder", CFrame.Angles(0, 0, Emotes.RAISE))
			bend(character, "RightLowerArm", "RightElbow", CFrame.identity)
			local shows = `{have} {places} {isPhone}`
			local sign = signs[other]
			if not sign or sign.shows ~= shows then
				clear(other)
				sign = { gui = makeSign(have, places, isPhone), shows = shows }
				sign.gui.Parent = playerGui
				signs[other] = sign
			end
			-- Roblox swaps the head when the avatar loads.
			sign.gui.Adornee = head
			local up = camera.CFrame.UpVector
			local spot = camera:WorldToViewportPoint(head.Position + up * OVER_HEAD)
			-- Players see their own pilot from behind, in the middle of the screen, so their own sign may cover the hair
			-- and has to clear the match lines.
			local isOwn = other == player
			local low = if isOwn then 0 else HEAD_TOP
			local lowest = camera:WorldToViewportPoint(head.Position + up * low)
			local top = if isOwn then belowHud(playerGui) else GuiService:GetGuiInset().Y
			local height = sign.gui.Size.Y.Offset
			local above = SignPlace.above(spot.Y, lowest.Y, top, height)
			-- Hangs on the head, which is on screen even with the camera close.
			sign.gui.StudsOffset = Vector3.yAxis * low
			sign.gui.SizeOffset = Vector2.new(0, above / height + 0.5)
		end
	end)
end

return SquadSigns
