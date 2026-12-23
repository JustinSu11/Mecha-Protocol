--!strict
-- The places in the hangar a player on foot can go to at once.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GetawayLink = require(script.Parent:WaitForChild("GetawayLink"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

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
		menu.update(player:GetAttribute("Watching") == nil and player:GetAttribute("Riding") == nil)
	end
	local function add(text: string, detail: string, order: number, stop: string?): Ui.Row
		local row = Ui.row(menu.panel, order)
		Ui.fillRow(row, text, detail, "GO")
		row.value.TextColor3 = Ui.colors.rust
		row.button.Activated:Connect(function()
			menu.hide()
			refresh()
			ask:FireServer(stop)
		end)
		return row
	end

	Pad.onBack(menu.close, function()
		menu.hide()
		refresh()
	end)
	local home = add("My dock", "Your mech, your rig and the builder", 2)
	home.stripe.BackgroundColor3 = Ui.colors.rust
	local names = ask:GetAttribute("Stops")
	if typeof(names) == "string" and names ~= "" then
		Ui.section(menu.panel, "Around the hangar", 3)
		for index, name in string.split(names, "\n") do
			add(name, "", 3 + index, name)
		end
	end
	local party = Ui.row(menu.panel, 1)
	party.stripe.BackgroundColor3 = Ui.colors.rust
	party.button.Activated:Connect(function()
		menu.hide()
		GetawayLink.ask("HopOn")
	end)
	menu.toggle.Activated:Connect(function()
		menu.show()
		refresh()
	end)
	while true do
		local ride = GetawayLink.ride()
		party.button.Visible = ride ~= nil
		if ride then
			Ui.fillRow(party, "The party train", `Ride along with {ride.owner}`, "HOP ON")
			party.value.TextColor3 = Ui.colors.rust
		end
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return TravelScreen
