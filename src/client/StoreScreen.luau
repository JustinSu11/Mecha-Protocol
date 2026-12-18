--!strict
-- The shop's Parts tab, and the button that opens the shop. Pick a grade, then a part, then buy or sell it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Parts = require(Shared:WaitForChild("Parts"))
local Passives = require(Shared:WaitForChild("Passives"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local StoreScreen = {}

local REFRESH_EVERY = 0.2
local HIGHEST_GRADE = 6

function StoreScreen.start()
	local player = Players.LocalPlayer
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	if not trade:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Shop", 0)
	local panel = menu.panel

	local jobs: { string } = {}
	for job in Grades.parts do
		table.insert(jobs, job)
	end
	table.sort(jobs)

	local grade = 1
	local picked: string? = nil
	local have, spare = 0, 0
	local message = ""
	local busy = false
	local close = HangarMenu.button(panel, "Close", 1)
	local info = HangarMenu.button(panel, "", 2)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y
	local buyButton = HangarMenu.button(panel, "", 3)
	local sellButton = HangarMenu.button(panel, "", 4)
	local gradeButton = HangarMenu.button(panel, "", 5)
	local rows: { [string]: TextButton } = {}

	local function refresh()
		local id = picked
		local part = id and Parts.list[id]
		info.Text = "Pick a part to buy or sell."
		if id and part then
			local passive = Passives.of(id)
			local effect = if passive then `\n{passive.name}: {passive.text}` else ""
			info.Text = `{part.name}, Power {part.power}{effect}\nYou have {have}, {spare} spare\n{message}`
			buyButton.Text = `Buy for {PartPrices.buy(id)} Scrap`
			sellButton.Text = `Sell a spare for {PartPrices.sell(id)} Scrap`
		end
		close.Text = if id then "Back" else "Close"
		buyButton.Visible = id ~= nil
		sellButton.Visible = id ~= nil and spare > 0
		gradeButton.Visible = id == nil
		gradeButton.Text = `{Grades.names[grade]}-Grade (tap for the next grade)`
		gradeButton.BackgroundColor3 = HangarMenu.PICKED
		for job, row in rows do
			local rowId = Grades.names[grade] .. job
			row.Visible = id == nil
			row.Text = `{Parts.list[rowId].name}: {PartPrices.buy(rowId)} Scrap`
		end
		local crates = 0
		for crate in Crates.list do
			local count = player:GetAttribute(`{crate}Crates`)
			crates += if typeof(count) == "number" then count else 0
		end
		menu.toggle.Text = if crates > 0 then `Shop ({crates} to open)` else "Shop"
		menu.update(true, true)
	end

	local function ask(action: string, id: string)
		if busy then
			return
		end
		busy = true
		local sent, worked, nowHave, nowSpare = pcall(function()
			return trade:InvokeServer(action, id)
		end)
		busy = false
		if sent and worked == true and type(nowHave) == "number" and type(nowSpare) == "number" then
			have, spare = nowHave, nowSpare
			message = if action == "buy" then "Bought one" elseif action == "sell" then "Sold one" else ""
		else
			message = "That didn't work. Check your Scrap and try again."
		end
		refresh()
	end

	for order, job in jobs do
		local row = HangarMenu.button(panel, "", 10 + order)
		rows[job] = row
		row.Activated:Connect(function()
			local id = Grades.names[grade] .. job
			picked = id
			have, spare, message = 0, 0, ""
			panel.CanvasPosition = Vector2.zero
			ask("look", id)
		end)
	end
	gradeButton.Activated:Connect(function()
		grade = grade % HIGHEST_GRADE + 1
		refresh()
	end)
	buyButton.Activated:Connect(function()
		if picked then
			ask("buy", picked)
		end
	end)
	sellButton.Activated:Connect(function()
		if picked then
			ask("sell", picked)
		end
	end)
	local function open()
		menu.show()
		refresh()
	end
	menu.toggle.Activated:Connect(open)
	HangarMenu.addTab(menu, "Parts", open)
	close.Activated:Connect(function()
		if picked then
			picked = nil
		else
			menu.hide()
		end
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return StoreScreen
