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
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local StoreScreen = {}

local REFRESH_EVERY = 0.2
local HIGHEST_GRADE = 6

local function price(amount: number?): string
	return if amount then UiText.number(amount) else "-"
end

-- What a part does, in a few numbers.
local function describe(part: Parts.Part): string
	local facts = { `Power {part.power}`, `Health {part.health}` }
	local gun = part.gun
	if gun then
		table.insert(facts, `Damage {gun.damage}`)
		table.insert(facts, `Range {gun.range}`)
	end
	if part.speed then
		table.insert(facts, `Speed {part.speed}`)
	end
	if part.shield then
		table.insert(facts, `Shield {part.shield}`)
	end
	return table.concat(facts, "   ")
end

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
	local info, infoCard = Ui.card(panel, 2)
	local buyButton = Ui.button(panel, "", 3)
	Ui.tint(buyButton, "Hot")
	local sellButton = Ui.button(panel, "", 4)
	local gradeTitle = Ui.section(panel, "Grade", 5)
	local gradeGrid = Ui.grid(panel, HIGHEST_GRADE, 3, 6)
	local gradeButtons: { TextButton } = {}
	local partsTitle = Ui.section(panel, "Parts", 7)
	local rows: { [string]: Ui.Row } = {}

	local function refresh()
		local id = picked
		local part = id and Parts.list[id]
		if id and part then
			local hex = Grades.colors[part.grade]
			local passive = Passives.of(id)
			local lines = {
				`<font size="22">{UiText.colored(UiText.escape(part.name), hex)}</font>`,
				UiText.colored(`{Grades.names[part.grade]}-Grade {string.lower(part.kind)}`, hex),
				describe(part),
			}
			if passive then
				table.insert(lines, `<b>{passive.name}:</b> {UiText.escape(passive.text)}`)
			end
			table.insert(lines, `You have {have}, {spare} spare`)
			if message ~= "" then
				table.insert(lines, `<b>{message}</b>`)
			end
			info.Text = table.concat(lines, "\n")
			buyButton.Text = `BUY FOR {price(PartPrices.buy(id))} SCRAP`
			sellButton.Text = `SELL A SPARE FOR {price(PartPrices.sell(id))} SCRAP`
		end
		menu.close.Text = if id then "BACK" else "CLOSE"
		infoCard.Visible = id ~= nil
		buyButton.Visible = id ~= nil
		sellButton.Visible = id ~= nil and spare > 0
		gradeTitle.Visible = id == nil
		gradeGrid.Visible = id == nil
		partsTitle.Visible = id == nil
		partsTitle.Text = string.upper(`{Grades.names[grade]}-Grade parts`)
		for at, chip in gradeButtons do
			local color = Ui.gradeColor(at)
			chip.BackgroundColor3 = if at == grade then color else Ui.colors.plate
			chip.TextColor3 = if at == grade then Ui.colors.ink else color
		end
		for job, row in rows do
			local rowId = Grades.names[grade] .. job
			local listed = Parts.list[rowId]
			row.button.Visible = id == nil
			row.stripe.BackgroundColor3 = Ui.gradeColor(grade)
			Ui.fillRow(row, listed.name, `{listed.kind}, Power {listed.power}`, price(PartPrices.buy(rowId)))
		end
		local crates = 0
		for crate in Crates.list do
			local count = player:GetAttribute(`{crate}Crates`)
			crates += if typeof(count) == "number" then count else 0
		end
		menu.toggle.Text = if crates > 0 then `SHOP ({crates} TO OPEN)` else "SHOP"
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
			message = if action == "buy" then "Bought one." elseif action == "sell" then "Sold one." else ""
		else
			message = "That didn't work. Check your Scrap and try again."
		end
		refresh()
	end

	for at = 1, HIGHEST_GRADE do
		local chip = Ui.button(gradeGrid, string.upper(Grades.names[at]), at)
		chip.TextSize = 14
		gradeButtons[at] = chip
		chip.Activated:Connect(function()
			grade = at
			refresh()
		end)
	end
	for order, job in jobs do
		local row = Ui.row(panel, 10 + order)
		rows[job] = row
		row.button.Activated:Connect(function()
			local id = Grades.names[grade] .. job
			picked = id
			have, spare, message = 0, 0, ""
			panel.CanvasPosition = Vector2.zero
			ask("look", id)
		end)
	end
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
	menu.close.Activated:Connect(function()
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
