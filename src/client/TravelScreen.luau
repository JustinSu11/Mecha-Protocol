--!strict
-- The places in the hangar a player on foot can go to at once.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Visits = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Visits"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local TravelScreen = {}

local REFRESH_EVERY = 0.2

function TravelScreen.start()
	-- The friends and squadmates here, one row each, and who each row is for.
	local heading: TextLabel
	local people: { Ui.Row }, ids: { number } = {}, {}
	local ask = assert(ReplicatedStorage:WaitForChild("QuickTravel", math.huge))
	if not ask:IsA("RemoteEvent") then
		return
	end
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Travel", -2)
	local function refresh()
		-- Spectators leave their seat first.
		menu.update(player:GetAttribute("Watching") == nil)
		local company = player:GetAttribute("Company")
		local shown = 0
		for _, id in if type(company) == "string" then string.split(company, ",") else {} do
			local other = Players:GetPlayerByUserId(tonumber(id) or 0)
			local row = people[shown + 1]
			if other and row then
				shown += 1
				ids[shown] = other.UserId
				Ui.fillRow(row, other.DisplayName, "Go to their dock", "GO")
			end
		end
		for index, row in people do
			row.button.Visible = index <= shown
		end
		heading.Visible = shown > 0
	end
	-- `where` is read when the row is pressed, because the person in a row can change.
	local function add(text: string, detail: string, order: number, where: () -> (string | number)?): Ui.Row
		local row = Ui.row(menu.panel, order)
		Ui.fillRow(row, text, detail, "GO")
		row.value.TextColor3 = Ui.colors.rust
		row.button.Activated:Connect(function()
			local to = where()
			menu.hide()
			refresh()
			ask:FireServer(to)
			GameSounds.play("Travel")
		end)
		return row
	end

	Pad.onBack(menu.close, function()
		menu.hide()
		refresh()
	end)
	local home = add("My dock", "Your mech, your rig and the builder", 2, function()
		return nil
	end)
	home.stripe.BackgroundColor3 = Ui.colors.rust
	heading = Ui.section(menu.panel, "Friends and squad", 3)
	for index = 1, Visits.MOST do
		people[index] = add("", "", 3 + index, function()
			return ids[index]
		end)
	end
	local names = ask:GetAttribute("Stops")
	if typeof(names) == "string" and names ~= "" then
		Ui.section(menu.panel, "Around the hangar", 4 + Visits.MOST)
		for index, name in string.split(names, "\n") do
			add(name, "", 4 + Visits.MOST + index, function()
				return name
			end)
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
