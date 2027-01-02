--!strict
-- The shop's Extras tab, in five pages: the starter pack until it is bought, small items, packs, the mech looks
-- with the limited palettes, and the server boosts. Each look has a page of its own. Built to the frames in
-- docs/screens/extras.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local RunService = game:GetService("RunService")
local LimitedStock = require(Shared:WaitForChild("LimitedStock"))
local Looks = require(Shared:WaitForChild("Looks"))
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local OfferFit = require(Shared:WaitForChild("OfferFit"))
local Overtime = require(Shared:WaitForChild("Overtime"))
local Packs = require(Shared:WaitForChild("Packs"))
local Paint = require(Shared:WaitForChild("Paint"))
local Products = require(Shared:WaitForChild("Products"))
local Purchases = require(Shared:WaitForChild("Purchases"))
local Season = require(Shared:WaitForChild("Season"))
local ServerBoost = require(Shared:WaitForChild("ServerBoost"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LookPage = require(script.Parent:WaitForChild("LookPage"))
local LookStage = require(script.Parent:WaitForChild("LookStage"))
local MechLooks = require(script.Parent:WaitForChild("MechLooks"))
local OfferArt = require(script.Parent:WaitForChild("OfferArt"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local StarterCard = require(script.Parent:WaitForChild("StarterCard"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local ExtrasScreen = {}

local REFRESH_EVERY = 0.2
-- How long the page can keep growing after it opens: the window pops up, and the next refresh fits the cards to it.
local GROWS_FOR = 1
-- Fewer copies than this get a red card that says how many are left.
local FEW = 50
-- The chips that switch between the pages: how tall one is, the room beside its word, the gap to the next, and the
-- room above them and at the sides of the window.
local CHIP_HEIGHT, CHIP_ROOM, CHIP_GAP = Ui.tall(Ui.pick(30, 28)), Ui.pick(12, 9), Ui.pick(4, 3)
local CHIP_TOP, CHIP_SIDE, CHIP_TEXT = Ui.pick(10, 6), Ui.pick(16, 8), Ui.pick(13, 11)
-- The pages, and what the line beside their tabs says. The starter pack's heading says it all.
local STARTER = "Starter"
local PAGES = { STARTER, "Small items", "Packs", "Looks", "Boosts" }
local NOTES: { [string]: string } = {
	["Small items"] = "Yours for good, except Overtime",
	Packs = "You see everything you get",
	Looks = "For every mech you build",
	Boosts = "For everyone here",
}
local PACK_TINTS: { [string]: OfferCard.Tint } =
	{ Welder = "Teal", SeasonStart = "Blue", Looks = "Red", WholeSeason = "Gold" }
local PACK_LINES: { [string]: string } = {
	Welder = "24 paint colors, Foil shine\n1 more saved mech\n2x Scrap, 10 fights",
	SeasonStart = `Season pass\n{Packs.SEASON_START_LEVELS} levels right away\nPlay for the rest`,
	Looks = "Overgrown + Blueprint\nColors and effects\nFor all your mechs",
	WholeSeason = "Season pass\nAll levels right away\nAll rewards, both rows",
}
-- The two looks on the pack's card: where each mech stands, and its size.
local LOOK_PLACES = { UDim2.fromScale(0.34, 0.36), UDim2.fromScale(0.66, 0.62) }
local LOOK_SIZE = UDim2.fromScale(0.68, 0.7)
-- When the shop opens on palettes, their squares are painted on this many seconds apart.
local SQUARE = 0.04
-- How far the "2x" of a boost grows when it beats.
local BOOST_BEAT = 1.13
-- What a card says when the server didn't open Roblox's purchase window.
local NOT_BOUGHT = "Not bought.\nTry again in a moment."
-- From this width there is room for the line beside the tabs, in pixels.
local NOTE_FROM = 720
local BOOST_TINTS: { [ServerBoost.Kind]: OfferCard.Tint } = { Scrap = "Gold", XP = "Blue" }
local BOOST_ICONS: { [ServerBoost.Kind]: string } = { Scrap = "Scrap", XP = "Xp" }

-- A row of cards that breaks into more rows on a narrow screen.
local function addRow(panel: Instance, order: number): Frame
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.LayoutOrder = order
	row.Parent = panel
	local grid = Instance.new("UIGridLayout")
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = row
	return row
end

-- Fits the cards and the title above them into the `visible` height of the list, so the prices show without scrolling.
local function fitRow(row: Frame, count: number, visible: number, hasHeading: boolean)
	local grid = row:FindFirstChildOfClass("UIGridLayout")
	if not grid then
		return
	end
	local columns, width, height, gap =
		OfferFit.cards({ width = TvScale.size(row).X, height = visible }, count, hasHeading)
	grid.CellSize = UDim2.fromOffset(width, height)
	grid.CellPadding = UDim2.fromOffset(gap, gap)
	grid.FillDirectionMaxCells = columns
	local rows = math.ceil(count / columns)
	row.Size = UDim2.new(1, 0, 0, rows * (height + gap))
end

type Sheet = { card: OfferCard.Offer, scale: UIScale, swatches: { Frame }, colors: { Color3 } }

-- Each palette is painted on square by square. Then a light runs over one card in each wave.
local function animatePalettes(row: Frame, panel: ScrollingFrame, sheets: { Sheet }, isShown: () -> boolean)
	local opening: { MotionSteps.Step } = {}
	local wave: { MotionSteps.Step } = {}
	for order, sheet in sheets do
		local lands = OfferMotion.FIRST + (order - 1) * OfferMotion.BETWEEN
		table.insert(opening, {
			at = lands,
			run = function()
				OfferMotion.pop(sheet.scale)
			end,
		})
		table.insert(opening, {
			at = OfferMotion.PRICE_AT,
			run = function()
				OfferMotion.rise(sheet.card.footScale)
				OfferMotion.stamp(sheet.card.starScale, true)
			end,
		})
		local turn = (order - 1) / #sheets * MotionSteps.WAVE
		for at, swatch in sheet.swatches do
			table.insert(opening, {
				at = lands + at * SQUARE,
				run = function()
					swatch.BackgroundTransparency = 0
				end,
			})
			table.insert(wave, {
				at = turn + at * SQUARE,
				run = function()
					OfferMotion.gleam(swatch, sheet.colors[at])
				end,
			})
		end
	end
	OfferMotion.play(row, { opening = opening, wave = wave }, {
		page = function()
			return if isShown() then "Palettes" else nil
		end,
		isSeen = function()
			return OfferMotion.isIn(row, panel)
		end,
		ready = function()
			for _, sheet in sheets do
				sheet.scale.Scale, sheet.card.footScale.Scale, sheet.card.starScale.Scale = 0, 0, 0
				for _, swatch in sheet.swatches do
					swatch.BackgroundTransparency = 1
				end
			end
		end,
	})
end

type Stamp = { card: OfferCard.Offer, scale: UIScale }

-- Each card's picture slams down, such as the "2x" of a boost. Then they take turns to beat. `name` says which row it is.
local function animateStamps(row: Frame, panel: ScrollingFrame, stamps: { Stamp }, name: string, isShown: () -> boolean)
	local opening: { MotionSteps.Step } = {}
	local wave: { MotionSteps.Step } = {}
	for order, stamp in stamps do
		table.insert(opening, {
			at = OfferMotion.FIRST + (order - 1) * OfferMotion.BETWEEN,
			run = function()
				OfferMotion.stamp(stamp.scale)
			end,
		})
		table.insert(opening, {
			at = OfferMotion.PRICE_AT,
			run = function()
				OfferMotion.rise(stamp.card.footScale)
				OfferMotion.stamp(stamp.card.starScale, true)
			end,
		})
		table.insert(wave, {
			at = (order - 1) / #stamps * MotionSteps.WAVE,
			run = function()
				OfferMotion.beatTwice(stamp.scale, BOOST_BEAT)
			end,
		})
	end
	OfferMotion.play(row, { opening = opening, wave = wave }, {
		page = function()
			return if isShown() then name else nil
		end,
		isSeen = function()
			return OfferMotion.isIn(row, panel)
		end,
		ready = function()
			for _, stamp in stamps do
				stamp.scale.Scale, stamp.card.footScale.Scale, stamp.card.starScale.Scale = 0, 0, 0
			end
		end,
	})
end

-- A row of chips, one for each page. Returns its buttons by name.
local function chips(parent: Instance): { [string]: TextButton }
	local row = Instance.new("ScrollingFrame")
	row.Name = "Pages"
	row.Position = UDim2.fromOffset(CHIP_SIDE, CHIP_TOP)
	row.Size = UDim2.new(1, -2 * CHIP_SIDE, 0, CHIP_HEIGHT)
	row.BackgroundTransparency = 1
	row.BorderSizePixel = 0
	row.ScrollingDirection = Enum.ScrollingDirection.X
	row.ScrollBarThickness = 0
	row.Selectable = false
	row.AutomaticCanvasSize = Enum.AutomaticSize.X
	row.CanvasSize = UDim2.new()
	Ui.list(row, CHIP_GAP, true)
	row.Parent = parent
	local buttons: { [string]: TextButton } = {}
	for order, name in PAGES do
		local chip = Ui.button(row, name, order)
		chip.TextSize = Ui.text(13, 11)
		chip.TextWrapped = false
		chip.Size = UDim2.fromOffset(TextPx.capitals(name, CHIP_TEXT) + 2 * CHIP_ROOM, CHIP_HEIGHT)
		buttons[name] = chip
	end
	return buttons
end

function ExtrasScreen.start()
	local player = Players.LocalPlayer
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	if not buyProduct:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Extras", 0, true, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()
	local panel = menu.panel

	local busy = false
	-- The card of what the server just refused to sell. It says so until something else is pressed.
	local refused: OfferCard.Offer? = nil
	local function ask(card: OfferCard.Offer, kind: Products.Kind, id: string)
		local offer = Products.offers(kind, id)[1]
		if busy or not offer or not RobuxPrices.get(offer.product) then
			return
		end
		busy, refused = true, nil
		-- Roblox shows its own window now. PurchaseShow thanks the player once it was handed out. The server answers as soon
		-- as the window opens, so closing it is no refusal.
		local ok, opened = pcall(function()
			return buyProduct:InvokeServer(offer.product)
		end)
		busy = false
		refused = if ok and opened == true then nil else card
	end
	local function priceOf(kind: Products.Kind, id: string): string?
		local offer = Products.offers(kind, id)[1]
		local robux = offer and RobuxPrices.get(offer.product)
		return if robux then UiText.number(robux) else nil
	end
	local looks: { [string]: { card: OfferCard.Offer, stage: LookStage.Stage } } = {}
	local page = LookPage.create(menu, 100, function(id)
		ask(looks[id].card, "Look", id)
	end)
	-- The page whose cards show, unless a look's own page covers them.
	local at = "Small items"
	local function isAt(name: string): () -> boolean
		return function()
			return menu.isShown() and page.look() == nil and at == name
		end
	end
	local function has(key: string): boolean
		return player:GetAttribute(key) ~= nil
	end

	local tabs = chips(menu.window.body)
	local note = Ui.label(menu.window.body, "", 13)
	note.AnchorPoint = Vector2.new(1, 0)
	note.Position = UDim2.new(1, -CHIP_SIDE, 0, CHIP_TOP)
	note.Size = UDim2.fromOffset(0, CHIP_HEIGHT)
	Ui.plate(note, true)
	panel.Position = UDim2.fromOffset(0, CHIP_TOP + CHIP_HEIGHT)
	panel.Size = UDim2.new(1, 0, 1, -CHIP_TOP - CHIP_HEIGHT)
	-- The price at a card's foot. Without a product it isn't for sale yet.
	local function showPrice(card: OfferCard.Offer, kind: Products.Kind, id: string): boolean
		local robux = priceOf(kind, id)
		if robux then
			card.setPrice(robux, "Robux")
		else
			local offer = Products.offers(kind, id)[1]
			card.setWords(RobuxPrices.without(offer and offer.product), false)
		end
		return robux ~= nil
	end

	local starterRow, starter = StarterCard.create(panel, 2, isAt(STARTER))
	local starterName = starter.name.Text
	starter.button.Activated:Connect(function()
		ask(starter, "StarterPack", "")
	end)

	-- A card with its picture, for a row whose pictures slam down.
	local function addStamp(
		row: Frame,
		stamps: { Stamp },
		tint: OfferCard.Tint,
		name: string,
		pressed: (card: OfferCard.Offer) -> ()
	): (OfferCard.Offer, Frame)
		local card = OfferCard.create(row, #stamps + 1)
		card.paint(tint)
		card.name.Text = string.upper(name)
		local art = OfferArt.place(card.view)
		table.insert(stamps, { card = card, scale = OfferMotion.scale(art) })
		card.button.Activated:Connect(function()
			pressed(card)
		end)
		return card, art
	end

	-- The palette and the finish are the next ones the player doesn't have yet.
	local function nextPalette(): Paint.Pack?
		for _, pack in Paint.packs do
			if not pack.limited and not pack.season and not has(`Palette{pack.id}`) then
				return pack
			end
		end
		return nil
	end
	local function nextFinish(): string?
		for order = Paint.FREE_FINISHES + 1, #Paint.FINISHES do
			if not has(`Finish{Paint.FINISHES[order]}`) then
				return Paint.FINISHES[order]
			end
		end
		return nil
	end
	local smallRow = addRow(panel, 3)
	local smallStamps: { Stamp } = {}
	local palette, paletteArt = addStamp(smallRow, smallStamps, "Teal", "Palette", function(card)
		local pack = nextPalette()
		if pack then
			ask(card, "Palette", pack.id)
		end
	end)
	local paletteSheet = OfferArt.place(paletteArt)
	local drawnPalette: string? = nil
	local finish, finishArt = addStamp(smallRow, smallStamps, "Steel", "Finish", function(card)
		local id = nextFinish()
		if id then
			ask(card, "Finish", id)
		end
	end)
	local finishSheet = OfferArt.place(finishArt)
	local drawnFinish: string? = nil
	local banner, bannerArt = addStamp(smallRow, smallStamps, "Red", "Wreck banner", function(card)
		if not has("BannerWreck") then
			ask(card, "Banner", "Wreck")
		end
	end)
	OfferArt.banner(bannerArt)
	local overtime, overtimeArt = addStamp(smallRow, smallStamps, "Gold", "Overtime", function(card)
		ask(card, "Overtime", "")
	end)
	OfferArt.more(overtimeArt, "Scrap", "x2")
	local slot, slotArt = addStamp(smallRow, smallStamps, "Blue", "Mech slot", function(card)
		ask(card, "MechSlot", "")
	end)
	OfferArt.slot(slotArt)
	animateStamps(smallRow, panel, smallStamps, "Small items", isAt("Small items"))

	local packRow = addRow(panel, 4)
	local packStamps: { Stamp } = {}
	local packs: { [string]: OfferCard.Offer } = {}
	-- The packs that wear words where the price goes. Pressing one buys nothing.
	local notSold: { [string]: boolean } = {}
	local packStages: { [string]: LookStage.Stage } = {}
	local levelsLeft: TextLabel? = nil
	for _, pack in Packs.list do
		local card, art = addStamp(packRow, packStamps, PACK_TINTS[pack.id], pack.name, function(pressed)
			if not notSold[pack.id] then
				ask(pressed, "Pack", pack.id)
			end
		end)
		packs[pack.id] = card
		-- Three lines stand below the picture.
		card.view.Size -= UDim2.fromScale(0, 0.32)
		if pack.id == "Welder" then
			local kit: { Paint.Pack } = {}
			local sheet = ""
			for _, content in Packs.contents(pack.id, 0) do
				sheet = if content.kind == "Finish" then content.id else sheet
				for _, colors in Paint.packs do
					if content.kind == "Palette" and colors.id == content.id then
						table.insert(kit, colors)
					end
				end
			end
			OfferArt.kit(art, kit, sheet)
		elseif pack.id == "Looks" then
			for order, look in Looks.list do
				local view = Instance.new("ViewportFrame")
				view.AnchorPoint = Vector2.new(0.5, 0.5)
				view.Position = LOOK_PLACES[order]
				view.Size = LOOK_SIZE
				view.BackgroundTransparency = 1
				view.Ambient = card.view.Ambient
				view.LightColor = card.view.LightColor
				view.Parent = art
				packStages[look.id] = LookStage.create(view)
			end
		elseif pack.id == "SeasonStart" then
			OfferArt.levels(art, `+{Packs.SEASON_START_LEVELS}`)
		else
			levelsLeft = OfferArt.levels(art, tostring(Season.LEVELS))
		end
	end
	animateStamps(packRow, panel, packStamps, "Packs", isAt("Packs"))

	-- Looks only show once their pieces are in the place.
	local lookTitle = Ui.section(panel, "Mech looks: colors and effects for your whole mech", 5)
	local lookRow = addRow(panel, 6)
	for order, look in Looks.list do
		local card = OfferCard.create(lookRow, order)
		card.paint("Teal")
		card.name.Text = string.upper(look.name)
		looks[look.id] = { card = card, stage = LookStage.create(card.view) }
		card.button.Activated:Connect(function()
			refused = nil
			page.open(look)
		end)
	end

	local boostTitle = Ui.section(panel, "Server boosts: double match rewards for everyone here", 7)
	local boostRow = addRow(panel, 8)
	local boosts: { [ServerBoost.Kind]: OfferCard.Offer } = {}
	local stamps: { Stamp } = {}
	for order, kind in ServerBoost.KINDS do
		local card = OfferCard.create(boostRow, order)
		boosts[kind] = card
		card.paint(BOOST_TINTS[kind])
		card.name.Text = `SERVER {string.upper(kind)}`
		local art = OfferArt.place(card.view)
		OfferArt.more(art, BOOST_ICONS[kind], `{ServerBoost.MULTIPLIER}x`)
		stamps[order] = { card = card, scale = OfferMotion.scale(art) }
		card.button.Activated:Connect(function()
			ask(card, "ServerBoost", kind)
		end)
	end
	animateStamps(boostRow, panel, stamps, "Boosts", isAt("Boosts"))

	local paletteTitle = Ui.section(panel, `Limited paint: {LimitedStock.COPIES} of each. 1 per player.`, 9)
	local paletteRow = addRow(panel, 10)
	local palettes: { [string]: OfferCard.Offer } = {}
	local limited: { Paint.Pack } = {}
	local sheets: { Sheet } = {}
	for order, pack in Paint.packs do
		if not pack.limited then
			continue
		end
		table.insert(limited, pack)
		local card = OfferCard.create(paletteRow, order)
		palettes[pack.id] = card
		card.name.Text = string.upper(pack.name)
		local sheet, swatches = OfferArt.palette(card.view, pack)
		local scale = OfferMotion.scale(sheet)
		local colors: { Color3 } = {}
		for number, swatch in swatches do
			colors[number] = swatch.BackgroundColor3
		end
		table.insert(sheets, { card = card, scale = scale, swatches = swatches, colors = colors })
		card.button.Activated:Connect(function()
			local board = ReplicatedStorage:FindFirstChild("LimitedStock")
			if player:GetAttribute(`Palette{pack.id}`) == nil then
				if not board or board:GetAttribute(pack.id) ~= 0 then
					ask(card, "Palette", pack.id)
				end
			elseif not Builder.refusal() then
				menu.hide()
				Builder.open(nil, true)
			end
		end)
	end
	animatePalettes(paletteRow, panel, sheets, isAt("Looks"))

	-- `isNarrow` hides the line beside the tabs, so the cards say what lasts themselves.
	local function showSmall(isNarrow: boolean)
		local forGood = if isNarrow then "\nYours for good" else ""
		local pack = nextPalette()
		if pack and drawnPalette ~= pack.id then
			drawnPalette = pack.id
			paletteSheet:ClearAllChildren()
			OfferArt.palette(paletteSheet, pack)
		end
		if pack then
			-- Too long for one line of a narrow card.
			local between = if isNarrow then "\n" else ": "
			palette.setDetail(`{pack.name}{between}{#pack.colors} paint colors{forGood}`, true)
			showPrice(palette, "Palette", pack.id)
		else
			palette.setDetail("You have them all", true)
			palette.setWords("YOURS", false)
		end
		local id = nextFinish()
		if id and drawnFinish ~= id then
			drawnFinish = id
			finishSheet:ClearAllChildren()
			OfferArt.finish(finishSheet, id)
		end
		if id then
			finish.setDetail(`{id} look for your paint{forGood}`, true)
			showPrice(finish, "Finish", id)
		else
			finish.setDetail("You have them all", true)
			finish.setWords("YOURS", false)
		end
		banner.setDetail("Who you wreck\nsees your name", true)
		slot.setDetail(`1 more saved mech{forGood}`, true)
		if has("BannerWreck") then
			banner.setWords("YOURS", false)
		else
			showPrice(banner, "Banner", "Wreck")
		end
		local fights = player:GetAttribute(Overtime.KEY)
		overtime.setDetail(
			if type(fights) == "number" and fights > 0
				then `{fights} left. Adds {Overtime.FIGHTS} fights`
				else `2x match Scrap, {Overtime.FIGHTS} fights`,
			true
		)
		showPrice(overtime, "Overtime", "")
		showPrice(slot, "MechSlot", "")
	end

	-- What one product with exactly this count costs now.
	local function priceFor(kind: Products.Kind, id: string, count: number): number?
		for _, offer in Products.offers(kind, id) do
			if offer.count == count then
				return RobuxPrices.get(offer.product)
			end
		end
		return nil
	end
	local function owns(content: Packs.Content): boolean
		local isOnce = content.kind == "Palette" or content.kind == "Finish" or content.kind == "Look"
		return isOnce and has(content.kind .. content.id)
	end
	local function showPacks(now: number)
		local level = player:GetAttribute("SeasonLevel")
		local reached = if type(level) == "number" then level else 0
		local left = math.max(Season.LEVELS - reached, 0)
		if levelsLeft then
			levelsLeft.Text = tostring(left)
		end
		local canSeason = Season.isSold(now // 86400)
		for id, card in packs do
			local contents = Packs.contents(id, reached)
			local lines = PACK_LINES[id]
			-- Colors and a finish the player has turn into Scrap.
			if
				id == "Welder"
				and not has("PackWelder")
				and (owns(contents[1]) or owns(contents[2]) or owns(contents[3]))
			then
				local rest = string.split(lines, "\n")
				rest[1] = `Owned: {UiText.number(Purchases.SCRAP_FOR_DOUBLE)} Scrap each`
				lines = table.concat(rest, "\n")
			end
			card.setDetail(lines, true)
			local isSeason = id == "SeasonStart" or id == "WholeSeason"
			local isYours = (id == "Welder" and has("PackWelder"))
				or (id == "Looks" and (owns(contents[1]) or owns(contents[2])))
			local words: string? = nil
			if isYours then
				words = "YOURS"
			elseif isSeason and not canSeason then
				words = "SOON"
			elseif isSeason and player:GetAttribute("SeasonPass") == true then
				words = "YOU HAVE THE PASS"
			elseif isSeason and not Packs.fits(id, reached) then
				words = "NEXT SEASON"
			end
			local saving: number? = nil
			notSold[id] = words ~= nil
			if words then
				card.setWords(words, false)
			elseif showPrice(card, "Pack", id) then
				local price = priceFor("Pack", id, 1)
				saving = if price then Packs.saving(price, contents, owns, priceFor) else nil
			end
			card.setSticker("SAVE", if saving then `{saving}%` else nil)
		end
	end
	-- Both looks need their pieces in the place, like each one alone.
	local function countPacks(): number
		local canWear = true
		for _, look in Looks.list do
			canWear = canWear and MechLooks.pieces(look.id) ~= nil
		end
		packs.Looks.button.Visible = canWear
		return if canWear then #Packs.list else #Packs.list - 1
	end

	local function refresh()
		if menu.isShown() then
			local now = os.time()
			local hasPack = has("StarterPack")
			local home = page.look() == nil
			if hasPack and at == STARTER then
				at = "Small items"
			end
			tabs[STARTER].Visible = not hasPack
			local isStarter, isLooks, isBoosts = home and at == STARTER, home and at == "Looks", home and at == "Boosts"
			-- On an upright phone the tabs need the whole width.
			local isNarrow = TvScale.size(menu.window.body).X < NOTE_FROM
			for name, tab in tabs do
				Ui.pickTab(tab, name == at)
			end
			note.Text = NOTES[at] or ""
			note.Visible = home and NOTES[at] ~= nil and not isNarrow
			starterRow.Visible = isStarter
			packRow.Visible = home and at == "Packs"
			smallRow.Visible = home and at == "Small items"
			boostTitle.Visible, boostRow.Visible = isBoosts, isBoosts
			paletteTitle.Visible, paletteRow.Visible = isLooks, isLooks
			showSmall(isNarrow)
			showPacks(now)
			local ready = 0
			for id, each in looks do
				local isReady = MechLooks.pieces(id) ~= nil
				ready += if isReady then 1 else 0
				each.card.button.Visible = isReady
				each.card.setDetail("New colors and effects", true)
				if player:GetAttribute(Looks.key(id)) ~= nil then
					local isWorn = player:GetAttribute(Looks.WORN) == Looks.byId[id].number
					each.card.setWords(if isWorn then "WORN" else "YOURS", true)
				else
					showPrice(each.card, "Look", id)
				end
			end
			lookTitle.Visible = isLooks and ready > 0
			lookRow.Visible = isLooks and ready > 0
			fitRow(lookRow, ready, panel.AbsoluteWindowSize.Y / TvScale.now(), true)
			local open = page.look()
			page.refresh(
				if open then priceOf("Look", open.id) else nil,
				if open and refused == looks[open.id].card then NOT_BOUGHT else nil
			)
			menu.close.Text = if home then "CLOSE" else "BACK"
			showPrice(starter, "StarterPack", "")
			-- The server refuses an XP boost that would give the player nothing, so it isn't offered. See RobuxShop.
			local sellsXp = Season.on(now // 86400) ~= nil or player:GetAttribute("CanBuyCrates") == true
			boosts.XP.button.Visible = sellsXp
			for kind, card in boosts do
				local name = ServerBoost.attribute(kind)
				local ends =
					ServerBoost.later(ReplicatedStorage:GetAttribute(name), Players.LocalPlayer:GetAttribute(name))
				local left = ServerBoost.left(ends, now)
				local minutes = ServerBoost.LASTS // 60
				card.setDetail(
					if left > 0
						then `On now: {UiText.clock(left)}. Adds {minutes} min`
						else `{ServerBoost.MULTIPLIER}x match {kind}, {minutes} min`
				)
				showPrice(card, "ServerBoost", kind)
			end
			local board = ReplicatedStorage:FindFirstChild("LimitedStock")
			for _, pack in limited do
				local card = palettes[pack.id]
				local copy = player:GetAttribute(`Palette{pack.id}`)
				local left = board and board:GetAttribute(pack.id)
				if type(copy) == "number" then
					card.paint("Teal")
					card.setSticker("YOURS", `#{copy}`)
					-- From the cockpit the builder stays shut, and the card says why.
					local why = Builder.refusal()
					card.setDetail(why or `Your copy: #{copy} of {LimitedStock.COPIES}`, why ~= nil)
					card.setWords("PAINT", why == nil)
				elseif left == 0 then
					card.paint("Steel")
					card.setSticker(nil, nil)
					card.setDetail(`All {LimitedStock.COPIES} are gone`)
					card.setWords("SOLD OUT", false)
				else
					local isSold = showPrice(card, "Palette", pack.id)
					local isFew = isSold and type(left) == "number" and left < FEW
					card.paint(if isFew then "Red" else "Blue")
					card.setSticker("ONLY", if isFew then tostring(left) else nil)
					card.setDetail(
						if isSold and type(left) == "number"
							then `{left} of {LimitedStock.COPIES} left`
							else `{#pack.colors} paint colors, {LimitedStock.COPIES} ever`
					)
				end
			end
			-- Written over what the card says otherwise, which comes back once something else is pressed.
			if refused and refused ~= starter then
				refused.setDetail(NOT_BOUGHT, true)
			end
			starter.name.Text = if refused == starter then string.upper((NOT_BOUGHT:gsub("\n", " "))) else starterName
			local visible = panel.AbsoluteWindowSize.Y / TvScale.now()
			fitRow(smallRow, #smallStamps, visible, false)
			fitRow(packRow, countPacks(), visible, false)
			fitRow(boostRow, #ServerBoost.KINDS, visible, true)
			fitRow(paletteRow, #limited, visible, true)
		end
		menu.update(true, true)
	end

	-- The cards show the player's own mech, as it is now.
	local function loadStages()
		if at ~= "Packs" and at ~= "Looks" then
			return
		end
		local shown = at
		local build = LookPage.load()
		if not build then
			return
		end
		for _, look in Looks.list do
			local stage = if shown == "Packs" then packStages[look.id] else looks[look.id].stage
			if MechLooks.pieces(look.id) then
				stage.show(build, look)
			end
		end
	end
	-- The white line around a card that another screen sent the player to.
	local found = Ui.stroke(slot.button, Ui.colors.head, 3)
	found.Enabled = false
	-- Scrolls to the mech slot and marks it.
	local function showSlot()
		refresh()
		found.Enabled = true
		local function measure(): (number, number)
			return panel.CanvasPosition.Y,
				slot.button.AbsolutePosition.Y
					+ slot.button.AbsoluteSize.Y
					- panel.AbsolutePosition.Y
					- panel.AbsoluteSize.Y
		end
		-- The cards only have their places once the page is drawn.
		task.delay(0, function()
			local scrolled, below = measure()
			-- Selecting comes first: Roblox scrolls to a selected card by where it was last drawn.
			Pad.select(slot.button)
			local till = os.clock() + GROWS_FOR
			while found.Enabled and menu.isShown() and os.clock() < till do
				if below > 0 then
					-- A list scrolls in real pixels, also where a TV draws the screens bigger.
					panel.CanvasPosition = Vector2.new(0, scrolled + below + CHIP_GAP * TvScale.now())
				end
				task.wait()
				scrolled, below = measure()
			end
		end)
	end
	local function go(name: string)
		found.Enabled = false
		at, refused = name, nil
		page.open(nil)
		panel.CanvasPosition = Vector2.zero
		refresh()
		task.spawn(loadStages)
	end
	for name, tab in tabs do
		tab.Activated:Connect(function()
			go(name)
		end)
	end
	HangarMenu.addTab(menu, "Extras", function(item: string?)
		menu.show()
		if item == "MechSlot" then
			go("Small items")
			showSlot()
		else
			-- The starter pack is the best offer until the player has it.
			go(if has("StarterPack") then "Small items" else STARTER)
		end
	end)
	Pad.onBack(menu.close, function()
		if page.look() then
			refused = nil
			page.open(nil)
			refresh()
		else
			menu.hide()
		end
	end)
	RunService.PreRender:Connect(function(passed)
		if menu.isShown() then
			page.step(passed)
		end
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return ExtrasScreen
