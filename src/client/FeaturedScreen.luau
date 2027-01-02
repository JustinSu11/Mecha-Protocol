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
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FeaturedScreen = {}

local REFRESH_EVERY = 0.2
-- How many smaller cards sit beside the big one: the next deals, and one for crates. Until a player has the starter pack,
-- it takes the place of the last deal.
local pick = Ui.pick
local BUY_WIDTH, CRATES_WIDTH = pick(250, 150), pick(150, 100)
local SIDE_CARDS = 4
-- From this width the big card and the small ones sit side by side and fill the window. Below it they stack, and then the
-- big one is this tall, and the small ones too.
local SIDE_BY_SIDE = pick(720, 520)
local STACKED_HERO, STACKED_CARD = pick(420, 300), pick(206, 160)
-- The big card's share of the width side by side, the least height for that, and the gap between cards.
local HERO_SHARE, LEAST_HEIGHT, GAP = 0.54, pick(420, 240), pick(10, 5)
-- The letters on the big card: its tag, the name, the line, the price, the button and the clock.
local TAG_TEXT, NAME_TEXT, LINE_TEXT = pick(24, 15), pick(54, 28), pick(20, 16)
local PRICE_TEXT, BUY_TEXT, CLOCK_TEXT = pick(22, 15), pick(26, 17), pick(18, 13)
local OLD_TEXT = pick(16, 13)
-- The room around the words, between two of them, inside the tag, and how high the button and the clock are.
local PAD, LINE_GAP, TAG_ROOM, BUY_HEIGHT = pick(18, 8), pick(6, 2), pick(14, 8), pick(78, 46)
local CLOCK_ROOM, CLOCK_HEIGHT, BUTTON_GAP = pick(14, 8), pick(44, 30), pick(14, 8)
-- The big card's background: how much of the grade's color its foot has, and where the middle is. The light behind the part: its middle and its size as shares of the card, and how see-through it is.
local FOOT_COLOR, MIDDLE_AT = 0.42, 0.55
local LIGHT_AT, LIGHT_SIZE, LIGHT_FADE = UDim2.fromScale(0.5, 0.38), UDim2.fromScale(0.93, 0.87), 0.31
-- How far the grade's color glows into the card and out of it, in pixels, and how see-through that is.
local GLOW_IN, GLOW_OUT, GLOW_FADE = 22, 16, 0.5
-- How far the small cards' pictures hop, in pixels.
local HOP = pick(10, 6)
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
	local light = hero:FindFirstChild("Spot")
	if light and light:IsA("Frame") then
		light.Position, light.Size = LIGHT_AT, LIGHT_SIZE
	end
	local heroView = Ui.view(hero)
	heroView.AnchorPoint = Vector2.new(0.5, 0)
	heroView.ZIndex = 2
	local heroTag = Ui.label(hero, "", TAG_TEXT, Ui.fonts.title)
	heroTag.TextSize = Ui.text(TAG_TEXT, TAG_TEXT)
	heroTag.AutomaticSize = Enum.AutomaticSize.X
	heroTag.Size = UDim2.fromOffset(0, heroTag.TextSize + 8)
	heroTag.BackgroundTransparency = 0
	heroTag.TextWrapped = false
	heroTag.ZIndex = 3
	Ui.pad(heroTag, TAG_ROOM, 0)
	Ui.stroke(heroTag, nil, 3)
	-- The words, from the bottom up. `under` is how far the last line is from the card's foot.
	local under = PAD + BUY_HEIGHT + LINE_GAP
	local function line(letters: number, font: Font?): TextLabel
		local label = Ui.label(hero, "", letters, font)
		label.TextSize = Ui.text(letters, letters)
		label.AnchorPoint = Vector2.new(0, 1)
		label.Position = UDim2.new(0, PAD, 1, -under)
		label.Size = UDim2.new(1, -2 * PAD, 0, label.TextSize)
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
		label.ZIndex = 3
		under += label.TextSize + LINE_GAP
		return label
	end
	local heroPrice = line(PRICE_TEXT, Ui.fonts.number)
	heroPrice.RichText = true
	local heroLine = line(LINE_TEXT)
	local lineColor, lineScale = heroLine.TextColor3, OfferMotion.scale(heroLine)
	local heroName = line(NAME_TEXT, Ui.fonts.title)
	heroName.TextTruncate = Enum.TextTruncate.None
	heroName.TextScaled = true
	local nameLimit = Instance.new("UITextSizeConstraint")
	TvScale.limit(nameLimit, Ui.text(NAME_TEXT, NAME_TEXT))
	nameLimit.Parent = heroName
	-- Its letters are all capitals, so the lower part of its line is empty and the next one moves up.
	heroName.Position += UDim2.fromOffset(0, NAME_TEXT // 4)
	local actions = Instance.new("Frame")
	actions.AnchorPoint = Vector2.new(0, 1)
	actions.Position = UDim2.new(0, PAD, 1, -PAD)
	actions.Size = UDim2.new(1, -2 * PAD, 0, BUY_HEIGHT)
	actions.BackgroundTransparency = 1
	actions.ZIndex = 3
	actions.Parent = hero
	local actionRow = Ui.list(actions, BUTTON_GAP, true)
	actionRow.VerticalAlignment = Enum.VerticalAlignment.Center
	local heroButton = Ui.button(actions, "", 1)
	heroButton.TextWrapped = false
	heroButton.TextSize = Ui.text(BUY_TEXT, BUY_TEXT)
	heroButton.ZIndex = 3
	-- Scarcity: when the deal runs out.
	local timer = Ui.label(actions, "", CLOCK_TEXT, Ui.fonts.number)
	timer.TextSize = Ui.text(CLOCK_TEXT, CLOCK_TEXT)
	timer.TextXAlignment = Enum.TextXAlignment.Center
	timer.BackgroundTransparency = 0
	timer.BackgroundColor3 = Ui.colors.well
	timer.TextColor3 = Ui.colors.head
	timer.TextWrapped = false
	timer.LayoutOrder = 2
	timer.ZIndex = 3
	Ui.stroke(timer)
	-- Colors the big card like its part's grade.
	local function paintHero(color: Color3)
		Ui.paintArt(hero, color, 0)
		local fade = hero:FindFirstChild("Fade")
		if fade and fade:IsA("UIGradient") then
			fade.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0, color:Lerp(Color3.new(1, 1, 1), 0.12)),
				ColorSequenceKeypoint.new(MIDDLE_AT, color:Lerp(Color3.new(), 0.25)),
				ColorSequenceKeypoint.new(1, Ui.colors.steel:Lerp(color, FOOT_COLOR)),
			})
		end
		if light and light:IsA("Frame") then
			light.BackgroundTransparency = LIGHT_FADE
		end
		Ui.glow(hero, color, GLOW_IN, true, GLOW_FADE)
		Ui.glow(hero, color, GLOW_OUT, false, GLOW_FADE)
	end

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
		local around = panel:FindFirstChildOfClass("UIPadding")
		local sides = if around then around.PaddingLeft.Offset + around.PaddingRight.Offset else 0
		local ends = if around then around.PaddingTop.Offset + around.PaddingBottom.Offset else 0
		local room = TvScale.size(panel)
		local isWide = room.X - sides >= SIDE_BY_SIDE
		local tall = if isWide then math.max(room.Y - ends, LEAST_HEIGHT) else STACKED_HERO
		local card = if isWide then (tall - GAP) // 2 else STACKED_CARD
		-- The part stands between the tag and the name.
		local above = heroTag.Size.Y.Offset
		heroView.Position = UDim2.new(0.5, 0, 0, above)
		heroView.Size = UDim2.new(1, -20, 1, -above - under + NAME_TEXT // 4)
		if isWide then
			top.Size = UDim2.new(1, 0, 0, tall)
			hero.Size = UDim2.new(HERO_SHARE, 0, 0, tall)
			side.Position = UDim2.new(HERO_SHARE, GAP, 0, 0)
			side.Size = UDim2.new(1 - HERO_SHARE, -GAP, 1, 0)
		else
			top.Size = UDim2.new(1, 0, 0, tall + 2 * (card + GAP))
			hero.Size = UDim2.new(1, 0, 0, tall)
			side.Position = UDim2.fromOffset(0, tall + GAP)
			side.Size = UDim2.new(1, 0, 0, 2 * card + GAP)
		end
		grid.CellSize = UDim2.new(0.5, -math.ceil(GAP / 2), 0, card)
	end
	panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

	-- Its width is set, because a buy button that sizes itself to its text grows with its plate on a TV.
	local function setHero(text: string, width: number)
		heroButton.Text = text
		heroButton.Size = UDim2.fromOffset(width, BUY_HEIGHT)
	end
	-- As wide as the words are with every digit a 0, so the box doesn't twitch with every second. In a narrow card only
	-- the time fits beside the button.
	local measured, wide = "", 0
	local function showClock(lead: string, clock: string)
		local steady = string.gsub(`{lead} {clock}`, "%d", "0")
		if measured ~= steady then
			measured = steady
			wide = Ui.textWidth(steady, timer.FontFace, timer.TextSize) or 0
		end
		local width = wide + 2 * CLOCK_ROOM
		local isFull = TvScale.size(actions).X - heroButton.Size.X.Offset - BUTTON_GAP >= width
		timer.Size = UDim2.fromOffset(if isFull then width else width * 0.6, CLOCK_HEIGHT)
		timer.Text = if isFull then `{lead} {clock}` else clock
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
		-- The most valuable deal they can pay for goes first. By the percentage alone it was often a Junk part.
		table.sort(open, function(a: BlackMarket.Offer, b: BlackMarket.Offer): boolean
			local scrap = Ui.scrap()
			local canA, canB = scrap >= a.price, scrap >= b.price
			if canA ~= canB then
				return canA
			elseif a.normal ~= b.normal then
				return a.normal > b.normal
			end
			return off(a) > off(b)
		end)
		best = open[1]
		local shows = menu.isShown()
		local clock = UiText.clock(math.max(left, 0))
		local deal = best
		if deal then
			local part = Parts.list[deal.id]
			paintHero(Ui.gradeColor(part.grade))
			Ui.dealPlate(heroTag)
			heroTag.Text = `DEAL OF THE DAY  -{off(deal)}%`
			heroName.Text = string.upper(part.name)
			-- A player who can't pay reads how much is missing, before they press.
			local short = deal.price - Ui.scrap()
			heroLine.Text = if short > 0
				then `You need {UiText.number(short)} more Scrap.`
				else `{Grades.shown[part.grade]} · {PartInfo.short(deal.id)}`
			heroLine.TextColor3 = if short > 0 then Ui.colors.short else lineColor
			heroPrice.TextColor3 = Ui.colors.head
			-- The old price is smaller than the one on the button, so it isn't read as the price.
			local was = `<font size="{Ui.text(OLD_TEXT, OLD_TEXT)}">WAS <s>{UiText.number(deal.normal)}</s></font>`
			heroPrice.Text =
				`{UiText.colored(was, Ui.colors.dim:ToHex())}   YOU SAVE {UiText.number(deal.normal - deal.price)}`
			setHero(`Buy for {UiText.number(deal.price)} SCRAP`, BUY_WIDTH)
			Ui.tintBuy(heroButton, deal.price)
			showClock("Ends in", clock)
			heroView.Visible = true
			if shows then
				PartPreview.part(heroView, deal.id)
			end
		else
			paintHero(Ui.colors.dim)
			Ui.countPlate(heroTag)
			heroTag.Text = "BLACK MARKET"
			heroName.Text = if #offers > 0 then "YOU BOUGHT EVERY DEAL" else "LOADING DEALS"
			heroLine.Text = "New stock comes every day."
			heroLine.TextColor3 = lineColor
			Ui.writePrice(heroPrice, "")
			setHero("See crates", CRATES_WIDTH)
			Ui.tint(heroButton, "Plain")
			showClock("New stock in", clock)
			heroView.Visible = false
		end
		-- The next deals, then crates.
		local crates = crateCount()
		local pack = if player:GetAttribute("StarterPack") == nil then Products.offers("StarterPack", "")[1] else nil
		local packPrice = pack and RobuxPrices.get(pack.product)
		-- While its price is on the way the pack keeps its place.
		local hasPack = pack ~= nil and (packPrice ~= nil or RobuxPrices.isWaiting(pack.product))
		for at, card in cards do
			local offer = open[at + 1]
			card.tag.Visible = false
			items[at] = nil
			if at == SIDE_CARDS - 1 and pack and hasPack then
				local shown = Purchases.STARTER_PARTS[1].id
				opens[at] = "Extras"
				card.button.Visible = true
				Ui.grade(card, Parts.list[shown].grade)
				card.name.Text = "Starter pack"
				card.detail.Text = "2 legs, 1 gun, Scrap"
				Ui.setPrice(
					card,
					if packPrice
						then `{UiText.number(packPrice)} ROBUX`
						else UiText.colored(RobuxPrices.without(pack.product), Ui.colors.dim:ToHex())
				)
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
				Ui.dealTag(card.tag)
				Ui.setPrice(card, `{UiText.number(offer.price)} SCRAP`, Ui.scrap() >= offer.price, offer.normal)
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
					Ui.countTag(card.tag)
					card.name.Text = if crates > 0 then "Open your crates" else crate.name
					card.detail.Text = `Usually {Grades.shown[Crates.usualGrade(crate)]}`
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
		if deal and Ui.scrap() >= deal.price then
			MarketScreen.buy(deal)
		elseif deal then
			-- The server would refuse it. The line that says how much is missing jumps out.
			Track.short(deal.id)
			refresh()
			OfferMotion.beat(lineScale)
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
			tagScale.Scale = 0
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
