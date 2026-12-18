--!strict
-- The shop's Black Market tab: today's discounted parts, each sold once to every player.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local MarketScreen = {}

local REFRESH_EVERY = 0.2
local TRY_AGAIN_AFTER = 5

function MarketScreen.start()
	local ask = assert(ReplicatedStorage:WaitForChild("BlackMarket", math.huge))
	if not ask:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Black Market", 0)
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
	Ui.tint(buyButton, "Hot")
	Ui.section(menu.panel, "Today's deals", 4)
	local rows: { Ui.Row } = {}

	local function refresh()
		local time = UiText.colored(UiText.clock(changesAt - os.clock()), Ui.colors.hazard:ToHex())
		info.Text = `New parts in <b>{time}</b>. You can buy each one once.{message}`
		local offer = picked
		buyButton.Visible = offer ~= nil
		if offer then
			buyButton.Text = `BUY {string.upper(Parts.list[offer.id].name)} FOR {UiText.number(offer.price)} SCRAP`
		end
		for index, row in rows do
			local shown = offers[index]
			row.button.Visible = shown ~= nil
			if shown then
				local part = Parts.list[shown.id]
				local off = math.floor(100 - shown.price / shown.normal * 100 + 0.5)
				local isBought = bought[shown.id] ~= nil
				local deal = `{Grades.names[part.grade]}-Grade, {off}% off {UiText.number(shown.normal)}`
				Ui.fillRow(
					row,
					part.name,
					if isBought then "Bought today" else deal,
					if isBought then "SOLD" else UiText.number(shown.price)
				)
				row.stripe.BackgroundColor3 = Ui.gradeColor(part.grade)
				row.title.TextColor3 = if isBought then Ui.colors.dim else Ui.gradeColor(part.grade)
				row.value.TextColor3 = if isBought then Ui.colors.dim else Ui.colors.scrap
				Ui.pickRow(row, shown == offer)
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
		local row = Ui.row(menu.panel, 10 + index)
		rows[index] = row
		row.button.Activated:Connect(function()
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
