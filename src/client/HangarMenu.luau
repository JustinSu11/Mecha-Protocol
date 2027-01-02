--!strict
-- The windows of the hangar, one open at a time, and the buttons that open them. Only three stand at the left edge: the
-- shop, the menu with all the others in it, and the settings.
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local PadPick = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PadPick"))
local PageFit = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PageFit"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local Track = require(script.Parent:WaitForChild("Track"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local HangarMenu = {}

export type Menu = {
	toggle: TextButton,
	window: Ui.Window,
	-- The list inside the window. Give its children a LayoutOrder.
	panel: ScrollingFrame,
	-- The button in the heading. A screen turns it into "BACK" while it shows a second page.
	close: TextButton,
	-- A column at the left for a big 3D view, shown only while `split` is on. The list then takes the rest. On an upright
	-- phone, the shop's view is on top instead, and the list below it.
	-- `foot` leaves that much room below the list.
	side: Frame,
	-- The buttons of the shop's pages, such as BUY, one below the other. They stay in sight below the list, which scrolls
	-- where a page has less room than it needs.
	actions: Frame,
	split: (on: boolean, onRight: boolean?, foot: number?) -> (),
	isShown: () -> boolean,
	-- Whether the player could open it now. Its button may still be folded away.
	canOpen: () -> boolean,
	show: () -> (),
	hide: () -> (),
	-- Call often. The button only shows if it is wanted, the mech is docked and no other window is open.
	-- With `whilePiloting`, the window also works in the mech, except during a match.
	update: (wanted: boolean, whilePiloting: boolean?) -> (),
}

local opened: Frame? = nil
-- The open window while a scene hides it.
local tucked: Frame? = nil
local hideOpened: (() -> ())? = nil
-- Whether the open window is the shop, which fills the whole screen.
local isShopOpen = false

-- The tabs of the shop window, and what opens each one. The shop opens on the first.
local TABS = { "Featured", "Parts", "Crates", "Black Market", "Extras", "Season" }
local openTab: { [string]: (item: string?) -> () } = {}
-- The windows that are tabs of the shop. Others look like it but sell nothing.
local tabWindows: { [Frame]: boolean } = {}
-- Every window's row of tabs, to put the red dots on all of them.
local tabRows: { { open: string, tabs: { [string]: TextButton } } } = {}
local news: { [string]: boolean } = {}
-- The news that also shows on the Shop button, because something waits there to be opened. New stock only shows on its
-- tab, or the dot would be bait to visit the shop.
local ON_SHOP = "Crates"
local shopButton: TextButton? = nil
-- The keys that open the shop's tabs while the shop is open, in the order of TABS.
local TAB_KEYS = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
}
-- How much of a split window the 3D column takes. In the shop the thing stands in the hangar, with more room.
local SIDE_SHARE, SHOP_SIDE_SHARE = 0.42, 0.6
-- The keys as the tabs show them.
local KEY_NAMES: { [string]: string } = {}
for at, tab in TABS do
	KEY_NAMES[tab] = tostring(at)
end
local pick = ShopUi.pick
-- In the shop's heading: the room at both ends, for its name and for the close button, how tall the Scrap's panel is,
-- and the gap between all of them.
local HEAD_SIDE, SHOP_NAME, CLOSE_WIDTH = pick(16, 8), pick(56, 40), 44
local SCRAP_HEIGHT, HEAD_GAP = pick(30, 24), 8
-- How far below the middle of the heading the Scrap sits where the shop's name stands over it.
local STACKED_SCRAP = 11
-- How see-through the dark layer between the hangar and the shop's cards is. The cards stand right in the hangar.
local SHOP_FADE = 0.75
-- The hangar behind the shop is out of focus, so its busy walls don't compete with the cards.
local SHOP_BLUR = 18
local blur: BlurEffect? = nil
-- The room inside the shop's list, above the buttons of a page and around its panel.
local LIST_SIDE, LIST_TOP, LIST_BOTTOM = pick(16, 8), pick(10, 6), pick(14, 6)
local ACTIONS_TOP, PAGE_GAP = 4, 10

-- The windows are see-through, so the name over the player's own head would stand right behind their text. The clan
-- window needs it: it shows a new clan tag over that head.
local KEEPS_NAME = "Clan"
local hiddenName: BillboardGui? = nil

local function hideName()
	local character = Players.LocalPlayer.Character
	local head = character and character:FindFirstChild("Head")
	local tag = head and head:FindFirstChild("PilotTag")
	if tag and tag:IsA("BillboardGui") and tag.Enabled then
		tag.Enabled, hiddenName = false, tag
	end
end

local function showName()
	if hiddenName then
		hiddenName.Enabled, hiddenName = true, nil
	end
end

-- Puts each window in the part of the screen that is free, in pixels from the bottom.
local fitWindows: { (foot: number) -> () } = {}

-- Keeps this many pixels at the bottom of the screen free of windows, for a bar that has to stay in view.
function HangarMenu.setFoot(pixels: number)
	for _, fit in fitWindows do
		fit(pixels)
	end
end

-- Closes a window that isn't one of these, such as the Leaderboard.
local closeOther: (() -> ())? = nil

-- Such a window stays beside the edge buttons, so it says here how to close it before one of these opens.
function HangarMenu.beforeShow(close: () -> ())
	closeOther = close
end

-- Closes whichever window is open.
function HangarMenu.close()
	local hide = hideOpened
	if hide then
		hide()
	end
end

-- Whether the match results are up. They need the room, so the buttons on foot hide meanwhile. ResultsBand says so on
-- this device, because a player can close them early or keep the scores open a little longer.
function HangarMenu.showsResults(): boolean
	return Players.LocalPlayer:GetAttribute("ResultsUp") == true
end

-- Whether one of the windows is open.
function HangarMenu.isOpen(): boolean
	return opened ~= nil
end

-- Whether the shop is open. Its panels are see-through, so texts behind it should hide.
function HangarMenu.isShop(): boolean
	return opened ~= nil and isShopOpen
end

-- The short names on the buttons at the left edge, from the design. The rest keep the text they were made with.
local SHORT_NAMES: { [string]: string } = {
	DAILY = "Daily",
	TRAVEL = "Travel",
	ACHIEVEMENTS = "Awards",
	SHOP = "Shop",
	INVENTORY = "Parts",
	OUTFIT = "Outfit",
	INVITE = "Invite",
	CLAN = "Clan",
	STATS = "Stats",
	LEADERBOARD = "Leaderboard",
	SETTINGS = "Settings",
	MENU = "Menu",
	FEEDBACK = "Feedback",
	ADMIN = "Admin",
	["LEAVE MECH (X)"] = "Leave (X)",
}
-- The icon on a button, and where the name starts with one and without one, in pixels.
local ICON_SIZE, ICON_LEFT, NAME_LEFT, PLAIN_LEFT = 24, 13, 45, 13
-- How far the icon and the name move to the right while the player is on the button, in pixels.
local NUDGE = 6

-- How tall a button of the column is here.
function HangarMenu.tall(): number
	return ShopUi.tall(EdgeColumn.BUTTON)
end

local function iconFrame(): Frame
	local icon = Instance.new("Frame")
	icon.Name = "Icon"
	icon.BackgroundTransparency = 1
	return icon
end

-- The three bars of the menu's button, in pixels: how long and thick they are, and from one to the next.
local BAR_WIDTH, BAR_HEIGHT, BAR_GAP = 22, 3, 7

local function menuBars(button: TextButton): Frame
	local icon = iconFrame()
	for at = 1, 3 do
		local bar = Instance.new("Frame")
		bar.Name = `Bar{at}`
		bar.AnchorPoint = Vector2.new(0.5, 0.5)
		bar.Size = UDim2.fromOffset(BAR_WIDTH, BAR_HEIGHT)
		bar.BackgroundColor3 = button.TextColor3
		bar.BorderSizePixel = 0
		ShopUi.stroke(bar)
		bar.Parent = icon
	end
	return icon
end

-- Shows the three bars, or an X while the menu is open.
local function crossBars(button: TextButton, isOpen: boolean)
	local icon = button:FindFirstChild("Icon")
	for at = 1, 3 do
		local bar = icon and icon:FindFirstChild(`Bar{at}`)
		if bar and bar:IsA("Frame") then
			bar.Position = UDim2.new(0.5, 0, 0.5, if isOpen then 0 else (at - 2) * BAR_GAP)
			bar.Rotation = if not isOpen then 0 elseif at == 1 then 45 else -45
			bar.Visible = at ~= 2 or not isOpen
		end
	end
end

-- The gear's ring and its eight teeth, in pixels, for the Settings button until its picture is uploaded.
local RING, RING_LINE, TOOTH_WIDE, TOOTH_LONG, TOOTH_AT = 11, 3, 4, 6, 9

local function gearStandIn(button: TextButton): Frame
	local icon = iconFrame()
	local pieces: { Frame } = {}
	local ring = Instance.new("Frame")
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Position = UDim2.fromScale(0.5, 0.5)
	ring.Size = UDim2.fromOffset(RING, RING)
	ring.BackgroundTransparency = 1
	ShopUi.corner(ring, 999)
	local line = ShopUi.stroke(ring, button.TextColor3, RING_LINE)
	ring.Parent = icon
	for at = 1, 8 do
		local angle = (at - 1) * 45
		local tooth = Instance.new("Frame")
		tooth.AnchorPoint = Vector2.new(0.5, 0.5)
		tooth.Position = UDim2.new(
			0.5,
			math.round(math.sin(math.rad(angle)) * TOOTH_AT),
			0.5,
			-math.round(math.cos(math.rad(angle)) * TOOTH_AT)
		)
		tooth.Size = UDim2.fromOffset(TOOTH_WIDE, TOOTH_LONG)
		tooth.Rotation = angle
		tooth.BorderSizePixel = 0
		tooth.Parent = icon
		table.insert(pieces, tooth)
	end
	for _, piece in pieces do
		piece.BackgroundColor3 = button.TextColor3
	end
	-- The flip turns the teeth dark by itself, but not a line.
	button:GetAttributeChangedSignal(HoverFlip.FLIPPED):Connect(function()
		line.Color = if button:GetAttribute(HoverFlip.FLIPPED) == true then HoverFlip.INK else button.TextColor3
	end)
	return icon
end

-- One of the buttons at the left edge of the screen. Other screens use it for theirs, so the edge stays one column.
-- They are see-through tabs with an icon and a name, like the kinds in Robocraft's inventory. Only the shop is a solid
-- green, so it stands out from everything else in the hangar.
function HangarMenu.edgeButton(parent: Instance, text: string): TextButton
	local button = ShopUi.button(parent, SHORT_NAMES[text] or text)
	button:AddTag(ShopUi.CONTROL)
	ShopUi.flat(button)
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Size = UDim2.fromOffset(EdgeColumn.WIDE, HangarMenu.tall())
	button.TextXAlignment = Enum.TextXAlignment.Left
	button.TextTruncate = Enum.TextTruncate.AtEnd
	button.TextWrapped = false
	local isShop = text == "SHOP"
	button.BackgroundColor3 = if isShop then ShopUi.colors.sell else ShopUi.colors.steel
	button.BackgroundTransparency = if isShop then 0 else ShopUi.PANEL_FADE
	-- View selects the lowest of these, so it lands on the shop.
	button.SelectionOrder = if isShop then -1 else 0
	-- Leaving is red on every screen.
	local color = if isShop
		then ShopUi.colors.head
		elseif text == "LEAVE MECH (X)" then ShopUi.colors.short
		else ShopUi.colors.bone
	button.TextColor3 = color
	local image = UiImages.icon(text)
	local draw = if image then nil elseif text == "SETTINGS" then gearStandIn elseif text == "MENU" then menuBars else nil
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, if image or draw then NAME_LEFT else PLAIN_LEFT)
	padding.Parent = button
	if image or draw then
		local icon: GuiObject
		if draw then
			icon = draw(button)
		else
			-- Eight black copies behind the picture make its stroke.
			local holder = Instance.new("Frame")
			holder.Name = "Icon"
			holder.BackgroundTransparency = 1
			for at = 1, 8 do
				local turn = math.rad(at * 45)
				local copy = Instance.new("ImageLabel")
				copy.Name = "Stroke"
				copy.BackgroundTransparency = 1
				copy.Image = image or ""
				copy.ImageColor3 = ShopUi.colors.stroke
				copy.Size = UDim2.fromScale(1, 1)
				copy.Position = UDim2.fromOffset(math.cos(turn) * 2, math.sin(turn) * 2)
				copy.Parent = holder
			end
			local picture = Instance.new("ImageLabel")
			picture.Name = "Picture"
			picture.Size = UDim2.fromScale(1, 1)
			picture.BackgroundTransparency = 1
			picture.Image = image or ""
			picture.ImageColor3 = color
			picture.Parent = holder
			icon = holder
		end
		icon.AnchorPoint = Vector2.new(0, 0.5)
		icon.Position = UDim2.new(0, ICON_LEFT - NAME_LEFT, 0.5, 0)
		icon.Size = UDim2.fromOffset(ICON_SIZE, ICON_SIZE)
		icon.Parent = button
	end
	local rest: UDim? = nil
	button:GetAttributeChangedSignal(HoverFlip.FLIPPED):Connect(function()
		local from = rest or padding.PaddingLeft
		rest = from
		local isOn = button:GetAttribute(HoverFlip.FLIPPED) == true
		local time = if GuiService.ReducedMotionEnabled then 0 else HoverFlip.TIME
		TweenService:Create(padding, TweenInfo.new(time, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), {
			PaddingLeft = if isOn then from + UDim.new(0, NUDGE) else from,
		}):Play()
	end)
	return button
end

-- Shows a few letters at the right of such a button, such as today's count.
function HangarMenu.note(button: TextButton, text: string, color: Color3)
	local found = button:FindFirstChild("Note")
	local label = if found and found:IsA("TextLabel") then found else ShopUi.label(button, "", 13, ShopUi.fonts.number)
	label.Name = "Note"
	label.AnchorPoint = Vector2.new(1, 0)
	label.Position = UDim2.new(1, -10, 0, 0)
	label.Size = UDim2.new(0, 60, 1, 0)
	label.TextXAlignment = Enum.TextXAlignment.Right
	label.TextWrapped = false
	label.TextColor3 = color
	label.Text = text
end

-- A button of the hangar. One with a `row` has its own place in the column. The rest are in the menu, in `order`.
type Edge = { button: TextButton, order: number, row: number?, isWanted: boolean }
local edges: { Edge } = {}
-- The menu: its button with a red dot and the controller's button for it, and the panel behind the open grid.
type Fold = { gui: ScreenGui, burger: TextButton, dot: Frame, key: TextLabel, back: Frame }
local fold: Fold? = nil
local isUnfolded = false
-- While a screen that isn't one of these windows has the middle, such as the leaderboard.
local isCovered = false
-- The room around the grid, less on a phone, where it can be right below the shop.
local FOLD_PAD = pick(5, 2)
-- The controller's button on the menu's button, and its gap to the right edge, or to a square's.
local KEY_HEIGHT, KEY_GAP = 20, 16
-- The menu's red dot stays inside its button, because the shop's is right above it.
local DOT_INSET = 8

local function isPiloting(): boolean
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
	return mech ~= nil and mech:GetAttribute("Piloted") == true
end

-- The red dot for something new, `inset` pixels in from the button's top right corner.
local function newDot(button: TextButton, inset: number): Frame
	local dot = Instance.new("Frame")
	dot.Name = "New"
	dot.AnchorPoint = Vector2.new(0.5, 0.5)
	dot.Position = UDim2.new(1, -inset, 0, inset)
	dot.Size = UDim2.fromOffset(10, 10)
	dot.BackgroundColor3 = ShopUi.colors.bad
	dot.Visible = false
	ShopUi.corner(dot, 999)
	ShopUi.stroke(dot, ShopUi.colors.ink, 2)
	dot.Parent = button
	return dot
end

-- Puts the red dot on one of these buttons, or takes it off.
function HangarMenu.dot(button: TextButton, isNew: boolean)
	local found = button:FindFirstChild("New")
	local dot = if found and found:IsA("Frame") then found else newDot(button, 1)
	dot.Visible = isNew
end

-- Whether a button in the menu has a dot, so that opening it always shows what is new.
local function hasNews(shown: { Edge }): boolean
	for _, edge in shown do
		local dot = edge.button:FindFirstChild("New")
		if dot and dot:IsA("GuiObject") and dot.Visible then
			return true
		end
	end
	return false
end

-- Shows the name of a button beside its icon, or the icon alone in the middle of a square.
local function nameButton(button: TextButton, isNamed: boolean)
	button.TextTransparency = if isNamed then 0 else 1
	local icon = button:FindFirstChild("Icon")
	if icon and icon:IsA("GuiObject") then
		local left = if isNamed then ICON_LEFT else (EdgeColumn.HEIGHT - ICON_SIZE) / 2
		icon.Position = UDim2.new(0, left - NAME_LEFT, 0.5, 0)
	end
end

-- Makes an edge button this wide. A square one only shows its icon.
function HangarMenu.sizeEdge(button: TextButton, wide: number)
	button.Size = UDim2.fromOffset(wide, HangarMenu.tall())
	nameButton(button, wide > EdgeColumn.HEIGHT)
end

-- Puts a controller's button at the right of a wide button, or beside it, as next to a square one.
local function placeKey(key: TextLabel, isBeside: boolean)
	key.AnchorPoint = Vector2.new(if isBeside then 0 else 1, 0.5)
	key.Position = UDim2.new(1, if isBeside then KEY_GAP else -KEY_GAP, 0.5, 0)
end

-- In a mech the D-pad switches weapons, so the shop's button names View, which makes Roblox select a button.
local shopKey: TextLabel? = nil
local function hintShop(button: TextButton, isOn: boolean)
	local key = shopKey or ShopUi.key(button, "", KEY_HEIGHT)
	shopKey = key
	key.Text = KeyNames.pad(Enum.KeyCode.ButtonSelect)
	key.Visible = isOn
	-- Never inside, where it covered the end of "SHOP (300)".
	placeKey(key, true)
end

-- Shows and places every button.
local function arrange()
	local made = fold
	if not made then
		return
	end
	local screen, tall, piloting = TvScale.size(made.gui), HangarMenu.tall(), isPiloting()
	local isSmall = EdgeColumn.isSmall(screen.X, screen.Y)
	-- In a mech only Invite is left beside the shop, and only a phone has no room for it.
	local isFolded = isSmall or not piloting
	local high = if isSmall then EdgeColumn.HEIGHT else tall
	local function place(button: TextButton, row: number)
		local x, y, wide = EdgeColumn.place(row, screen.X, screen.Y, piloting, tall)
		button.Position, button.Size = UDim2.fromOffset(x, y), UDim2.fromOffset(wide, high)
		nameButton(button, wide > EdgeColumn.HEIGHT)
	end
	local shown: { Edge } = {}
	-- In a new player's first fight, nothing on the screen competes with the mech in front of them.
	local isFighting = Players.LocalPlayer:GetAttribute("InFirstFight") == true
	for _, edge in edges do
		local isOn = edge.isWanted and not isCovered and not isFighting
		if edge.row then
			edge.button.Visible = isOn
			place(edge.button, edge.row)
		elseif isOn then
			table.insert(shown, edge)
		else
			edge.button.Visible = false
		end
	end
	table.sort(shown, function(a: Edge, b: Edge)
		return a.order < b.order
	end)
	isUnfolded = isUnfolded and isFolded and #shown > 0
	local burger = made.burger
	burger.Visible = isFolded and #shown > 0
	place(burger, EdgeColumn.MENU)
	crossBars(burger, isUnfolded)
	made.dot.Visible = not isUnfolded and hasNews(shown)
	-- In a mech the D-pad switches weapons, so the shop's button shows the way there instead.
	made.key.Visible = not piloting and not isUnfolded and KeyNames.onPad()
	placeKey(made.key, burger.Size.X.Offset <= EdgeColumn.HEIGHT)
	for _, edge in edges do
		if edge.row == EdgeColumn.SHOP then
			hintShop(edge.button, piloting and KeyNames.onPad())
		end
	end
	made.back.Visible = isUnfolded
	local low, far = Vector2.new(math.huge, math.huge), Vector2.zero
	for at, edge in shown do
		edge.button.Visible = isUnfolded or not isFolded
		if isFolded then
			local x, y, wide = EdgeColumn.grid(at, #shown, screen.X, screen.Y, piloting, tall)
			edge.button.Position, edge.button.Size = UDim2.fromOffset(x, y), UDim2.fromOffset(wide, high)
			low = low:Min(Vector2.new(x, y - high / 2))
			far = far:Max(Vector2.new(x + wide, y + high / 2))
		else
			place(edge.button, EdgeColumn.SHOP + at)
		end
	end
	if isUnfolded then
		made.back.Position = UDim2.fromOffset(low.X - FOLD_PAD, low.Y - FOLD_PAD)
		made.back.Size = UDim2.fromOffset(far.X - low.X + 2 * FOLD_PAD, far.Y - low.Y + 2 * FOLD_PAD)
	end
end

-- Closes the open menu. Says whether it was open.
local function foldUp(): boolean
	local was = isUnfolded
	if was then
		isUnfolded = false
		arrange()
	end
	return was
end

-- Makes the menu's button, with the panel that goes behind its open grid.
local function makeFold(): Fold
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "FoldedMenu"
	-- Behind the buttons themselves.
	gui.DisplayOrder = 1
	gui.ResetOnSpawn = false
	local back = ShopUi.panel(gui)
	-- Taps between the buttons must not fire the mech's weapons.
	back.Active = true
	back.Visible = false
	local burger = HangarMenu.edgeButton(gui, "MENU")
	burger.Name = "Menu"
	burger.Visible = false
	local dot = newDot(burger, DOT_INSET)
	-- Tells a controller how to get to the buttons.
	local key = ShopUi.key(burger, KeyNames.pad(Enum.KeyCode.DPadLeft), KEY_HEIGHT)
	key.Visible = false
	Pad.addMenu(burger, foldUp)
	burger.Activated:Connect(function()
		if foldUp() then
			return
		end
		isUnfolded = true
		arrange()
		local first: Edge? = nil
		for _, edge in edges do
			if not edge.row and edge.button.Visible and (not first or edge.order < first.order) then
				first = edge
			end
		end
		if first then
			Pad.toMenu(first.button)
		end
	end)
	KeyNames.follow(gui, function()
		task.defer(arrange)
	end)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(arrange)
	Players.LocalPlayer:GetAttributeChangedSignal("InFirstFight"):Connect(arrange)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return { gui = gui, burger = burger, dot = dot, key = key, back = back }
end

-- Hides all of these buttons behind a screen that isn't one of these windows, or shows them again.
function HangarMenu.cover(isOn: boolean)
	isCovered = isOn
	arrange()
end

-- Adds a button to the menu, in `order` from the first, or with a `row` to the column at the left edge. Call what it
-- returns to show or hide the button.
function HangarMenu.addEdge(button: TextButton, order: number, row: number?): (isWanted: boolean) -> ()
	fold = fold or makeFold()
	local edge: Edge = { button = button, order = order, row = row, isWanted = false }
	button.Visible = false
	Pad.addMenu(button)
	table.insert(edges, edge)
	button.Destroying:Connect(function()
		local at = table.find(edges, edge)
		if at then
			table.remove(edges, at)
		end
	end)
	-- Picking one closes the menu again.
	button.Activated:Connect(function()
		isUnfolded = false
		arrange()
	end)
	return function(isWanted: boolean)
		edge.isWanted = isWanted
		arrange()
	end
end

-- Where the things in the heading at the top of the screen start and end, clear of Roblox's own buttons.
local function headEnds(gui: ScreenGui): (number, number)
	local left, right = TopStrip.taken(gui)
	return math.max(left, HEAD_SIDE), math.max(right, HEAD_SIDE)
end

-- The windows whose buttons stay at the left edge.
local ROWS: { [string]: number } = { Shop = EdgeColumn.SHOP, Settings = EdgeColumn.SETTINGS }

-- `slot` orders the buttons in the menu, from the lowest. A `wide` window has room for
-- several shop cards side by side on a big screen. A `shop` window fills the screen and has the shop's tabs.
function HangarMenu.create(name: string, slot: number, wide: boolean?, shop: boolean?): Menu
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = name
	-- In front of the match text, which the window covers on a phone.
	gui.DisplayOrder = 2
	gui.ResetOnSpawn = false
	local toggle = HangarMenu.edgeButton(gui, string.upper(name))
	if name == "Shop" then
		shopButton = toggle
		HangarMenu.dot(toggle, news[ON_SHOP] == true)
	end
	local canOpen = false
	local setWanted = HangarMenu.addEdge(toggle, slot, ROWS[name])
	local window = ShopUi.window(gui, name)
	local frame = window.frame
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	local function fitWindow(foot: number)
		-- The shop's heading lies in the strip at the very top of the screen, beside Roblox's own buttons.
		local up = if shop then TopStrip.height() else 0
		frame.Position = UDim2.new(0.5, 0, 0.5, -(foot + up) / 2)
		frame.Size = if shop then UDim2.new(1, 0, 1, up - foot) else UDim2.new(1, -20, 1, -20 - foot)
	end
	local lastFoot = 0
	table.insert(fitWindows, function(foot: number)
		lastFoot = foot
		fitWindow(foot)
	end)
	TopStrip.follow(gui, function()
		fitWindow(lastFoot)
		if shop then
			local left, right = headEnds(gui)
			window.title.Position = UDim2.fromOffset(left, 0)
			window.title.Size = UDim2.new(1, -left - right - CLOSE_WIDTH - HEAD_GAP, 1, -2)
			if window.close.Parent == window.header then
				window.close.Position = UDim2.new(1, -right, 0.5, -1)
			end
		end
	end)
	frame.Visible = false
	if shop then
		-- The shop is a bar across the top with its cards over the hangar, not a box.
		frame.BackgroundTransparency = SHOP_FADE
		local edge = frame:FindFirstChildOfClass("UIStroke")
		if edge then
			edge:Destroy()
		end
	else
		local limit = Instance.new("UISizeConstraint")
		limit.MaxSize = if wide then Vector2.new(780, 560) else Vector2.new(400, 560)
		limit.Parent = frame
	end
	local panel = ShopUi.scroll(window.body, if shop then PAGE_GAP else 8, 10)
	local around = panel:FindFirstChildOfClass("UIPadding")
	if shop and around then
		around.PaddingLeft, around.PaddingRight = UDim.new(0, LIST_SIDE), UDim.new(0, LIST_SIDE)
		around.PaddingTop, around.PaddingBottom = UDim.new(0, LIST_TOP), UDim.new(0, LIST_BOTTOM)
	end
	panel.Size = UDim2.fromScale(1, 1)
	panel.BackgroundColor3 = ShopUi.colors.steel
	local sideShare = if shop then SHOP_SIDE_SHARE else SIDE_SHARE
	-- A page's panel is only as tall as what is in it.
	local fit = Instance.new("UISizeConstraint")
	fit.Parent = panel
	local rows = panel:FindFirstChildOfClass("UIListLayout")
	local side = Instance.new("Frame")
	side.Name = "Side"
	side.BackgroundTransparency = 1
	side.Size = UDim2.fromScale(sideShare, 1)
	side.Visible = false
	side.Parent = window.body
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	local actions = Instance.new("Frame")
	actions.Name = "Actions"
	actions.Active = true
	actions.BackgroundColor3 = ShopUi.colors.steel
	actions.BackgroundTransparency = ShopUi.PANEL_FADE
	actions.BorderSizePixel = 0
	actions.Visible = false
	actions.Parent = window.body
	local buttons = ShopUi.list(actions, PAGE_GAP)
	local ends = Instance.new("UIPadding")
	ends.PaddingLeft, ends.PaddingRight = UDim.new(0, LIST_SIDE), UDim.new(0, LIST_SIDE)
	ends.PaddingTop = UDim.new(0, ACTIONS_TOP)
	ends.Parent = actions
	-- Where the list starts: a screen may put its own tabs above it before the first split.
	local firstTop: number? = nil
	local isSplit, isOnRight, footRoom = false, false, 0
	-- Works out every size before it changes one, so a page that already fits sets nothing off.
	local function layOut(on: boolean, onRight: boolean, foot: number)
		local top = firstTop or panel.Position.Y.Offset
		firstTop = top
		local sideAt = UDim2.new(if onRight then 1 - sideShare else 0, 0, 0, top)
		local sideSize = UDim2.new(sideShare, 0, 1, -top)
		local listAt = UDim2.new(if on and not onRight then sideShare else 0, 0, 0, top)
		local listSize = UDim2.new(if on then 1 - sideShare else 1, 0, 1, -top - foot)
		local tall, below = math.huge, 0
		if shop and on then
			if rows then
				tall = rows.AbsoluteContentSize.Y / TvScale.now() + LIST_TOP + LIST_BOTTOM
			end
			local room = TvScale.size(window.body)
			local view = PageFit.top(room.X, room.Y - top, room.X * (1 - sideShare) - PAGE_GAP)
			if view then
				sideAt = UDim2.fromOffset(0, top)
				sideSize = UDim2.new(1, 0, 0, view)
				listAt = UDim2.fromOffset(PAGE_GAP, top + view)
				listSize = UDim2.new(1, -2 * PAGE_GAP, 1, -top - view - foot - PAGE_GAP)
			else
				listAt += UDim2.fromOffset(0, PAGE_GAP)
				listSize -= UDim2.fromOffset(PAGE_GAP, 2 * PAGE_GAP)
			end
			local shown = buttons.AbsoluteContentSize.Y / TvScale.now()
			below = if shown > 0 then ACTIONS_TOP + shown + LIST_BOTTOM else 0
			tall = PageFit.list(room.Y + listSize.Y.Offset, tall, below)
			actions.Position = listAt + UDim2.fromOffset(0, tall)
			actions.Size = UDim2.new(listSize.X, UDim.new(0, below))
		end
		actions.Visible = shop == true and on
		side.Visible, side.Position, side.Size = on, sideAt, sideSize
		panel.Position, panel.Size = listAt, listSize
		if shop then
			-- A page is one panel beside or below its view, and the hangar behind the picked thing stays clear.
			panel.BackgroundTransparency = if on then ShopUi.PANEL_FADE else 1
			frame.BackgroundTransparency = if on then 1 else SHOP_FADE
			fit.MaxSize = Vector2.new(math.huge, tall)
		end
	end
	local function refit()
		if isSplit then
			layOut(isSplit, isOnRight, footRoom)
		end
	end
	-- Turning the phone changes the layout of an open page, and how many lines its text takes.
	window.body:GetPropertyChangedSignal("AbsoluteSize"):Connect(refit)
	if rows then
		rows:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(refit)
	end
	buttons:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(refit)
	gui.Parent = player:WaitForChild("PlayerGui")

	if shop then
		frame:GetPropertyChangedSignal("Visible"):Connect(function()
			local effect = blur or Instance.new("BlurEffect")
			effect.Name = "ShopBlur"
			effect.Size = SHOP_BLUR
			effect.Parent = Lighting
			blur = effect
			effect.Enabled = frame.Visible
		end)
	end
	local function hide()
		frame.Visible = false
		if opened == frame then
			opened, hideOpened = nil, nil
			showName()
			if tabWindows[frame] then
				-- Another tab may open right after.
				task.defer(function()
					if not (opened and tabWindows[opened]) then
						Track.closed()
					end
				end)
			end
		end
	end
	return {
		toggle = toggle,
		window = window,
		panel = panel,
		close = window.close,
		side = side,
		actions = actions,
		split = function(on: boolean, onRight: boolean?, foot: number?)
			isSplit, isOnRight, footRoom = on, onRight == true, foot or 0
			layOut(isSplit, isOnRight, footRoom)
		end,
		hide = hide,
		isShown = function()
			return frame.Visible
		end,
		canOpen = function()
			return canOpen
		end,
		show = function()
			if not opened then
				if closeOther then
					closeOther()
				end
				opened, hideOpened, isShopOpen = frame, hide, shop == true
				frame.Visible = true
				if name ~= KEEPS_NAME then
					hideName()
				end
				Ui.pop(frame)
				Track.screen(name)
			end
		end,
		update = function(wanted: boolean, whilePiloting: boolean?)
			local mech = mechs:FindFirstChild(tostring(player.UserId))
			local piloting = mech ~= nil and mech:GetAttribute("Piloted") == true
			-- Nothing covers the fight that a spectator watches.
			local isWatching = player:GetAttribute("Watching") ~= nil
			-- Their match is about to start, and takes them to it.
			local isMustering = player:GetAttribute("Mustering") == true
			local allowed = mech ~= nil
				and not isMustering
				and mech:GetAttribute("InMatch") ~= true
				and (whilePiloting or not piloting)
				and not isWatching
			-- The builder turns prompts off while it is open.
			local free = allowed and ProximityPromptService.Enabled
			-- A tucked window waits for the scene in front of it, which also turns prompts off.
			if not free and (tucked ~= frame or isMustering) then
				hide()
			end
			-- Also for a new body, which gets a name of its own.
			if opened == frame and name ~= KEEPS_NAME then
				hideName()
			end
			canOpen = free and wanted and not opened and not HangarMenu.showsResults()
			setWanted(canOpen)
		end,
	}
end

-- Whether the three buttons at the left edge show, as they do on foot. The settings are only there then.
function HangarMenu.isOnFoot(): boolean
	for _, edge in edges do
		if edge.row == EdgeColumn.SETTINGS then
			return edge.button.Visible
		end
	end
	return false
end

-- Whether the menu's grid is open beside the three buttons.
function HangarMenu.isUnfolded(): boolean
	return isUnfolded
end

-- Whether the open menu takes the top of a phone's screen, where the tip and the match lines are.
function HangarMenu.coversTop(): boolean
	local screen = if fold then TvScale.size(fold.gui) else nil
	return isUnfolded and screen ~= nil and EdgeColumn.isSmall(screen.X, screen.Y)
end

-- How far down the three buttons reach on an upright phone, where they stand beside the match lines, and 0 while they hide.
function HangarMenu.columnEnds(): number
	local screen = if fold then TvScale.size(fold.gui) else nil
	return if screen and HangarMenu.isOnFoot() then EdgeColumn.ends(screen.X, screen.Y) else 0
end

-- The buttons of the column at the left edge, with the menu's own, also while they hide.
function HangarMenu.column(): { TextButton }
	local column = {}
	for _, edge in edges do
		if edge.row then
			table.insert(column, edge.button)
		end
	end
	if fold then
		table.insert(column, fold.burger)
	end
	return column
end

-- How far down the open menu reaches, and 0 while it is closed.
function HangarMenu.foldEnds(): number
	local made = fold
	return if made and made.back.Visible then made.back.Position.Y.Offset + made.back.Size.Y.Offset else 0
end

-- Hides the open window for a moment, for a scene in front of the hangar. Call what it returns to bring it back.
function HangarMenu.tuck(): () -> ()
	local frame = opened
	if frame then
		frame.Visible = false
	end
	tucked = frame
	return function()
		tucked = nil
		if frame and opened == frame then
			frame.Visible = true
		end
	end
end

-- Makes a window one of the shop's tabs: the tabs and the player's Scrap go in the heading.
-- The window must be made with `shop`.
function HangarMenu.addTab(menu: Menu, name: string, open: (item: string?) -> ())
	local player = Players.LocalPlayer
	tabWindows[menu.window.frame] = true
	local gui = assert(menu.window.frame:FindFirstAncestorOfClass("ScreenGui"))
	local title = menu.window.title
	title.Text = "Shop"
	title.Size = UDim2.new(0, SHOP_NAME, 1, -2)
	local scrap, writeScrap = ShopUi.scrapPill(menu.window.header)
	scrap.AnchorPoint = Vector2.new(1, 0.5)
	scrap.Size = UDim2.fromOffset(0, SCRAP_HEIGHT)
	-- On a page, "BACK" sits at the bottom left of the 3D view and an X in the heading closes the whole shop.
	local close, header = menu.close, menu.window.header
	local place = close.Position
	local leave = ShopUi.button(header, "X")
	leave.AnchorPoint, leave.Position = close.AnchorPoint, place
	leave.Size, leave.TextSize = close.Size, close.TextSize
	leave.Visible = false
	leave.Activated:Connect(function()
		menu.hide()
	end)
	local function placeBack()
		local isBack = close.Text == "BACK"
		leave.Visible = isBack
		close.Parent = if isBack then menu.window.body else header
		close.AnchorPoint = if isBack then Vector2.new(0, 1) else leave.AnchorPoint
		-- A page without the view, such as the parts to choose from, has it at the bottom left of the window.
		local side = menu.side
		local bottom = if side.Visible then side.Position.Y + side.Size.Y else UDim.new(1, 0)
		close.Position = if isBack then UDim2.new(UDim.new(0, 14), bottom - UDim.new(0, 12)) else place
	end
	close:GetPropertyChangedSignal("Text"):Connect(placeBack)
	for _, property in { "Visible", "Size", "Position" } do
		menu.side:GetPropertyChangedSignal(property):Connect(placeBack)
	end
	placeBack()
	local function held(): number
		local amount = player:GetAttribute("Scrap")
		return if typeof(amount) == "number" then amount else 0
	end
	local tabs = ShopUi.tabs(header, TABS)
	local row = header:FindFirstChild("Tabs")
	-- The tabs shrink until all of them show, beside the shop's name where there is room for it. An upright phone has no
	-- room for them beside the Scrap, so there they get a line of their own below it.
	local function placeTabs()
		local size = TvScale.size(menu.window.frame)
		local left, right = headEnds(gui)
		writeScrap(held())
		leave.Position = UDim2.new(1, -right, 0.5, -1)
		if close.Parent == header then
			close.Position = leave.Position
		end
		place = leave.Position
		local most = ShopUi.scrapWidth(held())
		local beside = size.X - left - right - CLOSE_WIDTH - most - 3 * HEAD_GAP
		local isBelow = size.X < size.Y and beside < ShopUi.leastTabs(TABS)
		local isNamed = isBelow or beside - SHOP_NAME - HEAD_GAP >= ShopUi.wholeTabs(TABS)
		-- A small phone has no room for the name beside the Scrap, so there the name stands over it.
		local isStacked = isBelow and beside < SHOP_NAME - HEAD_GAP
		title.TextYAlignment = if isStacked then Enum.TextYAlignment.Top else Enum.TextYAlignment.Center
		scrap.Position = UDim2.new(1, -right - CLOSE_WIDTH - HEAD_GAP, 0.5, if isStacked then STACKED_SCRAP else -1)
		title.Visible = isNamed
		title.Position = UDim2.fromOffset(left, 0)
		if isNamed then
			left += SHOP_NAME + HEAD_GAP
			beside -= SHOP_NAME + HEAD_GAP
		end
		local top = ShopUi.HEADER_HEIGHT + if isBelow then ShopUi.TABS_HEIGHT else 0
		menu.window.body.Position = UDim2.fromOffset(0, top)
		menu.window.body.Size = UDim2.new(1, 0, 1, -top)
		if row and row:IsA("ScrollingFrame") then
			row.Position = UDim2.fromOffset(if isBelow then 0 else left, if isBelow then ShopUi.HEADER_HEIGHT else 0)
			row.Size = if isBelow then UDim2.new(1, 0, 0, ShopUi.TABS_HEIGHT) else UDim2.new(0, beside, 1, -2)
			row.BackgroundColor3 = ShopUi.colors.base
			row.BackgroundTransparency = if isBelow then 0.2 else 1
			-- A line of their own goes from edge to edge, but the tabs on it start where the cards below them start.
			local sides = row:FindFirstChildOfClass("UIPadding")
			if sides then
				local side = UDim.new(0, if isBelow then HEAD_SIDE else 0)
				sides.PaddingLeft, sides.PaddingRight = side, side
			end
		end
		local room = if isBelow then size.X - 2 * HEAD_SIDE else beside
		ShopUi.fitTabs(tabs, room, if KeyNames.onKeys() then KEY_NAMES else nil)
	end
	player:GetAttributeChangedSignal("Scrap"):Connect(placeTabs)
	TopStrip.follow(menu.window.frame, placeTabs)
	menu.window.frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeTabs)
	KeyNames.follow(menu.window.frame, placeTabs)
	table.insert(tabRows, { open = name, tabs = tabs })
	-- On a phone the row is wider than its room, so it scrolls to the open tab.
	local function showTab()
		local tab = tabs[name]
		if row and row:IsA("ScrollingFrame") and tab then
			local past = tab.AbsolutePosition.X
				+ tab.AbsoluteSize.X / 2
				- row.AbsolutePosition.X
				- row.AbsoluteSize.X / 2
			row.CanvasPosition = Vector2.new(math.max(0, row.CanvasPosition.X + past), 0)
		end
	end
	if row and row:IsA("ScrollingFrame") then
		-- The first time a window opens, its row only gets its width a moment later.
		row:GetPropertyChangedSignal("AbsoluteCanvasSize"):Connect(showTab)
		row:GetPropertyChangedSignal("AbsoluteSize"):Connect(showTab)
	end
	openTab[name] = function(item: string?)
		open(item)
		showTab()
		-- The row has no places for its tabs until the open window has been drawn once.
		task.delay(0, showTab)
	end
	local function go(other: string)
		local show = openTab[other]
		if other ~= name and show then
			menu.hide()
			show()
		end
	end
	UserInputService.InputBegan:Connect(function(input, taken)
		local at = table.find(TAB_KEYS, input.KeyCode)
		if at and not taken and menu.isShown() then
			-- After every window has seen this key, or the next one would answer it too.
			task.defer(go, TABS[at])
		end
	end)
	Pad.tabs(menu.window.frame, function(step)
		go(TABS[PadPick.step(table.find(TABS, name) or 1, step, #TABS)])
	end)
	for other, tab in tabs do
		ShopUi.pickTab(tab, other == name)
		ShopUi.markNew(tab, other ~= name and news[other] == true)
		tab.Activated:Connect(function()
			go(other)
		end)
	end
end

-- Opens one of the shop's tabs, such as "Featured". With an `item`, such as a part's or a crate's id, the tab opens on
-- it, if it knows how.
function HangarMenu.open(name: string, item: string?)
	local show = openTab[name]
	if show then
		-- Another window that is open would keep this one shut.
		HangarMenu.close()
		show(item)
	end
end

-- Puts a red dot on a shop tab while it has something new, on every window's row of tabs. Crates that wait also put
-- one on the Shop button.
function HangarMenu.markNew(name: string, isNew: boolean)
	if news[name] == isNew then
		return
	end
	news[name] = isNew
	if name == ON_SHOP and shopButton then
		HangarMenu.dot(shopButton, isNew)
	end
	for _, row in tabRows do
		local tab = row.tabs[name]
		-- The open tab never needs a dot: the player is looking at it.
		if tab and row.open ~= name then
			ShopUi.markNew(tab, isNew)
		end
	end
end

return HangarMenu
