--!strict
-- A client says the player opened a screen, so the funnels and the player's path through the game can count it, and what the
-- game is played with, such as a gamepad.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TrackingPlan = require(ReplicatedStorage.Shared.TrackingPlan)
local Funnels = require(script.Parent.Parent.Funnels)

local Track = {}

-- Nobody presses through the shop faster than this, in a second or in a minute, so anything more is dropped. There is no
-- pause to keep between two, because a player flipping through tabs is quick.
local MOST_A_SECOND = 10
local MOST_REPORTS = 60
-- Of those, how many screens also go out as ScreenOpened and on the player's path. Roblox takes about 20 events a minute
-- for each player, and one client that floods it would push out everyone's.
local MOST_SCREENS = 20
-- Each close lets another shop visit begin, with events of its own.
local MOST_CLOSES = 10

type Minute = { start: number, reports: number, screens: number, closes: number, second: number, now: number }

function Track.start()
	local opened = Instance.new("RemoteEvent")
	opened.Name = "ScreenOpened"
	opened.Parent = ReplicatedStorage
	local played = Instance.new("RemoteEvent")
	played.Name = "InputUsed"
	played.Parent = ReplicatedStorage
	local minute: { [Player]: Minute } = {}
	local inputs: { [Player]: { [string]: boolean } } = {}
	Players.PlayerRemoving:Connect(function(player)
		minute[player], inputs[player] = nil, nil
	end)
	-- `what` is nothing for an opened screen. Otherwise it says what `name` is: an "Item" looked at, a "Short" press, what
	-- opens the shop ("From"), or that the shop "Closed".
	opened.OnServerEvent:Connect(function(player: Player, name: unknown, what: unknown)
		if type(name) ~= "string" then
			return
		end
		local now = os.clock()
		local current = minute[player]
		if not current or now - current.start >= 60 then
			current = { start = now, reports = 0, screens = 0, closes = 0, second = now, now = 0 }
			minute[player] = current
		end
		if now - current.second >= 1 then
			current.second, current.now = now, 0
		end
		current.reports += 1
		current.now += 1
		if current.reports > MOST_REPORTS or current.now > MOST_A_SECOND then
			return
		end
		if what == nil then
			if table.find(TrackingPlan.screens, name) then
				current.screens += 1
				Funnels.screen(player, name, current.screens > MOST_SCREENS)
			end
		elseif what == "Item" then
			Funnels.item(player, name)
		elseif what == "Short" then
			Funnels.short(player, name)
		elseif what == "From" then
			if table.find(TrackingPlan.shopSources, name) then
				Funnels.shopOpener(player, name)
			end
		elseif what == "Closed" then
			current.closes += 1
			if current.closes <= MOST_CLOSES then
				Funnels.closedShop(player)
			end
		end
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
