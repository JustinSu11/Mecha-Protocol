--!strict
-- The starter pack as a small card in the hangar, for a player who has fought twice and doesn't have it yet. It is the
-- only offer outside the shop, and makes way for the part they save for, so there is never more than one. A press opens
-- the pack's page, and the X puts the card away until they join again.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local Products = require(Shared:WaitForChild("Products"))
local Purchases = require(Shared:WaitForChild("Purchases"))
local StarterTiming = require(Shared:WaitForChild("StarterTiming"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Track = require(script.Parent:WaitForChild("Track"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local StarterOffer = {}

local pick = Ui.pick
-- The card, its heading, its line, its price and the X, in pixels. The X is big enough for a thumb on a phone.
local WIDE, TALL, HEAD, LINE, FOOT, CLOSE =
	pick(168, 126), pick(188, 124), pick(30, 24), pick(22, 18), pick(32, 26), pick(28, 30)
local TITLE_TEXT, LINE_TEXT, PRICE_TEXT, EDGE = pick(16, 13), pick(14, 12), pick(20, 16), 5
-- The gap to the column above it, or to the edge and the card above it on a phone.
local GAP, SIDE = 8, 10

export type Offer = { show: (isWanted: boolean, below: number) -> () }

-- On a phone the card stands at the right, `below` the other cards there: the left thumb steers under the column. An
-- upright phone has no room beside its lines.
function StarterOffer.create(gui: ScreenGui, fights: () -> number, hasPack: () -> boolean): Offer
	local card = Instance.new("TextButton")
	card.Name = "StarterOffer"
	card.Size = UDim2.fromOffset(WIDE, TALL)
	card.Text = ""
	card.AutoButtonColor = false
	card.BorderSizePixel = 0
	card.ClipsDescendants = true
	card.Visible = false
	card:AddTag(Ui.CONTROL)
	local art = Instance.new("Frame")
	art.Name = "Art"
	art.Size = UDim2.fromScale(1, 1)
	art.BorderSizePixel = 0
	Ui.art(art)
	art.Parent = card
	Ui.paintArt(art, Ui.colors.scrap, 0)
	local outline = Ui.stroke(card, nil, 3)
	HoverFlip.watch(card, function(isOn: boolean)
		outline.Color = if isOn then Ui.colors.head else Ui.colors.stroke
	end)
	local view = Ui.view(card)
	view.AnchorPoint = Vector2.new(0.5, 0)
	view.Position = UDim2.new(0.5, 0, 0, HEAD - 6)
	view.Size = UDim2.new(1, 0, 1, 12 - HEAD - LINE - FOOT - EDGE)
	view.ZIndex = 3
	PartPreview.part(view, Purchases.STARTER_PARTS[1].id)
	local function text(size: number, font: Font): TextLabel
		local label = Ui.label(card, "", size, font)
		label.TextSize = Ui.text(size, size)
		label.TextWrapped = false
		label.TextColor3 = Ui.colors.head
		label.ZIndex = 5
		return label
	end
	local title = text(TITLE_TEXT, Ui.fonts.title)
	title.Text = "STARTER PACK"
	title.Position = UDim2.fromOffset(EDGE + 2, 0)
	title.Size = UDim2.new(1, -CLOSE - EDGE, 0, HEAD)
	local parts = 0
	for _, gives in Purchases.STARTER_PARTS do
		parts += gives.count
	end
	local line = text(LINE_TEXT, Ui.fonts.title)
	line.Text = `{parts} PARTS + {UiText.number(Purchases.STARTER_SCRAP)} SCRAP`
	line.TextXAlignment = Enum.TextXAlignment.Center
	line.AnchorPoint = Vector2.new(0, 1)
	line.Position = UDim2.new(0, 0, 1, -FOOT - EDGE - 2)
	line.Size = UDim2.new(1, 0, 0, LINE)
	local foot = Instance.new("Frame")
	foot.Name = "Foot"
	foot.AnchorPoint = Vector2.new(0.5, 1)
	foot.Position = UDim2.new(0.5, 0, 1, -EDGE)
	foot.Size = UDim2.new(1, -2 * EDGE, 0, FOOT)
	foot.BackgroundColor3 = Ui.colors.sell
	foot.BorderSizePixel = 0
	foot.ZIndex = 4
	Ui.stroke(foot)
	foot.Parent = card
	local price = BuyButton.letters(foot, PRICE_TEXT)
	price.TextSize = Ui.text(PRICE_TEXT, PRICE_TEXT)
	price.Size = UDim2.fromScale(1, 1)
	price.ZIndex = 5
	card.Parent = gui

	local close = Ui.button(gui, "X")
	close.Name = "StarterOfferClose"
	close.Size = UDim2.fromOffset(CLOSE, CLOSE)
	close.ZIndex = 6
	close.Visible = false
	local isClosed = false
	close.Activated:Connect(function()
		isClosed = true
		card.Visible, close.Visible = false, false
	end)
	card.Activated:Connect(function()
		Track.from("Starter card")
		HangarMenu.open("Extras", "StarterPack")
	end)
	Pad.addMenu(card)
	Pad.addMenu(close)

	return {
		show = function(isWanted: boolean, below: number)
			local screen = TvScale.size(gui)
			local product = Products.offers("StarterPack", "")[1]
			local wants = isWanted and not isClosed and StarterTiming.isDue(fights(), hasPack())
			-- Roblox is only asked for the price once the card could show.
			local robux = if wants and product then RobuxPrices.get(product.product) else nil
			local left, top = EdgeColumn.LEFT, 0
			if EdgeColumn.isSmall(screen.X, screen.Y) then
				left, top = screen.X - SIDE - WIDE, below
			else
				local _, middle = EdgeColumn.place(EdgeColumn.SETTINGS, screen.X, screen.Y, false, HangarMenu.tall())
				top = middle + HangarMenu.tall() / 2 + GAP
			end
			local fits = StarterTiming.fits(screen.X, screen.Y, top, TALL)
			local isShown = robux ~= nil and fits
			if isShown and robux then
				price.Text = BuyButton.price(UiText.number(robux), "Robux", price.TextSize)
				card.Position = UDim2.fromOffset(left, top)
				close.Position = UDim2.fromOffset(left + WIDE - CLOSE, top)
			end
			card.Visible, close.Visible = isShown, isShown
		end,
	}
end

return StarterOffer
