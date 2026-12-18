--!strict
-- The shop's Parts tab, and the button that opens the shop. Pick a grade, then a part's card, then buy or sell it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Parts = require(Shared:WaitForChild("Parts"))
local StatBars = require(Shared:WaitForChild("StatBars"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local StoreScreen = {}

local REFRESH_EVERY = 0.2
local HIGHEST_GRADE = 6
-- The types the cards can be cut down to. A chip for all of them comes first.
local KINDS: { Parts.Kind } = { "Cpu", "Structure", "Movement", "Joint", "Arm", "Weapon", "Utility" }
-- How tall the picked part's 3D window is, and how fast it turns, in radians a second.
local VIEW_HEIGHT, TURN_SPEED = 190, 0.6

local function price(amount: number?): string
	return if amount then UiText.number(amount) else "-"
end

function StoreScreen.start()
	local player = Players.LocalPlayer
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	if not trade:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Shop", 0, true)
	local panel = menu.panel

	local jobs: { string } = {}
	for job in Grades.parts do
		table.insert(jobs, job)
	end
	table.sort(jobs)

	local grade = 1
	local kind: Parts.Kind? = nil
	local picked: string? = nil
	local have, spare = 0, 0
	local message = ""
	local busy = false
	-- The picked part's page.
	local view = Ui.view(panel)
	view.Size = UDim2.new(1, 0, 0, VIEW_HEIGHT)
	view.LayoutOrder = 1
	Ui.stroke(view)
	local info, infoCard = Ui.card(panel, 2)
	local stats: { Ui.Stat } = {}
	for at = 1, StatBars.MOST do
		stats[at] = Ui.stat(panel, 2 + at)
	end
	local buyButton = Ui.button(panel, "", 20)
	buyButton.Size = UDim2.new(1, 0, 0, 48)
	Ui.tint(buyButton, "Hot")
	local sellButton = Ui.button(panel, "", 21)
	-- The front page.
	local gradeTitle = Ui.section(panel, "Grade", 30)
	local gradeGrid = Ui.grid(panel, HIGHEST_GRADE, 3, 31)
	local gradeButtons: { TextButton } = {}
	local kindTitle = Ui.section(panel, "Type", 32)
	local kindGrid = Ui.grid(panel, #KINDS + 1, 4, 33)
	local kindChips: { [string]: TextButton } = {}
	local partsTitle = Ui.section(panel, "Parts", 34)
	local cardGrid = Ui.cards(panel, 35)
	local cards: { [string]: Ui.Item } = {}

	local function refresh()
		local id = picked
		local part = id and Parts.list[id]
		if id and part then
			local hex = Grades.colors[part.grade]
			local lines = PartInfo.lines(id)
			for at, line in lines do
				lines[at] = UiText.escape(line)
			end
			lines[1] = UiText.colored(lines[1], hex)
			table.insert(lines, 1, `<font size="24"><b>{UiText.colored(string.upper(part.name), hex)}</b></font>`)
			table.insert(lines, `<b>You have {have}.</b> {spare} spare.`)
			if message ~= "" then
				table.insert(lines, `<b>{UiText.colored(message, Ui.colors.hazard:ToHex())}</b>`)
			end
			info.Text = table.concat(lines, "\n")
			buyButton.Text = `BUY FOR {price(PartPrices.buy(id))} SCRAP`
			sellButton.Text = `SELL A SPARE FOR {price(PartPrices.sell(id))} SCRAP`
			PartPreview.part(view, id)
		end
		local bars = if id then StatBars.of(id) else {}
		for at, stat in stats do
			local bar = bars[at]
			stat.frame.Visible = bar ~= nil
			if bar and part then
				stat.name.Text = string.upper(bar.name)
				stat.value.Text = PartInfo.number(bar.value)
				stat.bar.set(bar.share, Ui.gradeColor(part.grade))
			end
		end
		local isHome = id == nil
		menu.close.Text = if isHome then "CLOSE" else "BACK"
		view.Visible = not isHome
		infoCard.Visible = not isHome
		buyButton.Visible = not isHome
		sellButton.Visible = not isHome and spare > 0
		for _, item in { gradeTitle, gradeGrid, kindTitle, kindGrid, partsTitle, cardGrid } do
			item.Visible = isHome
		end
		partsTitle.Text = string.upper(`{Grades.names[grade]}-Grade parts`)
		for at, chip in gradeButtons do
			local color = Ui.gradeColor(at)
			chip.BackgroundColor3 = if at == grade then color else Ui.colors.plate
			chip.TextColor3 = if at == grade then Ui.colors.ink else color
		end
		for name, chip in kindChips do
			Ui.tint(chip, if name == (kind or "All") then "Hot" else "Plain")
		end
		local color = Ui.gradeColor(grade)
		for job, card in cards do
			local cardId = Grades.names[grade] .. job
			local listed = Parts.list[cardId]
			card.button.Visible = not kind or listed.kind == kind
			-- A hidden page doesn't build its 3D windows.
			if isHome and card.button.Visible and menu.isShown() then
				PartPreview.part(card.view, cardId)
			end
			card.stripe.BackgroundColor3 = color
			card.name.TextColor3 = color
			card.name.Text = string.upper(listed.name)
			-- In capitals, so the CPU reads as "CPU".
			card.detail.Text = string.upper(`{listed.kind}, Power {listed.power}`)
			card.price.Text = `{price(PartPrices.buy(cardId))} SCRAP`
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
	local function addChip(name: string, order: number, shows: Parts.Kind?)
		local chip = Ui.button(kindGrid, string.upper(name), order)
		chip.TextSize = 14
		kindChips[name] = chip
		chip.Activated:Connect(function()
			kind = shows
			refresh()
		end)
	end
	addChip("All", 0, nil)
	for order, name in KINDS do
		addChip(name, order, name)
	end
	for order, job in jobs do
		local card = Ui.item(cardGrid, order)
		cards[job] = card
		card.button.Activated:Connect(function()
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
	-- The picked part turns slowly so every side can be seen.
	local turn = PartPreview.TURN
	RunService.PreRender:Connect(function(step)
		if picked and menu.isShown() then
			turn += step * TURN_SPEED
			PartPreview.aim(view, turn)
		end
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return StoreScreen
