--!strict
-- The shop's Black Market tab: today's discounted parts as cards, each sold once to every player.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local Grades = require(Shared:WaitForChild("Grades"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local MarketScreen = {}

local REFRESH_EVERY = 0.2
local TRY_AGAIN_AFTER = 5
-- The Robux deals for grade 7 and up aren't built yet. This many locked cards hold their place.
local LOCKED_DEALS = 5

function MarketScreen.start()
	local ask = assert(ReplicatedStorage:WaitForChild("BlackMarket", math.huge))
	if not ask:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Black Market", 0, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()

	local offers: { BlackMarket.Offer } = {}
	local bought: { [string]: number } = {}
	local changesAt = 0
	local picked: BlackMarket.Offer? = nil
	local message = ""
	local busy = false
	local info = Ui.card(menu.panel, 2)
	local buyButton = Ui.button(menu.panel, "", 3)
	buyButton.Size = UDim2.new(1, 0, 0, 48)
	Ui.tint(buyButton, "Hot")
	Ui.section(menu.panel, "Today's deals", 4)
	local dealGrid = Ui.cards(menu.panel, 5)
	local cards: { Ui.Item } = {}
	Ui.section(menu.panel, "Premium deals, grade 7 and up: coming soon", 6)
	local lockedGrid = Ui.cards(menu.panel, 7)

	local function refresh()
		local time = UiText.colored(UiText.clock(changesAt - os.clock()), Ui.colors.hazard:ToHex())
		local offer = picked
		local about = ""
		if offer then
			local part = Parts.list[offer.id]
			local lines = PartInfo.lines(offer.id)
			local hex = Ui.gradeColor(part.grade):ToHex()
			for at, line in lines do
				lines[at] = UiText.escape(line)
			end
			lines[1] = UiText.colored(lines[1], hex)
			about = `\n<font size="20"><b>{UiText.colored(string.upper(part.name), hex)}</b></font>\n`
				.. table.concat(lines, "\n")
			buyButton.Text = `BUY {string.upper(part.name)} FOR {UiText.number(offer.price)} SCRAP`
		end
		info.Text = `New deals in <b>{time}</b>. You can buy each one once.{message}{about}`
		buyButton.Visible = offer ~= nil
		for index, card in cards do
			local shown = offers[index]
			card.button.Visible = shown ~= nil
			if shown then
				local part = Parts.list[shown.id]
				local color = Ui.gradeColor(part.grade)
				local off = math.floor(100 - shown.price / shown.normal * 100 + 0.5)
				local isBought = bought[shown.id] ~= nil
				if menu.isShown() then
					PartPreview.part(card.view, shown.id)
				end
				card.stripe.BackgroundColor3 = color
				card.name.Text = string.upper(part.name)
				card.name.TextColor3 = if isBought then Ui.colors.dim else color
				card.detail.Text = `{Grades.names[part.grade]}-Grade {string.lower(part.kind)}`
				card.tag.Visible = true
				card.tag.Text = if isBought then "SOLD" else `-{off}%`
				card.tag.BackgroundColor3 = if isBought then Ui.colors.line else Ui.colors.hazard
				card.tag.TextColor3 = if isBought then Ui.colors.bone else Ui.colors.ink
				local was = `<s>{UiText.number(shown.normal)}</s>`
				card.price.Text = if isBought
					then UiText.colored("BOUGHT TODAY", Ui.colors.dim:ToHex())
					else `{UiText.colored(was, Ui.colors.dim:ToHex())} {UiText.number(shown.price)}`
				Ui.pickItem(card, shown == offer)
			end
		end
		menu.update(true, true)
	end

	-- Loads today's offers, and buys one first if it is given.
	local function load(offer: BlackMarket.Offer?)
		if busy then
			return
		end
		busy = true
		local sent, worked, nowOffers, nowBought, left = pcall(function()
			return ask:InvokeServer(offer and offer.id, offer and offer.price)
		end)
		busy = false
		picked = nil
		if sent and type(nowOffers) == "table" and type(nowBought) == "table" and type(left) == "number" then
			offers, bought, changesAt = nowOffers, nowBought, os.clock() + left
		else
			changesAt = os.clock() + TRY_AGAIN_AFTER
		end
		if offer then
			message = if sent and worked == true
				then `\n<b>You bought 1 {UiText.escape(Parts.list[offer.id].name)}.</b>`
				else "\n<b>That didn't work. Check your Scrap and try again.</b>"
		end
		refresh()
	end

	for index = 1, BlackMarket.SCRAP_OFFERS do
		local card = Ui.item(dealGrid, index)
		cards[index] = card
		card.button.Activated:Connect(function()
			local offer = offers[index]
			if offer and not bought[offer.id] then
				picked = offer
				message = ""
				-- The Buy button is at the top.
				menu.panel.CanvasPosition = Vector2.zero
				refresh()
			end
		end)
	end
	for index = 1, LOCKED_DEALS do
		local card = Ui.item(lockedGrid, index)
		card.button.AutoButtonColor = false
		card.name.Text = "LOCKED"
		card.name.TextColor3 = Ui.colors.dim
		card.detail.Text = "Grade 7 and up"
		card.price.Text = UiText.colored("COMING SOON", Ui.colors.dim:ToHex())
		-- Over the empty 3D window.
		local mark = Ui.label(card.button, "?", 48, Ui.fonts.title)
		mark.Position = card.view.Position
		mark.Size = card.view.Size
		mark.TextColor3 = Ui.colors.line
		mark.TextXAlignment = Enum.TextXAlignment.Center
	end
	buyButton.Activated:Connect(function()
		if picked then
			load(picked)
		end
	end)
	HangarMenu.addTab(menu, "Black Market", function()
		message = ""
		menu.show()
		refresh()
		load(nil)
	end)
	menu.close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		if menu.isShown() and os.clock() >= changesAt then
			load(nil)
		end
		task.wait(REFRESH_EVERY)
	end
end

return MarketScreen
