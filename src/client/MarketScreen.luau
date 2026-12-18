--!strict
-- The shop's Black Market tab: today's discounted parts, each sold once to every player.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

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
	local close = HangarMenu.button(menu.panel, "Close", 1)
	local info = HangarMenu.button(menu.panel, "", 2)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y
	local buyButton = HangarMenu.button(menu.panel, "", 3)
	buyButton.BackgroundColor3 = HangarMenu.PICKED
	local rows: { TextButton } = {}

	local function refresh()
		local left = math.max(0, math.ceil(changesAt - os.clock()))
		local time = string.format("%d:%02d:%02d", left // 3600, left // 60 % 60, left % 60)
		info.Text = `New parts in {time}. You can buy each one once.{message}`
		local offer = picked
		buyButton.Visible = offer ~= nil
		if offer then
			buyButton.Text = `Buy {Parts.list[offer.id].name} for {offer.price} Scrap`
		end
		for index, row in rows do
			local shown = offers[index]
			row.Visible = shown ~= nil
			if shown then
				local part = Parts.list[shown.id]
				local off = math.floor(100 - shown.price / shown.normal * 100 + 0.5)
				local deal = `{shown.price} Scrap, normally {shown.normal} ({off}% off)`
				if bought[shown.id] then
					deal = "Bought today"
				end
				row.Text = `{part.name} ({Grades.names[part.grade]}-Grade)\n{deal}`
				row.BackgroundColor3 = if shown == offer then HangarMenu.PICKED else HangarMenu.DARK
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
				then `\nYou bought 1 {Parts.list[offer.id].name}.`
				else "\nThat didn't work. Check your Scrap and try again."
		end
		refresh()
	end

	for index = 1, BlackMarket.SCRAP_OFFERS do
		local row = HangarMenu.button(menu.panel, "", 10 + index)
		row.Size = UDim2.new(1, 0, 0, 60)
		rows[index] = row
		row.Activated:Connect(function()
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
	close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		if menu.panel.Visible and os.clock() >= changesAt then
			load(nil)
		end
		task.wait(REFRESH_EVERY)
	end
end

return MarketScreen
