--!strict
-- The shop's Season tab: the player's level in the season, both reward tracks level by level, and the buttons for the
-- pass and for more levels. The server gives the rewards by itself when a level is reached. Built to the Season frames
-- in docs/screens/shop-robocraft.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local Paint = require(Shared:WaitForChild("Paint"))
local Parts = require(Shared:WaitForChild("Parts"))
local Products = require(Shared:WaitForChild("Products"))
local Season = require(Shared:WaitForChild("Season"))
local Titles = require(Shared:WaitForChild("Titles"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))

local SeasonScreen = {}

local REFRESH_EVERY = 0.2
-- The room around the tab and between its pieces, and how tall the level bar and the buttons are.
local SIDES, EDGE, LOW_EDGE, GAP, TOP, FOOT = Ui.pick(16, 8), Ui.pick(10, 6), 6, Ui.pick(10, 5), 52, Ui.tall(34)
-- A level's column: how wide, and how tall the strip with its number is. The names of the tracks stand to the left.
local COLUMN, STRIP, NAMES = Ui.pick(118, 104), 24, Ui.pick(92, 72)
-- A card of a level is no taller than this, so it stays a small card and the hangar shows below.
local MOST_CELL = Ui.pick(170, 130)
-- A page narrower than this, as on an upright phone, puts the XP bar and the buttons on lines of their own.
local NARROW, NARROW_TOP = 560, 64
-- Below this height, such as on a phone, everything is smaller.
local SHORT = 420
-- With less room than this for both tracks, such as on a phone, the rewards leave out their second line, so both tracks
-- still show without scrolling. Below the last number they do scroll. The strip with a level's number is lower there too.
local ROOMY_TRACKS, LEAST_TRACKS, LOW_STRIP = 270, 112, 18
-- The Scrap on a level, in pixels.
local SCRAP_PICTURE = 48
local SKIPS = { 1, 10 }
-- How much of the buttons' room each skip takes, and how much of the width that room and the note take.
local SKIP_SHARES, BUTTONS, LOW_BUTTONS, NOTE = { 0.25, 0.29 }, 0.62, 0.72, 0.36
-- How many of a palette's colors its picture shows.
local SWATCHES = 4
-- The room around the levels for the outline of the one the player is on, and how thick the bar below them is.
local OUTLINE, TRACK_BAR = 3, 6
-- The premium row lights up level by level, this many seconds apart, for at most this many levels, and how see-through
-- that light starts. A shine runs along the row at the same pace.
local LEVEL_AFTER, MOST_LIT = 0.07, 24
local OPEN_LIGHT = 0.1
-- How far the next premium reward that was made for the season glows, in pixels.
local GLOW = 14

-- A cell's card, what it shows, and the lights over it.
type Cell = { box: Frame, mark: TextLabel, scale: UIScale, light: Frame, shine: () -> () }

type Column = { frame: Frame, number: TextLabel, edge: UIStroke, free: Cell, premium: Cell }

-- What the player holds of the season, as PlayerData sends it. Before season 1 all of it is 0.
local function held(name: string): number
	local value = Players.LocalPlayer:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end

-- Keeps the levels, and the names of the two tracks beside them, clear of the bar, which cut off the premium cards.
local function padTrack(frame: GuiObject, sides: number)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft, padding.PaddingRight = UDim.new(0, sides), UDim.new(0, sides)
	padding.PaddingTop, padding.PaddingBottom = UDim.new(0, OUTLINE), UDim.new(0, OUTLINE + TRACK_BAR)
	padding.Parent = frame
end

local function centered(parent: Instance, text: string, size: number, height: number, order: number): TextLabel
	local label = Ui.label(parent, text, size)
	label.Size = UDim2.new(1, 0, 0, height)
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.LayoutOrder = order
	return label
end

-- A palette's first colors as a row of squares.
local function swatches(parent: Instance, pack: Paint.Pack, size: number)
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Size = UDim2.new(1, 0, 0, size)
	row.LayoutOrder = 1
	row.Parent = parent
	Ui.list(row, 2, true).HorizontalAlignment = Enum.HorizontalAlignment.Center
	for at = 1, SWATCHES do
		local color = pack.colors[at]
		if color then
			local square = Instance.new("Frame")
			square.Size = UDim2.fromOffset(size, size)
			square.BackgroundColor3 = Color3.fromRGB(color.rgb[1], color.rgb[2], color.rgb[3])
			square.BorderSizePixel = 0
			square.LayoutOrder = at
			square.Parent = row
		end
	end
end

-- Fills a cell with what a level gives. Its `mark` is the text in its corner, a tick or a lock. A low one says less.
local function cell(column: Frame, reward: Season.Reward?, isPremium: boolean, isLow: boolean): Cell
	local box = Ui.panel(column)
	local strip, gap = if isLow then LOW_STRIP else STRIP, if isLow then GAP / 2 else GAP
	box.Size = UDim2.new(1, 0, 0.5, -(strip / 2 + gap))
	box.Position = if isPremium then UDim2.new(0, 0, 0.5, strip / 2 + gap) else UDim2.fromOffset(0, strip + gap)
	local part = if reward and reward.part then Parts.list[reward.part] else nil
	-- The premium track stands apart: lighter cards with a brighter edge.
	if isPremium then
		box.BackgroundColor3 = Ui.colors.picked
		local edge = box:FindFirstChildOfClass("UIStroke")
		if edge then
			edge.Color = Ui.colors.dim
		end
	end
	-- A part's card is tinted in its grade's color, like its card in the shop.
	if part then
		Ui.art(box)
		Ui.paintArt(box, Ui.gradeColor(part.grade), Ui.tier(part.grade))
	end
	local back = Instance.new("Frame")
	back.BackgroundTransparency = 1
	back.Size = UDim2.fromScale(1, 1)
	back.ClipsDescendants = true
	back.Parent = box
	-- Behind the words, so a light that passes never covers them.
	local shine = OfferMotion.shine(back, 0, true)
	local inside = Instance.new("Frame")
	inside.AnchorPoint = Vector2.new(0.5, 0.5)
	inside.BackgroundTransparency = 1
	inside.Size = UDim2.new(1, -8, 1, 0)
	inside.Position = UDim2.fromScale(0.5, 0.5)
	-- Over the light behind a part.
	inside.ZIndex = 3
	inside.Parent = box
	local list = Ui.list(inside, 2)
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	if reward and reward.part and part then
		-- Its own box, so the word that stands in while the picture loads doesn't get a place in the list.
		local room = Instance.new("Frame")
		room.BackgroundTransparency = 1
		room.Size = UDim2.new(1, 0, 1, if isLow then -18 else -44)
		room.LayoutOrder = 1
		room.Parent = inside
		local view = Ui.view(room)
		view.Size = UDim2.fromScale(1, 1)
		PartPreview.part(view, reward.part)
		local count = reward.count or 1
		local name =
			centered(inside, if count > 1 then `{count} x {part.name}` else part.name, 13, if isLow then 15 else 32, 2)
		name.TextWrapped = not isLow
		name.TextTruncate = Enum.TextTruncate.AtEnd
		Ui.outline(name)
	end
	if reward and reward.scrap then
		if not isLow and not reward.extra then
			local picture = Instance.new("ImageLabel")
			picture.BackgroundTransparency = 1
			picture.Size = UDim2.fromOffset(SCRAP_PICTURE, SCRAP_PICTURE)
			picture.Image = UiImages.scrapReward(reward.scrap) or ""
			picture.Parent = inside
		end
		local amount = centered(inside, UiText.number(reward.scrap), 16, 24, 1)
		amount.FontFace = Ui.fonts.number
		amount.TextColor3 = Ui.colors.scrap
		centered(inside, "Scrap", 13, 16, 2).TextColor3 = Ui.colors.dim
	end
	local extra = reward and reward.extra
	if extra then
		for _, title in Titles.list do
			if Titles.key(title.id) == extra then
				centered(inside, "Title", 13, 16, 3).TextColor3 = Ui.colors.bone
				centered(inside, title.name, 14, if isLow then 16 else 34, 4).TextColor3 = Ui.colors.head
			end
		end
		for _, pack in Paint.packs do
			if `Palette{pack.id}` == extra then
				swatches(inside, pack, if isLow then 16 else 20)
				if not isLow then
					centered(inside, "Palette", 13, 16, 3)
				end
				centered(inside, pack.name, 14, if isLow then 16 else 34, 4)
			end
		end
	end
	if not reward then
		centered(inside, "—", 14, 20, 1).TextColor3 = Ui.colors.dim
	end
	local mark = Ui.label(box, "", 14, Ui.fonts.number)
	mark.AnchorPoint = Vector2.new(1, 0)
	mark.Position = UDim2.new(1, -5, 0, 2)
	mark.Size = UDim2.fromOffset(20, 20)
	mark.TextXAlignment = Enum.TextXAlignment.Right
	local light = Instance.new("Frame")
	light.BackgroundColor3 = Color3.new(1, 1, 1)
	light.BackgroundTransparency = 1
	light.BorderSizePixel = 0
	light.Size = UDim2.fromScale(1, 1)
	light.ZIndex = 5
	light.Parent = box
	mark.ZIndex = 4
	return {
		box = box,
		mark = mark,
		scale = OfferMotion.scale(inside),
		light = light,
		shine = shine,
	}
end

function SeasonScreen.start()
	local buyProduct = assert(ReplicatedStorage:WaitForChild("BuyProduct", math.huge))
	if not buyProduct:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Season", 0, true, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()
	menu.panel.Visible = false
	local page = Instance.new("Frame")
	page.BackgroundTransparency = 1
	page.Parent = menu.window.body

	local top = Ui.panel(page)
	local level = Ui.label(top, "", 24, Ui.fonts.title)
	level.Position = UDim2.fromOffset(12, 0)
	level.Size = UDim2.new(0, 110, 1, 0)
	level.TextWrapped = false
	local name = Ui.label(top, "", 13)
	name.Position = UDim2.fromOffset(126, 4)
	name.Size = UDim2.new(1, -370, 0, 20)
	name.TextColor3 = Ui.colors.dim
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local xp = Ui.label(top, "", 14, Ui.fonts.number)
	xp.AnchorPoint = Vector2.new(1, 0)
	xp.Position = UDim2.new(1, -140, 0, 4)
	xp.Size = UDim2.fromOffset(110, 20)
	xp.TextXAlignment = Enum.TextXAlignment.Right
	xp.TextWrapped = false
	local bar = Ui.bar(top, Ui.colors.meter)
	bar.frame.AnchorPoint = Vector2.new(0, 1)
	bar.frame.Position = UDim2.new(0, 126, 1, -8)
	bar.frame.Size = UDim2.new(1, -266, 0, 8)
	local ends = Ui.label(top, "", 14, Ui.fonts.number)
	ends.AnchorPoint = Vector2.new(1, 0)
	ends.Position = UDim2.new(1, -12, 0, 0)
	ends.Size = UDim2.new(0, 120, 1, 0)
	ends.TextColor3 = Ui.colors.head
	ends.TextXAlignment = Enum.TextXAlignment.Right

	local tracks = Instance.new("ScrollingFrame")
	tracks.Selectable = false
	tracks.BackgroundTransparency = 1
	tracks.BorderSizePixel = 0
	tracks.ScrollingDirection = Enum.ScrollingDirection.Y
	tracks.ScrollBarThickness = 6
	tracks.ScrollBarImageColor3 = Ui.colors.dim
	tracks.Parent = page
	local names = Instance.new("Frame")
	names.BackgroundTransparency = 1
	names.Parent = tracks
	padTrack(names, 0)
	local track = Instance.new("ScrollingFrame")
	track.Selectable = false
	track.BackgroundTransparency = 1
	track.BorderSizePixel = 0
	track.ScrollingDirection = Enum.ScrollingDirection.X
	track.ScrollBarThickness = TRACK_BAR
	track.ScrollBarImageColor3 = Ui.colors.dim
	padTrack(track, OUTLINE)
	track.CanvasSize = UDim2.fromOffset(Season.LEVELS * (COLUMN + GAP) + GAP, 0)
	track.Parent = tracks
	Ui.list(track, GAP, true)
	local rows: { TextLabel } = {}
	for at, text in { "Free", "Premium" } do
		rows[at] = Ui.label(names, string.upper(text), 16, Ui.fonts.title)
		rows[at].TextColor3 = Ui.colors.head
		-- As dark as the rewards beside it, so it can be read over anything in the hangar.
		rows[at].BackgroundColor3 = Ui.colors.steel
		rows[at].BackgroundTransparency = Ui.PANEL_FADE
		rows[at].TextXAlignment = Enum.TextXAlignment.Center
		Ui.corner(rows[at], 2)
	end

	-- The premium track's name is as light as its cards, with the same edge, so the two tracks can't be mistaken.
	rows[2].BackgroundColor3, rows[2].BackgroundTransparency = Ui.colors.picked, 0
	Ui.stroke(rows[2], Ui.colors.dim)

	local columns: { Column } = {}
	-- The premium card that glows.
	local lit: Frame? = nil
	-- Made the first time the tab opens, because its 3D windows take a moment. `number` is the season they are for.
	local madeFor, madeLow = 0, false
	local isLow = false
	local function build(number: number)
		if madeFor == number and madeLow == isLow then
			return
		end
		madeFor, madeLow = number, isLow
		lit = nil
		for _, column in columns do
			column.frame:Destroy()
		end
		table.clear(columns)
		for at = 1, Season.LEVELS do
			local frame = Instance.new("Frame")
			frame.BackgroundTransparency = 1
			frame.Size = UDim2.new(0, COLUMN, 1, 0)
			frame.LayoutOrder = at
			frame.Parent = track
			local strip = Ui.label(frame, tostring(at), 13, Ui.fonts.title)
			Ui.corner(strip, 2)
			strip.Size = UDim2.new(1, 0, 0, if isLow then LOW_STRIP else STRIP)
			strip.BackgroundTransparency = 0
			strip.TextXAlignment = Enum.TextXAlignment.Center
			local edge = Ui.stroke(frame, Ui.colors.head, 2)
			edge.Enabled = false
			columns[at] = {
				frame = frame,
				number = strip,
				edge = edge,
				free = cell(frame, Season.freeReward(at), false, isLow),
				premium = cell(frame, Season.premiumReward(number, at), true, isLow),
			}
		end
	end

	local foot = Instance.new("Frame")
	foot.BackgroundTransparency = 1
	foot.Parent = page
	local note = Ui.label(foot, "", 14)
	Ui.plate(note)
	note.TextTruncate = Enum.TextTruncate.AtEnd
	note.TextColor3 = Ui.colors.bone
	local buttons = Instance.new("Frame")
	buttons.BackgroundTransparency = 1
	buttons.Parent = foot
	Ui.list(buttons, Ui.pick(4, 3), true).HorizontalAlignment = Enum.HorizontalAlignment.Right
	-- The more words a button has, the wider it is.
	local function button(order: number, share: number): TextButton
		local made = Ui.button(buttons, "", order)
		made.Size = UDim2.new(share, -Ui.pick(4, 3), 1, 0)
		made.TextSize = Ui.text(15, 11)
		return made
	end
	local skips: { TextButton } = {}
	for at in SKIPS do
		skips[at] = button(at, SKIP_SHARES[at])
	end
	local pass = button(#SKIPS + 1, 1 - SKIP_SHARES[1] - SKIP_SHARES[2])

	-- The product of a pass, or of `count` levels, once Roblox has told its price.
	local function offer(kind: Products.Kind, count: number): (number?, number?)
		for _, found in Products.offers(kind, "") do
			if kind == "SeasonPass" or found.count == count then
				return found.product, RobuxPrices.get(found.product)
			end
		end
		return nil, nil
	end

	-- Which buttons buy something now, and whether the server refused the last one pressed.
	local sells: { [TextButton]: boolean } = {}
	local refused = false
	local function place()
		local whole = TvScale.size(menu.window.body).Y
		local isShort = whole < SHORT
		local around = if isShort then LOW_EDGE else EDGE
		page.Position = UDim2.fromOffset(SIDES, around)
		page.Size = UDim2.new(1, -2 * SIDES, 1, -2 * around)
		local isNarrow = TvScale.size(menu.window.body).X < NARROW
		local above = if isShort then 36 elseif isNarrow then NARROW_TOP else TOP
		local below = FOOT
		local gap = if isShort then GAP / 2 else GAP
		top.Size = UDim2.new(1, 0, 0, above)
		tracks.Position = UDim2.fromOffset(0, above + gap)
		-- There the note stands above the buttons.
		local footTall = if isNarrow then 2 * below + gap else below
		local room = whole - 2 * around - above - footTall - 2 * gap
		isLow = room < ROOMY_TRACKS
		local strip, between = if isLow then LOW_STRIP else STRIP, if isLow then GAP / 2 else GAP
		local tall = math.clamp(room, LEAST_TRACKS, 2 * (MOST_CELL + between) + strip)
		local seen = math.min(room, tall)
		tracks.Size = UDim2.new(1, 0, 0, seen)
		foot.Position = UDim2.fromOffset(0, above + seen + 2 * gap)
		for at, label in rows do
			label.Position = UDim2.new(0, 0, (at - 1) / 2, between + if at == 1 then strip else strip / 2)
			label.Size = UDim2.new(1, -GAP, 0.5, -strip / 2 - between)
		end
		local share = if isShort then LOW_BUTTONS else BUTTONS
		buttons.AnchorPoint = Vector2.new(1, 1)
		buttons.Position = UDim2.fromScale(1, 1)
		buttons.Size = if isNarrow then UDim2.new(1, 0, 0, below) else UDim2.fromScale(share, 1)
		note.Size = if isNarrow
			then UDim2.new(1, 0, 0, below)
			else UDim2.fromScale(if isShort then 1 - LOW_BUTTONS - 0.02 else NOTE, 1)
		-- Beside the level: the season's name over the bar, with the XP at its right. On a narrow page the name has the
		-- whole line, and the XP and the time left share the one below it.
		name.Size = UDim2.new(1, if isNarrow then -134 else -370, 0, 20)
		xp.AnchorPoint = Vector2.new(if isNarrow then 0 else 1, 0)
		xp.Position = if isNarrow then UDim2.fromOffset(126, 24) else UDim2.new(1, -140, 0, 4)
		xp.TextXAlignment = if isNarrow then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
		bar.frame.Size = UDim2.new(1, if isNarrow then -138 else -266, 0, 8)
		-- The low head of a phone on its side: with 8 pixels below it, the bar would cut off the letters above it.
		bar.frame.Position = UDim2.new(0, 126, 1, if isShort then -4 else -8)
		ends.Position = UDim2.new(1, -12, 0, if isNarrow then 24 else 0)
		ends.Size = if isNarrow then UDim2.fromOffset(120, 20) else UDim2.new(0, 120, 1, 0)
		note.TextSize = Ui.text(if isShort then 12 else 14)
		tracks.CanvasSize = UDim2.fromOffset(0, tall)
		names.Size = UDim2.fromOffset(NAMES, tall)
		track.Position = UDim2.fromOffset(NAMES, 0)
		-- Room at the right for the bar that scrolls down.
		track.Size = UDim2.new(1, -NAMES - 8, 0, tall)
		foot.Size = UDim2.new(1, 0, 0, footTall)
	end
	menu.window.body:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

	local function refresh()
		menu.update(true, true)
		if not menu.isShown() then
			return
		end
		local now = os.time()
		local running = Season.on(now // 86400)
		-- Before the first season, the tab shows what is coming.
		local number = running or 1
		build(number)
		local theme = Season.themes[number]
		-- The save still has the last season's numbers until the player's first fight of a new one.
		local isCurrent = held("SeasonNumber") == running
		local at = if isCurrent then held("SeasonLevel") elseif running then Season.HEAD_START else 0
		local hasPass = isCurrent and Players.LocalPlayer:GetAttribute("SeasonPass") == true
		local into = if isCurrent then held("SeasonXp") else 0
		level.Text = `LEVEL {at}`
		name.Text = `Season {number}{if theme then `: {theme.name}` else ""}`
		xp.Text = `{into} / {Season.XP_PER_LEVEL} XP`
		bar.set(into / Season.XP_PER_LEVEL)
		local left = Season.secondsLeft(now)
		ends.Text = if left then `ENDS IN {left // 86400}d {left % 86400 // 3600}h` else "STARTS SOON"
		local nextPlace: Frame? = nil
		for index, column in columns do
			local isHere = index == at
			column.edge.Enabled = isHere
			column.number.BackgroundColor3 = if isHere then Ui.colors.on else Ui.colors.plate
			column.number.TextColor3 = if isHere then Ui.colors.ink else Ui.colors.bone
			column.free.mark.Text = if index <= at then "✓" else ""
			column.free.mark.TextColor3 = Ui.colors.good
			local gives = theme ~= nil
			column.premium.mark.Text = if not gives
				then ""
				elseif not hasPass then "🔒"
				elseif index <= at then "✓"
				else ""
			column.premium.mark.TextColor3 = if hasPass then Ui.colors.good else Ui.colors.dim
			-- What was made for the season, not the Scrap between it.
			local isSpecial = theme ~= nil and theme.premium[index] ~= nil
			if isSpecial and index > at and not nextPlace then
				nextPlace = column.premium.box
			end
		end
		if lit ~= nextPlace then
			if lit then
				Ui.glow(lit, nil, GLOW, false)
			end
			if nextPlace then
				Ui.glow(nextPlace, Ui.colors.head, GLOW, false, 0.4)
			end
			lit = nextPlace
		end
		local isSold = Season.isSold(now // 86400)
		local _, passPrice = offer("SeasonPass", 1)
		local canPass = isSold and passPrice ~= nil and not hasPass
		sells[pass] = canPass
		Ui.tint(pass, if canPass then "Hot" else "Off")
		pass.Text = if hasPass
			then "You have the pass"
			elseif canPass then `Get premium pass  {UiText.number(passPrice or 0)} Robux`
			else "Premium pass: coming soon"
		for index, count in SKIPS do
			local _, price = offer("SeasonSkip", count)
			local canSkip = isSold and price ~= nil and at + count <= Season.LEVELS
			skips[index].Visible = isSold and price ~= nil
			sells[skips[index]] = canSkip
			Ui.tint(skips[index], if canSkip then "Hot" else "Off")
			skips[index].Text = `+{count} {if count == 1 then "level" else "levels"}  {UiText.number(price or 0)} Robux`
		end
		note.Text = if refused
			then "Not bought. Try again in a moment."
			elseif hasPass then "Rewards arrive by themselves when you reach a level."
			else "The pass also gives every premium reward you passed."
	end

	local busy = false
	local function buy(pressed: TextButton, kind: Products.Kind, count: number)
		local product, price = offer(kind, count)
		-- A button that only says something, such as "You have the pass", sells nothing.
		if busy or not sells[pressed] or not product or not price then
			return
		end
		busy, refused = true, false
		-- Roblox shows its own window now. The server checks everything again.
		local ok, opened = pcall(function()
			return buyProduct:InvokeServer(product)
		end)
		busy = false
		-- The server answers as soon as the window opens, so closing it is no refusal.
		refused = not (ok and opened == true)
	end
	pass.Activated:Connect(function()
		buy(pass, "SeasonPass", 1)
	end)
	for index, count in SKIPS do
		skips[index].Activated:Connect(function()
			buy(skips[index], "SeasonSkip", count)
		end)
	end
	-- The columns that show in the row now: the first one, and how many.
	local function inView(): (number, number)
		local wide = COLUMN + GAP
		local left = track.CanvasPosition.X / TvScale.now()
		local first = left // wide + 1
		local last = math.ceil((left + track.AbsoluteWindowSize.X / TvScale.now()) / wide)
		return first, math.clamp(math.min(last, Season.LEVELS) - first + 1, 0, MOST_LIT)
	end
	-- What is hidden until its turn comes, so a scroll in between can't leave anything out.
	local waiting: { Cell } = {}
	local opening: { MotionSteps.Step } = {}
	local wave: { MotionSteps.Step } = {}
	for step = 1, MOST_LIT do
		table.insert(opening, {
			at = OfferMotion.FIRST + step * LEVEL_AFTER,
			run = function()
				local shown = waiting[step]
				if shown then
					OfferMotion.pop(shown.scale)
					OfferMotion.flash(shown.light, OPEN_LIGHT)
				end
			end,
		})
		-- The shine runs along the row and ends in the button that buys the pass.
		table.insert(wave, {
			at = step * LEVEL_AFTER,
			run = function()
				local first, count = inView()
				local column = columns[first + step - 1]
				if column and step <= count then
					column.premium.shine()
				end
				if step == math.max(count, 1) then
					BuyButton.beat(pass)
				end
			end,
		})
	end
	for order, skip in skips do
		table.insert(opening, {
			at = OfferMotion.PRICE_AT + (order - 1) * OfferMotion.BETWEEN,
			run = function()
				BuyButton.slide(skip)
			end,
		})
	end
	table.insert(opening, {
		at = OfferMotion.PRICE_AT + #skips * OfferMotion.BETWEEN,
		run = function()
			BuyButton.pop(pass)
		end,
	})
	OfferMotion.play(page, { opening = opening, wave = wave }, {
		page = function()
			return if menu.isShown() and #columns > 0 and track.AbsoluteWindowSize.X > 0 then "Season" else nil
		end,
		ready = function()
			-- Anything the last opening didn't get to.
			for _, shown in waiting do
				shown.scale.Scale = 1
			end
			table.clear(waiting)
			local first, count = inView()
			for at = first, first + count - 1 do
				local shown = columns[at].premium
				shown.scale.Scale = 0
				table.insert(waiting, shown)
			end
			for _, skip in skips do
				BuyButton.hide(skip)
			end
			BuyButton.hide(pass)
		end,
	})
	HangarMenu.addTab(menu, "Season", function()
		refused = false
		menu.show()
		refresh()
		-- Starts a little before the level the player is on. A list scrolls in real pixels, also where a TV draws the screens
		-- bigger.
		local start = math.max(0, held("SeasonLevel") - 3) * (COLUMN + GAP)
		track.CanvasPosition = Vector2.new(start * TvScale.now(), 0)
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return SeasonScreen
