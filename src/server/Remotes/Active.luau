--!strict
-- A client says its player is still there, so the time they play keeps counting.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PlayTime = require(script.Parent.Parent.PlayTime)

local Active = {}

function Active.start()
	local event = Instance.new("RemoteEvent")
	event.Name = "Active"
	event.Parent = ReplicatedStorage
	-- It only notes the time, so sending it often gains nothing.
	event.OnServerEvent:Connect(function(player: Player)
		PlayTime.seen(player)
	end)
end

return Active
