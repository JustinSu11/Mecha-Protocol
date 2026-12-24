--!strict
-- A player on foot asks to go to a stop in the hangar, to the dock of a friend or squadmate, or to their own dock if
-- they name none. It also tells each player's device whose docks they can go to.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HangarStops = require(script.Parent.Parent.HangarStops)

local QuickTravel = {}

local SHORTEST_GAP = 1
-- How often the list of friends and squadmates is brought up to date, in seconds.
local REFRESH_EVERY = 1

function QuickTravel.start(yard: Model)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "QuickTravel"
	-- The stops may not be loaded on a player's device, so it gets their names this way.
	ask:SetAttribute("Stops", table.concat(HangarStops.start(yard), "\n"))
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, name: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		if name == nil then
			HangarStops.goHome(player)
		elseif type(name) == "string" then
			HangarStops.go(player, name)
		elseif type(name) == "number" and name % 1 == 0 then
			HangarStops.visit(player, name)
		end
	end)
	task.spawn(function()
		while true do
			for _, player in Players:GetPlayers() do
				player:SetAttribute("Company", table.concat(HangarStops.company(player), ","))
			end
			task.wait(REFRESH_EVERY)
		end
	end)
end

return QuickTravel
