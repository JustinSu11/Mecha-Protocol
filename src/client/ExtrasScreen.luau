--!strict
-- The shop's Extras tab: the starter pack until it is bought, boosts for the whole server, and the limited palettes with
-- how many copies are left. Built to the frames in docs/screens/extras.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local LimitedStock = require(Shared:WaitForChild("LimitedStock"))
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local Paint = require(Shared:WaitForChild("Paint"))
local Products = require(Shared:WaitForChild("Products"))
local ServerBoost = require(Shared:WaitForChild("ServerBoost"))
local UiText = require(Shared:WaitForChild("UiText"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local StarterCard = require(script.Parent:WaitForChild("StarterCard"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local ExtrasScreen = {}

local REFRESH_EVERY = 0.2
-- How tall a card is for its width, how wide one gets, and the gaps between them, in pixels.
local TALL, WIDEST, GAP = 1.42, 230, 22
-- The narrowest a card may get before the row breaks into two.
local NARROWEST = 130
-- A card and the title above it, this many pixels with its gaps, always fit on the screen, so its price shows without
-- scrolling. On a phone on its side a card gets wider for its height, up to a square. It never gets lower than LOWEST.
local TITLE, LOWEST = 46, 130
-- Fewer copies than this get a red card that says how many are left.
local FEW = 50
local INK = Color3.fromHex("#07090c")
-- When the shop opens on palettes, their squares are painted on this many seconds apart.
local SQUARE = 0.04
-- How far the "2x" of a boost grows when it beats.
local BOOST_BEAT = 1.13
local BOOST_TINTS: { [ServerBoost.Kind]: OfferCard.Tint } = { Scrap = "Gold", XP = "Blue" }

-- A row of cards that breaks into more rows on a narrow screen.
local function addRow(panel: Instance, order: number): Frame
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.LayoutOrder = order
	row.Parent = panel
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.fromOffset(GAP, GAP)
	grid.HorizontalAlignment = Enum.HorizontalAlignment.Center
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = row
	return row
end

local function fitRow(row: Frame, count: number, visible: number)
	local grid = row:FindFirstChildOfClass("UIGridLayout")
	if not grid then
		return
	end
	-- The star at a card's corner sticks out, so the row keeps a gap at both ends.
	local room = row.AbsoluteSize.X - GAP
	local columns = math.clamp((room + GAP) // (NARROWEST + GAP), 1, math.max(count, 1))
	local width = math.floor(math.clamp(room / columns - GAP, 1, WIDEST))
	local height = math.min(math.floor(width * TALL), math.max(math.floor(visible) - TITLE, LOWEST))
	width = math.min(width, height)
	grid.CellSize = UDim2.fromOffset(width, height)
	grid.FillDirectionMaxCells = columns
	local rows = math.ceil(count / columns)
	row.Size = UDim2.new(1, 0, 0, rows * (height + GAP))
end

-- The palette's colors as a tilted sheet of swatches, over the empty 3D view. Returns the sheet's size and the swatches.
local function addSwatches(view: Instance, pack: Paint.Pack): (UIScale, { Frame })
	local sheet = Instance.new("Frame")
	sheet.AnchorPoint = Vector2.new(0.5, 0.5)
	sheet.Position = UDim2.fromScale(0.5, 0.45)
	sheet.Size = UDim2.fromScale(0.74, 0.72)
	sheet.Rotation = -3
	sheet.BorderSizePixel = 0
	sheet.BackgroundColor3 = INK
	Ui.stroke(sheet, Color3.new(1, 1, 1), 2)
	sheet.Parent = view
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.new()
	grid.CellSize = UDim2.fromScale(1 / 4, 1 / math.ceil(#pack.colors / 4))
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = sheet
	local swatches: { Frame } = {}
	for order, color in pack.colors do
		local swatch = Instance.new("Frame")
		swatch.BorderSizePixel = 0
		swatch.BackgroundColor3 = Color3.fromRGB(color.rgb[1], color.rgb[2], color.rgb[3])
		swatch.LayoutOrder = order
		swatch.Parent = sheet
		swatches[order] = swatch
	end
	return OfferMotion.scale(sheet), swatches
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
				OfferMotion.pop(sheet.card.footScale)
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

-- The "2x" slams down onto each boost. Then the two take turns to beat.
local function animateBoosts(row: Frame, panel: ScrollingFrame, stamps: { Stamp }, isShown: () -> boolean)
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
				OfferMotion.pop(stamp.card.footScale)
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
			return if isShown() then "Boosts" else nil
		end,
		isSeen = function()
			return OfferMotion.isIn(row, panel)
		end,
		ready = function()
			for _, stamp in stamps do
				stamp.scale.Scale, stamp.card.footScale.Scale = 0, 0
			end
		end,
	})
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
	local function ask(kind: Products.Kind, id: string)
		local offer = Products.offers(kind, id)[1]
		if busy or not offer or not RobuxPrices.get(offer.product) then
			return
		end
		busy = true
		-- Roblox shows its own window now. PurchaseShow thanks the player once it was handed out.
		pcall(function()
			buyProduct:InvokeServer(offer.product)
		end)
		busy = false
	end
	-- The price at a card's foot. Without a product it isn't for sale yet.
	local function showPrice(card: OfferCard.Offer, kind: Products.Kind, id: string): boolean
		local offer = Products.offers(kind, id)[1]
		local robux = offer and RobuxPrices.get(offer.product)
		if robux then
			card.setPrice(UiText.number(robux), "Robux")
		else
			card.setWords("SOON", false)
		end
		return robux ~= nil
	end

	local starterTitle = Ui.section(panel, "Starter pack: once for each pilot", 1)
	local starterRow, starter = StarterCard.create(panel, 2, menu.isShown)
	starter.button.Activated:Connect(function()
		ask("StarterPack", "")
	end)

	Ui.section(panel, "Server boosts: double match rewards for everyone here", 3)
	local boostRow = addRow(panel, 4)
	local boosts: { [ServerBoost.Kind]: OfferCard.Offer } = {}
	local stamps: { Stamp } = {}
	for order, kind in ServerBoost.KINDS do
		local card = OfferCard.create(boostRow, order)
		boosts[kind] = card
		card.paint(BOOST_TINTS[kind])
		card.name.Text = `SERVER {string.upper(kind)}`
		local big = BuyButton.letters(card.view, 24, INK)
		big.AnchorPoint = Vector2.new(0.5, 0.5)
		big.Position = UDim2.fromScale(0.5, 0.425)
		big.Size = UDim2.fromScale(1, 0.85)
		big.TextScaled = true
		big.Text = `{ServerBoost.MULTIPLIER}x`
		stamps[order] = { card = card, scale = OfferMotion.scale(big) }
		card.button.Activated:Connect(function()
			ask("ServerBoost", kind)
		end)
	end
	animateBoosts(boostRow, panel, stamps, menu.isShown)

	Ui.section(
		panel,
		`Limited palettes: {LimitedStock.COPIES} numbered copies of each, one per player, never sold again`,
		5
	)
	local paletteRow = addRow(panel, 6)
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
		local scale, swatches = addSwatches(card.view, pack)
		local colors: { Color3 } = {}
		for at, swatch in swatches do
			colors[at] = swatch.BackgroundColor3
		end
		table.insert(sheets, { card = card, scale = scale, swatches = swatches, colors = colors })
		card.button.Activated:Connect(function()
			if player:GetAttribute(`Palette{pack.id}`) ~= nil then
				menu.hide()
				Builder.open()
			else
				ask("Palette", pack.id)
			end
		end)
	end
	animatePalettes(paletteRow, panel, sheets, menu.isShown)

	local function refresh()
		if menu.isShown() then
			local now = os.time()
			local hasPack = player:GetAttribute("StarterPack") ~= nil
			starterTitle.Visible = not hasPack
			starterRow.Visible = not hasPack
			showPrice(starter, "StarterPack", "")
			for kind, card in boosts do
				local ends = ReplicatedStorage:GetAttribute(ServerBoost.attribute(kind))
				local left = ServerBoost.left(if type(ends) == "number" then ends else nil, now)
				local minutes = ServerBoost.LASTS // 60
				card.setDetail(
					if left > 0 then `On now: {UiText.clock(left)}. Adds {minutes} min` else `{minutes} minutes for all`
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
					card.setDetail(`Your copy: #{copy} of {LimitedStock.COPIES}`)
					card.setWords("PAINT", true)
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
							else `{LimitedStock.COPIES} copies`
					)
				end
			end
			fitRow(boostRow, #ServerBoost.KINDS, panel.AbsoluteWindowSize.Y)
			fitRow(paletteRow, #limited, panel.AbsoluteWindowSize.Y)
		end
		menu.update(true, true)
	end

	HangarMenu.addTab(menu, "Extras", function()
		menu.show()
		refresh()
	end)
	menu.close.Activated:Connect(function()
		menu.hide()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return ExtrasScreen
