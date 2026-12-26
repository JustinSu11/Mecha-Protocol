--!strict
-- Every achievement, how far the player is and what it gives.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local UiText = require(Shared:WaitForChild("UiText"))
local BordersPage = require(script.Parent:WaitForChild("BordersPage"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local AchievementScreen = {}

local REFRESH_EVERY = 0.2
-- The most room the list takes from side to side.
local LIST_WIDE = 780
-- With the goal on one line, and where the reward sits then.
local ROW_HEIGHT, REWARD_AT, GOAL_LINE = 84, 47, 18

function AchievementScreen.start()
	local player = Players.LocalPlayer
	-- The same shape of window as the borders tab, so the close button and the tabs stay where they are.
	local menu = HangarMenu.create("Achievements", 0, true, true)
	-- The window fills the screen, but a goal as wide as a monitor is hard to read.
	menu.panel.AnchorPoint = Vector2.new(0.5, 0)
	menu.panel.Position = UDim2.fromScale(0.5, 0)
	menu.panel.BackgroundColor3 = Ui.colors.steel
	menu.panel.BackgroundTransparency = Ui.PANEL_FADE
	local column = menu.panel:FindFirstChildOfClass("UISizeConstraint")
	if column then
		column.MaxSize = Vector2.new(LIST_WIDE, math.huge)
	end
	local summary = Ui.card(menu.panel, 1)
	local rows: { [string]: Ui.Row } = {}
	local bars: { [string]: Ui.Bar } = {}
	local rewards: { [string]: TextLabel } = {}
	for order, item in Achievements.list do
		local row = Ui.row(menu.panel, 10 + order)
		row.button.AutoButtonColor = false
		-- Goals have to be readable in full, so long ones take more lines.
		row.detail.TextWrapped = true
		row.detail.TextTruncate = Enum.TextTruncate.None
		row.detail.TextYAlignment = Enum.TextYAlignment.Top
		local bar = Ui.bar(row.button, Ui.colors.meter)
		bar.frame.AnchorPoint = Vector2.new(0, 1)
		bar.frame.Position = UDim2.new(0, 12, 1, -8)
		bar.frame.Size = UDim2.new(1, -22, 0, 8)
		local reward = Ui.label(row.button, `Gives: {Achievements.describe(item)}`, 14, Ui.fonts.strong)
		-- Stops short of the percentage at the right.
		reward.Size = UDim2.new(1, -140, 0, 18)
		reward.TextColor3 = Ui.colors.scrap
		reward.TextWrapped = false
		reward.TextTruncate = Enum.TextTruncate.AtEnd
		rows[item.id] = row
		bars[item.id] = bar
		rewards[item.id] = reward
	end

	local function refresh()
		menu.update(true)
		if not menu.isShown() then
			return
		end
		local done = 0
		for _, item in Achievements.list do
			local value = player:GetAttribute(`Feat{item.feat}`)
			local count = math.min(if typeof(value) == "number" then value else 0, item.goal)
			local isDone = count == item.goal
			done += if isDone then 1 else 0
			local row = rows[item.id]
			Ui.fillRow(
				row,
				item.name,
				`{UiText.number(count)} of {UiText.number(item.goal)} {Achievements.FEATS[item.feat]}`,
				if isDone then "DONE" else `{math.floor(UiText.share(count, item.goal) * 100)}%`
			)
			local extra = math.max(0, math.ceil(row.detail.TextBounds.Y / TvScale.now()) - GOAL_LINE)
			row.button.Size = UDim2.new(1, 0, 0, ROW_HEIGHT + extra)
			rewards[item.id].Position = UDim2.fromOffset(12, REWARD_AT + extra)
			row.title.TextColor3 = if isDone then Ui.colors.good else Ui.colors.bone
			row.value.TextColor3 = if isDone then Ui.colors.good else Ui.colors.dim
			row.stripe.BackgroundColor3 = if isDone then Ui.colors.good else Ui.colors.line
			bars[item.id].set(UiText.share(count, item.goal))
		end
		summary.Text = `<b>{done} of {#Achievements.list}</b> done. Each one gives its reward once.`
	end
	local function open()
		menu.show()
		refresh()
	end
	-- The same name as on its button, with the achievements and the borders as its two tabs.
	local borders = BordersPage.create(open)
	BordersPage.tabs(menu, "Achievements", function()
		menu.hide()
		borders.open()
	end)
	menu.toggle.Activated:Connect(open)
	Pad.onBack(menu.close, function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		borders.update()
		task.wait(REFRESH_EVERY)
	end
end

return AchievementScreen
