--!strict
-- A plain list of every achievement, how far the player is and what it gives.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Achievements"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local AchievementScreen = {}

local REFRESH_EVERY = 0.2

function AchievementScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Achievements", -1)
	local close = HangarMenu.button(menu.panel, "Close", 1)
	local rows: { [string]: TextButton } = {}
	for order, item in Achievements.list do
		local row = HangarMenu.button(menu.panel, "", 10 + order)
		row.AutoButtonColor = false
		row.TextSize = 14
		row.Size = UDim2.new(1, 0, 0, 66)
		rows[item.id] = row
	end

	local function refresh()
		menu.update(true)
		if not menu.panel.Visible then
			return
		end
		for _, item in Achievements.list do
			local value = player:GetAttribute(`Feat{item.feat}`)
			local count = math.min(if typeof(value) == "number" then value else 0, item.goal)
			local row = rows[item.id]
			row.Text = `{item.name}: {Achievements.describe(item)}\n`
				.. `{count} of {item.goal} {Achievements.FEATS[item.feat]}`
			row.BackgroundColor3 = if count == item.goal then HangarMenu.PICKED else HangarMenu.DARK
		end
	end
	menu.toggle.Activated:Connect(function()
		menu.show()
		refresh()
	end)
	close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return AchievementScreen
