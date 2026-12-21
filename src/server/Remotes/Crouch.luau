--!strict
-- A pilot tells the server when their mech on legs crouches or stands, so every player sees its legs bend. The pilot's
-- device moves the mech itself, as for all driving.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Crouch = {}

-- Crouching more often than this, in seconds, is ignored. Standing up always counts.
local SHORTEST_GAP = 0.05

-- `mechOf` says which mech a player is piloting.
function Crouch.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Crouch"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, on: unknown)
		if typeof(on) ~= "boolean" then
			return
		end
		local now = os.clock()
		if on and now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		local mech = mechOf(player)
		if mech then
			mech:SetAttribute("Crouching", (on and mech:GetAttribute("CanCrouch") == true) or nil)
		end
	end)
end

return Crouch
