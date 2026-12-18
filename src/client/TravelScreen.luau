--!strict
-- A plain list of places in the hangar a player on foot can go to at once.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local TravelScreen = {}

local REFRESH_EVERY = 0.2

function TravelScreen.start()
	local ask = assert(ReplicatedStorage:WaitForChild("QuickTravel", math.huge))
	if not ask:IsA("RemoteEvent") then
		return
	end
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Travel", -2)
	local function refresh()
		-- Spectators leave their seat first.
		menu.update(player:GetAttribute("Watching") == nil)
	end
	local function add(text: string, order: number, stop: string?)
		HangarMenu.button(menu.panel, text, order).Activated:Connect(function()
			menu.hide()
			refresh()
			ask:FireServer(stop)
		end)
	end

	HangarMenu.button(menu.panel, "Close", 1).Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	add("My dock", 2)
	local names = ask:GetAttribute("Stops")
	if typeof(names) == "string" and names ~= "" then
		for index, name in string.split(names, "\n") do
			add(name, 2 + index, name)
		end
	end
	menu.toggle.Activated:Connect(function()
		menu.show()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return TravelScreen
