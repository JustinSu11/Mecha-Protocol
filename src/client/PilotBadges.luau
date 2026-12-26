--!strict
-- A pilot's level in its border beside their name over their head, in the hangar and the yard. The words are the
-- server's (PilotTag). Over mechs in a fight nothing changes, because Justin wants few marks there.
local Players = game:GetService("Players")
local LevelBadge = require(script.Parent:WaitForChild("LevelBadge"))
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Levels = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Levels"))

local PilotBadges = {}

local REFRESH_EVERY = 0.5
-- The badge's size and its gap to the words, in pixels.
local SIZE, GAP = 40, 6
-- How far the border's picture reaches past the badge on each side. It stays inside the tag.
local REACH = math.ceil(SIZE * (LevelBadge.PICTURE - 1) / 2)

function PilotBadges.start()
	type Worn = { gui: BillboardGui, badge: LevelBadge.Badge }
	local worn: { [Player]: Worn } = {}
	Players.PlayerRemoving:Connect(function(player)
		worn[player] = nil
	end)
	local function update(player: Player)
		local character = player.Character
		local head = character and character:FindFirstChild("Head")
		local gui = head and head:FindFirstChild("PilotTag")
		local label = gui and gui:FindFirstChild("Label")
		local xp = player:GetAttribute("XP")
		if not (gui and gui:IsA("BillboardGui") and label and label:IsA("TextLabel")) or type(xp) ~= "number" then
			return
		end
		local one = worn[player]
		-- A new pilot has a new tag.
		if not one or one.gui ~= gui then
			one = { gui = gui, badge = LevelBadge.create(gui, SIZE) }
			one.badge.frame.AnchorPoint = Vector2.new(1, 1)
			worn[player] = one
		end
		one.badge.show(Levels.at(xp))
		-- Left of the widest line, level with the name and the clone number.
		local left = math.max(-label.TextBounds.X / 2 - GAP - REACH, SIZE + REACH - gui.Size.X.Offset / 2)
		one.badge.frame.Position = UDim2.new(0.5, left, 1, -REACH)
	end
	while true do
		for _, player in Players:GetPlayers() do
			update(player)
		end
		task.wait(REFRESH_EVERY)
	end
end

return PilotBadges
