--!strict
-- Getting into a mech at the rig, and leaving it again.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Parent.Docks)

local Rig = {}

-- Seconds between two leaves of one player, because each one builds the mech again for everyone.
local SHORTEST_GAP = 1

function Rig.start()
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		-- Docks checks that the rig belongs to this player.
		if prompt.Name == "PilotPrompt" then
			Docks.plugIn(player, prompt)
		end
	end)
	local leave = Instance.new("RemoteEvent")
	leave.Name = "LeaveMech"
	leave.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	local waiting: { [Player]: boolean } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], waiting[player] = nil, nil
	end)
	-- Getting in is never held back. A leave that comes too soon after another is answered late, not dropped.
	leave.OnServerEvent:Connect(function(player: Player)
		if waiting[player] or Docks.isDocked(player) then
			return
		end
		local early = (last[player] or -math.huge) + SHORTEST_GAP - os.clock()
		if early > 0 then
			local mech = Docks.piloted(player)
			waiting[player] = true
			task.wait(early)
			waiting[player] = nil
			-- A match or their death may have taken that mech away meanwhile.
			if Docks.piloted(player) ~= mech then
				return
			end
		end
		last[player] = os.clock()
		Docks.unplug(player)
	end)
end

return Rig
