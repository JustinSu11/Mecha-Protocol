--!strict
-- The shop's Featured tab, where the shop opens: today's best Black Market deal big, with its timer and a buy
-- button, and a few more things worth a look beside it. Few choices first and one clear button follow Hick's law
-- and the isolation effect, as "The shop's look" in docs/DESIGN.md asks.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local Crates = require(Shared:WaitForChild("Crates"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local MarketScreen = require(script.Parent:WaitForChild("MarketScreen"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local FeaturedScreen = {}

local REFRESH_EVERY = 0.2
-- How many smaller cards sit beside the big one: the next deals, and one for crates.
local SIDE_CARDS = 4
-- From this width the big card and the small ones sit side by side. Below it they stack.
local SIDE_BY_SIDE = 720
-- The big card's share of the width side by side, and its height when stacked.
local HERO_SHARE, HERO_HEIGHT = 0.54, 300
local CARD_HEIGHT, GAP = 206, 14
-- How fast the big card's part turns, in radians a second.
local TURN_SPEED = 0.5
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

	-- The big card: orange, with the part turning at its right.
	local hero = Instance.new("Frame")
	hero.BorderSizePixel = 0
	hero.ClipsDescendants = true
	Ui.corner(hero, 18)
	Ui.stroke(hero)
	local heroFade = Instance.new("UIGradient")
	heroFade.Rotation = 35
	heroFade.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromHex("#ffb020")),
		ColorSequenceKeypoint.new(0.55, Color3.fromHex("#ff6a00")),
		ColorSequenceKeypoint.new(1, Color3.fromHex("#c2410c")),
	})
	heroFade.Parent = hero
	hero.BackgroundColor3 = Color3.new(1, 1, 1)
	hero.Parent = top
	local heroView = Ui.view(hero)
	heroView.AnchorPoint = Vector2.new(1, 0)
	heroView.Position = UDim2.new(1, -10, 0, 10)
	heroView.Size = UDim2.fromScale(0.55, 0.62)
	local heroTag = Ui.label(hero, "", 18, Ui.fonts.title)
	heroTag.Position = UDim2.fromOffset(16, 14)
	heroTag.AutomaticSize = Enum.AutomaticSize.X
	heroTag.Size = UDim2.fromOffset(0, 28)
	heroTag.BackgroundTransparency = 0
	heroTag.BackgroundColor3 = Ui.colors.hazard
	heroTag.TextColor3 = Ui.colors.ink
	heroTag.TextWrapped = false
	heroTag.Rotation = -3
	Ui.pad(heroTag, 10, 0)
	Ui.corner(heroTag, 10)
	Ui.stroke(heroTag, nil, 2)
	-- The words and the button, from the bottom up.
	local words = Instance.new("Frame")
	words.AnchorPoint = Vector2.new(0, 1)
	words.Position = UDim2.new(0, 18, 1, -16)
	words.Size = UDim2.new(1, -36, 1, -60)
	words.BackgroundTransparency = 1
	words.Parent = hero
	local stack = Ui.list(words, 6)
	stack.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local heroName = Ui.label(words, "", 40, Ui.fonts.title)
	heroName.Size = UDim2.new(1, 0, 0, 44)
	heroName.TextScaled = true
	heroName.LayoutOrder = 1
	Ui.outline(heroName)
	local nameLimit = Instance.new("UITextSizeConstraint")
	nameLimit.MaxTextSize = 44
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
	Ui.outline(heroPrice)
	local actions = Instance.new("Frame")
	actions.Size = UDim2.new(1, 0, 0, 56)
	actions.BackgroundTransparency = 1
	actions.LayoutOrder = 4
	actions.Parent = words
	local actionRow = Ui.list(actions, 10, true)
	actionRow.VerticalAlignment = Enum.VerticalAlignment.Center
	local heroButton = Ui.button(actions, "", 1)
	heroButton.AutomaticSize = Enum.AutomaticSize.X
	heroButton.Size = UDim2.fromOffset(0, 56)
	heroButton.TextSize = 22
	heroButton.TextWrapped = false
	Ui.pad(heroButton, 18, 0)
	-- Scarcity: when the deal runs out.
	local timer = Ui.label(actions, "", 16, Ui.fonts.number)
	timer.AutomaticSize = Enum.AutomaticSize.X
	timer.Size = UDim2.fromOffset(0, 40)
	timer.BackgroundTransparency = 0
	timer.BackgroundColor3 = Color3.fromHex("#3b2a00")
	timer.TextColor3 = Color3.fromHex("#ffcf2e")
	timer.TextWrapped = false
	timer.RichText = true
	timer.LayoutOrder = 2
	Ui.pad(timer, 14, 0)
	Ui.corner(timer, 999)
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
	for at = 1, SIDE_CARDS do
		local card = Ui.item(side, at)
		cards[at] = card
		card.button.Activated:Connect(function()
			if opens[at] then
				menu.hide()
				HangarMenu.open(opens[at])
			end
		end)
	end

	local function place()
		local width = panel.AbsoluteSize.X - 28
		local isWide = width >= SIDE_BY_SIDE
		local sideHeight = 2 * CARD_HEIGHT + GAP
		if isWide then
			top.Size = UDim2.new(1, 0, 0, sideHeight)
			hero.Size = UDim2.new(HERO_SHARE, -GAP / 2, 1, 0)
			side.Position = UDim2.new(HERO_SHARE, GAP / 2, 0, 0)
			side.Size = UDim2.new(1 - HERO_SHARE, -GAP / 2, 1, 0)
		else
			top.Size = UDim2.new(1, 0, 0, HERO_HEIGHT + GAP + sideHeight)
			hero.Size = UDim2.new(1, 0, 0, HERO_HEIGHT)
			side.Position = UDim2.fromOffset(0, HERO_HEIGHT + GAP)
			side.Size = UDim2.new(1, 0, 0, sideHeight)
		end
		grid.CellSize = UDim2.new(0.5, -GAP / 2, 0, CARD_HEIGHT)
	end
	panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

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
			heroTag.Text = `TODAY'S BEST DEAL  -{off(deal)}%`
			heroName.Text = part.name
			heroLine.Text = PartInfo.short(deal.id)
			heroPrice.Text = `<s>{UiText.number(deal.normal)}</s>  {UiText.number(deal.price)} SCRAP`
			heroButton.Text = "Buy"
			Ui.tintBuy(heroButton, deal.price)
			timer.Text = `Ends in <font color="#ffffff">{clock}</font>`
			heroView.Visible = true
			if shows then
				PartPreview.part(heroView, deal.id)
			end
		else
			heroTag.Text = "BLACK MARKET"
			heroName.Text = if #offers > 0 then "You bought every deal" else "Loading deals"
			heroLine.Text = "New stock comes every day."
			heroPrice.Text = ""
			heroButton.Text = "See crates"
			Ui.tint(heroButton, "Plain")
			timer.Text = `New stock in <font color="#ffffff">{clock}</font>`
			heroView.Visible = false
		end
		-- The next deals, then crates.
		local crates = crateCount()
		for at, card in cards do
			local offer = open[at + 1]
			card.tag.Visible = false
			if at < SIDE_CARDS and offer then
				local part = Parts.list[offer.id]
				opens[at] = "Black Market"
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
				card.button.Visible = crate ~= nil
				if crate then
					local bestGrade = 1
					for grade in crate.odds do
						bestGrade = math.max(bestGrade, grade)
					end
					Ui.grade(card, bestGrade)
					card.tag.Visible = crates > 0
					card.tag.Text = `{crates} TO OPEN`
					card.tag.BackgroundColor3 = Ui.colors.hazard
					card.tag.TextColor3 = Ui.colors.ink
					card.name.Text = if crates > 0 then "Open your crates" else crate.name
					card.detail.Text = "Best grade"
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
	menu.close.Activated:Connect(function()
		menu.hide()
	end)
	local turn = PartPreview.TURN
	RunService.PreRender:Connect(function(step)
		if best and menu.isShown() then
			turn += step * TURN_SPEED
			PartPreview.aim(heroView, turn)
		end
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return FeaturedScreen
