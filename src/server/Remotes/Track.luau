--!strict
-- A client says the player opened a screen, so the funnels and the player's path through the game can count it, and what the
-- game is played with, such as a gamepad.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TrackingPlan = require(ReplicatedStorage.Shared.TrackingPlan)
local Funnels = require(script.Parent.Parent.Funnels)

local Track = {}

-- Nobody opens screens faster than this, so anything faster is dropped.
local SHORTEST_GAP = 0.5
-- Nor more than this many in a minute. Roblox takes about 20 events a minute for each player, and one client that floods
-- it would push out everyone's.
local MOST_A_MINUTE = 20

function Track.start()
	local opened = Instance.new("RemoteEvent")
	opened.Name = "ScreenOpened"
	opened.Parent = ReplicatedStorage
	local played = Instance.new("RemoteEvent")
	played.Name = "InputUsed"
	played.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	local minute: { [Player]: { start: number, count: number } } = {}
	local inputs: { [Player]: { [string]: boolean } } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], minute[player], inputs[player] = nil, nil, nil
	end)
	opened.OnServerEvent:Connect(function(player: Player, name: unknown)
		local now = os.clock()
		if
			type(name) ~= "string"
			or not table.find(TrackingPlan.screens, name)
			or now - (last[player] or 0) < SHORTEST_GAP
		then
			return
		end
		last[player] = now
		local current = minute[player]
		if not current or now - current.start >= 60 then
			current = { start = now, count = 0 }
			minute[player] = current
		end
		current.count += 1
		if current.count > MOST_A_MINUTE then
			return
		end
		Funnels.screen(player, name)
	end)
	played.OnServerEvent:Connect(function(player: Player, input: unknown)
		if type(input) ~= "string" or not table.find(TrackingPlan.inputs, input) then
			return
		end
		local known = inputs[player] or {}
		inputs[player] = known
		if not known[input] then
			known[input] = true
			Funnels.input(player, input)
		end
	end)
end

return Track
