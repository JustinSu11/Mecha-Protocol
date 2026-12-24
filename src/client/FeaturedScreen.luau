--!strict
-- The shop's Featured tab, where the shop opens: today's best Black Market deal big, with its timer and a buy
-- button, and a few more things worth a look beside it. Few choices first and one clear button follow Hick's law
-- and the isolation effect, as "The shop's look" in docs/DESIGN.md asks.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local Products = require(Shared:WaitForChild("Products"))
local Purchases = require(Shared:WaitForChild("Purchases"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local MarketScreen = require(script.Parent:WaitForChild("MarketScreen"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FeaturedScreen = {}

local REFRESH_EVERY = 0.2
-- How many smaller cards sit beside the big one: the next deals, and one for crates. Until a player has the starter pack,
-- it takes the place of the last deal.
-- The deal's clock with its words and alone, in pixels.
local TIMER_WIDTH, CLOCK_WIDTH = 200, 110
local BUY_WIDTH, CRATES_WIDTH = 84, 150
local SIDE_CARDS = 4
-- From this width the big card and the small ones sit side by side. Below it they stack.
local SIDE_BY_SIDE = 720
-- On a phone on its side they always do from this width, and the big card is as high as what shows without scrolling,
-- so its buy button is in view. That is a list lower than SHORT.
local SHORT, SHORT_SIDE_BY_SIDE, LOWEST = 380, 520, 160
-- The big card's share of the width side by side, and its height when stacked.
local HERO_SHARE, HERO_HEIGHT = 0.54, 300
local CARD_HEIGHT, GAP = 206, 10
-- How see-through the rays behind the big card's part are, and how far the small cards' pictures hop, in pixels.
local RAYS_FADE, HOP = 0.45, 10
local RAYS_IN = 4
-- The crate shown when the player has none to open: the cheapest one Scrap can buy.
local SHOWN_CRATE = "Rustbox"

-- What share of the normal price an offer takes off, in whole percent.
local function off(offer: BlackMarket.Offer): number
	return math.floor(100 - offer.price / offer.normal * 100 + 0.5)
end

function FeaturedScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Featured", 0, true, true)
	-- The Shop button opens this window.
	menu.toggle:Destroy()
	local panel = menu.panel

	local top = Instance.new("Frame")
	top.BackgroundTransparency = 1
	top.LayoutOrder = 1
	top.Parent = panel

	-- The big card: filled with the color of its part's grade like the small ones, so it stands out the most.
	local hero = Ui.panel(top)
	Ui.art(hero)
	-- Cuts the rays off a bit inside the card, because something that turns shows a few pixels past the edge that cuts it
	-- (seen in Studio on 2026-12-22).
	local behind = Instance.new("Frame")
	behind.BackgroundTransparency = 1
	behind.Position = UDim2.fromOffset(RAYS_IN, RAYS_IN)
	behind.Size = UDim2.new(1, -2 * RAYS_IN, 1, -2 * RAYS_IN)
	behind.ClipsDescendants = true
	behind.Parent = hero
	local rays = OfferCard.rays(behind, UDim2.fromScale(0.5, 0.5))
	rays.ImageTransparency = RAYS_FADE
	local raysScale = OfferMotion.scale(rays)
	-- Darker behind the words, which are white on every grade.
	local shade = Instance.new("Frame")
	shade.AnchorPoint = Vector2.new(0, 1)
	shade.Position = UDim2.fromScale(0, 1)
	shade.Size = UDim2.fromScale(1, 0.7)
	shade.BackgroundColor3 = Ui.colors.ink
	shade.BorderSizePixel = 0
	local shadeFade = Instance.new("UIGradient")
	shadeFade.Rotation = 90
	shadeFade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 0.35),
		NumberSequenceKeypoint.new(1, 0.15),
	})
	shadeFade.Parent = shade
	shade.Parent = hero
	local heroView = Ui.view(hero)
	heroView.AnchorPoint = Vector2.new(1, 0)
	local heroTag = Ui.label(hero, "", 18, Ui.fonts.title)
	heroTag.Position = UDim2.fromOffset(0, 0)
	heroTag.AutomaticSize = Enum.AutomaticSize.X
	heroTag.Size = UDim2.fromOffset(0, 28)
	heroTag.BackgroundTransparency = 0
	heroTag.BackgroundColor3 = Ui.colors.hazard
	heroTag.TextColor3 = Ui.colors.ink
	heroTag.TextWrapped = false
	Ui.pad(heroTag, 14, 0)
	-- The words and the button, from the bottom up.
	local words = Instance.new("Frame")
	words.AnchorPoint = Vector2.new(0, 1)
	words.BackgroundTransparency = 1
	words.Parent = hero
	local stack = Ui.list(words, 6)
	stack.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local heroName = Ui.label(words, "", 40, Ui.fonts.title)
	heroName.TextScaled = true
	heroName.LayoutOrder = 1
	local nameLimit = Instance.new("UITextSizeConstraint")
	TvScale.limit(nameLimit, 44)
	nameLimit.Parent = heroName
	local heroLine = Ui.label(words, "", 16)
	heroLine.Size = UDim2.new(1, 0, 0, 20)
	heroLine.TextTruncate = Enum.TextTruncate.AtEnd
	heroLine.TextWrapped = false
	heroLine.LayoutOrder = 2
	local heroPrice = Ui.label(words, "", 20, Ui.fonts.number)
	heroPrice.Size = UDim2.new(1, 0, 0, 26)
	heroPrice.RichText = true
	heroPrice.TextWrapped = false
	heroPrice.LayoutOrder = 3
	local actions = Instance.new("Frame")
	actions.BackgroundTransparency = 1
	actions.LayoutOrder = 4
	actions.Parent = words
	local actionRow = Ui.list(actions, 10, true)
	actionRow.VerticalAlignment = Enum.VerticalAlignment.Center
	local heroButton = Ui.button(actions, "", 1)
	heroButton.TextWrapped = false
	-- Scarcity: when the deal runs out.
	local timer = Ui.label(actions, "", 16, Ui.fonts.number)
	timer.TextScaled = true
	timer.TextXAlignment = Enum.TextXAlignment.Center
	local timerLimit = Instance.new("UITextSizeConstraint")
	TvScale.limit(timerLimit, 16)
	timerLimit.Parent = timer
	timer.BackgroundTransparency = 0
	timer.BackgroundColor3 = Ui.colors.well
	timer.TextColor3 = Ui.colors.rust
	timer.TextWrapped = false
	timer.RichText = true
	timer.LayoutOrder = 2
	Ui.pad(timer, 14, 0)
	Ui.stroke(timer)

	-- The small cards: a grid two wide.
	local side = Instance.new("Frame")
	side.BackgroundTransparency = 1
	side.Parent = top
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.fromOffset(GAP, GAP)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = side
	local cards: { Ui.Item } = {}
	-- What each small card opens.
	local opens: { string } = {}
	-- The part or crate each one shows, to open just that.
	local items: { [number]: string? } = {}
	for at = 1, SIDE_CARDS do
		local card = Ui.item(side, at)
		cards[at] = card
		card.button.Activated:Connect(function()
			if opens[at] then
				menu.hide()
				HangarMenu.open(opens[at], items[at])
			end
		end)
	end

	local function place()
		local width = TvScale.size(panel).X - 28
		local visible = TvScale.size(panel).Y - 28
		local isShort = visible < SHORT
		local isWide = width >= (if isShort then SHORT_SIDE_BY_SIDE else SIDE_BY_SIDE)
		local sideHeight = 2 * CARD_HEIGHT + GAP
		local tall = math.clamp(visible, LOWEST, if isWide then sideHeight else HERO_HEIGHT)
		-- On a low card the part stands beside its name instead of above it.
		heroView.Position = if isShort then UDim2.new(1, -6, 0, 6) else UDim2.new(1, -10, 0, 30)
		heroView.Size = if isShort then UDim2.new(0.5, 0, 1, -56) else UDim2.new(1, -20, 0.6, -30)
		-- The middle of the part.
		rays.Position = if isShort then UDim2.new(0.75, -6, 0.5, -22) else UDim2.new(0.5, 0, 0.3, 15)
		words.Position = if isShort then UDim2.new(0, 10, 1, -8) else UDim2.new(0, 18, 1, -16)
		words.Size = if isShort then UDim2.new(1, -20, 1, -36) else UDim2.new(1, -36, 1, -60)
		stack.Padding = UDim.new(0, if isShort then 2 else 6)
		heroName.Size = if isShort then UDim2.new(0.6, 0, 0, 30) else UDim2.new(1, 0, 0, 44)
		local button = if isShort then 44 else 56
		actions.Size = UDim2.new(1, 0, 0, button)
		heroButton.Size = UDim2.fromOffset(heroButton.Size.X.Offset, button)
		heroButton.TextSize = if isShort then 18 else 22
		if isWide then
			top.Size = UDim2.new(1, 0, 0, sideHeight)
			hero.Size = UDim2.new(HERO_SHARE, -GAP / 2, 0, tall)
			side.Position = UDim2.new(HERO_SHARE, GAP / 2, 0, 0)
			side.Size = UDim2.new(1 - HERO_SHARE, -GAP / 2, 1, 0)
		else
			top.Size = UDim2.new(1, 0, 0, tall + GAP + sideHeight)
			hero.Size = UDim2.new(1, 0, 0, tall)
			side.Position = UDim2.fromOffset(0, tall + GAP)
			side.Size = UDim2.new(1, 0, 0, sideHeight)
		end
		grid.CellSize = UDim2.new(0.5, -GAP / 2, 0, CARD_HEIGHT)
	end
	panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

	-- Its width is set, because a buy button that sizes itself to its text grows with its plate on a TV.
	local function setHero(text: string, width: number)
		heroButton.Text = text
		heroButton.Size = UDim2.fromOffset(width, heroButton.Size.Y.Offset)
	end
	-- In a narrow card only the time fits beside the button.
	local function showClock(lead: string, clock: string)
		local room = TvScale.size(actions).X - heroButton.Size.X.Offset - 10
		local isFull = room >= TIMER_WIDTH
		timer.Size = UDim2.fromOffset(if isFull then TIMER_WIDTH else CLOCK_WIDTH, 40)
		timer.Text = `{if isFull then lead .. " " else ""}<font color="#eef1f5">{clock}</font>`
	end

	local best: BlackMarket.Offer? = nil
	local function crateCount(): number
		local total = 0
		for id in Crates.list do
			local count = player:GetAttribute(`{id}Crates`)
			total += if typeof(count) == "number" then count else 0
		end
		return total
	end

	local function refresh()
		local offers, bought, left = MarketScreen.today()
		local open: { BlackMarket.Offer } = {}
		for _, offer in offers do
			if not bought[offer.id] then
				table.insert(open, offer)
			end
		end
		-- Anchoring: the biggest saving goes first.
		table.sort(open, function(a, b)
			return off(a) > off(b)
		end)
		best = open[1]
		local shows = menu.isShown()
		local clock = UiText.clock(math.max(left, 0))
		local deal = best
		if deal then
			local part = Parts.list[deal.id]
			Ui.paintArt(hero, Ui.gradeColor(part.grade), Ui.tier(part.grade))
			heroTag.Text = `TODAY'S BEST DEAL  -{off(deal)}%`
			heroName.Text = part.name
			heroLine.Text = PartInfo.short(deal.id)
			heroPrice.Text = `<s>{UiText.number(deal.normal)}</s>  {UiText.number(deal.price)} SCRAP`
			setHero("Buy", BUY_WIDTH)
			Ui.tintBuy(heroButton, deal.price)
			showClock("Ends in", clock)
			heroView.Visible, rays.Visible = true, true
			if shows then
				PartPreview.part(heroView, deal.id)
			end
		else
			Ui.paintArt(hero, Ui.colors.line, 0)
			heroTag.Text = "BLACK MARKET"
			heroName.Text = if #offers > 0 then "You bought every deal" else "Loading deals"
			heroLine.Text = "New stock comes every day."
			heroPrice.Text = ""
			setHero("See crates", CRATES_WIDTH)
			Ui.tint(heroButton, "Plain")
			showClock("New stock in", clock)
			heroView.Visible, rays.Visible = false, false
		end
		-- The next deals, then crates.
		local crates = crateCount()
		local pack = if player:GetAttribute("StarterPack") == nil then Products.offers("StarterPack", "")[1] else nil
		local packPrice = pack and RobuxPrices.get(pack.product)
		for at, card in cards do
			local offer = open[at + 1]
			card.tag.Visible = false
			items[at] = nil
			if at == SIDE_CARDS - 1 and packPrice then
				local shown = Purchases.STARTER_PARTS[1].id
				opens[at] = "Extras"
				card.button.Visible = true
				Ui.grade(card, Parts.list[shown].grade)
				card.name.Text = "Starter pack"
				card.detail.Text = "Parts, colors and Scrap"
				Ui.setPrice(card, `{UiText.number(packPrice)} ROBUX`)
				if shows then
					PartPreview.part(card.view, shown)
				end
			elseif at < SIDE_CARDS and offer then
				local part = Parts.list[offer.id]
				opens[at], items[at] = "Black Market", offer.id
				card.button.Visible = true
				Ui.grade(card, part.grade)
				card.name.Text = part.name
				card.detail.Text = PartInfo.short(offer.id)
				card.tag.Visible = true
				card.tag.Text = `-{off(offer)}%`
				card.tag.BackgroundColor3 = Ui.colors.bad
				card.tag.TextColor3 = Ui.colors.bone
				Ui.setPrice(
					card,
					`{UiText.colored(`<s>{UiText.number(offer.normal)}</s>`, Ui.colors.dim:ToHex())} {UiText.number(
						offer.price
					)} SCRAP`,
					Ui.scrap() >= offer.price
				)
				if shows then
					PartPreview.part(card.view, offer.id)
				end
			elseif at == SIDE_CARDS then
				local crate = Crates.list[SHOWN_CRATE]
				opens[at] = "Crates"
				items[at] = if crates > 0 then nil else SHOWN_CRATE
				card.button.Visible = crate ~= nil
				if crate then
					Ui.grade(card, Crates.usualGrade(crate))
					card.tag.Visible = crates > 0
					card.tag.Text = `{crates} TO OPEN`
					card.tag.BackgroundColor3 = Ui.colors.hazard
					card.tag.TextColor3 = Ui.colors.ink
					card.name.Text = if crates > 0 then "Open your crates" else crate.name
					card.detail.Text = `Usually {Grades.names[Crates.usualGrade(crate)]}`
					local canBuy = player:GetAttribute("CanBuyCrates") == true and crate.price ~= nil
					Ui.setPrice(
						card,
						if canBuy
							then `{UiText.number(crate.price or 0)} SCRAP`
							else UiText.colored("FROM PLAYING", Ui.colors.dim:ToHex()),
						not canBuy or Ui.scrap() >= (crate.price or 0)
					)
					if shows then
						PartPreview.crate(card.view, SHOWN_CRATE)
					end
				end
			else
				opens[at] = "Parts"
				card.button.Visible = false
			end
		end
		menu.update(true, true)
	end

	heroButton.Activated:Connect(function()
		local deal = best
		-- A grey button does nothing: the price on it says why.
		if deal and Ui.scrap() >= deal.price then
			MarketScreen.buy(deal)
		elseif deal then
			return
		else
			menu.hide()
			HangarMenu.open("Crates")
		end
		refresh()
	end)
	HangarMenu.addTab(menu, "Featured", function()
		menu.show()
		refresh()
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)
	-- The deal starts as a dark shape, lights up and keeps swinging. Everything around it takes short turns.
	local tagScale = OfferMotion.scale(heroTag)
	local opening: { MotionSteps.Step } = {
		{
			at = OfferMotion.FIRST,
			run = function()
				OfferMotion.light(heroView)
				OfferMotion.burst(raysScale)
			end,
		},
		{
			at = OfferMotion.FIRST + OfferMotion.BETWEEN,
			run = function()
				OfferMotion.stamp(tagScale)
			end,
		},
		{
			at = OfferMotion.PRICE_AT,
			run = function()
				BuyButton.pop(heroButton)
			end,
		},
	}
	local wave: { MotionSteps.Step } = {
		{
			at = (SIDE_CARDS + 1) * OfferMotion.BETWEEN,
			run = function()
				BuyButton.beat(heroButton)
			end,
		},
	}
	for at, card in cards do
		local home = card.view.Position
		table.insert(opening, {
			at = OfferMotion.FIRST + at * OfferMotion.BETWEEN,
			run = function()
				OfferMotion.light(card.view)
			end,
		})
		table.insert(wave, {
			at = at * OfferMotion.BETWEEN,
			run = function()
				OfferMotion.hop(card.view, home, UDim2.fromOffset(0, HOP))
			end,
		})
	end
	OfferMotion.play(hero, { opening = opening, wave = wave }, {
		page = function()
			return if menu.isShown() then "Featured" else nil
		end,
		ready = function()
			heroView.ImageColor3 = Color3.new()
			raysScale.Scale, tagScale.Scale = 0, 0
			BuyButton.hide(heroButton)
			for _, card in cards do
				card.view.ImageColor3 = Color3.new()
			end
		end,
		move = function(time)
			if best then
				PartPreview.aim(heroView, OfferMotion.swing(time))
			end
		end,
	})
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return FeaturedScreen
