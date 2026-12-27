--!strict
-- The Change emotes screen: pick an emote, then its place on the wheel, and the two swap. The emote wheel opens it.
-- Built to the "Change emotes" frame in docs/screens/emotes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EmoteLayout = require(Shared:WaitForChild("EmoteLayout"))
local List = require(Shared:WaitForChild("Emotes"))
local WheelShape = require(Shared:WaitForChild("WheelShape"))
local EmoteFigure = require(script.Parent:WaitForChild("EmoteFigure"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local EmoteScreen = {}

-- Seconds between two looks at whether the window may stay open and whether a change has to be sent. Longer than the
-- server's shortest gap.
local REFRESH_EVERY = 0.6
-- The hole in the wheel, as a share of its radius.
local HOLE = 0.34
local DONE_WIDTH, DONE_HEIGHT = 72, Ui.tall(36)

type Card = { button: TextButton, slot: Frame, name: TextLabel, place: TextLabel, edge: UIStroke, emote: List.Emote }

local openNow: (() -> ())? = nil

-- The player's emotes in the order of their wheel.
function EmoteScreen.order(): { List.Emote }
	local saved = Players.LocalPlayer:GetAttribute(List.ORDER)
	return List.sorted(if type(saved) == "string" then string.split(saved, ",") else {})
end

function EmoteScreen.open()
	local show = openNow
	if show then
		show()
	end
end

function EmoteScreen.start()
	local player = Players.LocalPlayer
	local send = ReplicatedStorage:WaitForChild("OrderEmotes", math.huge)
	if not send or not send:IsA("RemoteEvent") then
		return
	end
	local menu = HangarMenu.create("ChangeEmotes", 1, true, true)
	-- The emote wheel opens this window.
	menu.toggle:Destroy()
	menu.panel.Visible = false
	menu.close.Visible = false
	menu.window.title.Text = "Emotes"
	-- The hangar stays clear behind it.
	menu.window.frame.BackgroundTransparency = 1
	local body = menu.window.body
	local done = Ui.button(menu.window.header, "Done")
	done.AnchorPoint = Vector2.new(1, 0.5)
	done.Position = UDim2.new(1, -8, 0.5, -1)
	done.Size = UDim2.fromOffset(DONE_WIDTH, DONE_HEIGHT)
	done.TextSize = Ui.text(16)
	Ui.tint(done, "Main")
	done.Activated:Connect(function()
		menu.hide()
	end)
	-- Its own X is hidden, but a controller's B still closes the window.
	Pad.onBack(menu.close, function()
		menu.hide()
	end)

	local hint = Ui.label(body, "Pick an emote, then pick its place on the wheel. The two swap.", 15)
	Ui.plate(hint)
	-- Takes every click and tap on the wheel.
	local ring = Instance.new("TextButton")
	ring.Text = ""
	ring.AutoButtonColor = false
	ring.BackgroundTransparency = 1
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Selectable = false
	ring.Parent = body

	local cards: { Card } = {}
	local wedges: { Wheel.Wedge } = {}
	local faceName: TextLabel? = nil
	local faceNote: TextLabel? = nil
	local picked: string? = nil
	local isUnsent = false
	local outer, inner = 0, 0

	local function paint()
		local order = EmoteScreen.order()
		local shown: List.Emote? = nil
		for place, emote in order do
			local isPicked = emote.id == picked
			if isPicked then
				shown = emote
			end
			if wedges[place] then
				Wheel.light(wedges[place], isPicked)
			end
			for _, card in cards do
				if card.emote == emote then
					card.place.Text = tostring(place)
					card.edge.Color = if isPicked then Ui.colors.head else Ui.colors.line
					card.edge.Thickness = if isPicked then 2 else 1
					for _, label in { card.name, card.place } do
						label.BackgroundColor3 = if isPicked then Ui.colors.on else Ui.colors.plate
						label.TextColor3 = if isPicked then Ui.colors.ink else Ui.colors.bone
					end
				end
			end
		end
		if faceName and faceNote then
			faceName.Text = if shown then string.upper(shown.label) else ""
			faceNote.Text = if shown then "Pick a place" else "Pick an emote"
		end
	end

	local drawWheel: () -> ()
	local function choose(place: number?)
		local there = place and EmoteScreen.order()[place]
		if not place or not there then
			return
		elseif not picked then
			picked = there.id
			paint()
		elseif there.id ~= picked then
			local ids: { string } = {}
			for index, emote in EmoteScreen.order() do
				ids[index] = emote.id
			end
			-- Shows at once. The server keeps it, and answers with the same order.
			player:SetAttribute(List.ORDER, table.concat(List.moved(ids, picked, place), ","))
			isUnsent = true
			drawWheel()
		end
	end

	function drawWheel()
		ring:ClearAllChildren()
		wedges, faceName, faceNote = {}, nil, nil
		local order = EmoteScreen.order()
		local isPhone = math.min(TvScale.size(body).X, TvScale.size(body).Y) < EmoteLayout.PHONE_HEIGHT
		for place, emote in order do
			wedges[place] = Wheel.wedge(ring, outer, inner, place, #order, {
				label = emote.label,
				draw = function(slot: Frame)
					EmoteFigure.draw(slot, emote)
				end,
				act = function() end,
			}, isPhone)
			-- For a controller, which can't point into a wedge.
			local x, y = WheelShape.middle(place, #order, (outer + inner) / 2)
			local spot = Instance.new("TextButton")
			spot.Text = ""
			spot.BackgroundTransparency = 1
			spot.AnchorPoint = Vector2.new(0.5, 0.5)
			spot.Position = UDim2.fromOffset(outer + x, outer + y)
			spot.Size = UDim2.fromOffset((outer - inner) * 0.7, (outer - inner) * 0.7)
			spot.ZIndex = 4
			spot.Activated:Connect(function()
				choose(place)
			end)
			spot.Parent = ring
		end
		-- The words in the middle stand on a plate, because the hangar is behind them.
		local plate = Instance.new("Frame")
		plate.AnchorPoint = Vector2.new(0.5, 0.5)
		plate.Position = UDim2.fromScale(0.5, 0.5)
		plate.Size = UDim2.fromOffset(inner * 2 - 6, inner * 2 - 6)
		plate.BorderSizePixel = 0
		plate.BackgroundColor3 = Ui.colors.steel
		plate.BackgroundTransparency = Ui.PANEL_FADE
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(0.5, 0)
		round.Parent = plate
		plate.Parent = ring
		faceName, faceNote = Wheel.middle(ring, inner, isPhone)
		paint()
	end
	ring.Activated:Connect(function(input)
		local middle = ring.AbsolutePosition + ring.AbsoluteSize / 2
		local scale = TvScale.now()
		local x, y = (input.Position.X - middle.X) / scale, (input.Position.Y - middle.Y) / scale
		if math.sqrt(x * x + y * y) <= outer then
			choose(WheelShape.at(x, y, #wedges, inner))
		end
	end)

	for _, emote in List.list do
		local button = Instance.new("TextButton")
		button.Text = ""
		button.AutoButtonColor = false
		button:AddTag(HoverFlip.PRESSABLE)
		button.BorderSizePixel = 0
		button.BackgroundColor3 = Ui.colors.steel
		button.BackgroundTransparency = Ui.PANEL_FADE
		button.Parent = body
		local slot = Instance.new("Frame")
		slot.BackgroundTransparency = 1
		slot.Parent = button
		local name = Ui.label(button, string.upper(emote.label), 15, Ui.fonts.title)
		name.AnchorPoint = Vector2.new(0, 1)
		name.Position = UDim2.fromScale(0, 1)
		local place = Ui.label(button, "", 14, Ui.fonts.number)
		place.Size = UDim2.fromOffset(24, 24)
		for _, label in { name, place } do
			label.BackgroundTransparency = 0
			label.TextXAlignment = Enum.TextXAlignment.Center
			label.TextWrapped = false
		end
		button.Activated:Connect(function()
			picked = emote.id
			paint()
		end)
		local edge = Ui.stroke(button)
		table.insert(cards, { button = button, slot = slot, name = name, place = place, edge = edge, emote = emote })
	end

	local function build()
		local size = TvScale.size(body)
		local layout = EmoteLayout.fit(size.X, size.Y, #cards)
		local isPhone = math.min(size.X, size.Y) < EmoteLayout.PHONE_HEIGHT
		local bar = if isPhone then 22 else 34
		for index, card in cards do
			local column = (index - 1) % EmoteLayout.COLUMNS
			local row = (index - 1) // EmoteLayout.COLUMNS
			card.button.Position = UDim2.fromOffset(
				layout.left + column * (layout.cardWidth + layout.gap),
				layout.top + row * (layout.cardHeight + layout.gap)
			)
			card.button.Size = UDim2.fromOffset(layout.cardWidth, layout.cardHeight)
			card.name.Size = UDim2.new(1, 0, 0, bar)
			card.name.TextSize = Ui.text(if isPhone then 12 else 15)
			card.slot.Size = UDim2.new(1, 0, 1, -bar)
			card.slot:ClearAllChildren()
			EmoteFigure.draw(card.slot, card.emote)
		end
		hint.Position = UDim2.fromOffset(layout.left, layout.hintTop)
		hint.Size = UDim2.fromOffset(
			EmoteLayout.COLUMNS * (layout.cardWidth + layout.gap) - layout.gap,
			EmoteLayout.HINT_HEIGHT
		)
		hint.TextSize = Ui.text(if isPhone then 11 else 13)
		outer, inner = layout.outer, layout.outer * HOLE
		ring.Position = UDim2.fromOffset(layout.wheelX, layout.wheelY)
		ring.Size = UDim2.fromOffset(outer * 2, outer * 2)
		drawWheel()
	end
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if menu.isShown() then
			build()
		end
	end)
	-- Frees the moving figures.
	menu.window.frame:GetPropertyChangedSignal("Visible"):Connect(function()
		if not menu.isShown() then
			ring:ClearAllChildren()
			wedges, faceName, faceNote = {}, nil, nil
			for _, card in cards do
				card.slot:ClearAllChildren()
			end
		end
	end)

	openNow = function()
		picked = nil
		menu.show()
		if menu.isShown() then
			build()
		end
	end
	while true do
		menu.update(true)
		if isUnsent then
			isUnsent = false
			local ids: { string } = {}
			for index, emote in EmoteScreen.order() do
				ids[index] = emote.id
			end
			send:FireServer(ids)
		end
		task.wait(REFRESH_EVERY)
	end
end

return EmoteScreen
