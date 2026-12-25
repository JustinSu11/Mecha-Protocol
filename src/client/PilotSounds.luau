--!strict
-- What only the pilot hears about the fight: the squad spotted an enemy. When their mech hits something, wins a kill or
-- is close to exploding is in `FightFeedback`. A hit on it and a lost part sound the same as on any other mech.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Spotting = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Spotting"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))

local PilotSounds = {}

function PilotSounds.start()
	local name = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local function isFighting(): boolean
		local mech = mechs:FindFirstChild(name)
		return mech ~= nil and mech:GetAttribute("Armed") == true
	end

	local spotted: { [string]: true } = {}
	local remote = ReplicatedStorage:WaitForChild("Tags", math.huge)
	assert(remote and remote:IsA("RemoteEvent"), "Tags is a RemoteEvent")
	remote.OnClientEvent:Connect(function(tags: { Spotting.Tag })
		local nowSpotted: { [string]: true } = {}
		local isNew = false
		for _, tag in tags do
			if not tag.isFriend then
				nowSpotted[tag.id] = true
				isNew = isNew or not spotted[tag.id]
			end
		end
		spotted = nowSpotted
		-- Whoever watches from a seat sees the tags of the mech they watch, but it isn't their fight.
		if isNew and isFighting() then
			GameSounds.play("Spotted")
		end
	end)
end

return PilotSounds
