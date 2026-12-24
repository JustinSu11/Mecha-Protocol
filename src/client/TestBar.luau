--!strict
-- The bar at the top of the yard during a test drive or while a part is tried: what is going on, the way back, and for a
-- tried part the time left and a button that buys it. TestBarState says the words and where it goes. The server ends a
-- try. Also gives the builder's TEST button its job.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BlackMarket = require(Shared:WaitForChild("BlackMarket"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Products = require(Shared:WaitForChild("Products"))
local TestBarState = require(Shared:WaitForChild("TestBarState"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local MarketScreen = require(script.Parent:WaitForChild("MarketScreen"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TestDrive = require(script.Parent:WaitForChild("TestDrive"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local TestBar = {}

-- Where the bar and the line under it end, in pixels from the very top. 0 while it is away.
local ends = 0
function TestBar.ends(): number
	return ends
end

local REFRESH_EVERY = 0.2
-- While the mech is piloted, D-pad left and right switch the weapons. Up and down only do something on foot.
local KEY, PAD, BUY_PAD = Enum.KeyCode.T, Enum.KeyCode.DPadUp, Enum.KeyCode.DPadDown
-- Seconds the button that buys is held, so nobody spends Scrap by accident.
local BUY_HOLD = 0.8
-- How long a reason why something didn't work stays under the bar, in seconds.
local SAY_FOR = 4
-- The room left at the two sides of a bar that fills a narrow screen, in pixels.
local SIDES = 8

-- The sizes of the frames: a PC's and a phone's.
local TITLE, DETAIL, CLOCK, NAME_GAP = Ui.pick(18, 13), Ui.pick(14, 11), Ui.pick(28, 19), Ui.pick(14, 9)
local BACK, SHOP, BUY, KEY_TEXT = Ui.pick(19, 14), Ui.pick(17, 13), Ui.pick(19, 14), 11
local ROOM, BACK_ROOM = Ui.pick(20, 12), Ui.pick(22, 14)
local NOTE, NOTE_TALL = Ui.pick(14, 11), Ui.pick(22, 18)

-- About how wide a line of the body's letters is, which are narrower than the headings'.
local function bodyWidth(text: string, size: number): number
	return math.ceil((utf8.len(text) or #text) * size * 0.5)
end

local FAILED = "That didn't work. Check your Scrap and try again."

local function number(player: Player, name: string): number?
	local value = player:GetAttribute(name)
	return if type(value) == "number" then value else nil
end

-- Today's Black Market offer, if the part was tried from there.
local function marketOffer(id: string): BlackMarket.Offer?
	local offers, bought = MarketScreen.today()
	return TestBarState.offer(id, offers, bought)
end

local function isFromMarket(): boolean
	return TestDrive.triedFrom() == MarketScreen.TAB
end

-- What a part costs in Scrap on the page it was tried from.
local function scrapPrice(id: string): number?
	if isFromMarket() then
		local offer = marketOffer(id)
		return offer and offer.price
	end
	return PartPrices.buy(id)
end

-- What that page asks for a part, as the buy button reads it. Nothing while it has no price. A Robux deal of the Black
-- Market is only sold on its own page.
local function price(id: string): string?
	local scrap = scrapPrice(id)
	if scrap then
		return `BUY FOR {UiText.number(scrap)} SCRAP`
	elseif isFromMarket() then
		return nil
	end
	local offer = Products.offers("Part", id)[1]
	local robux = offer and RobuxPrices.get(offer.product)
	return if robux then `BUY FOR {UiText.number(robux)} ROBUX` else nil
end

function TestBar.start()
	local player = Players.LocalPlayer
	Builder.onTest(TestDrive.start)

	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "TestBar"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Enabled = false
	-- The bar lies in the strip at the very top, so this reaches up into it.
	local root = Instance.new("Frame")
	root.BackgroundTransparency = 1
	root.Parent = gui

	local panel = Ui.panel(root)
	panel.Active = true
	local function line(size: number, font: Font, color: Color3): TextLabel
		local label = Ui.label(panel, "", size, font)
		label.TextSize = Ui.text(size, size)
		label.TextColor3 = color
		label.TextWrapped = false
		label.TextYAlignment = Enum.TextYAlignment.Center
		return label
	end
	local title = line(TITLE, Ui.fonts.title, Ui.colors.bone)
	local detail = line(DETAIL, Ui.fonts.body, Ui.colors.dim)
	local clock = line(CLOCK, Ui.fonts.number, Ui.colors.bone)
	local back = Ui.button(panel, "")
	back.RichText = true
	back.TextWrapped = false
	local buy = Ui.button(panel, "")
	local note = Ui.label(root, "", NOTE)
	note.TextSize = Ui.text(NOTE, NOTE)
	note.TextXAlignment = Enum.TextXAlignment.Center
	note.TextWrapped = false
	Ui.plate(note)

	local shown: TestBarState.Bar? = nil
	-- Which of their mechs is out, once the server has said.
	local mech: number? = nil
	local asked = false
	local tried: string? = nil
	local endsAt: number? = nil
	local said, saidUntil = "", 0
	local busy = false

	local function say(text: string)
		said, saidUntil = text, os.clock() + SAY_FOR
	end

	local function goBack()
		if busy then
			return
		end
		busy = true
		local worked, problem = TestDrive.back()
		busy = false
		if not worked then
			UiSounds.play("Failure")
			say(problem or "Couldn't go back. Try again.")
		end
	end

	-- The way the shop buys the part: Scrap through TradePart, Robux through Roblox's own window.
	local function buyPart()
		local id = tried
		if not id or busy or not price(id) then
			return
		end
		busy = true
		local offer = if isFromMarket() then marketOffer(id) else nil
		if offer then
			if not MarketScreen.buy(offer) then
				say(FAILED)
			end
		elseif PartPrices.buy(id) then
			local trade = ReplicatedStorage:WaitForChild("TradePart", 10)
			local sent, worked = false, false :: unknown
			if trade and trade:IsA("RemoteFunction") then
				sent, worked = pcall(function()
					return trade:InvokeServer("buy", id)
				end)
			end
			if sent and worked == true then
				RevealScreen.show({ id })
			else
				UiSounds.play("Failure")
				say(FAILED)
			end
		else
			local product = ReplicatedStorage:WaitForChild("BuyProduct", 10)
			if product and product:IsA("RemoteFunction") then
				pcall(function()
					product:InvokeServer(Products.offers("Part", id)[1].product)
				end)
			end
		end
		busy = false
	end

	local listen = PadKeys.create("TestBack", {
		[KEY] = function()
			task.spawn(goBack)
		end,
		[PAD] = function()
			task.spawn(goBack)
		end,
	})
	local listenBuy = PadKeys.create("TestBuy", {
		[BUY_PAD] = function()
			task.spawn(buyPart)
		end,
	}, BUY_HOLD)
	back.Activated:Connect(goBack)
	buy.Activated:Connect(buyPart)

	-- Which mech is out: the server's answer to the Mechs page says it. It ignores questions that come too close.
	local function askMech()
		asked = true
		task.spawn(function()
			local list = ReplicatedStorage:WaitForChild("ListMechs", 10)
			if not list or not list:IsA("RemoteFunction") then
				return
			end
			for _ = 1, 3 do
				local sent, _, selected = pcall(function()
					return list:InvokeServer()
				end)
				if sent and type(selected) == "number" then
					mech = selected
					return
				end
				task.wait(1)
			end
		end)
	end

	local function draw(bar: TestBarState.Bar)
		local screen = TvScale.size(gui)
		local strip = TopStrip.height()
		root.Position = UDim2.fromOffset(0, -strip)
		root.Size = UDim2.new(1, 0, 1, strip)
		local isTest = bar.kind == "Test"
		local backKey = if KeyNames.onPad() then KeyNames.pad(PAD) elseif KeyNames.onKeys() then KEY.Name else nil
		local cost = if tried then price(tried) else nil

		-- How wide each piece would like to be.
		local nameWidth, detailWidth = TextPx.capitals(bar.title, TITLE), bodyWidth(bar.detail or "", DETAIL)
		local clockWidth = if bar.clock then TextPx.number(bar.clock, CLOCK) else 0
		local backSize = if isTest then BACK else SHOP
		local keyWidth = if backKey then TextPx.capitals(`[{backKey}]`, KEY_TEXT) + 2 * KEY_TEXT else 0
		local backWidth = 2 * BACK_ROOM + TextPx.capitals(bar.back, backSize) + keyWidth
		local buyWidth = if cost then 2 * ROOM + TextPx.capitals(cost, BUY) else 0
		local oneLine = 2 * ROOM
			+ if isTest then math.max(nameWidth, detailWidth) else nameWidth + NAME_GAP + clockWidth
		local room = screen.X - 2 * SIDES
		-- Where one line is too wide, the clock goes under the name.
		local stacked = not isTest and oneLine + backWidth + buyWidth > room
		local titleWidth = if stacked then 2 * ROOM + math.max(nameWidth, clockWidth) else oneLine
		local whole = titleWidth + backWidth + buyWidth
		local share = math.min(1, room / whole)
		titleWidth = math.floor(titleWidth * share)
		backWidth = math.floor(backWidth * share)
		buyWidth = math.floor(buyWidth * share)
		local wide = titleWidth + backWidth + buyWidth

		local left, right = TopStrip.taken(root)
		local spot = TestBarState.place(screen.X, TvScale.isPhone(), strip, wide, left, right)
		panel.Position = UDim2.fromOffset(spot.x, spot.y)
		panel.Size = UDim2.fromOffset(wide, spot.h)
		local pad = math.floor(ROOM * share)
		local function size(design: number): number
			return Ui.text(design * share, design * share)
		end
		title.TextSize, detail.TextSize, clock.TextSize = size(TITLE), size(DETAIL), size(CLOCK)
		title.Text, detail.Text, clock.Text = bar.title, bar.detail or "", bar.clock or ""
		detail.Visible, clock.Visible = isTest, bar.clock ~= nil
		if isTest or stacked then
			local under = if isTest then detail else clock
			local first = if isTest then spot.h // 2 else spot.h * 2 // 5
			title.Position, title.Size = UDim2.fromOffset(pad, 2), UDim2.fromOffset(titleWidth - 2 * pad, first - 1)
			under.Position = UDim2.fromOffset(pad, first + 1)
			under.Size = UDim2.fromOffset(titleWidth - 2 * pad, spot.h - first - 3)
		else
			local named = math.floor(nameWidth * share)
			title.Position, title.Size = UDim2.fromOffset(pad, 0), UDim2.new(0, named, 1, 0)
			clock.Position = UDim2.fromOffset(pad + named + math.floor(NAME_GAP * share), 0)
			clock.Size = UDim2.new(0, math.floor(clockWidth * share) + 4, 1, 0)
		end

		Ui.tint(back, if isTest then "Main" else "Plain")
		back.TextSize = size(backSize)
		back.Text = if backKey
			then `{bar.back}  <font size="{Ui.text(KEY_TEXT, KEY_TEXT)}">[{backKey}]</font>`
			else bar.back
		back.Position, back.Size = UDim2.fromOffset(titleWidth, 0), UDim2.fromOffset(backWidth, spot.h)
		buy.Visible = cost ~= nil
		if cost and tried then
			buy.TextSize = size(BUY)
			buy.Text = cost
			Ui.tintBuy(buy, scrapPrice(tried))
			buy.Position = UDim2.fromOffset(titleWidth + backWidth, 0)
			buy.Size = UDim2.fromOffset(buyWidth, spot.h)
		end

		local words: string? = if os.clock() < saidUntil then said else nil
		-- How to reach the buy button, where the bar can't say it itself. A held mouse needs Left Alt first.
		if not words and cost then
			words = if KeyNames.onPad()
				then `Hold {KeyNames.pad(BUY_PAD)} to buy`
				elseif KeyNames.onKeys() then "Hold Left Alt to click"
				else nil
		end
		note.Visible = words ~= nil
		note.Text = words or ""
		note.AnchorPoint = Vector2.new(0.5, 0)
		note.Position = UDim2.fromOffset(spot.x + wide // 2, spot.y + spot.h + 4)
		note.AutomaticSize = Enum.AutomaticSize.X
		note.Size = UDim2.fromOffset(0, NOTE_TALL)
		ends = spot.y + spot.h + if words then 4 + NOTE_TALL else 0
	end

	local function refresh()
		local testing = player:GetAttribute("Testing") == true
		local value = player:GetAttribute("Trying")
		local trying = if type(value) == "string" then value else nil
		local now = workspace:GetServerTimeNow()
		if tried and not trying and player:GetAttribute("Mustering") ~= true and TestBarState.ranOut(endsAt, now) then
			-- The time is up: back to the shop's page of that part, without an offer.
			TestDrive.showPart(tried)
		end
		tried = trying
		endsAt = if trying then number(player, "TryEndsAt") else nil
		if testing and not asked then
			askMech()
		elseif not testing then
			mech, asked = nil, false
		end
		shown = TestBarState.of(testing, trying, mech, endsAt, now)
		local listens = TestBarState.listens(testing, trying, UserInputService:GetFocusedTextBox() ~= nil)
		-- Windows and the tablet take the view, and a controller needs its D-pad to move around in them.
		local isShown = shown ~= nil and not HangarMenu.isOpen() and not Tablet.isOpen() and not RevealScreen.isOpen()
		listen(listens and isShown)
		listenBuy(listens and isShown and trying ~= nil)
		gui.Enabled = isShown
		ends = 0
		if shown and isShown then
			draw(shown)
		end
	end

	gui.Parent = player:WaitForChild("PlayerGui")
	TopStrip.follow(root, refresh)
	for _, name in { "Testing", "Trying", "TryEndsAt" } do
		player:GetAttributeChangedSignal(name):Connect(refresh)
	end
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return TestBar
