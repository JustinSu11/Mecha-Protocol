--!strict
-- Pays the top players of a finished leaderboard week, and shows the title of the best ones over their heads.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WeeklyRewards = require(ReplicatedStorage.Shared.WeeklyRewards)
local PlayerData = require(script.Parent.PlayerData)
local Showcase = require(script.Parent.Showcase)

local WeeklyPayout = {}

-- Also looks again for players who stay through the reset, and after a failure.
local CHECK_EVERY = 300
local NEWS_FOR = 180
local TAG = "TitleTag"

local function showTitle(player: Player)
	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	if not head then
		return
	end
	local tag = head:FindFirstChild(TAG)
	local title = player:GetAttribute("Title")
	if typeof(title) ~= "string" then
		if tag then
			tag:Destroy()
		end
		return
	end
	if tag then
		return
	end
	local gui = Instance.new("BillboardGui")
	gui.Name = TAG
	gui.Size = UDim2.fromOffset(200, 24)
	gui.StudsOffset = Vector3.new(0, 3, 0)
	gui.MaxDistance = 100
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextColor3 = Color3.fromRGB(240, 190, 40)
	label.TextStrokeTransparency = 0
	label.TextSize = 16
	label.Text = title
	label.Parent = gui
	gui.Parent = head
end

local function tell(player: Player, news: string)
	player:SetAttribute("WeekNews", news)
	task.delay(NEWS_FOR, function()
		if player:GetAttribute("WeekNews") == news then
			player:SetAttribute("WeekNews", nil)
		end
	end)
end

-- Throws when a data store call fails. Weeks that weren't reached stay unpaid, so the next check tries them again.
local function check(player: Player)
	local save = PlayerData.wait(player)
	if not save then
		return
	end
	local last = WeeklyRewards.lastWeek(os.time())
	if save.paidWeek < last then
		for _, week in WeeklyRewards.due(save.paidWeek, Showcase.lastScored(player.UserId), last) do
			local place = Showcase.placeIn(week, player.UserId)
			local reward = if place then WeeklyRewards.forPlace(place) else nil
			if PlayerData.payWeek(player, week, reward) and place and reward then
				tell(player, WeeklyRewards.describe(place, reward))
			end
		end
	end
	local place = Showcase.placeIn(last, player.UserId)
	player:SetAttribute("Title", if place and WeeklyRewards.hasTitle(place) then WeeklyRewards.TITLE else nil)
	showTitle(player)
end

local function tryCheck(player: Player)
	local ok, problem = pcall(check, player)
	if not ok then
		warn(`Couldn't look up {player.UserId}'s weekly reward: {problem}`)
	end
end

function WeeklyPayout.start()
	local function join(player: Player)
		player.CharacterAdded:Connect(function(character)
			character:WaitForChild("Head", 10)
			showTitle(player)
		end)
		tryCheck(player)
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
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
