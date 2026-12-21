--!strict
-- Pays the top players of a finished leaderboard week, and gives the best ones their title.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WeeklyRewards = require(ReplicatedStorage.Shared.WeeklyRewards)
local PlayerData = require(script.Parent.PlayerData)
local Showcase = require(script.Parent.Showcase)

local WeeklyPayout = {}

-- Also looks again for players who stay through the reset, and after a failure.
local CHECK_EVERY = 300

-- The player's HUD shows it until they had time to read it. Two weeks can be paid at once.
local function tell(player: Player, news: string)
	local before = player:GetAttribute("WeekNews")
	player:SetAttribute("WeekNews", if typeof(before) == "string" then `{before}\n{news}` else news)
end

-- Throws when a data store call fails. Weeks that weren't reached stay unpaid, so the next check tries them again.
local function check(player: Player)
	local save = PlayerData.wait(player)
	if not save then
		return
	end
	local last = WeeklyRewards.lastWeek(os.time())
	if save.paidWeek < last then
		for _, week in WeeklyRewards.due(save.paidWeek, Showcase.scoredWeeks(player.UserId), last) do
			local place = Showcase.placeIn(week, player.UserId)
			local reward = if place then WeeklyRewards.forPlace(place) else nil
			if PlayerData.payWeek(player, week, reward) and place and reward then
				tell(player, WeeklyRewards.describe(place, reward))
			end
		end
	end
	local place = Showcase.placeIn(last, player.UserId)
	player:SetAttribute("WeeklyTitle", (place and WeeklyRewards.hasTitle(place)) or nil)
	PlayerData.showTitle(player)
end

local function tryCheck(player: Player)
	local ok, problem = pcall(check, player)
	if not ok then
		warn(`Couldn't look up {player.UserId}'s weekly reward: {problem}`)
	end
end

function WeeklyPayout.start()
	Players.PlayerAdded:Connect(tryCheck)
	for _, player in Players:GetPlayers() do
		task.spawn(tryCheck, player)
	end
	task.spawn(function()
		while true do
			task.wait(CHECK_EVERY)
			for _, player in Players:GetPlayers() do
				tryCheck(player)
			end
		end
	end)
end

return WeeklyPayout
