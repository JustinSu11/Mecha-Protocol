--!strict
-- The shop's Black Market tab: today's discounted parts as cards, each sold once to every player.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local Products = require(Shared:WaitForChild("Products"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local PartSheet = require(script.Parent:WaitForChild("PartSheet"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))

local MarketScreen = {}

-- Its name in the shop's row of tabs.
MarketScreen.TAB = "Black Market"

local REFRESH_EVERY = 0.2
local TRY_AGAIN_AFTER = 5

-- Today's stock, for the Featured tab too. Filled once the server has answered.
local today: { offers: { BlackMarket.Offer }, bought: { [string]: number }, changesAt: number } =
	{ offers = {}, bought = {}, changesAt = 0 }
local buyNow: ((offer: BlackMarket.Offer) -> boolean)? = nil

-- Today's Scrap offers, the ones the player bought, and how many seconds until new stock. Empty until loaded.
function MarketScreen.today(): ({ BlackMarket.Offer }, { [string]: number }, number)
	return today.offers, today.bought, today.changesAt - os.clock()
end

-- Buys one of today's Scrap offers, as the tab's own buy button does. Returns whether it worked.
function MarketScreen.buy(offer: BlackMarket.Offer): boolean
	return buyNow ~= nil and buyNow(offer)
end

function MarketScreen.start()
	local ask = assert(ReplicatedStorage:WaitForChild("BlackMarket", math.huge))
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	if not ask:IsA("RemoteFunction") or not buyProduct:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create(MarketScreen.TAB, 0, true, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()

	local offers: { BlackMarket.Offer } = {}
	local deals: { Products.Deal } = {}
	local bought: { [string]: number } = {}
	local changesAt = 0
	local picked: BlackMarket.Offer? = nil
	local pickedDeal: Products.Deal? = nil
	local message = ""
	local busy = false
	-- Today's stock as one text, and the stock the player last saw, for the tab's red dot.
	local stock, seen = "", ""
	local info = Ui.card(menu.panel, 2)
	local buyButton = Ui.button(menu.panel, "", 3)
	Ui.tint(buyButton, "Hot")
	-- The same TRY IT and goal as on a part's page.
	local row = PartSheet.row(menu.panel, 3, buyButton, MarketScreen.TAB)
	Ui.section(menu.panel, "For Scrap: each one once, until new stock", 4)
	local dealGrid = Ui.cards(menu.panel, 5)
	local cards: { Ui.Item } = {}
	local premiumTitle = Ui.section(menu.panel, "", 6)
	local premiumGrid = Ui.cards(menu.panel, 7)
	local premiumCards: { Ui.Item } = {}
	-- A question mark over the empty 3D window of a card without a deal.
	local marks: { TextLabel } = {}

	-- What a Robux deal costs, now and normally. Returns nothing until both prices are known and it really is cheaper.
	local function pricesOf(deal: Products.Deal): (number?, number?)
		local price, normal = RobuxPrices.get(deal.product), RobuxPrices.get(deal.normal)
		if price and normal and price < normal then
			return price, normal
		end
		return nil, nil
	end

	local function show(card: Ui.Item, id: string, price: number, normal: number, unit: string, isPicked: boolean)
		local part = Parts.list[id]
		local off = math.floor(100 - price / normal * 100 + 0.5)
		local isBought = bought[id] ~= nil
		if menu.isShown() then
			PartPreview.part(card.view, id)
		end
		Ui.grade(card, part.grade, isBought)
		card.name.Text = part.name
		card.detail.Text = PartInfo.short(id)
		card.tag.Visible = true
		card.tag.Text = if isBought then "BOUGHT" else `-{off}%`
		if isBought then
			Ui.countTag(card.tag)
		else
			Ui.dealTag(card.tag)
		end
		if isBought then
			Ui.setPrice(card, UiText.colored("BOUGHT TODAY", Ui.colors.dim:ToHex()))
		else
			local canPay = unit ~= " SCRAP" or Ui.scrap() >= price
			Ui.setPrice(card, `{UiText.number(price)}{unit}`, canPay, normal)
		end
		Ui.pickItem(card, isPicked)
	end

	-- How much Scrap the player lacks for an offer, or 0.
	local function lacks(offer: BlackMarket.Offer): number
		return math.max(offer.price - Ui.scrap(), 0)
	end

	local function refresh()
		local time = UiText.colored(UiText.clock(changesAt - os.clock()), Ui.colors.head:ToHex())
		local offer, deal = picked, pickedDeal
		local robux = deal and pricesOf(deal)
		local id = if offer then offer.id elseif deal and robux then deal.id else nil
		local about = ""
		if id then
			local part = Parts.list[id]
			local lines = PartInfo.lines(id)
			local hex = Ui.gradeText(part.grade):ToHex()
			for at, line in lines do
				lines[at] = UiText.escape(line)
			end
			lines[1] = UiText.colored(lines[1], hex)
			about = `\n{Ui.headline(part.name, hex)}\n{Ui.brief(id)}`
			local short = if offer then lacks(offer) else 0
			if short > 0 then
				about ..= `\n{UiText.colored(`You need {UiText.number(short)} more Scrap.`, Ui.colors.short:ToHex())}`
			end
			local cost = if offer then `{UiText.number(offer.price)} SCRAP` else `{UiText.number(robux or 0)} ROBUX`
			Ui.tintBuy(buyButton, offer and offer.price)
			buyButton.Text = `BUY FOR {cost}`
		end
		info.Text = `New deals in <b>{time}</b>. You can buy each one once.{message}{about}`
		row.show(id)
		if id and menu.isShown() then
			Track.item(id)
		end
		for index, card in cards do
			local shown = offers[index]
			card.button.Visible = shown ~= nil
			if shown then
				show(card, shown.id, shown.price, shown.normal, " SCRAP", shown == offer)
			end
		end
		local isOpen, isLoading = false, false
		for index, card in premiumCards do
			local shown = deals[index]
			local price, normal: number? = nil, nil
			if shown then
				price, normal = pricesOf(shown)
			end
			marks[index].Visible = price == nil
			card.button.AutoButtonColor = price ~= nil
			if shown and price and normal then
				isOpen = true
				show(card, shown.id, price, normal, " ROBUX", shown == deal)
			else
				card.tag.Visible = false
				Ui.grade(card, 7, true)
				card.name.Text = "Locked"
				card.detail.Text = "Grade 5 to 10"
				-- A deal whose price hasn't arrived is on its way, not missing.
				local product: number? = nil
				if shown then
					product = if RobuxPrices.isWaiting(shown.product) then shown.product else shown.normal
					isLoading = isLoading or RobuxPrices.isWaiting(product)
				end
				Ui.setPrice(card, UiText.colored(RobuxPrices.without(product), Ui.colors.dim:ToHex()))
			end
		end
		premiumTitle.Text = if isOpen or isLoading
			then "For Robux: grades 5 to 10"
			else "For Robux, grades 5 to 10: coming soon"
		HangarMenu.markNew(MarketScreen.TAB, stock ~= seen)
		menu.update(true, true)
	end

	-- The part another tab asked for, until the stock that was on its way has arrived.
	local wanted: string? = nil
	local function pick(id: string)
		for _, offer in offers do
			if offer.id == id and not bought[id] then
				picked, pickedDeal = offer, nil
				-- The Buy button is at the top.
				menu.panel.CanvasPosition = Vector2.zero
			end
		end
	end

	-- Loads today's offers, and buys one first if it is given. Returns whether that worked.
	local function load(offer: BlackMarket.Offer?): boolean
		if busy then
			return false
		end
		busy = true
		local sent, worked, nowOffers, nowBought, left, nowDeals = pcall(function()
			return ask:InvokeServer(offer and offer.id, offer and offer.price)
		end)
		busy = false
		picked, pickedDeal = nil, nil
		if sent and type(nowOffers) == "table" and type(nowBought) == "table" and type(left) == "number" then
			offers, bought, changesAt = nowOffers, nowBought, os.clock() + left
			deals = if type(nowDeals) == "table" then nowDeals else {}
			today.offers, today.bought, today.changesAt = offers, bought, changesAt
			local ids = {}
			for _, shown in offers do
				table.insert(ids, shown.id)
			end
			stock = table.concat(ids, " ")
			if menu.isShown() then
				seen = stock
			end
		else
			changesAt = os.clock() + TRY_AGAIN_AFTER
		end
		if offer then
			message = if sent and worked == true
				then `\n<b>You bought 1 {UiText.escape(Parts.list[offer.id].name)}.</b>`
				else "\n<b>That didn't work. Check your Scrap and try again.</b>"
			if sent and worked == true then
				RevealScreen.show({ offer.id })
			end
		end
		if wanted then
			pick(wanted)
			wanted = nil
		end
		refresh()
		return sent and worked == true
	end

	for index = 1, BlackMarket.SCRAP_OFFERS do
		local card = Ui.item(dealGrid, index)
		cards[index] = card
		card.button.Activated:Connect(function()
			local offer = offers[index]
			if offer and not bought[offer.id] then
				picked, pickedDeal = offer, nil
				message = ""
				-- The Buy button is at the top.
				menu.panel.CanvasPosition = Vector2.zero
				refresh()
			end
		end)
	end
	for index = 1, BlackMarket.ROBUX_DEALS do
		local card = Ui.item(premiumGrid, index)
		premiumCards[index] = card
		-- Over the whole picture, where the model would be.
		local mark = Ui.label(card.stripe, "?", 40, Ui.fonts.title)
		mark.Size = UDim2.fromScale(1, 1)
		mark.ZIndex = 5
		mark.TextColor3 = Ui.colors.dim
		mark.TextXAlignment = Enum.TextXAlignment.Center
		marks[index] = mark
		card.button.Activated:Connect(function()
			local deal = deals[index]
			if deal and pricesOf(deal) and not bought[deal.id] then
				picked, pickedDeal = nil, deal
				message = ""
				menu.panel.CanvasPosition = Vector2.zero
				refresh()
			end
		end)
	end
	buyButton.Activated:Connect(function()
		local deal = pickedDeal
		if picked and lacks(picked) > 0 then
			-- The server would refuse it. The line above the button says how much is missing.
			Track.short(picked.id)
			menu.panel.CanvasPosition = Vector2.zero
			BuyButton.beat(buyButton)
		elseif picked then
			load(picked)
		elseif deal and not busy then
			busy = true
			-- Roblox shows its own window now. Purchases below changes once the part was handed out.
			pcall(function()
				buyProduct:InvokeServer(deal.product)
			end)
			busy = false
		end
	end)
	Players.LocalPlayer:GetAttributeChangedSignal("Purchases"):Connect(function()
		load(nil)
	end)
	buyNow = load
	local views: { ViewportFrame } = {}
	for _, list in { cards, premiumCards } do
		for _, card in list do
			table.insert(views, card.view)
		end
	end
	OfferMotion.lightUp(dealGrid, views, function()
		return if menu.isShown() then MarketScreen.TAB else nil
	end)
	HangarMenu.addTab(menu, MarketScreen.TAB, function(item: string?)
		message = ""
		seen = stock
		menu.show()
		wanted = item
		if item then
			pick(item)
		end
		refresh()
		load(nil)
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		-- Loaded even while closed, so the Featured tab and the red dot know today's stock.
		if os.clock() >= changesAt then
			load(nil)
		end
		task.wait(REFRESH_EVERY)
	end
end

return MarketScreen
