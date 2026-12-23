--!strict
-- The shop's Crates tab: a card for every crate, and a page for each with its odds, where it is opened and bought.
-- The server decides what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuyText = require(Shared:WaitForChild("BuyText"))
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local HeldParts = require(Shared:WaitForChild("HeldParts"))
local Parts = require(Shared:WaitForChild("Parts"))
local Products = require(Shared:WaitForChild("Products"))
local UiText = require(Shared:WaitForChild("UiText"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local CrateScreen = {}

local REFRESH_EVERY = 0.2
-- Cheapest first. The last two are the Robux crates, which only hold their place until they have products.
local ORDER = { "Rustbox", "Lockbox", "Warden", "Doomsday", "Contraband", "Kingpin" }
local SMALL_ROW = 32
-- The most ways to buy one Robux crate, such as 1, 5 or 10 at once.
local MOST_OFFERS = 3
-- The names of the smaller sizes. The biggest has the red BEST ribbon and says how many it holds.
local OFFER_NAMES = { "GOOD", "BETTER" }
-- The offers' colors from the smallest to the best, and how tall one is for its width.
local OFFER_TINTS: { OfferCard.Tint } = { "Steel", "Blue", "Gold" }
local OFFER_GAP, OFFER_TALL, OFFER_MOST = 14, 1.42, 230
-- The crates of an offer fall in from this high above their place, as a share of the card.
local ABOVE = UDim2.fromScale(0, 0.9)
-- When a wave begins, the best pile rattles. Its price beats this many seconds later.
local PRICE_BEAT = 0.72

-- Whole numbers stay short, and small chances keep every digit.
local function percent(value: number): string
	return (string.gsub(string.gsub(string.format("%.4f", value), "0+$", ""), "%.$", "")) .. "%"
end

function CrateScreen.start()
	local player = Players.LocalPlayer
	local open = assert(ReplicatedStorage:WaitForChild("OpenCrate", math.huge))
	local buy = assert(ReplicatedStorage:WaitForChild("BuyCrate", math.huge))
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	if not open:IsA("RemoteFunction") or not buy:IsA("RemoteFunction") or not buyProduct:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Crates", 0, true, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()
	local panel = menu.panel

	local choice = Crates.CHOICES[1]
	local message = "Pick a crate to see what is inside."
	local busy = false
	-- The crate whose page is on the screen. Players can only buy from there, so they always see the odds first.
	local viewing: string? = nil
	local choices: { [string]: TextButton } = {}
	local cards: { [string]: Ui.Item } = {}

	local function count(id: string): number
		local value = player:GetAttribute(`{id}Crates`)
		return if typeof(value) == "number" then value else 0
	end
	-- Whether a crate has a page. A Robux crate that isn't sold yet has none, unless the player already owns one.
	local function hasPage(id: string): boolean
		return not Crates.list[id].paid or count(id) > 0 or #Products.offers("Crate", id) > 0
	end
	local info = Ui.card(panel, 1)
	-- The picked crate's page: the crate standing in the hangar at the left, and the rest in the panel at the right.
	local stand = Ui.stand(menu.side)
	local kindTitle = Ui.section(panel, "Kind of part you want", 6)
	local kindGrid = Ui.grid(panel, #Crates.CHOICES, #Crates.CHOICES, 7)
	local openButton = Ui.button(panel, "", 8)
	openButton.Size = UDim2.new(1, 0, 0, 60)
	openButton.TextSize = 24
	-- The crate is already theirs, so opening it costs nothing.
	Ui.tint(openButton, "Main")
	local openManyButton = Ui.button(panel, "", 9)
	local crateTitle = Ui.section(panel, "Crates", 310)
	local crateGrid = Ui.cards(panel, 311, true)

	-- The last thing on a crate's page, so players scroll past every chance before they can buy.
	local buyButton = Ui.button(panel, "", 1000)
	buyButton.Size = UDim2.new(1, 0, 0, 60)
	buyButton.TextSize = 22
	Ui.tint(buyButton, "Hot")
	-- The Robux offers side by side. Each whole card is a button.
	local offerRow = Instance.new("Frame")
	offerRow.BackgroundTransparency = 1
	offerRow.LayoutOrder = 1001
	offerRow.Parent = panel
	local offerList = Ui.list(offerRow, OFFER_GAP, true)
	offerList.HorizontalAlignment = Enum.HorizontalAlignment.Center
	offerList.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local offers: { OfferCard.Offer } = {}
	for at = 1, MOST_OFFERS do
		offers[at] = OfferCard.create(offerRow, at)
	end
	-- The offer with the BEST ribbon, or 0.
	local best = 0
	-- Makes the cards share the row's width, with room for the ribbon and the star that stick out.
	local function fitOffers(shown: number)
		local each = (TvScale.size(offerRow).X - (shown + 1) * OFFER_GAP) / math.max(shown, 1)
		local width = math.floor(math.clamp(each, 1, OFFER_MOST))
		local tall = math.floor(width * OFFER_TALL)
		for _, offer in offers do
			offer.button.Size = UDim2.fromOffset(width, tall)
		end
		offerRow.Size = UDim2.new(1, 0, 0, math.floor(tall * 1.12) + 8)
	end
	-- How many of the crate on the screen the player had a moment ago, to notice when a purchase arrives.
	local hadBefore = 0
	local oddsItems: { Instance } = {}
	local oddsShown = ""
	-- Each chance gets its own row, because one long text gets cut off on phones.
	local function showOdds(id: string?)
		local wanted = if id then `{id} {choice}` else ""
		if wanted == oddsShown then
			return
		end
		oddsShown = wanted
		for _, item in oddsItems do
			item:Destroy()
		end
		table.clear(oddsItems)
		if not id then
			return
		end
		local crate = Crates.list[id]
		local order = 400
		-- First the chance of each grade as bars, measured against the likeliest one.
		local likeliest = 0
		for _, chance in crate.odds do
			likeliest = math.max(likeliest, chance)
		end
		order += 1
		table.insert(oddsItems, Ui.section(panel, `Chance of each grade for the {string.lower(choice)} part`, order))
		for grade = #Grades.names, 1, -1 do
			local chance = crate.odds[grade]
			if chance then
				order += 1
				local stat = Ui.stat(panel, order)
				stat.name.Text = string.upper(Grades.names[grade])
				stat.name.TextColor3 = Ui.gradeColor(grade)
				stat.value.Text = percent(chance)
				stat.bar.set(chance / likeliest, Ui.gradeColor(grade))
				table.insert(oddsItems, stat.frame)
			end
		end
		local function addChances(heading: string, chances: { Crates.Chance })
			order += 1
			table.insert(oddsItems, Ui.section(panel, heading, order))
			for _, chance in chances do
				local part = Parts.list[chance.id]
				order += 1
				local row = Ui.row(panel, order)
				row.button.AutoButtonColor = false
				row.button.Size = UDim2.new(1, 0, 0, SMALL_ROW)
				row.title.TextSize = 15
				row.stripe.BackgroundColor3 = Ui.gradeColor(part.grade)
				row.value.TextColor3 = Ui.colors.bone
				Ui.fillRow(row, `{part.name} ({Grades.names[part.grade]})`, "", percent(chance.percent))
				table.insert(oddsItems, row.button)
			end
		end
		local main, extra = Crates.chances(crate, choice, HeldParts.read(workspace:GetAttribute("HeldParts")))
		addChances(`The exact chance of every {string.lower(choice)} part`, main)
		addChances("And three smaller parts, each one", extra)
	end

	local function refresh()
		local canBuy = player:GetAttribute("CanBuyCrates") == true
		local id = viewing
		local isHome = id == nil
		local total = 0
		for crateId, card in cards do
			local crate = Crates.list[crateId]
			local have = count(crateId)
			total += have
			-- The Robux crates only show where paid random items are allowed.
			card.button.Visible = isHome and (canBuy or not crate.paid)
			if card.button.Visible and menu.isShown() then
				PartPreview.crate(card.view, crateId)
			end
			Ui.grade(card, Crates.usualGrade(crate), not hasPage(crateId))
			card.name.Text = crate.name
			card.button.AutoButtonColor = hasPage(crateId)
			card.detail.Text = `Usually {Grades.names[Crates.usualGrade(crate)]}`
			card.tag.Visible = have > 0
			card.tag.Text = `x{have}`
			card.tag.BackgroundColor3 = Ui.colors.rust
			local offer = Products.offers("Crate", crateId)[1]
			local robux = offer and RobuxPrices.get(offer.product)
			local price, isPrice = BuyText.crate(crate.price, robux, canBuy)
			Ui.setPrice(
				card,
				if isPrice then price else UiText.colored(price, Ui.colors.dim:ToHex()),
				robux ~= nil or not crate.price or not canBuy or Ui.scrap() >= crate.price
			)
		end
		menu.close.Text = if isHome then "CLOSE" else "BACK"
		crateTitle.Visible = isHome
		crateTitle.Text = if total > 0
			then "Crates"
			else "Crates: none to open yet. Earn them with daily match rewards."
		HangarMenu.markNew("Crates", total > 0)
		crateGrid.Visible = isHome
		for name, item in choices do
			Ui.tint(item, if name == choice then "Picked" else "Plain")
		end
		showOdds(id)
		menu.split(not isHome)
		kindTitle.Visible = not isHome
		kindGrid.Visible = not isHome
		offerRow.Visible = false
		if id then
			local crate = Crates.list[id]
			local have = count(id)
			local hex = Ui.gradeColor(Crates.usualGrade(crate)):ToHex()
			PartPreview.crate(stand.view, id)
			stand.paint(Ui.gradeColor(Crates.usualGrade(crate)))
			openButton.Visible = have > 0
			openButton.Text = string.upper(`Open 1 for a {choice} part`)
			openManyButton.Visible = have > 1
			openManyButton.Text = `OPEN {math.min(have, Crates.MOST_AT_ONCE)} AT ONCE`
			buyButton.Visible = canBuy and crate.price ~= nil
			Ui.tintBuy(buyButton, crate.price)
			buyButton.Text = `BUY FOR {UiText.number(crate.price or 0)} SCRAP`
			local isSold = buyButton.Visible
			local sold = Products.offers("Crate", id)
			local first = sold[1]
			local single = if first and first.count == 1 then RobuxPrices.get(first.product) else nil
			local shown, bestAt, bestSaving = 0, 0, 0
			for at, card in offers do
				local offer = sold[at]
				local robux = if offer and canBuy then RobuxPrices.get(offer.product) else nil
				card.button.Visible = robux ~= nil
				if offer and robux then
					shown += 1
					isSold = true
					card.paint(OFFER_TINTS[at])
					local holds = if offer.count == 1 then "1 crate" else `{offer.count} crates`
					local isLast = at == #sold
					card.name.Text = if isLast then string.upper(holds) else OFFER_NAMES[at] or string.upper(holds)
					card.setDetail(if isLast then "" else holds)
					card.setPrice(UiText.number(robux), "Robux")
					if menu.isShown() then
						PartPreview.crates(card.view, id, offer.count)
					end
					local saving = if single then BuyText.saving(offer.count, robux, single) else 0
					card.setSticker("SAVE", if saving > 0 then `{saving}%` else nil)
					if saving > bestSaving then
						bestSaving, bestAt = saving, at
					end
				end
			end
			-- Anchoring: the bundle that really saves the most is marked as the best one.
			for at, card in offers do
				card.setBest(at == bestAt)
			end
			best = bestAt
			offerRow.Visible = shown > 0
			if shown > 0 then
				fitOffers(shown)
			end
			local short = if buyButton.Visible and crate.price then crate.price - Ui.scrap() else 0
			-- The button to open it is at the top.
			if crate.paid and have > hadBefore then
				panel.CanvasPosition = Vector2.zero
			end
			hadBefore = have
			local forbiddenWithin = player:GetAttribute("ForbiddenWithin")
			info.Text = `<font size="24"><b>{UiText.colored(crate.name, hex)}</b></font>\n`
				.. `<b>You have {have} to open.</b> Each one holds 1 {string.lower(choice)} part and 3 smaller parts.\n`
				.. (if crate.guarantee
					then `At least every {crate.guarantee}th {crate.name} holds a Forbidden part. `
						.. `Yours comes within the next {forbiddenWithin or crate.guarantee}.\n`
					else "")
				.. (if short > 0
					then UiText.colored(
						`You need {UiText.number(short)} more Scrap for one.\n`,
						Ui.colors.short:ToHex()
					)
					else "")
				.. (
					if isSold
						then `{if KeyNames.onPad() then "Go" else "Scroll"} down past the odds to buy one.`
						elseif crate.paid then "This crate isn't for sale right now."
						elseif crate.price then "This crate also comes from playing."
						elseif
							#Products.offers("Crate", id) == 0
						then "This crate comes from hard achievements and the weekly leaderboard. Robux sales are coming soon."
						else "This crate comes from hard achievements and the weekly leaderboard."
				)
		else
			openButton.Visible, openManyButton.Visible, buyButton.Visible = false, false, false
			info.Text = `<b>{message}</b>`
		end
		menu.update(true, true)
	end

	for order, name in Crates.CHOICES do
		local item = Ui.button(kindGrid, string.upper(name), order)
		item.TextSize = 14
		choices[name] = item
		item.Activated:Connect(function()
			choice = name
			refresh()
		end)
	end
	local function openCrates(many: boolean): ()
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		local sent, parts = pcall(function()
			return open:InvokeServer(id, choice, many)
		end)
		if sent and type(parts) == "table" then
			menu.hide()
			CrateScene.play(id, Crates.best(parts))
			menu.show()
			message = "Pick a crate to see what is inside."
			-- The page stays if there is another one to open.
			if count(id) == 0 then
				viewing = nil
			end
			panel.CanvasPosition = Vector2.zero
			local name = Crates.list[id].name
			-- The button says how many it opens, so nobody opens ten by mistake.
			local more = math.min(count(id), Crates.MOST_AT_ONCE)
			RevealScreen.show(
				parts,
				name,
				if viewing
					then function()
						openCrates(many)
					end
					else nil,
				if many and more > 1 then `Open {more} more` else "Open another"
			)
		else
			UiSounds.play("Failure")
			message = "That didn't open. Try again."
			viewing = nil
		end
		busy = false
		refresh()
	end
	openButton.Activated:Connect(function()
		openCrates(false)
	end)
	openManyButton.Activated:Connect(function()
		openCrates(true)
	end)
	for order, id in ORDER do
		local crate = Crates.list[id]
		if not crate then
			continue
		end
		local card = Ui.item(crateGrid, order)
		cards[id] = card
		card.button.Activated:Connect(function()
			if hasPage(id) then
				viewing = id
				hadBefore = count(id)
				panel.CanvasPosition = Vector2.zero
				refresh()
			end
		end)
	end
	buyButton.Activated:Connect(function()
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		local sent, bought = pcall(function()
			return buy:InvokeServer(id)
		end)
		busy = false
		UiSounds.result(sent and bought == true)
		local name = Crates.list[id].name
		message = if sent and bought == true then `You bought a {name}.` else `You can't buy a {name} right now.`
		viewing = nil
		panel.CanvasPosition = Vector2.zero
		refresh()
	end)
	for at, card in offers do
		card.button.Activated:Connect(function()
			local id = viewing
			local offer = id and Products.offers("Crate", id)[at]
			if busy or not offer then
				return
			end
			busy = true
			-- Roblox shows its own window now. The crates appear here once the server has saved them.
			pcall(function()
				buyProduct:InvokeServer(offer.product)
			end)
			busy = false
		end)
	end
	local views: { ViewportFrame } = {}
	for _, id in ORDER do
		local card = cards[id]
		if card then
			table.insert(views, card.view)
		end
	end
	OfferMotion.lightUp(crateGrid, views, function()
		return if menu.isShown() and not viewing then "Crates" else nil
	end)
	-- The offers: the crates drop in, the star and the ribbon get stamped on, and the prices come last. Then only the
	-- best one moves. Its pile rattles and light leaks out, as with the loot boxes of Overwatch.
	local opening: { MotionSteps.Step } = {}
	for at, card in offers do
		local lands = OfferMotion.FIRST + (at - 1) * OfferMotion.BETWEEN
		table.insert(opening, {
			at = lands,
			run = function()
				OfferMotion.drop(card.view, OfferCard.VIEW - ABOVE, OfferCard.VIEW)
			end,
		})
		table.insert(opening, {
			at = OfferMotion.PRICE_AT,
			run = function()
				OfferMotion.rise(card.footScale)
				OfferMotion.stamp(card.starScale, true)
				OfferMotion.stamp(card.ribbonScale, true)
			end,
		})
	end
	OfferMotion.play(offerRow, {
		opening = opening,
		wave = {
			{
				at = 0,
				run = function()
					local card = offers[best]
					if card then
						OfferMotion.rattle(card.view)
						OfferMotion.blink(card.glow)
					end
				end,
			},
			{
				at = PRICE_BEAT,
				run = function()
					local card = offers[best]
					if card then
						card.shine()
						OfferMotion.beat(card.footScale)
					end
				end,
			},
		},
	}, {
		page = function()
			return if menu.isShown() and offerRow.Visible then viewing else nil
		end,
		isSeen = function()
			return OfferMotion.isIn(offerRow, panel)
		end,
		ready = function()
			for _, card in offers do
				card.view.Position = OfferCard.VIEW - ABOVE
				card.footScale.Scale, card.starScale.Scale, card.ribbonScale.Scale = 0, 0, 0
			end
		end,
	})
	HangarMenu.addTab(menu, "Crates", function()
		menu.show()
		refresh()
	end)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		if menu.isShown() then
			refresh()
		end
	end)
	Pad.onBack(menu.close, function()
		if viewing then
			viewing = nil
		else
			menu.hide()
		end
		refresh()
	end)
	RunService.PreRender:Connect(function(step)
		if viewing and menu.isShown() then
			stand.turn(step)
		end
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return CrateScreen
