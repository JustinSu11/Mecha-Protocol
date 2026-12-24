--!strict
-- The Mechs page of the parts window: a card for every saved mech, one press to put another one in the dock, and a
-- card that sells one more slot. Built to the frame in docs/screens/shop/slots-pc.jpg and slots-phone.jpg.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local MechCards = require(Shared:WaitForChild("MechCards"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local Products = require(Shared:WaitForChild("Products"))
local UiText = require(Shared:WaitForChild("UiText"))
local Draft = require(script.Parent:WaitForChild("Draft"))
local OfferArt = require(script.Parent:WaitForChild("OfferArt"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local PartCard = require(script.Parent:WaitForChild("PartCard"))

local MechList = {}

export type Page = {
	frame: Frame,
	-- Asks the server for the mechs again. Call it whenever the page opens.
	load: () -> (),
	-- How many mechs there are, once they are loaded.
	count: () -> number,
	-- Call often while the page shows.
	refresh: () -> (),
}

local HELP = "Switching swaps the mech in your dock. Only in the hangar, never during a match."
local SHORT_HELP = "Pick the mech in your dock. Never during a match."
local OFFLINE = "Couldn't reach the server. Try again."
-- The server ignores questions that come too close together, so a refused one is asked once more after this long.
local AGAIN = 0.6
-- After the last mech, however many there are.
local LAST = 1000000

type Card = {
	frame: Frame,
	edge: UIStroke,
	art: Frame,
	view: ViewportFrame,
	name: TextLabel,
	power: TextLabel,
	parts: TextLabel,
	state: TextLabel,
	button: TextButton,
}

-- `parent` is the window's body. `isShown` says whether the player is looking at the page.
function MechList.new(parent: Instance, isShown: () -> boolean): Page
	local askList = assert(ReplicatedStorage:WaitForChild("ListMechs", math.huge))
	local askSelect = assert(ReplicatedStorage:WaitForChild("SelectMech", math.huge))
	local askBuy = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	assert(askList:IsA("RemoteFunction"), "ListMechs should be a RemoteFunction")
	assert(askSelect:IsA("RemoteFunction"), "SelectMech should be a RemoteFunction")
	assert(askBuy:IsA("RemoteFunction"), "BuyProduct should be a RemoteFunction")

	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundTransparency = 1
	-- Taps between its buttons must not fire the mech's weapons.
	frame.Active = true
	frame.Parent = parent
	local help = Ui.label(frame, HELP, 15)
	help.TextXAlignment = Enum.TextXAlignment.Center
	Ui.outline(help)
	local shelf = Instance.new("ScrollingFrame")
	shelf.Selectable = false
	shelf.BackgroundTransparency = 1
	shelf.BorderSizePixel = 0
	shelf.CanvasSize = UDim2.new()
	shelf.ScrollingDirection = Enum.ScrollingDirection.Y
	shelf.ScrollBarThickness = 6
	shelf.ScrollBarImageColor3 = Ui.colors.dim
	-- The white line around the mech in the dock isn't cut off.
	Ui.pad(shelf, 2)
	local grid = Instance.new("UIGridLayout")
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.HorizontalAlignment = Enum.HorizontalAlignment.Center
	grid.Parent = shelf
	grid:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		shelf.CanvasSize = UDim2.fromOffset(0, grid.AbsoluteContentSize.Y / TvScale.now() + 4)
	end)
	shelf.Parent = frame

	local builds: { BuildRules.Build? } = {}
	local told: { MechCards.Card } = {}
	local total, selected = 0, 0
	local cards: { Card } = {}
	local isSmall = false
	-- What the last press led to, shown in place of the help until the page opens again.
	local note: string?, isBad = nil, false
	-- The mech being switched to, and whether Roblox was asked to sell a slot.
	local switching: number?, buying = nil, false
	-- Each question for the list, so an old answer never replaces a newer one. `drawn` is the one the pictures show.
	local asked, drawn = 0, 0
	local refresh: () -> ()

	local offer = OfferCard.create(shelf, LAST)
	offer.paint("Blue")
	offer.name.Text = "MECH SLOT"
	OfferArt.slot(OfferArt.place(offer.view))
	offer.setDetail("One more mech", true)

	local function press(index: number)
		if switching or index == selected then
			return
		end
		local before = selected
		switching, note = index, nil
		-- A copy still waiting for the builder stays with the mech it was made on. It moves before the answer comes,
		-- so a builder opened in that moment never gets another mech's copy.
		Draft.follow(index)
		refresh()
		local sent, worked, why = pcall(function()
			return askSelect:InvokeServer(index)
		end)
		switching = nil
		if sent and worked == true then
			selected = index
			note, isBad = `Mech {index} is in your dock now.`, false
		else
			Draft.follow(before)
			note = if sent and type(why) == "string" then why else OFFLINE
			isBad = true
		end
		UiSounds.result(sent and worked == true)
		refresh()
	end

	local function makeCard(index: number): Card
		local panel = Ui.panel(shelf)
		panel.LayoutOrder = index
		panel.Active = true
		panel.ClipsDescendants = true
		local edge = panel:FindFirstChildOfClass("UIStroke") or Ui.stroke(panel)
		local art = Instance.new("Frame")
		art.BorderSizePixel = 0
		PartCard.paint(art, Ui.colors.line)
		art.Parent = panel
		local view = Ui.view(art)
		view.Size = UDim2.fromScale(1, 1)
		view.ZIndex = 3
		-- Its room is only known once the card is drawn.
		view:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
			PartPreview.aim(view, PartPreview.TURN)
		end)
		local name = Ui.label(panel, `MECH {index}`, 16, Ui.fonts.title)
		name.TextWrapped = false
		local power = Ui.label(panel, "", 15, Ui.fonts.number)
		power.TextXAlignment = Enum.TextXAlignment.Right
		power.TextWrapped = false
		power.TextColor3 = Ui.colors.head
		local parts = Ui.label(panel, "", 15)
		parts.TextColor3 = Ui.colors.dim
		parts.TextYAlignment = Enum.TextYAlignment.Top
		parts.TextTruncate = Enum.TextTruncate.AtEnd
		local state = Ui.label(panel, "", 15, Ui.fonts.strong)
		state.TextYAlignment = Enum.TextYAlignment.Top
		state.TextTruncate = Enum.TextTruncate.AtEnd
		local button = Ui.button(panel, "")
		button.AnchorPoint = Vector2.new(0, 1)
		button.Activated:Connect(function()
			press(index)
		end)
		return {
			frame = panel,
			edge = edge,
			art = art,
			view = view,
			name = name,
			power = power,
			parts = parts,
			state = state,
			button = button,
		}
	end

	local function placeCard(card: Card, height: number)
		local pad = if isSmall then 6 else 10
		local nameTall, partsTall = if isSmall then 24 else 34, if isSmall then 34 else 40
		local stateTall, buttonTall = if isSmall then 32 else 38, Ui.tall(34)
		local artTall = height - 2 * pad - nameTall - partsTall - stateTall - buttonTall - 8
		card.art.Position = UDim2.fromOffset(pad, pad)
		card.art.Size = UDim2.new(1, -2 * pad, 0, artTall)
		local top = pad + artTall + 4
		card.name.Position = UDim2.fromOffset(pad, top)
		card.name.Size = UDim2.new(0.5, 0, 0, nameTall)
		card.name.TextSize = Ui.text(if isSmall then 14 else 16)
		card.power.Position = UDim2.new(0.5, 0, 0, top)
		card.power.Size = UDim2.new(0.5, -pad, 0, nameTall)
		card.parts.Position = UDim2.fromOffset(pad, top + nameTall)
		card.parts.Size = UDim2.new(1, -2 * pad, 0, partsTall)
		card.state.Position = UDim2.fromOffset(pad, top + nameTall + partsTall)
		card.state.Size = UDim2.new(1, -2 * pad, 0, stateTall)
		local text = Ui.text(if isSmall then 12 else 13)
		card.power.TextSize, card.parts.TextSize, card.state.TextSize = text, text, text
		card.button.Position = UDim2.new(0, pad, 1, -pad)
		card.button.Size = UDim2.new(1, -2 * pad, 0, buttonTall)
		card.button.TextSize = Ui.text(if isSmall then 13 else 15)
	end

	function refresh()
		if not isShown() then
			return
		end
		local size = TvScale.size(frame)
		local fit = MechCards.fit(size.X, size.Y)
		isSmall = fit.small
		help.Position = UDim2.fromOffset(fit.edge, fit.edge / 2)
		help.Size = UDim2.new(1, -2 * fit.edge, 0, fit.line)
		help.TextSize = Ui.text(if isSmall then 12 else 14)
		help.Text = if note
			then UiText.escape(note)
			elseif total == 0 then "Loading your mechs..."
			elseif size.X < 700 then SHORT_HELP
			else HELP
		help.TextColor3 = if note and isBad then Ui.colors.short else Ui.colors.bone
		local top = fit.edge + fit.line
		shelf.Position = UDim2.fromOffset(fit.edge - 2, top - 2)
		shelf.Size = UDim2.new(1, -2 * fit.edge + 4, 1, -top - fit.edge + 4)
		grid.CellSize = UDim2.fromOffset(fit.card.w, fit.card.h)
		grid.CellPadding = UDim2.fromOffset(fit.gap, fit.gap)

		for index = 1, total do
			local card = cards[index]
			if not card then
				card = makeCard(index)
				cards[index] = card
			end
			placeCard(card, fit.card.h)
			local said = told[index]
			local isDocked = index == selected
			card.frame.Visible = true
			card.edge.Color = if isDocked then Ui.colors.bone else Ui.colors.line
			card.edge.Thickness = if isDocked then 2 else 1
			card.power.Text = `{UiText.number(said.power)} PWR`
			card.parts.Text = said.parts
			local waits = not said.problem and Draft.has(index)
			card.state.Text = said.problem or (if waits then "A copied build waits for the builder" else "")
			card.state.TextColor3 = if said.problem then Ui.colors.short else Ui.colors.scrap
			card.button.Text = if isDocked
				then "IN THE DOCK"
				elseif switching == index then "SWITCHING..."
				else "PILOT THIS"
			Ui.tint(card.button, if isDocked then "Off" else "Main")
			local build = builds[index]
			local shows = `Mech{index}:{drawn}`
			if build and said.canDraw then
				PartPreview.build(card.view, shows, build)
			else
				PartPreview.clear(card.view)
			end
		end
		for index = total + 1, #cards do
			cards[index].frame.Visible = false
		end

		local product = Products.offers("MechSlot", "")[1]
		local robux = product and RobuxPrices.get(product.product)
		if robux then
			offer.setPrice(UiText.number(robux), "Robux")
		else
			offer.setWords("SOON", false)
		end
		-- Nobody buys a slot before they see the ones they have.
		offer.button.Visible = total > 0
	end

	local function load()
		asked += 1
		local this = asked
		local sent, list, at, owned
		for attempt = 1, 2 do
			sent, list, at, owned = pcall(function()
				return askList:InvokeServer()
			end)
			if this ~= asked then
				return
			end
			if sent and type(list) == "table" then
				break
			elseif attempt == 1 then
				task.wait(AGAIN)
				if this ~= asked then
					return
				end
			end
		end
		if not sent or type(list) ~= "table" or type(at) ~= "number" or type(owned) ~= "table" then
			note, isBad = "Your mechs didn't load. Close this and try again.", true
			refresh()
			return
		end
		drawn = this
		total = #list
		for index, raw in list :: { unknown } do
			local build = MechLayout.read(raw)
			builds[index] = build
			told[index] = MechCards.of(build, owned :: { [string]: number })
		end
		-- While a switch is on its way, its answer says which mech is in the dock.
		if not switching then
			selected = at
			Draft.follow(at)
		end
		refresh()
	end

	offer.button.Activated:Connect(function()
		local product = Products.offers("MechSlot", "")[1]
		if buying or not product or not RobuxPrices.get(product.product) then
			return
		end
		buying, note = true, nil
		-- Roblox shows its own window now. The list is asked for again once the slot arrives.
		local sent, opened = pcall(function()
			return askBuy:InvokeServer(product.product)
		end)
		buying = false
		if not sent or opened ~= true then
			note, isBad = "The store didn't open. Try again in a moment.", true
		end
		refresh()
	end)
	-- This changes with every purchase, also a pack with a slot in it. The thanks for it hides the window for a moment,
	-- so the list is asked for also while nobody sees it.
	game:GetService("Players").LocalPlayer:GetAttributeChangedSignal("Purchases"):Connect(function()
		task.spawn(load)
	end)
	frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(refresh)

	return {
		frame = frame,
		load = function()
			note = nil
			load()
		end,
		count = function()
			return total
		end,
		refresh = refresh,
	}
end

return MechList
