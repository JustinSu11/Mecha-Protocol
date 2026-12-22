--!strict
-- The text over a pilot's head: their name and which clone they are, with their title and clan tag if they have them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PilotTagText = require(ReplicatedStorage.Shared.PilotTagText)

local PilotTag = {}

local TAG = "PilotTag"

local function addLabel(head: Instance): TextLabel
	local gui = Instance.new("BillboardGui")
	gui.Name = TAG
	gui.Size = UDim2.fromOffset(PilotTagText.WIDTH, PilotTagText.HEIGHT)
	gui.StudsOffset = Vector3.new(0, 3, 0)
	-- Keeps the text clear of a spectator's headset from any distance.
	gui.SizeOffset = Vector2.new(0, 1.15)
	gui.MaxDistance = 100
	local label = Instance.new("TextLabel")
	label.Name = "Label"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.RichText = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.TextSize = 16
	label.TextYAlignment = Enum.TextYAlignment.Bottom
	label.Parent = gui
	gui.Parent = head
	return label
end

-- Writes the tag over a head. Roblox's own name label is turned off, or the name would show twice.
function PilotTag.show(head: Instance, name: string, clone: number?, title: string?, clan: string?, about: string?)
	local tag = head:FindFirstChild(TAG)
	local found = tag and tag:FindFirstChild("Label")
	local label = if found and found:IsA("TextLabel") then found else addLabel(head)
	label.Text = PilotTagText.write(name, clone, title, clan, about)
	local humanoid = head.Parent and head.Parent:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	end
end

local function refresh(player: Player)
	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	local clone, title, clan =
		player:GetAttribute("Clone"), player:GetAttribute("Title"), player:GetAttribute("ClanTag")
	if not head then
		return
	end
	local about = player:GetAttribute("LookingAbout")
	PilotTag.show(
		head,
		player.DisplayName,
		-- It arrives with the player's save.
		if typeof(clone) == "number" then clone else nil,
		if typeof(title) == "string" then title else nil,
		if typeof(clan) == "string" and clan ~= "" then clan else nil,
		if typeof(about) == "string" then about else nil
	)
end

-- Roblox swaps the head for another one when the player's avatar loads, and the tag goes with the old one.
local function watchHead(player: Player, character: Model)
	local function check(child: Instance)
		if child.Name == "Head" then
			task.defer(refresh, player)
		end
	end
	character.ChildAdded:Connect(check)
	character.ChildRemoved:Connect(check)
	refresh(player)
end

function PilotTag.start()
	local function join(player: Player)
		player:GetAttributeChangedSignal("Clone"):Connect(function()
			refresh(player)
		end)
		for _, name in { "Title", "ClanTag", "LookingAbout" } do
			player:GetAttributeChangedSignal(name):Connect(function()
				refresh(player)
			end)
		end
		player.CharacterAdded:Connect(function(character)
			watchHead(player, character)
		end)
		if player.Character then
			watchHead(player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		join(player)
	end
end

return PilotTag
