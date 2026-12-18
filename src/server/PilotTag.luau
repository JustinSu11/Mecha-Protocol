--!strict
-- The text over a pilot's head: which clone they are, and their title if they have one.
local Players = game:GetService("Players")

local PilotTag = {}

local TAG = "PilotTag"

local function addLabel(head: Instance): TextLabel
	local gui = Instance.new("BillboardGui")
	gui.Name = TAG
	gui.Size = UDim2.fromOffset(200, 44)
	gui.StudsOffset = Vector3.new(0, 3, 0)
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

local function refresh(player: Player)
	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	local clone, title = player:GetAttribute("Clone"), player:GetAttribute("Title")
	-- The clone number arrives with the player's save.
	if not head or typeof(clone) ~= "number" then
		return
	end
	local tag = head:FindFirstChild(TAG)
	local found = tag and tag:FindFirstChild("Label")
	local label = if found and found:IsA("TextLabel") then found else addLabel(head)
	local above = if typeof(title) == "string" then `<font color="#F0BE28">{title}</font>\n` else ""
	label.Text = `{above}Clone #{clone}`
end

function PilotTag.start()
	local function join(player: Player)
		player:GetAttributeChangedSignal("Clone"):Connect(function()
			refresh(player)
		end)
		player:GetAttributeChangedSignal("Title"):Connect(function()
			refresh(player)
		end)
		player.CharacterAdded:Connect(function(character)
			character:WaitForChild("Head", 10)
			refresh(player)
		end)
		refresh(player)
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		join(player)
	end
end

return PilotTag
