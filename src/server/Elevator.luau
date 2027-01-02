--!strict
-- The walk-in elevator to the modes that are separate places. There are none since Teams took over from Duo and Trio.
-- Everyone inside when the doors shut travels together.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local TeleportService = game:GetService("TeleportService")
local TweenService = game:GetService("TweenService")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local Bounds = require(script.Parent.Bounds)
local Docks = require(script.Parent.Docks)
local Squads = require(script.Parent.Squads)

local Elevator = {}

type Door = { part: BasePart, shut: CFrame, open: CFrame }
type Cab = { zone: BasePart, doors: { Door }, sign: TextLabel, prompts: { ProximityPrompt } }

-- Seconds others have to step in or out after someone picks a level.
local BOARDING = 10
local DOOR_TIME = 1.5
-- Seconds Roblox gets to move everyone before the doors open again.
local TRAVEL_TIME = 15
local KEYS = { Enum.KeyCode.E, Enum.KeyCode.F }
local GAMEPAD_KEYS = { Enum.KeyCode.ButtonX, Enum.KeyCode.ButtonY }
local PICK = "Pick a level"

local cab: Cab? = nil
local riding = false

-- Only players on foot can ride, because their mech stays in its dock.
local function isAboard(player: Player, zone: BasePart): boolean
	local character = player.Character
	if not character or not Docks.isDocked(player) then
		return false
	end
	local at = zone.CFrame:PointToObjectSpace(character:GetPivot().Position)
	return Bounds.contains({ at.X, at.Y, at.Z }, { zone.Size.X, zone.Size.Y, zone.Size.Z })
end

local function riders(zone: BasePart): { Player }
	local aboard: { Player } = {}
	for _, player in Players:GetPlayers() do
		if isAboard(player, zone) then
			table.insert(aboard, player)
		end
	end
	return aboard
end

local function moveDoors(doors: { Door }, open: boolean)
	for _, door in doors do
		local goal = { CFrame = if open then door.open else door.shut }
		TweenService:Create(door.part, TweenInfo.new(DOOR_TIME), goal):Play()
	end
	task.wait(DOOR_TIME)
end

-- Sends each party to one server together. Returns whether Roblox accepted at least one of them.
function Elevator.send(placeId: number, squadSize: number, aboard: { Player }): boolean
	local accepted = false
	for _, party in Squads.parties(aboard, squadSize) do
		local ids: { number } = {}
		for _, player in party do
			table.insert(ids, player.UserId)
		end
		local options = Instance.new("TeleportOptions")
		options:SetTeleportData({ party = ids })
		local ok, problem = pcall(function()
			TeleportService:TeleportAsync(placeId, party, options)
		end)
		if ok then
			accepted = true
		else
			warn(`The elevator couldn't send a party: {problem}`)
		end
	end
	return accepted
end

-- Starts a ride if the player stands in the cab and nobody else started one.
function Elevator.ride(player: Player, name: string)
	local current = cab
	local level = GameConfig.Levels[name]
	if not current or not level or riding or not isAboard(player, current.zone) then
		return
	end
	riding = true
	for _, prompt in current.prompts do
		prompt.Enabled = false
	end
	for left = BOARDING, 1, -1 do
		current.sign.Text = `Going to {name} in {left}`
		task.wait(1)
	end
	current.sign.Text = `Going to {name}`
	moveDoors(current.doors, false)
	local aboard = riders(current.zone)
	if #aboard > 0 then
		-- Studio has no place to go to, so a ride there always ends in the message below.
		if Elevator.send(level.placeId or 0, level.squadSize, aboard) then
			task.wait(TRAVEL_TIME)
		end
	end
	local stuck = #riders(current.zone) > 0
	current.sign.Text = if stuck then `Couldn't reach {name}. Try again` else PICK
	moveDoors(current.doors, true)
	for _, prompt in current.prompts do
		prompt.Enabled = true
	end
	riding = false
end

local function addSign(zone: BasePart): TextLabel
	local gui = Instance.new("BillboardGui")
	gui.Name = "ElevatorSign"
	gui.Size = UDim2.fromOffset(240, 40)
	gui.StudsOffsetWorldSpace = Vector3.new(0, zone.Size.Y / 2, 0)
	gui.MaxDistance = 80
	gui.AlwaysOnTop = true
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundColor3 = Color3.fromRGB(25, 25, 30)
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Font = Enum.Font.GothamBold
	label.TextSize = 16
	label.Parent = gui
	gui.Parent = zone
	return label
end

-- `here` is this server's level. Maps without an elevator are fine.
function Elevator.start(yard: Model, here: string)
	local model = yard:FindFirstChild("Elevator")
	if not model then
		return
	end
	local zone = model:FindFirstChild("BoardingZone", true)
	local left, right = model:FindFirstChild("LeftDoor", true), model:FindFirstChild("RightDoor", true)
	if not (zone and zone:IsA("BasePart") and left and left:IsA("BasePart") and right and right:IsA("BasePart")) then
		warn("SoloYard.Elevator needs the parts BoardingZone, LeftDoor and RightDoor")
		return
	end

	local names: { string } = {}
	for name, level in GameConfig.Levels do
		-- Those in this same place are picked beside FIGHT.
		if name ~= here and level.placeId and level.placeId ~= GameConfig.Levels[here].placeId then
			table.insert(names, name)
		end
	end
	table.sort(names)
	local prompts: { ProximityPrompt } = {}
	for index, name in names do
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "ElevatorPrompt"
		prompt.Style = Enum.ProximityPromptStyle.Custom
		prompt.ActionText = name
		prompt.ObjectText = "Elevator"
		prompt.KeyboardKeyCode = KEYS[index]
		prompt.GamepadKeyCode = GAMEPAD_KEYS[index]
		prompt.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
		-- One above the other, around the middle.
		prompt.UIOffset = Vector2.new(0, (index - (#names + 1) / 2) * 80)
		prompt.MaxActivationDistance = zone.Size.Magnitude / 2
		prompt.RequiresLineOfSight = false
		prompt:SetAttribute("Level", name)
		prompt.Parent = zone
		table.insert(prompts, prompt)
	end

	-- The doors are placed shut, side by side. Each slides away from the other by its own width.
	local apart = left.Position - right.Position
	local doors: { Door } = {
		{ part = left, shut = left.CFrame, open = left.CFrame + apart },
		{ part = right, shut = right.CFrame, open = right.CFrame - apart },
	}
	for _, door in doors do
		door.part.CFrame = door.open
	end
	local sign = addSign(zone)
	sign.Text = if #names > 0 then PICK else "Out of order"
	cab = { zone = zone, doors = doors, sign = sign, prompts = prompts }
end

return Elevator
