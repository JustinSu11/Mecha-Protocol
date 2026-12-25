--!strict
-- The last tab of the outfit editor: the outfits a pilot kept, the codes that share one, and the button that puts what
-- they wear on their Roblox avatar. Built to the frames in docs/screens/outfit.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Outfit = require(Shared:WaitForChild("Outfit"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local OutfitFigure = require(script.Parent:WaitForChild("OutfitFigure"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local OutfitSaved = {}

export type Calls = {
	put: (text: string) -> (),
	save: () -> (),
	drop: (at: number) -> (),
	-- Both wait for the server. `share` returns the code.
	find: (code: string) -> (),
	share: () -> string?,
	keep: () -> (),
}
-- `first` is where a controller starts: the first outfit, or the card that saves one.
export type Panel = {
	frame: Frame,
	show: (worn: Outfit.Outfit, saved: { string }) -> (),
	first: () -> GuiObject,
}
type Card = { button: TextButton, name: TextLabel, edge: UIStroke, off: TextButton }

local pick, colors, fonts = ShopUi.pick, ShopUi.colors, ShopUi.fonts
local PAD, GAP = pick(10, 5), pick(8, 4)
local STRIP, NAME = pick(32, 24), pick(32, 20)
-- A card, and the most on a line.
local CARD, COLUMNS = pick(150, 92), 4
-- A phone with a very low screen has smaller cards and leaves the words out.
local LOW, LOW_CARD = 320, 78
-- The buttons and the box for a code, the heading above them, and the line above the last button.
local TALL, HEAD, WORDS = ShopUi.tall(pick(48, 36)), pick(30, 20), pick(28, 20)
local WEAR = pick(100, 70)
-- The X on a card, and how much of the card's corner a finger can press for it.
local OFF, OFF_NEAR = pick(28, 26), pick(28, 44)
-- Seconds a card keeps asking whether to delete it.
local ASKS = 3

function OutfitSaved.create(parent: Instance, calls: Calls): Panel
	local frame = ShopUi.panel(parent)
	frame.Active = true
	frame.ClipsDescendants = true
	local strip = ShopUi.tape(frame, STRIP)
	strip.BackgroundColor3 = colors.base
	local function heading(content: string, side: Enum.TextXAlignment): TextLabel
		local label = ShopUi.label(strip, content, 15, fonts.title)
		label.TextSize = ShopUi.text(15, 12)
		label.TextXAlignment = side
		label.Position, label.Size = UDim2.fromOffset(PAD + 4, 0), UDim2.new(1, -2 * PAD - 8, 1, 0)
		return label
	end
	heading("MY OUTFITS", Enum.TextXAlignment.Left)
	local count = heading("", Enum.TextXAlignment.Right)
	count.TextColor3 = colors.dim

	-- Everything below the cards, from the bottom up.
	local keep = ShopUi.button(frame, "Save to my Roblox avatar")
	ShopUi.tint(keep, "Main")
	keep.TextSize = ShopUi.text(20, 15)
	keep.AnchorPoint = Vector2.new(0, 1)
	keep.Position, keep.Size = UDim2.new(0, PAD, 1, -PAD), UDim2.new(1, -2 * PAD, 0, TALL)
	local words = ShopUi.label(frame, "Only things you own go to your Roblox avatar.", 15)
	words.TextSize = ShopUi.text(15, 11)
	words.TextColor3 = colors.dim
	words.AnchorPoint = Vector2.new(0, 1)
	words.Position, words.Size = UDim2.new(0, PAD, 1, -PAD - TALL), UDim2.new(1, -2 * PAD, 0, WORDS)

	local codes = Instance.new("Frame")
	codes.BackgroundTransparency = 1
	codes.AnchorPoint = Vector2.new(0, 1)
	codes.Parent = frame
	local title = ShopUi.label(codes, "OUTFIT CODE", 18, fonts.title)
	title.TextSize = ShopUi.text(18, 13)
	title.Size = UDim2.new(1, 0, 0, HEAD - 2)
	local function field(hint: string): TextBox
		local box = Instance.new("TextBox")
		box.BackgroundColor3 = colors.well
		box.BorderSizePixel = 0
		box.FontFace = fonts.body
		box.TextSize = ShopUi.text(17, 13)
		box.TextColor3 = colors.bone
		box.PlaceholderText = hint
		box.PlaceholderColor3 = colors.dim
		box.Text = ""
		box.ClearTextOnFocus = false
		box.ClipsDescendants = true
		ShopUi.stroke(box, colors.raised)
		ShopUi.pad(box, 12, 0)
		box.Parent = codes
		return box
	end
	local typed = field("Type a code from a friend")
	typed.TextXAlignment = Enum.TextXAlignment.Left
	typed.Size = UDim2.new(1, -WEAR - GAP, 0, TALL)
	local wear = ShopUi.button(codes, "Wear")
	wear.TextSize = ShopUi.text(18, 14)
	wear.AnchorPoint = Vector2.new(1, 0)
	wear.Size = UDim2.fromOffset(WEAR, TALL)
	local share = ShopUi.button(codes, "Show my code")
	share.TextSize = ShopUi.text(18, 14)
	-- The code takes the button's place, in a box so it can be copied on a PC.
	local mine = field("")
	mine.TextEditable = false
	mine.FontFace = fonts.number
	mine.TextSize = ShopUi.text(24, 18)
	mine.TextXAlignment = Enum.TextXAlignment.Center
	mine.Visible = false
	share.Size, mine.Size = UDim2.new(1, 0, 0, TALL), UDim2.new(1, 0, 0, TALL)

	local list = Instance.new("ScrollingFrame")
	list.Selectable = false
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.CanvasSize = UDim2.new()
	list.ScrollingDirection = Enum.ScrollingDirection.Y
	list.ScrollBarThickness = 6
	list.ScrollBarImageColor3 = colors.dim
	list.Position = UDim2.fromOffset(PAD - 2, STRIP + GAP - 2)
	ShopUi.pad(list, 2, 2)
	list.Parent = frame
	local layout = Instance.new("UIGridLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		list.CanvasSize = UDim2.fromOffset(0, layout.AbsoluteContentSize.Y / TvScale.now() + 4)
	end)
	list:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		ShopUi.fill(list, layout, COLUMNS, GAP, function()
			return if words.Visible then CARD else LOW_CARD
		end)
	end)
	local function place()
		local isLow = TvScale.size(frame).Y < LOW
		words.Visible, title.Visible = not isLow, not isLow
		local head, below = if isLow then 0 else HEAD, PAD + TALL + if isLow then GAP else WORDS + GAP
		local tall = head + 2 * TALL + GAP
		codes.Position, codes.Size = UDim2.new(0, PAD, 1, -below), UDim2.new(1, -2 * PAD, 0, tall)
		typed.Position, wear.Position = UDim2.fromOffset(0, head), UDim2.new(1, 0, 0, head)
		for _, item in { share, mine } :: { GuiObject } do
			item.Position = UDim2.fromOffset(0, head + TALL + GAP)
		end
		list.Size = UDim2.new(1, -2 * PAD + 4, 1, -STRIP - 2 * GAP - tall - below)
	end
	frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

	local worn = ""
	local kept: { string } = {}
	-- The card of each kept outfit, by its text, so its pilot loads only once.
	local cards: { [string]: Card } = {}
	-- The outfit whose card asks whether to delete it.
	local dropping: string? = nil
	-- Pilots load one after the other.
	local waiting: { { figure: OutfitFigure.Figure, text: string } } = {}
	local isLoading = false

	local function fillViews()
		if isLoading then
			return
		end
		isLoading = true
		while #waiting > 0 do
			local next = table.remove(waiting, 1)
			local outfit = if next then Outfit.read(next.text) else nil
			if next and outfit then
				next.figure.show(outfit)
			end
		end
		isLoading = false
	end

	local function card(): (TextButton, UIStroke)
		local button = Instance.new("TextButton")
		button.Text = ""
		button.BorderSizePixel = 0
		button.BackgroundColor3 = colors.steel
		button.ClipsDescendants = true
		ShopUi.corner(button, 2)
		local edge = ShopUi.stroke(button)
		HoverFlip.add(button, NAME)
		button.Parent = list
		return button, edge
	end
	local function label(button: TextButton, content: string, size: number, phone: number): TextLabel
		local made = ShopUi.label(button, content, size, fonts.title)
		made.TextSize = ShopUi.text(size, phone)
		made.TextXAlignment = Enum.TextXAlignment.Center
		made.AnchorPoint = Vector2.new(0, 1)
		made.Position, made.Size = UDim2.fromScale(0, 1), UDim2.new(1, 0, 0, NAME)
		return made
	end

	local add = card()
	add.LayoutOrder = Outfit.MOST_SAVED + 1
	add.BackgroundColor3 = colors.plate
	local plus = label(add, "+", 34, 24)
	plus.AnchorPoint = Vector2.new(0, 0.5)
	plus.Position, plus.Size = UDim2.new(0, 0, 0.5, -NAME / 2), UDim2.new(1, 0, 0, 2 * NAME)
	label(add, "SAVE THIS ONE", 14, 11)
	add.Activated:Connect(function()
		calls.save()
	end)

	local mark: () -> ()
	local function outfitCard(text: string): Card
		local button, edge = card()
		local art = Instance.new("Frame")
		art.Size = UDim2.new(1, 0, 1, -NAME)
		art.BackgroundColor3 = Color3.fromHex("#5a626c")
		art.BorderSizePixel = 0
		art.Parent = button
		local view = ShopUi.view(art)
		view.Size = UDim2.fromScale(1, 1)
		table.insert(waiting, { figure = OutfitFigure.create(view, false), text = text })
		local off = ShopUi.button(button, "X")
		off.Name = "Delete"
		off.TextSize = ShopUi.text(14, 12)
		off.AnchorPoint = Vector2.new(1, 0)
		off.Position, off.Size = UDim2.fromScale(1, 0), UDim2.fromOffset(OFF, OFF)
		local made = { button = button, name = label(button, "", 16, 12), edge = edge, off = off }
		button.Activated:Connect(function()
			if dropping == text then
				dropping = nil
				mark()
			else
				calls.put(text)
			end
		end)
		-- The second press deletes it, because that can't be undone.
		local function drop()
			if dropping == text then
				dropping = nil
				local at = table.find(kept, text)
				if at then
					calls.drop(at)
				end
				return
			end
			dropping = text
			mark()
			task.wait(ASKS)
			if dropping == text then
				dropping = nil
				mark()
			end
		end
		off.Activated:Connect(drop)
		local near = Instance.new("TextButton")
		near.Text = ""
		near.BackgroundTransparency = 1
		near.Selectable = false
		near.AnchorPoint = Vector2.new(1, 0)
		near.Position, near.Size = UDim2.fromScale(1, 0), UDim2.fromOffset(OFF_NEAR, OFF_NEAR)
		near.Activated:Connect(drop)
		near.Parent = button
		-- The X lies on top, so it still shows that it is pressed.
		off.ZIndex = 2
		return made
	end

	mark = function()
		for at, text in kept do
			local made = cards[text]
			local isOn, asks = text == worn, dropping == text
			made.button.LayoutOrder = at
			made.name.Text = `OUTFIT {at}`
			made.edge.Color = if isOn then colors.head else colors.line
			made.edge.Thickness = if isOn then 2 else 1
			made.off.Text = if asks then "Delete?" else "X"
			made.off.Size = if asks then UDim2.new(1, 0, 0, OFF) else UDim2.fromOffset(OFF, OFF)
			ShopUi.tint(made.off, if asks then "Danger" else "Plain")
		end
		add.Visible = #kept < Outfit.MOST_SAVED and not table.find(kept, worn)
		count.Text = `{#kept} / {Outfit.MOST_SAVED}`
	end

	wear.Activated:Connect(function()
		calls.find(typed.Text)
	end)
	typed.FocusLost:Connect(function(isEntered)
		if isEntered then
			calls.find(typed.Text)
		end
	end)
	local isSharing = false
	share.Activated:Connect(function()
		if isSharing then
			return
		end
		isSharing = true
		share.Text = "One moment"
		local before = worn
		local code = calls.share()
		isSharing = false
		share.Text = "Show my code"
		-- They may have changed meanwhile.
		if code and before == worn then
			mine.Text = code
			mine.Visible, share.Visible = true, false
		end
	end)
	keep.Activated:Connect(function()
		calls.keep()
	end)

	return {
		frame = frame,
		show = function(outfit: Outfit.Outfit, saved: { string })
			local text = Outfit.write(outfit)
			if text ~= worn then
				worn = text
				mine.Visible, share.Visible = false, true
			end
			kept = saved
			local isKept: { [string]: boolean } = {}
			for _, one in kept do
				isKept[one] = true
				if not cards[one] then
					cards[one] = outfitCard(one)
				end
			end
			for one, made in cards do
				if not isKept[one] then
					made.button:Destroy()
					cards[one] = nil
				end
			end
			mark()
			task.spawn(fillViews)
		end,
		first = function()
			local made = if kept[1] then cards[kept[1]] else nil
			return if made then made.button else add
		end,
	}
end

return OutfitSaved
