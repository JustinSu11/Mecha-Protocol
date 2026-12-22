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
local Products = require(Shared:WaitForChild("Products"))
local StatBars = require(Shared:WaitForChild("StatBars"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local StoreScreen = {}

local REFRESH_EVERY = 0.2
local HIGHEST_GRADE = 12
-- The types the cards can be cut down to. A chip for all of them comes first.
local KINDS: { Parts.Kind } = { "Cpu", "Structure", "Movement", "Joint", "Arm", "Weapon", "Utility" }

-- What a part costs, such as "320 SCRAP". Returns nothing for a Robux part that isn't for sale yet.
local function price(id: string): string?
	local scrap = PartPrices.buy(id)
	if scrap then
		return `{UiText.number(scrap)} SCRAP`
	end
	local offer = Products.offers("Part", id)[1]
	local robux = offer and RobuxPrices.get(offer.product)
	return if robux then `{UiText.number(robux)} ROBUX` else nil
end

-- What a part says while it has no price.
local function unsold(id: string): string
	return if Parts.list[id].grade > Products.HIGHEST_PART_GRADE then "ONLY FROM CRATES" else "COMING SOON"
end

function StoreScreen.start()
	local player = Players.LocalPlayer
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	if not trade:IsA("RemoteFunction") or not buyProduct:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Shop", 0, true, true)
	local panel = menu.panel

	-- The parts of the grade on the screen. One card shows each, so the grade with the most parts needs the most cards.
	local ids = Parts.ofGrade(1)
	local mostCards = 0
	for at = 1, HIGHEST_GRADE do
		mostCards = math.max(mostCards, #Parts.ofGrade(at))
	end

	local grade = 1
	local kind: Parts.Kind? = nil
	local picked: string? = nil
	local have, spare = 0, 0
	local message = ""
	local busy = false
	-- The picked part's page: the part standing in the hangar at the left, and the rest in the panel at the right.
	local stand = Ui.stand(menu.side)
	local info, infoCard = Ui.card(panel, 2)
	local stats: { Ui.Stat } = {}
	for at = 1, StatBars.MOST do
		stats[at] = Ui.stat(panel, 2 + at)
	end
	local buyButton = Ui.button(panel, "", 20)
	buyButton.Size = UDim2.new(1, 0, 0, 60)
	buyButton.TextSize = 24
	Ui.tint(buyButton, "Hot")
	local sellButton = Ui.button(panel, "", 21)
	-- The front page.
	local gradeTitle = Ui.section(panel, "Grade", 30)
	local gradeGrid = Ui.grid(panel, HIGHEST_GRADE, 4, 31)
	local gradeButtons: { TextButton } = {}
	local kindTitle = Ui.section(panel, "Type", 32)
	local kindGrid = Ui.grid(panel, #KINDS + 1, 4, 33)
	local kindChips: { [string]: TextButton } = {}
	local partsTitle = Ui.section(panel, "Parts", 34)
	local cardGrid = Ui.cards(panel, 35)
	local cards: { Ui.Item } = {}

	-- Whether a card is on the screen, or less than a screen away from it. Only those build their 3D windows, because a
	-- grade can have a hundred parts.
	local function isNear(item: GuiObject): boolean
		local top, room = item.AbsolutePosition.Y - panel.AbsolutePosition.Y, panel.AbsoluteSize.Y
		return top < room * 2 and top + item.AbsoluteSize.Y > -room
	end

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
			local cost = price(id)
			Ui.tintBuy(buyButton, PartPrices.buy(id))
			buyButton.Text = if cost then `BUY FOR {cost}` else unsold(id)
			sellButton.Text = `SELL A SPARE FOR {UiText.number(PartPrices.sell(id) or 0)} SCRAP`
			PartPreview.part(stand.view, id)
			stand.paint(Ui.gradeColor(part.grade))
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
		menu.split(not isHome)
		infoCard.Visible = not isHome
		buyButton.Visible = not isHome
		sellButton.Visible = id ~= nil and spare > 0 and PartPrices.sell(id) ~= nil
		for _, item in { gradeTitle, gradeGrid, kindTitle, kindGrid, partsTitle, cardGrid } do
			item.Visible = isHome
		end
		partsTitle.Text = string.upper(`{Grades.names[grade]}-Grade parts`)
		for at, chip in gradeButtons do
			local color = Ui.gradeColor(at)
			local isPicked = at == grade
			chip.BackgroundColor3 = if isPicked then color else Ui.colors.plate
			chip.TextColor3 = if isPicked then Ui.colors.ink else color
		end
		for name, chip in kindChips do
			Ui.tint(chip, if name == (kind or "All") then "Picked" else "Plain")
		end
		local held = Ui.scrap()
		for at, card in cards do
			local cardId = ids[at]
			local listed = cardId and Parts.list[cardId]
			card.button.Visible = listed ~= nil and (not kind or listed.kind == kind)
			if not listed then
				continue
			end
			-- A hidden page doesn't build its 3D windows.
			if isHome and card.button.Visible and menu.isShown() and isNear(card.button) then
				PartPreview.part(card.view, cardId)
			end
			Ui.grade(card, listed.grade)
			card.name.Text = listed.name
			card.detail.Text = `{if listed.kind == "Cpu" then "CPU" else listed.kind}, Power {listed.power}`
			local scrap = PartPrices.buy(cardId)
			Ui.setPrice(
				card,
				price(cardId) or UiText.colored(unsold(cardId), Ui.colors.dim:ToHex()),
				scrap == nil or held >= scrap
			)
		end
		local crates = 0
		for crate in Crates.list do
			local count = player:GetAttribute(`{crate}Crates`)
			crates += if typeof(count) == "number" then count else 0
		end
		menu.toggle.Text = if crates > 0 then `Shop ({crates})` else "Shop"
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
			if action == "sell" then
				UiSounds.play("Success")
			end
			message = if action == "buy" then "Bought one." elseif action == "sell" then "Sold one." else ""
			-- PurchaseShow shows a part bought with Robux.
			if action == "buy" then
				RevealScreen.show({ id })
			end
		else
			UiSounds.play("Failure")
			message = "That didn't work. Check your Scrap and try again."
		end
		refresh()
	end

	for at = 1, HIGHEST_GRADE do
		local chip = Ui.button(gradeGrid, Grades.names[at], at)
		chip.TextSize = 15
		-- Its grade's own color, not a fade.
		Ui.flat(chip)
		gradeButtons[at] = chip
		chip.Activated:Connect(function()
			grade = at
			ids = Parts.ofGrade(at)
			refresh()
		end)
	end
	local function addChip(name: string, order: number, shows: Parts.Kind?)
		local chip = Ui.button(kindGrid, if name == "Cpu" then "CPU" else name, order)
		chip.TextSize = 15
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
	for at = 1, mostCards do
		local card = Ui.item(cardGrid, at)
		cards[at] = card
		card.button.Activated:Connect(function()
			local id = ids[at]
			picked = id
			have, spare, message = 0, 0, ""
			panel.CanvasPosition = Vector2.zero
			ask("look", id)
		end)
	end
	buyButton.Activated:Connect(function()
		local id = picked
		if id and PartPrices.buy(id) then
			ask("buy", id)
		elseif id and not busy and price(id) then
			busy = true
			-- Roblox shows its own window now. Purchases below changes once the part was handed out.
			pcall(function()
				buyProduct:InvokeServer(Products.offers("Part", id)[1].product)
			end)
			busy = false
		end
	end)
	player:GetAttributeChangedSignal("Purchases"):Connect(function()
		if picked then
			ask("look", picked)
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
	-- The shop opens on its Featured tab.
	menu.toggle.Activated:Connect(function()
		HangarMenu.open("Featured")
	end)
	HangarMenu.addTab(menu, "Parts", open)
	menu.close.Activated:Connect(function()
		if picked then
			picked = nil
		else
			menu.hide()
		end
		refresh()
	end)
	RunService.PreRender:Connect(function(step)
		if picked and menu.isShown() then
			stand.turn(step)
		end
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return StoreScreen
