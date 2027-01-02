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
local GridFit = require(Shared:WaitForChild("GridFit"))
local HeldParts = require(Shared:WaitForChild("HeldParts"))
local Parts = require(Shared:WaitForChild("Parts"))
local Products = require(Shared:WaitForChild("Products"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartCard = require(script.Parent:WaitForChild("PartCard"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local CrateScreen = {}

local REFRESH_EVERY = 0.2
-- The chip that takes the mark off the part being chased.
local NO_MARK = "NO MARK"
-- Cheapest first. The last two are the Robux crates, which only hold their place until they have products.
local ORDER = { "Rustbox", "Lockbox", "Warden", "Doomsday", "Contraband", "Kingpin" }
local SMALL_ROW = 32
-- How high the buttons of a page are: the main one, which buys or opens, and the rest.
local BIG, SMALL = Ui.pick(56, 44), Ui.tall(34)
-- A chip is one of a few things to choose between: how tall it is, the room beside its word, and the gap to the next.
local CHIP_HEIGHT, CHIP_ROOM, CHIP_GAP, CHIP_TEXT = Ui.tall(Ui.pick(30, 28)), Ui.pick(12, 9), Ui.pick(4, 3), 13
-- The room for a chance in such a row, and the narrowest list where the longest name still fits with its grade behind it.
local CHANCE_WIDTH, NAMES_WIDTH = 74, 260
-- The most ways to buy one Robux crate, such as 1, 5 or 10 at once.
local MOST_OFFERS = 3
-- The names of the smaller sizes. The biggest has the BEST strip and says how many it holds.
local OFFER_NAMES = { "GOOD", "BETTER" }
-- The offers' colors from the smallest to the best, and how tall one is for its width.
local OFFER_TINTS: { OfferCard.Tint } = { "Steel", "Blue", "Gold" }
local OFFER_GAP, OFFER_TALL, OFFER_MOST = Ui.pick(10, 5), 1.42, 230
-- The gap between two buttons that stand side by side below the list.
local PAIR_GAP = Ui.pick(8, 6)
-- Where things stand in a page's list: the chance of each grade, the bundles, what only some crates have, the kind of
-- part and the exact chance of every part. Who has a crate to open gets the kind first, because it decides what comes.
local GRADES, BUNDLES, KIND_LATER, PARTS, KIND_FIRST = 200, 250, 400, 500, 6
-- The crates of an offer fall in from this high above their place, as a share of the card.
local ABOVE = UDim2.fromScale(0, 0.9)
-- The part being chased, how wide the button beside it is, and the least room its name needs between or beside them.
local MARK_ART, MARK_BUTTON, MARK_WORDS = 64, 76, 100
-- The cards to choose it from end this high above the bottom, because BACK sits there.
local BACK_ROOM = 56
-- They are at least this wide.
local PICK_WIDTH, PICK_GAP = 128, Ui.pick(10, 5)
-- When a wave begins, the best pile rattles. Its price beats this many seconds later.
local PRICE_BEAT = 0.72

-- Whole numbers stay short, and small chances keep every digit.
local function percent(value: number): string
	return (string.gsub(string.gsub(string.format("%.4f", value), "0+$", ""), "%.$", "")) .. "%"
end

-- Makes a button one of the chips in a row, as wide as its words.
local function chip(button: TextButton, words: string)
	button.TextSize = Ui.text(CHIP_TEXT, 11)
	button.TextWrapped = false
	button.Size = UDim2.fromOffset(TextPx.capitals(words, Ui.pick(CHIP_TEXT, 11)) + 2 * CHIP_ROOM, CHIP_HEIGHT)
end

-- Two buttons side by side, or one over the whole width.
local function pair(row: Frame, first: GuiButton, second: GuiButton)
	local both = first.Visible and second.Visible
	row.Visible = first.Visible or second.Visible
	first.Size = if both then UDim2.new(0.5, -PAIR_GAP / 2, 1, 0) else UDim2.fromScale(1, 1)
	second.Size = if both then UDim2.new(0.5, -PAIR_GAP / 2, 1, 0) else UDim2.fromScale(1, 1)
	second.AnchorPoint, second.Position = Vector2.new(1, 0), UDim2.fromScale(1, 0)
end

-- Text that stands straight on a page's panel, with no box of its own inside it.
local function bare(box: Frame, isBare: boolean)
	box.BackgroundTransparency = if isBare then 1 else Ui.PANEL_FADE
	local edge = box:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Enabled = not isBare
	end
	local around = box:FindFirstChildOfClass("UIPadding")
	if around then
		local sides = UDim.new(0, if isBare then 0 else 12)
		around.PaddingLeft, around.PaddingRight = sides, sides
	end
end

function CrateScreen.start()
	local player = Players.LocalPlayer
	local open = assert(ReplicatedStorage:WaitForChild("OpenCrate", math.huge))
	local buy = assert(ReplicatedStorage:WaitForChild("BuyCrate", math.huge))
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	local markRemote = assert(ReplicatedStorage:WaitForChild("MarkForbidden", math.huge))
	if not open:IsA("RemoteFunction") or not buy:IsA("RemoteFunction") or not buyProduct:IsA("RemoteFunction") then
		return
	end
	if not markRemote:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Crates", 0, true, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()
	local panel = menu.panel

	local choice = Crates.CHOICES[1]
	local message = "Pick a crate to see what is inside."
	local busy = false
	-- The crate whose page is on the screen. Players can only buy from there, where all its odds are.
	local viewing: string? = nil
	-- How far the list of crates was scrolled when a page opened.
	local leftAt = Vector2.zero
	-- How the last try to buy on this page went, or what arrived.
	local bought: { id: string, worked: boolean, text: string }? = nil
	-- Whether the player is choosing the part to chase, and which kind of part the cards show.
	local picking = false
	local pickKind = choice
	-- How many waiting crates the player has seen in this window, for the red dot.
	local seen = 0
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
	local info, infoBox = Ui.card(panel, 1)
	-- The picked crate's page: the crate standing in the hangar at the left, and the rest in the panel at the right.
	local stand = Ui.stand(menu.side)
	local kindTitle = Ui.section(panel, "Kind of part you want", 6)
	local kindRow = Instance.new("Frame")
	kindRow.BackgroundTransparency = 1
	kindRow.Size = UDim2.new(1, 0, 0, CHIP_HEIGHT)
	kindRow.LayoutOrder = 7
	kindRow.Parent = panel
	Ui.list(kindRow, CHIP_GAP, true)
	-- What ten opened at once always hold.
	local promiseText, promiseBox = Ui.card(panel, 310)
	bare(promiseBox, true)

	-- Below the list, always in sight: how the last try to buy went, the buttons to open, and the ones to buy.
	local noteText = Ui.label(menu.actions, "", 15, Ui.fonts.strong)
	noteText.Size = UDim2.new(1, 0, 0, 20)
	Ui.fitText(noteText, 20)
	noteText.LayoutOrder = 1
	local function buttonRow(order: number): Frame
		local row = Instance.new("Frame")
		row.BackgroundTransparency = 1
		row.Size = UDim2.new(1, 0, 0, BIG)
		row.LayoutOrder = order
		row.Parent = menu.actions
		return row
	end
	local openRow, buyRow = buttonRow(2), buttonRow(3)
	local openButton = Ui.button(openRow, "", 1)
	openButton.TextSize = Ui.text(22, 16)
	-- The crate is already theirs, so opening it costs nothing.
	Ui.tint(openButton, "Main")
	local openManyButton = Ui.button(openRow, "", 2)
	openManyButton.TextSize = Ui.text(22, 16)
	local buyButton = Ui.button(buyRow, "", 1)
	buyButton.TextSize = Ui.text(22, 16)
	-- One crate for Robux. The bundles are cards in the list.
	local robuxButton = Ui.button(buyRow, "", 2)
	robuxButton.TextSize = Ui.text(22, 16)

	-- The chase of a crate whose chance climbs: the marked part, how far along it is, and the rule in numbers.
	local chaseTitle = Ui.section(panel, "Your chase", 311)
	local chaseRow = Instance.new("Frame")
	chaseRow.BackgroundTransparency = 1
	chaseRow.Size = UDim2.new(1, 0, 0, MARK_ART)
	chaseRow.LayoutOrder = 312
	chaseRow.Parent = panel
	local markArt = Instance.new("Frame")
	markArt.Size = UDim2.fromOffset(MARK_ART, MARK_ART)
	markArt.BorderSizePixel = 0
	markArt.Parent = chaseRow
	Ui.art(markArt)
	Ui.paintArt(markArt, Ui.gradeColor(#Grades.names), Ui.tier(#Grades.names))
	local markView = Ui.view(markArt)
	markView.Size = UDim2.fromScale(1, 1)
	markView.ZIndex = 3
	local markName = Ui.label(chaseRow, "", 15, Ui.fonts.title)
	markName.TextTruncate = Enum.TextTruncate.AtEnd
	local markLine = Ui.label(chaseRow, "", 13)
	markLine.TextColor3 = Ui.colors.dim
	markLine.TextYAlignment = Enum.TextYAlignment.Top
	markLine.TextTruncate = Enum.TextTruncate.AtEnd
	local chooseButton = Ui.button(chaseRow, "", 0)
	chooseButton.AnchorPoint = Vector2.new(1, 0)
	chooseButton.TextSize = Ui.text(15)
	-- On a small phone the button goes below, and on an upright one the words go below the picture too.
	local function fitChase()
		local width = TvScale.size(chaseRow).X
		local isBeside = width >= MARK_ART + 10 + MARK_WORDS + 10 + MARK_BUTTON
		local isStacked = width < MARK_ART + 10 + MARK_WORDS
		local x, y = if isStacked then 0 else MARK_ART + 10, if isStacked then MARK_ART + 4 else 6
		local taken = x + (if isBeside then MARK_BUTTON + 10 else 0)
		local nameTall = if isStacked then 46 else 26
		markName.TextWrapped = isStacked
		markName.Position = UDim2.fromOffset(x, y)
		markName.Size = UDim2.new(1, -taken, 0, nameTall)
		markLine.Position = UDim2.fromOffset(x, y + nameTall)
		markLine.Size = UDim2.new(1, -taken, 0, 32)
		local below = y + nameTall + 32 + 6
		local tall = SMALL
		chooseButton.Position = UDim2.new(1, 0, 0, if isBeside then (MARK_ART - tall) / 2 else below)
		chooseButton.Size = if isBeside then UDim2.fromOffset(MARK_BUTTON, tall) else UDim2.new(1, 0, 0, tall)
		chaseRow.Size = UDim2.new(1, 0, 0, if isBeside then MARK_ART else below + tall)
	end
	chaseRow:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitChase)
	fitChase()
	local chaseBar = Ui.bar(panel, Ui.colors.meter)
	chaseBar.frame.Size = UDim2.new(1, 0, 0, 8)
	chaseBar.frame.LayoutOrder = 313
	chaseBar.fill.ZIndex = 2
	-- The crates with a raised chance, and a line where they start.
	local climb = assert(Crates.list.Kingpin.climb, "The Kingpin has a climb")
	local guarantee = assert(Crates.list.Kingpin.guarantee, "The Kingpin has a guarantee")
	local zone = Instance.new("Frame")
	zone.Position = UDim2.fromScale((climb.from - 1) / guarantee, 0)
	zone.Size = UDim2.fromScale(1 - (climb.from - 1) / guarantee, 1)
	zone.BackgroundColor3 = Ui.gradeColor(#Grades.names)
	zone.BackgroundTransparency = 0.6
	zone.BorderSizePixel = 0
	zone.Parent = chaseBar.frame
	local start = Instance.new("Frame")
	start.Position = UDim2.new((climb.from - 1) / guarantee, 0, 0, -3)
	start.Size = UDim2.new(0, 2, 1, 6)
	start.BackgroundColor3 = Ui.colors.bone
	start.BorderSizePixel = 0
	start.ZIndex = 3
	Ui.stroke(start, Ui.colors.ink)
	start.Parent = chaseBar.frame
	local chaseSince = Ui.label(panel, "", 13)
	chaseSince.Size = UDim2.new(1, 0, 0, 20)
	Ui.fitText(chaseSince, 20)
	chaseSince.LayoutOrder = 314
	local chaseText, chaseBox = Ui.card(panel, 315)
	bare(chaseBox, true)
	local chaseItems: { GuiObject } = { chaseTitle, chaseRow, chaseBar.frame, chaseSince, chaseBox }

	-- The cards to choose the chased part from, over the whole width of the shop.
	local noMarkButton = Ui.button(kindRow, NO_MARK, #Crates.CHOICES + 1)
	chip(noMarkButton, NO_MARK)
	local pickGrid = Instance.new("Frame")
	pickGrid.BackgroundTransparency = 1
	pickGrid.LayoutOrder = 17
	local pickLayout = Instance.new("UIGridLayout")
	pickLayout.CellPadding = UDim2.fromOffset(PICK_GAP, PICK_GAP)
	pickLayout.SortOrder = Enum.SortOrder.LayoutOrder
	pickLayout.Parent = pickGrid
	pickGrid.Parent = panel
	local function fitPicks()
		local width = TvScale.size(pickGrid).X
		Ui.fill(pickGrid, pickLayout, GridFit.columns(width, PICK_WIDTH, PICK_GAP), PICK_GAP, math.floor)
		pickGrid.Size = UDim2.new(1, 0, 0, pickLayout.AbsoluteContentSize.Y / TvScale.now())
	end
	pickGrid:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitPicks)
	pickLayout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fitPicks)
	local pickCards: { [string]: PartCard.Card } = {}
	local crateTitle = Ui.section(panel, "Crates", 320)
	-- All six crates side by side on a PC.
	local crateGrid = Ui.cards(panel, 321, not TvScale.isPhone(), Ui.pick(330, 150), Ui.pick(0.41, 0.45))

	-- The Robux offers side by side, right after the chance of each grade. Each whole card is a button.
	local offerRow = Instance.new("Frame")
	offerRow.BackgroundTransparency = 1
	offerRow.LayoutOrder = BUNDLES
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
	-- Makes the cards share the row's width, with a gap at both ends for the one that grows under the pointer.
	local function fitOffers(shown: number)
		local each = (TvScale.size(offerRow).X - (shown + 1) * OFFER_GAP) / math.max(shown, 1)
		local width = math.floor(math.clamp(each, 1, OFFER_MOST))
		local tall = math.floor(width * OFFER_TALL)
		for _, offer in offers do
			offer.button.Size = UDim2.fromOffset(width, tall)
		end
		-- A card grows a little under the pointer.
		offerRow.Size = UDim2.new(1, 0, 0, tall + 8)
	end
	-- How many of the crate on the screen the player had a moment ago, to notice when a purchase arrives.
	local hadBefore = 0
	local oddsItems: { Instance } = {}
	local oddsShown = ""
	-- How many crates of this kind in a row didn't hold its best grade, and the part the player marked.
	local function chase(crate: Crates.Crate): (number, string?)
		local within = player:GetAttribute("ForbiddenWithin")
		local mark = player:GetAttribute("ForbiddenMark")
		local dry = if crate.guarantee and typeof(within) == "number" then crate.guarantee - within else 0
		return dry, if typeof(mark) == "string" then mark else nil
	end
	-- Each chance gets its own row, because one long text gets cut off on phones.
	-- The odds are those of the next crate, so they change with the counter and the mark.
	local function showOdds(id: string?)
		local held = workspace:GetAttribute("HeldParts")
		local isNarrow = TvScale.size(panel).X < NAMES_WIDTH
		local wanted = ""
		if id then
			local dry, mark = chase(Crates.list[id])
			wanted = `{id} {choice} {dry} {mark} {held} {isNarrow}`
		end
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
		local dry, mark = chase(crate)
		local odds = Crates.odds(crate, dry)
		local marked = Crates.marked(crate, dry, mark, HeldParts.read(held))
		local order = GRADES
		-- First the chance of each grade as bars, measured against the likeliest one.
		local likeliest = 0
		for _, chance in odds do
			likeliest = math.max(likeliest, chance)
		end
		order += 1
		local ofWhat = if crate.climb then "your next crate" else `the {string.lower(choice)} part`
		table.insert(oddsItems, Ui.section(panel, `Chance of each grade for {ofWhat}`, order))
		for grade = #Grades.names, 1, -1 do
			local chance = odds[grade]
			if chance and chance > 0 then
				order += 1
				local stat = Ui.stat(panel, order)
				stat.name.Text = string.upper(Grades.shown[grade])
				stat.name.TextColor3 = Ui.gradeText(grade)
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
				local row = Ui.row(panel, order, CHANCE_WIDTH)
				row.button.AutoButtonColor = false
				-- There is nothing to press, and a controller would have to walk through all of them to get to BUY.
				row.button.Selectable = false
				row.button.Size = UDim2.new(1, 0, 0, SMALL_ROW)
				row.title.TextSize = Ui.text(15)
				row.title.TextColor3 = Ui.gradeText(part.grade)
				row.stripe.BackgroundColor3 = Ui.gradeColor(part.grade)
				row.value.TextColor3 = Ui.colors.bone
				-- On a small phone the grade is only in the color, because the name matters more.
				local text = if isNarrow then part.name else `{part.name} ({Grades.shown[part.grade]})`
				Ui.fillRow(row, text, "", percent(chance.percent))
				table.insert(oddsItems, row.button)
			end
		end
		local main, extra = Crates.chances(crate, choice, HeldParts.read(held), dry, mark)
		order = PARTS
		-- The marked part can be of another kind than the one picked.
		addChances(`The exact chance of every {if marked then "main" else string.lower(choice)} part`, main)
		addChances("And three smaller parts, each one", extra)
	end

	local function showChase(crate: Crates.Crate)
		local dry, mark = chase(crate)
		local held = HeldParts.read(workspace:GetAttribute("HeldParts"))
		local chased = if mark and Parts.list[mark] then Parts.list[mark] else nil
		local top = #Grades.names
		if mark and chased then
			if menu.isShown() then
				PartPreview.part(markView, mark)
			end
			markName.Text = string.upper(chased.name)
			markName.TextColor3 = Ui.gradeText(top)
			markLine.Text = `{Grades.shown[top]} part you marked`
		else
			PartPreview.clear(markView)
			markName.Text = "NO PART MARKED"
			markName.TextColor3 = Ui.colors.bone
			markLine.Text = `Any {Grades.shown[top]} part`
		end
		chooseButton.Text = if chased then "CHANGE" else "CHOOSE"
		Ui.tint(chooseButton, if chased then "Plain" else "Main")
		chaseBar.set(dry / guarantee)
		chaseSince.Text = Crates.sinceText(dry, Grades.shown[top])

		local number, from, step = dry + 1, climb.from, climb.step
		local isUsable = mark ~= nil and Crates.canMark(mark, held)
		local target = if not chased
			then `Mark a part, and from crate {from} {Grades.one(top)} part is always that one.`
			elseif not isUsable then `{chased.name} is held back right now, so any {Grades.shown[top]} part can come.`
			elseif number >= from then `Every {Grades.shown[top]} part is now {chased.name}, whatever kind you pick.`
			else `From crate {from} {Grades.one(top)} part is always {chased.name}.`
		local now = percent(Crates.odds(crate, dry)[top])
		local within = guarantee - dry
		chaseText.Text = (
			if number >= guarantee
				then `<b>Your next crate is certain to hold {Grades.one(top)} part.</b> `
				elseif number >= from then `<b>Rising now: {now} on your next crate</b>, {step}% more with each crate. `
					.. `One is certain within {within} crates. `
				else `{Grades.shown[top]} part: {percent(crate.odds[top])} until crate {from - 1}. From crate {from} it rises {step}% a crate: `
					.. `{from} is {percent(Crates.odds(crate, from - 1)[top])}, `
					.. `{from + 1} is {percent(Crates.odds(crate, from)[top])}. `
					.. `Crate {guarantee} always holds one. <b>Rises in {from - dry} crates, certain in {within}.</b> `
		) .. target
	end

	-- The cards of the kind being looked at, with the marked one outlined.
	local function showPicks()
		local _, mark = chase(Crates.list.Kingpin)
		local shown: { [string]: boolean } = {}
		local held = HeldParts.read(workspace:GetAttribute("HeldParts"))
		for at, partId in Crates.markable(pickKind, held) do
			local card = pickCards[partId]
			if not card then
				card = PartCard.create(pickGrid, partId)
				pickCards[partId] = card
				card.button.Activated:Connect(function()
					if busy then
						return
					end
					busy = true
					local sent, marked = pcall(function()
						return markRemote:InvokeServer(partId)
					end)
					busy = false
					if sent and marked == true then
						picking = false
						panel.CanvasPosition = Vector2.zero
					end
				end)
			end
			shown[partId] = true
			card.button.LayoutOrder = at
			card.button.Visible = true
			card.pick(partId == mark)
			-- A hidden page doesn't build its 3D windows.
			if menu.isShown() then
				card.draw()
			end
		end
		for partId, card in pickCards do
			if not shown[partId] then
				card.button.Visible = false
			end
		end
	end

	local function refresh()
		local answer = player:GetAttribute("CanBuyCrates")
		-- Nothing while Roblox hasn't answered. Nothing is bought then, but nothing they own looks gone.
		local isChecking = answer == nil
		local canBuy = answer == true
		local id = viewing
		local isHome = id == nil
		if id and menu.isShown() then
			Track.item(id)
		end
		local total = 0
		for crateId, card in cards do
			local crate = Crates.list[crateId]
			local have = count(crateId)
			total += have
			-- The Robux crates only show where paid random items are allowed.
			card.button.Visible = isHome and (canBuy or not crate.paid or (isChecking and have > 0))
			if card.button.Visible and menu.isShown() then
				PartPreview.crate(card.view, crateId)
			end
			Ui.grade(card, Crates.usualGrade(crate), not hasPage(crateId))
			card.name.Text = crate.name
			card.button.AutoButtonColor = hasPage(crateId)
			card.detail.Text = `Usually {Grades.shown[Crates.usualGrade(crate)]}`
			card.tag.Visible = have > 0
			card.tag.Text = `x{have}`
			Ui.countTag(card.tag)
			local offer = Products.offers("Crate", crateId)[1]
			local robux = offer and RobuxPrices.get(offer.product)
			local canPay = not crate.price or Ui.scrap() >= crate.price
			local price, isPrice = BuyText.crate(
				crate.price,
				robux,
				if isChecking then nil else canBuy,
				(if canPay then Ui.colors.scrap else Ui.colors.short):ToHex(),
				Ui.colors.bone:ToHex()
			)
			if canBuy and not isPrice and offer then
				price = RobuxPrices.without(offer.product)
			end
			Ui.setPrice(
				card,
				if isPrice then price else UiText.colored(price, Ui.colors.dim:ToHex()),
				canPay or not canBuy
			)
		end
		menu.close.Text = if isHome then "CLOSE" else "BACK"
		crateTitle.Visible = isHome
		crateTitle.Text = if total > 0
			then "Crates: pick one to see what is inside"
			else "Crates: none to open yet. Earn them with daily match rewards."
		local isNew
		isNew, seen = Crates.dot(total, seen, menu.isShown())
		HangarMenu.markNew("Crates", isNew)
		crateGrid.Visible = isHome
		if isHome then
			picking = false
		end
		for name, item in choices do
			Ui.tint(item, if name == (if picking then pickKind else choice) then "Picked" else "Plain")
		end
		local isPage = not isHome and not picking
		showOdds(if isPage then id else nil)
		menu.split(isPage, false, if picking then BACK_ROOM else 0)
		kindTitle.Visible = isPage
		kindRow.Visible = not isHome
		-- On a page the words stand on its one panel.
		bare(infoBox, isPage)
		infoBox.Visible = not isHome
		offerRow.Visible = false
		local promise = if id and isPage then Crates.list[id].promise else nil
		promiseBox.Visible = promise ~= nil
		if promise then
			local grade = Grades.shown[promise.grade]
			local others, last = promise.count - 1, `{promise.count}th`
			promiseText.Text = `<b>{promise.count} opened at once</b> always hold a main part of {grade}-Grade or better: `
				.. `if the other {others} have none and the {last} rolls lower, the {last} is upgraded to {grade}.`
		end
		local climbing = if id and isPage and Crates.list[id].climb then Crates.list[id] else nil
		for _, item in chaseItems do
			item.Visible = climbing ~= nil
		end
		if climbing then
			showChase(climbing)
		end
		noMarkButton.Visible = picking
		pickGrid.Visible = picking
		if picking then
			kindRow.LayoutOrder = KIND_FIRST
			info.Text = `{Ui.headline("Choose the part you chase")}\n`
				.. `From crate {climb.from} {Grades.one(#Grades.names)} part from the Kingpin Crate is always this one. `
				.. "You can change it at any time."
			showPicks()
		elseif id then
			local crate = Crates.list[id]
			local have = count(id)
			local hex = Ui.gradeText(Crates.usualGrade(crate)):ToHex()
			PartPreview.crate(stand.view, id)
			stand.paint(Ui.gradeColor(Crates.usualGrade(crate)))
			local mayOpen = not (isChecking and crate.paid)
			openButton.Visible = mayOpen and have > 0
			openManyButton.Visible = mayOpen and have > 1
			-- Two have half the width each, and the kind is right above them then.
			openButton.Text = if openManyButton.Visible then "OPEN 1" else string.upper(`Open 1: {choice} part`)
			openManyButton.Text = `OPEN {math.min(have, Crates.MOST_AT_ONCE)}`
			pair(openRow, openButton, openManyButton)
			-- Who has one to open picks its kind first. For everyone else the odds come first.
			kindTitle.LayoutOrder = if openButton.Visible then KIND_FIRST else KIND_LATER
			kindRow.LayoutOrder = kindTitle.LayoutOrder + 1
			buyButton.Visible = canBuy and crate.price ~= nil
			Ui.tintBuy(buyButton, crate.price)
			buyButton.Text = `BUY FOR {UiText.number(crate.price or 0)} SCRAP`
			local sold = Products.offers("Crate", id)
			local first = sold[1]
			local single = if first and first.count == 1 then RobuxPrices.get(first.product) else nil
			local isLoading = canBuy and first ~= nil and RobuxPrices.isWaiting(first.product)
			robuxButton.Visible = (canBuy and single ~= nil) or isLoading
			if single then
				Ui.tintBuy(robuxButton)
			else
				-- Green only ever means that it can be bought.
				Ui.tint(robuxButton, "Off")
			end
			robuxButton.Text = if single
				then `BUY FOR {UiText.number(single)} ROBUX`
				else RobuxPrices.without(first and first.product)
			pair(buyRow, buyButton, robuxButton)
			local isSold = buyRow.Visible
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
			if have > hadBefore then
				bought = { id = id, worked = true, text = BuyText.cratesCame(crate.name, have - hadBefore) }
			end
			hadBefore = have
			local note = if bought and bought.id == id then bought else nil
			noteText.Visible = note ~= nil
			noteText.Text = if note then note.text else ""
			noteText.TextColor3 = if note and note.worked then Ui.colors.good else Ui.colors.short
			-- How far away a certain one is stays in sight too, because that is part of the odds.
			local within = if crate.guarantee then crate.guarantee - chase(crate) else nil
			local top = Grades.shown[#Grades.names]
			info.Text = `{Ui.headline(crate.name, hex)}\n`
				-- Short, so it takes one line beside a crate on a phone.
				.. (if have > 0
					then `<b>You have {have}.</b> Each: 1 {string.lower(choice)} part, 3 smaller ones.\n`
					else `Each one holds 1 {string.lower(choice)} part and 3 smaller parts.\n`)
				.. (if within == nil
					then ""
					elseif within <= 1 then `<b>{top} certain in your next crate.</b>\n`
					else `<b>{top} certain within {within} crates.</b>\n`)
				.. (if short > 0
					then UiText.colored(
						`You need {UiText.number(short)} more Scrap for one.\n`,
						Ui.colors.short:ToHex()
					)
					else "")
				.. (
					if isChecking
						then `Checking if you can {if crate.paid then "open" else "buy"} it. Try again in a moment.`
						elseif
							isSold
						then `{if KeyNames.onPad() then "Right stick" else "Scroll down"}: the exact chance of every part.`
						elseif crate.paid then "This crate isn't for sale right now."
						elseif crate.price then "This crate also comes from playing."
						elseif
							#Products.offers("Crate", id) == 0
						then "This crate comes from hard awards, the weekly leaderboard and every 50th level. Robux sales are coming soon."
						else "This crate comes from hard awards, the weekly leaderboard and every 50th level."
				)
		else
			info.Text = `<b>{message}</b>`
		end
		menu.update(true, true)
	end

	for order, name in Crates.CHOICES do
		local item = Ui.button(kindRow, string.upper(name), order)
		chip(item, name)
		choices[name] = item
		item.Activated:Connect(function()
			if picking then
				pickKind = name
			else
				choice = name
			end
			refresh()
		end)
	end
	local function openCrates(many: boolean): ()
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		bought = nil
		local sent, parts = pcall(function()
			return open:InvokeServer(id, choice, many)
		end)
		if sent and type(parts) == "table" then
			Track.hold()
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
			message = "That didn't open. Try again."
			viewing = nil
		end
		busy = false
		refresh()
	end
	chooseButton.Activated:Connect(function()
		picking, pickKind = true, choice
		panel.CanvasPosition = Vector2.zero
		refresh()
	end)
	noMarkButton.Activated:Connect(function()
		if busy then
			return
		end
		busy = true
		local sent, cleared = pcall(function()
			return markRemote:InvokeServer("")
		end)
		busy = false
		if sent and cleared == true then
			picking = false
			panel.CanvasPosition = Vector2.zero
			refresh()
		end
	end)
	openButton.Activated:Connect(function()
		openCrates(false)
	end)
	openManyButton.Activated:Connect(function()
		openCrates(true)
	end)
	-- A keyboard's or a controller's selection goes to the button that matters most on the page: open, or else buy.
	local function selectFirst()
		Pad.select(if openButton.Visible then openButton elseif buyButton.Visible then buyButton else robuxButton)
	end
	for order, id in ORDER do
		local crate = Crates.list[id]
		if not crate then
			continue
		end
		local card = Ui.item(crateGrid, order)
		cards[id] = card
		card.button.Activated:Connect(function()
			if hasPage(id) then
				leftAt = panel.CanvasPosition
				viewing = id
				bought = nil
				hadBefore = count(id)
				panel.CanvasPosition = Vector2.zero
				refresh()
				selectFirst()
			end
		end)
	end
	buyButton.Activated:Connect(function()
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		local sent, answer = pcall(function()
			return buy:InvokeServer(id)
		end)
		busy = false
		local worked = sent and answer == true
		local crate = Crates.list[id]
		local short = if crate.price then crate.price - Ui.scrap() else 0
		bought = { id = id, worked = worked, text = BuyText.crateBought(crate.name, worked, short) }
		refresh()
		if worked and viewing == id then
			selectFirst()
		end
	end)
	local function buyForRobux(at: number)
		local id = viewing
		local offer = id and Products.offers("Crate", id)[at]
		if busy or not id or not offer or not RobuxPrices.get(offer.product) then
			return
		end
		busy = true
		bought = nil
		-- Roblox shows its own window now. The crates appear here once the server has saved them.
		local sent, answer = pcall(function()
			return buyProduct:InvokeServer(offer.product)
		end)
		busy = false
		if not (sent and answer == true) then
			bought = { id = id, worked = false, text = BuyText.crateBought(Crates.list[id].name, false, 0) }
		end
		refresh()
	end
	robuxButton.Activated:Connect(function()
		buyForRobux(1)
	end)
	for at, card in offers do
		card.button.Activated:Connect(function()
			buyForRobux(at)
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
	HangarMenu.addTab(menu, "Crates", function(item: string?)
		-- Players who can't buy paid random items never see a Robux crate, unless they own one.
		local isShown = item
			and (not Crates.list[item].paid or player:GetAttribute("CanBuyCrates") ~= false or count(item) > 0)
		if item and isShown and hasPage(item) then
			viewing = item
			leftAt = Vector2.zero
			hadBefore = count(item)
			panel.CanvasPosition = Vector2.zero
		end
		picking = false
		bought = nil
		menu.show()
		refresh()
		if viewing then
			selectFirst()
		end
	end)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		if menu.isShown() then
			refresh()
		end
	end)
	Pad.onBack(menu.close, function()
		local left = viewing
		if picking then
			picking = false
			panel.CanvasPosition = Vector2.zero
			refresh()
		elseif left then
			viewing = nil
			refresh()
			-- As in StoreScreen: first the card that led to the page, and then the place of the list.
			Pad.select(cards[left].button)
			panel.CanvasPosition = leftAt
			task.delay(0, function()
				if not viewing then
					panel.CanvasPosition = leftAt
				end
			end)
		else
			menu.hide()
			refresh()
		end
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
