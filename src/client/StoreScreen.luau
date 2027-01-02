--!strict
-- The shop's Parts tab, and the button that opens the shop. One row of filters, then
-- the cards of the parts. Pick one to try, save for, buy or sell it.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local Crates = require(Shared:WaitForChild("Crates"))
local Fusing = require(Shared:WaitForChild("Fusing"))
local Grades = require(Shared:WaitForChild("Grades"))
local PartCompare = require(Shared:WaitForChild("PartCompare"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Parts = require(Shared:WaitForChild("Parts"))
local Products = require(Shared:WaitForChild("Products"))
local StatBars = require(Shared:WaitForChild("StatBars"))
local StoreList = require(Shared:WaitForChild("StoreList"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LookPage = require(script.Parent:WaitForChild("LookPage"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local PartSheet = require(script.Parent:WaitForChild("PartSheet"))
local PressTwice = require(script.Parent:WaitForChild("PressTwice"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local StoreScreen = {}

local REFRESH_EVERY = 0.2
local HIGHEST_GRADE = 12
local ALL = "All"
-- The bars a part's page lists first, in the design's order. The rest come after them.
local BAR_ORDER: { [string]: number } = { Damage = 1, Range = 2, Health = 3, Power = 4 }
-- The row of filters: how high a chip is, its letters and the room at each side of them, in the pixels of the design's
-- frames. A thumb gets a higher chip.
local CHIP_HEIGHT, CHIP_TEXT, CHIP_SIDES = Ui.tall(30), Ui.pick(13, 11), Ui.pick(10, 6)
-- How many cards the list starts with, and how many more each time the player nears its end. All of them at once would
-- be hundreds.
local MORE_CARDS = 24
-- The server refuses a look that comes right after another one, so it is asked again this many seconds later.
local LOOK_AGAIN_AFTER = 0.2
-- The types the cards can be cut down to, in the order of the builder's list. A chip for all of them comes first.
-- Structure is left out, because the body blocks are free.
local KINDS: { Parts.Kind } = { "Weapon", "Movement", "Utility" }
local KIND_NAMES: { [Parts.Kind]: string } = { Weapon = "Weapons" }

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
	if Parts.list[id].grade > Products.HIGHEST_PART_GRADE then
		return "ONLY FROM CRATES"
	end
	local offer = Products.offers("Part", id)[1]
	return RobuxPrices.without(offer and offer.product)
end

-- How much Scrap the player is short of for a part. 0 for one they can pay, or that isn't sold for Scrap.
local function lacks(id: string): number
	return math.max((PartPrices.buy(id) or 0) - Ui.scrap(), 0)
end

function StoreScreen.start()
	local player = Players.LocalPlayer
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	if not trade:IsA("RemoteFunction") or not buyProduct:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Shop", -4, true, true)
	local panel = menu.panel

	-- The parts that pass the filters, and how many of them have a card so far.
	local ids = StoreList.of(nil, nil)
	local listed = MORE_CARDS

	local grade: number? = nil
	-- Whether the grades to choose from are open, below the row.
	local isChoosing = false
	local kind: Parts.Kind? = nil
	local picked: string? = nil
	local have, spare = 0, 0
	local message = ""
	local busy = false
	-- The picked part's page: the part standing in the hangar at the left, and the rest in the panel at the right.
	local stand = Ui.stand(menu.side)
	local head = PartSheet.head(panel, 1)
	local info, infoCard = Ui.card(panel, 14)
	local stats: { Ui.Stat } = {}
	for at = 1, StatBars.MOST do
		stats[at] = Ui.stat(head.bars, at)
	end
	-- Every number, one press away.
	local more = Ui.button(panel, "", 14)
	local isOpen = false
	more.Activated:Connect(function()
		isOpen = not isOpen
	end)
	-- Under the bars: how the part compares with the one on the player's mech.
	local versus, versusCard = Ui.card(panel, 15)
	-- The mech in the player's dock, or nothing until the server has sent it.
	local mech: BuildRules.Build? = nil
	local function loadMech()
		task.spawn(function()
			mech = LookPage.load()
		end)
	end
	local buyButton = Ui.button(menu.actions, "")
	Ui.tint(buyButton, "Hot")
	local row = PartSheet.row(menu.actions, 1, buyButton, nil, panel)
	local sellButton = Ui.button(menu.actions, "", 2)
	local selling = PressTwice.create()
	-- The front page.
	local filters = Instance.new("ScrollingFrame")
	filters.Selectable = false
	filters.Name = "Filters"
	filters.Size = UDim2.new(1, 0, 0, CHIP_HEIGHT)
	filters.BackgroundTransparency = 1
	filters.BorderSizePixel = 0
	filters.ScrollingDirection = Enum.ScrollingDirection.X
	filters.ScrollBarThickness = 0
	filters.AutomaticCanvasSize = Enum.AutomaticSize.X
	filters.CanvasSize = UDim2.new()
	filters.LayoutOrder = 30
	filters.Parent = panel
	Ui.list(filters, 4, true)
	local gradeButton = Ui.button(filters, "", #KINDS + 2)
	gradeButton.TextWrapped = false
	Ui.flat(gradeButton)
	-- By grade, with All at 0.
	local gradeGrid = Ui.grid(panel, HIGHEST_GRADE + 1, 4, 31)
	local gradeButtons: { [number]: TextButton } = {}
	local kindChips: { [string]: TextButton } = {}
	local cardGrid = Ui.cards(panel, 35)
	local cards: { Ui.Item } = {}
	local pick: (id: string) -> ()
	-- How far the list was scrolled when its last part was picked. BACK returns there.
	local leftAt = Vector2.zero

	-- Whether a card is on the screen, or less than a screen away from it. Only those are painted and
	-- have a 3D window, because the list can have hundreds.
	local function isNear(item: GuiObject): boolean
		local top, room = item.AbsolutePosition.Y - panel.AbsolutePosition.Y, panel.AbsoluteSize.Y
		return top < room * 2 and top + item.AbsoluteSize.Y > -room
	end

	-- One more card at the end of the list.
	local function addCard()
		local at = #cards + 1
		local card = Ui.item(cardGrid, at)
		cards[at] = card
		card.button.Activated:Connect(function()
			pick(ids[at])
		end)
	end

	-- A chip is as wide as its name. A set width keeps the row steady.
	local function fitChip(chip: TextButton, text: string)
		chip.Text = text
		chip.TextSize = Ui.text(CHIP_TEXT, CHIP_TEXT)
		chip.Size = UDim2.fromOffset(2 * CHIP_SIDES + TextPx.capitals(text, CHIP_TEXT), CHIP_HEIGHT)
	end

	local function refresh()
		local id = picked
		local part = id and Parts.list[id]
		if id and part then
			local hex = Ui.gradeText(part.grade):ToHex()
			local lines = PartInfo.lines(id)
			for at, line in lines do
				lines[at] = UiText.escape(line)
			end
			lines[1] = UiText.colored(lines[1], hex)
			table.insert(lines, `<b>You have {have}</b> ({Fusing.extra(have, spare)} spare)`)
			info.Text = table.concat(lines, "\n")
			more.Text = if isOpen then "Less info" else "More info"
			local cost = price(id)
			if cost then
				Ui.tintBuy(buyButton, PartPrices.buy(id))
			else
				-- Green only ever means that it can be bought.
				Ui.tint(buyButton, "Off")
			end
			buyButton.Text = if cost then `BUY FOR {cost}` else unsold(id)
			sellButton.Text = if selling.isAsked(id)
				then "PRESS AGAIN TO SELL ONE"
				else `SELL A SPARE FOR {UiText.number(PartPrices.sell(id) or 0)} SCRAP`
			PartPreview.part(stand.view, id)
			stand.paint(Ui.gradeColor(part.grade))
		end
		head.show(id)
		if id and menu.isShown() then
			Track.item(id)
		end
		local short = if id then lacks(id) else 0
		if message ~= "" or short == 0 then
			row.show(id, if message ~= "" then message else nil)
		else
			row.show(id, `You need {UiText.number(short)} more Scrap.`, true)
		end
		local bars = if id then StatBars.of(id) else {}
		for at, stat in stats do
			local bar = bars[at]
			stat.frame.Visible = bar ~= nil
			if bar and part then
				stat.name.Text = string.upper(bar.name)
				-- "2,200" reads faster than "2200".
				stat.value.Text = PartInfo.number(bar.value)
				stat.bar.set(bar.share, Ui.colors.bone)
				stat.frame.LayoutOrder = BAR_ORDER[bar.name] or 4 + at
			end
		end
		local mine = if id and mech then PartCompare.mine(id, mech) else nil
		local compared = if id
				and part
				and mine
			then PartCompare.text(
				Parts.list[mine].name,
				PartCompare.changes(part, Parts.list[mine]),
				Ui.colors.good:ToHex(),
				Ui.colors.short:ToHex()
			)
			else nil
		versusCard.Visible = compared ~= nil
		versus.Text = compared or ""
		local isHome = id == nil
		menu.close.Text = if isHome then "CLOSE" else "BACK"
		menu.split(not isHome)
		infoCard.Visible, more.Visible = not isHome and isOpen, not isHome
		sellButton.Visible = id ~= nil and Fusing.extra(have, spare) > 0 and PartPrices.sell(id) ~= nil
		filters.Visible, cardGrid.Visible, gradeGrid.Visible = isHome, isHome, isHome and isChoosing
		fitChip(gradeButton, `{if grade then Grades.shown[grade] else "Grade"} {if isChoosing then "▲" else "▼"}`)
		for at, chip in gradeButtons do
			local color = if at == 0 then Ui.colors.on else Ui.gradeColor(at)
			local isPicked = at == (grade or 0)
			chip.BackgroundColor3 = if isPicked then color else Ui.colors.plate
			chip.TextColor3 = if isPicked then Ui.colors.ink elseif at == 0 then Ui.colors.bone else color
		end
		gradeButton.BackgroundColor3 = if grade then Ui.gradeColor(grade) else Ui.colors.raised
		gradeButton.TextColor3 = if grade then Ui.colors.ink else Ui.colors.bone
		for name, chip in kindChips do
			Ui.tint(chip, if name == (kind or ALL) then "Picked" else "Plain")
		end
		local shows = isHome and menu.isShown()
		-- More cards once the end of the list is less than a screen away.
		local left = panel.AbsoluteCanvasSize.Y - panel.CanvasPosition.Y - panel.AbsoluteSize.Y
		if shows and left < panel.AbsoluteSize.Y and #cards >= math.min(listed, #ids) then
			listed = math.min(listed + MORE_CARDS, #ids)
		end
		while shows and #cards < math.min(listed, #ids) do
			addCard()
		end
		local held = Ui.scrap()
		for at, card in cards do
			local cardId = ids[at]
			local listing = cardId and Parts.list[cardId]
			card.button.Visible = listing ~= nil and at <= listed
			-- A hidden page doesn't build its 3D windows.
			if not listing or not shows or at > listed then
				continue
			elseif not isNear(card.button) then
				PartPreview.clear(card.view)
				continue
			end
			PartPreview.part(card.view, cardId)
			Ui.grade(card, listing.grade)
			card.name.Text = listing.name
			card.detail.Text = PartInfo.short(cardId)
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
		local isDone = sent and worked == true and type(nowHave) == "number" and type(nowSpare) == "number"
		if isDone then
			-- PurchaseShow shows a part bought with Robux.
			if action == "buy" then
				RevealScreen.show({ id })
			end
		end
		-- The player can be on another part's page by now. This answer says nothing about that one.
		if picked ~= id then
			if picked then
				ask("look", picked)
			end
			return
		end
		if isDone then
			have, spare = nowHave, nowSpare
			message = if action == "buy" then "Bought one." elseif action == "sell" then "Sold one." else ""
		elseif action == "look" then
			task.delay(LOOK_AGAIN_AFTER, function()
				if picked == id then
					ask("look", id)
				end
			end)
		else
			message = "That didn't work. Try again in a moment."
		end
		refresh()
	end

	pick = function(id)
		if not picked then
			leftAt = panel.CanvasPosition
		end
		picked = id
		have, spare, message = 0, 0, ""
		panel.CanvasPosition = Vector2.zero
		-- The mech can have changed since the last part.
		loadMech()
		ask("look", id)
		-- With a keyboard or a controller, Roblox would select the lowest button and scroll the part's name away.
		if GuiService.SelectedObject and picked == id then
			GuiService.SelectedObject = buyButton
			task.wait()
			panel.CanvasPosition = Vector2.zero
		end
	end
	-- Starts the list over with what passes the filters now.
	local function filter()
		ids = StoreList.of(grade, kind)
		listed = MORE_CARDS
		panel.CanvasPosition = Vector2.zero
		refresh()
	end
	gradeButton.Activated:Connect(function()
		isChoosing = not isChoosing
		refresh()
	end)
	for at = 0, HIGHEST_GRADE do
		local chip = Ui.button(gradeGrid, if at == 0 then ALL else Grades.shown[at], at)
		chip.TextSize = Ui.text(CHIP_TEXT, CHIP_TEXT)
		-- Its grade's own color, not a fade.
		Ui.flat(chip)
		gradeButtons[at] = chip
		chip.Activated:Connect(function()
			grade = if at == 0 then nil else at
			isChoosing = false
			filter()
		end)
	end
	local function addChip(name: string, order: number, shows: Parts.Kind?)
		local chip = Ui.button(filters, "", order)
		chip.TextWrapped = false
		fitChip(chip, if shows then KIND_NAMES[shows] or name else name)
		kindChips[name] = chip
		chip.Activated:Connect(function()
			kind = shows
			filter()
		end)
	end
	addChip(ALL, 1, nil)
	for order, name in KINDS do
		addChip(name, order + 1, name)
	end
	buyButton.Activated:Connect(function()
		local id = picked
		if id and lacks(id) > 0 then
			-- The server would refuse it. The line under the button says how much is missing.
			message = ""
			Track.short(id)
			BuyButton.beat(buyButton)
			refresh()
		elseif id and PartPrices.buy(id) then
			ask("buy", id)
		elseif id and not busy and price(id) then
			busy = true
			-- Roblox shows its own window now. Purchases below changes once the part was handed out.
			local sent, answer = pcall(function()
				return buyProduct:InvokeServer(Products.offers("Part", id)[1].product)
			end)
			busy = false
			if picked == id then
				message = if sent and answer == true then "" else "Not bought. Try again in a moment."
				refresh()
			end
		end
	end)
	player:GetAttributeChangedSignal("Purchases"):Connect(function()
		if picked then
			ask("look", picked)
		end
	end)
	sellButton.Activated:Connect(function()
		if not picked or busy then
			return
		elseif selling.press(picked) then
			ask("sell", picked)
		else
			refresh()
		end
	end)
	-- `item` is a part to open on its page, such as the one the player saves for.
	local function open(item: string?)
		menu.show()
		if item and Parts.list[item] then
			task.spawn(pick, item)
		elseif picked then
			loadMech()
		end
		refresh()
	end
	-- The shop opens on its Featured tab.
	menu.toggle.Activated:Connect(function()
		Track.from("Shop button")
		HangarMenu.open("Featured")
	end)
	HangarMenu.addTab(menu, "Parts", open)
	Pad.onBack(menu.close, function()
		local left = picked
		if not left then
			menu.hide()
			refresh()
			return
		end
		picked = nil
		refresh()
		-- Roblox scrolls to a selected card by where it was last drawn, so the list gets its place back after that. It is
		-- long enough for that again from the next frame on.
		local card = cards[table.find(ids, left) or 0]
		if card then
			Pad.select(card.button)
		end
		panel.CanvasPosition = leftAt
		task.delay(0, function()
			if not picked then
				panel.CanvasPosition = leftAt
			end
		end)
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
