--!strict
-- The Mechs page of the parts window: a card for every saved mech, one press to put another one in the dock, and
-- locked cards after them that lead to the shop's mech slot. Built to frame 06. See docs/screens/ten/mechs.jpg.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local MechCards = require(Shared:WaitForChild("MechCards"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local UiText = require(Shared:WaitForChild("UiText"))
local Draft = require(script.Parent:WaitForChild("Draft"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local PartCard = require(script.Parent:WaitForChild("PartCard"))

local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local UserInputService = game:GetService("UserInputService")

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

local HELP = "The mech you pick goes into your dock."
local OFFLINE = "Couldn't reach the server. Try again."
-- The server ignores questions that come too close together, so a refused one is asked once more after this long.
local AGAIN = 0.6
-- The padlock on a locked card, as a share of its picture's height, and how far apart its stripes are.
local LOCK, STRIPE = 0.4, 28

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

type Locked = {
	button: TextButton,
	edge: UIStroke,
	art: Frame,
	lock: { Frame | UIStroke },
	title: TextLabel,
	hint: TextLabel,
	go: TextButton,
	-- Whether the player is on it: with the pointer, a controller or a finger.
	isOn: boolean,
}

-- A padlock drawn from frames, so it needs no picture. Returns what takes its color.
local function padlock(art: Frame): { Frame | UIStroke }
	local lock = Instance.new("Frame")
	lock.Name = "Lock"
	lock.BackgroundTransparency = 1
	lock.AnchorPoint = Vector2.new(0.5, 0.5)
	lock.Position = UDim2.fromScale(0.5, 0.5)
	lock.Size = UDim2.fromScale(LOCK, LOCK)
	lock.SizeConstraint = Enum.SizeConstraint.RelativeYY
	lock.ZIndex = 2
	lock.Parent = art
	local function box(position: UDim2, size: UDim2, round: number): (Frame, UIStroke)
		local frame = Instance.new("Frame")
		frame.BackgroundColor3 = Ui.colors.well
		frame.Position, frame.Size = position, size
		frame.BorderSizePixel = 0
		frame.ZIndex = 2
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(round, 0)
		corner.Parent = frame
		local stroke = Ui.stroke(frame, Ui.colors.raised, 4)
		frame.Parent = lock
		return frame, stroke
	end
	-- The body covers the lower end of the shackle.
	local _, shackle = box(UDim2.fromScale(0.25, 0.05), UDim2.fromScale(0.5, 0.65), 0.5)
	local _, body = box(UDim2.fromScale(0.12, 0.45), UDim2.fromScale(0.76, 0.52), 0.08)
	local keyhole = Instance.new("Frame")
	keyhole.AnchorPoint = Vector2.new(0.5, 0.5)
	keyhole.Position = UDim2.fromScale(0.5, 0.71)
	keyhole.Size = UDim2.new(0, 4, 0.18, 0)
	keyhole.BorderSizePixel = 0
	keyhole.BackgroundColor3 = Ui.colors.raised
	keyhole.ZIndex = 3
	keyhole.Parent = lock
	return { shackle, body, keyhole }
end

-- Slanted stripes, so a locked card reads as shut before its word is read.
local function stripes(art: Frame)
	for at = -6, 14 do
		local stripe = Instance.new("Frame")
		stripe.AnchorPoint = Vector2.new(0.5, 0.5)
		stripe.Position = UDim2.new(0, at * STRIPE, 0.5, 0)
		stripe.Size = UDim2.new(0, STRIPE / 2, 2, 0)
		stripe.Rotation = 45
		stripe.BorderSizePixel = 0
		stripe.BackgroundColor3 = Ui.colors.plate
		stripe.BackgroundTransparency = 0.8
		stripe.Parent = art
	end
end

-- `parent` is the window's body. `isShown` says whether the player is looking at the page.
function MechList.new(parent: Instance, isShown: () -> boolean): Page
	local askList = assert(ReplicatedStorage:WaitForChild("ListMechs", math.huge))
	local askSelect = assert(ReplicatedStorage:WaitForChild("SelectMech", math.huge))
	assert(askList:IsA("RemoteFunction"), "ListMechs should be a RemoteFunction")
	assert(askSelect:IsA("RemoteFunction"), "SelectMech should be a RemoteFunction")

	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundTransparency = 1
	-- Taps between its buttons must not fire the mech's weapons.
	frame.Active = true
	frame.Parent = parent
	local help = Ui.label(frame, HELP, 15)
	help.AnchorPoint = Vector2.new(0.5, 0)
	help.TextXAlignment = Enum.TextXAlignment.Center
	Ui.plate(help, true)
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
	-- The mech being switched to.
	local switching: number? = nil
	-- Each question for the list, so an old answer never replaces a newer one. `drawn` is the one the pictures show.
	local asked, drawn = 0, 0
	local refresh: () -> ()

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

	local locked: { Locked } = {}

	local function paintLocked(card: Locked, isFirst: boolean)
		-- A finger can't hover, so on a touch screen the first one always says where slots come from.
		local isHot = card.isOn or (isFirst and UserInputService.PreferredInput == Enum.PreferredInput.Touch)
		card.edge.Color = if isHot then Ui.colors.bone else Ui.colors.line
		card.edge.Thickness = if isHot then 2 else 1
		for _, piece in card.lock do
			local color = if isHot then Ui.colors.bone else Ui.colors.raised
			if piece:IsA("UIStroke") then
				piece.Color = color
			elseif piece:IsA("Frame") then
				piece.BackgroundColor3 = color
			end
		end
		card.title.TextColor3 = if isHot then Ui.colors.bone else Ui.colors.raised
		card.hint.Visible, card.go.Visible = isHot, isHot
	end

	local function toShop()
		HangarMenu.open(MechCards.SHOP.tab, MechCards.SHOP.item)
	end

	local function makeLocked(at: number): Locked
		local button = Instance.new("TextButton")
		button.Name = "Locked"
		button.Text = ""
		button.AutoButtonColor = false
		button.BackgroundColor3 = Ui.colors.steel
		button.BackgroundTransparency = Ui.PANEL_FADE
		button.BorderSizePixel = 0
		-- After every mech, however many there are.
		button.LayoutOrder = 1000 + at
		button.ClipsDescendants = true
		local edge = Ui.stroke(button)
		local art = Instance.new("Frame")
		art.BackgroundColor3 = Ui.colors.well
		art.BorderSizePixel = 0
		art.ClipsDescendants = true
		art.Parent = button
		stripes(art)
		local title = Ui.label(button, MechCards.LOCKED, 16, Ui.fonts.title)
		title.TextWrapped = false
		local hint = Ui.label(button, MechCards.LOCKED_HINT, 15)
		hint.TextColor3 = Ui.colors.dim
		hint.TextYAlignment = Enum.TextYAlignment.Top
		local go = Ui.button(button, MechCards.LOCKED_BUTTON)
		go.AnchorPoint = Vector2.new(0, 1)
		-- A controller picks the whole card.
		go.Selectable = false
		Ui.tint(go, "Hot")
		local card: Locked = {
			button = button,
			edge = edge,
			art = art,
			lock = padlock(art),
			title = title,
			hint = hint,
			go = go,
			isOn = false,
		}
		HoverFlip.watch(button, function(isOn)
			card.isOn = isOn
			paintLocked(card, at == 1)
		end)
		button.Activated:Connect(toShop)
		go.Activated:Connect(toShop)
		button.Parent = shelf
		return card
	end

	-- Where everything on a locked card goes: the same as on a mech's.
	local function placeLocked(card: Locked, height: number)
		local pad = if isSmall then 6 else 10
		local nameTall, partsTall = if isSmall then 24 else 34, if isSmall then 34 else 40
		local stateTall, buttonTall = if isSmall then 32 else 38, Ui.tall(34)
		local artTall = height - 2 * pad - nameTall - partsTall - stateTall - buttonTall - 8
		card.art.Position = UDim2.fromOffset(pad, pad)
		card.art.Size = UDim2.new(1, -2 * pad, 0, artTall)
		local top = pad + artTall + 4
		card.title.Position = UDim2.fromOffset(pad, top)
		card.title.Size = UDim2.new(1, -2 * pad, 0, nameTall)
		card.title.TextSize = Ui.text(if isSmall then 14 else 16)
		card.hint.Position = UDim2.fromOffset(pad, top + nameTall)
		card.hint.Size = UDim2.new(1, -2 * pad, 0, partsTall)
		card.hint.TextSize = Ui.text(if isSmall then 12 else 13)
		card.go.Position = UDim2.new(0, pad, 1, -pad)
		card.go.Size = UDim2.new(1, -2 * pad, 0, buttonTall)
		card.go.TextSize = Ui.text(if isSmall then 13 else 15)
	end

	function refresh()
		if not isShown() then
			return
		end
		local size = TvScale.size(frame)
		local fit = MechCards.fit(size.X, size.Y)
		isSmall = fit.small
		help.Position = UDim2.new(0.5, 0, 0, fit.edge / 2)
		help.Size = UDim2.fromOffset(0, fit.line)
		help.TextSize = Ui.text(if isSmall then 12 else 14)
		help.Text = if note then UiText.escape(note) elseif total == 0 then "Loading your mechs..." else HELP
		help.TextColor3 = if note and isBad then Ui.colors.short else Ui.colors.bone
		local top = fit.edge + fit.line
		shelf.Position = UDim2.fromOffset(fit.edge - 2, top - 2)
		shelf.Size = UDim2.new(1, -2 * fit.edge + 4, 1, -top - fit.edge + 4)
		grid.CellSize = TvScale.cell(fit.card.w, fit.card.h)
		grid.CellPadding = UDim2.fromOffset(fit.gap, fit.gap)
		grid.FillDirectionMaxCells = fit.columns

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
			card.power.Text = `{UiText.number(said.power)} Power`
			card.parts.Text = said.parts
			local waits = not said.problem and Draft.has(index)
			card.state.Text = said.problem or (if waits then "A build waits for the builder" else "")
			card.state.TextColor3 = if said.problem then Ui.colors.short else Ui.colors.scrap
			card.button.Text = if isDocked
				then "IN YOUR DOCK"
				elseif switching == index then "SWITCHING..."
				else "PILOT THIS"
			Ui.tint(card.button, if isDocked then "Off" else "Plain")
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

		-- Nobody is sent to the shop before they see the mechs they have.
		local shut = if total > 0 then MechCards.locked(fit.columns, total) else 0
		for at = 1, shut do
			local card = locked[at]
			if not card then
				card = makeLocked(at)
				locked[at] = card
			end
			placeLocked(card, fit.card.h)
			card.button.Visible = true
			paintLocked(card, at == 1)
		end
		for at = shut + 1, #locked do
			locked[at].button.Visible = false
		end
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
