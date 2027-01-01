--!strict
-- The flip of the button the player is on: a white plate wipes over it with a slanted edge, and its words turn dark.
-- Justin liked how a menu's colors switch under the pointer in Metaphor: ReFantazio, and picked this on 2026-12-24.
-- The same happens to the button a controller has selected, and while a finger presses one.
-- The plate lies over the button's own color and text, so a screen can keep changing both meanwhile.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local ScreenColors = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ScreenColors"))

local HoverFlip = {}

-- How long the wipe takes, and when the words change, in seconds.
HoverFlip.TIME = 0.13
local SWAP = 0.05
-- How far the plate's edge leans, in degrees, and how far it travels to each side, in widths of the button.
local LEAN, REACH = 12, 0.75
local NAME = "Flip"
-- The attribute of a button that says it is flipped.
HoverFlip.FLIPPED = "Flipped"
-- The attribute of words that lie on a plate of their own, such as the price on a card, so they keep their color.
HoverFlip.STAYS = "Stays"
-- The tag of a button that can be pressed although it doesn't light up by itself. The others without AutoButtonColor
-- are plain rows or cover the screen, and never flip.
HoverFlip.PRESSABLE = "Pressable"

local ON, DOWN = Color3.fromHex(ScreenColors.list.on), Color3.fromHex(ScreenColors.list.dim)
local BONE, SHORT = Color3.fromHex(ScreenColors.list.bone), Color3.fromHex(ScreenColors.list.short)
local LIP = Color3.fromHex(ScreenColors.looks.Main.lip)
-- A hair off the color of dark text, so a screen that sets that color while the button is flipped is noticed.
HoverFlip.INK = Color3.fromHex(ScreenColors.list.ink):Lerp(Color3.new(1, 1, 1), 0.01)
local INK_TAG = `color="#{HoverFlip.INK:ToHex()}"`

-- A gradient that shows what is left of a hard step. Move its Offset with `wipe`.
function HoverFlip.edge(parent: GuiObject): UIGradient
	local edge = Instance.new("UIGradient")
	edge.Name = "Wipe"
	edge.Rotation = LEAN
	edge.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(0.501, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	edge.Offset = Vector2.new(-REACH, 0)
	edge.Parent = parent
	return edge
end

-- Slides the plate in or out. Players who asked for less motion see it at once.
function HoverFlip.wipe(edge: UIGradient, isOn: boolean)
	local time = if GuiService.ReducedMotionEnabled then 0 else HoverFlip.TIME
	TweenService:Create(edge, TweenInfo.new(time, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), {
		Offset = Vector2.new(if isOn then REACH else -REACH, 0),
	}):Play()
end

-- Whether pressing it does something.
local function isPressable(button: GuiButton): boolean
	return button.Active and (button.AutoButtonColor or button:HasTag(HoverFlip.PRESSABLE))
end

-- Calls back when the player gets on or off a button: with the pointer, with a controller or with a finger.
function HoverFlip.watch(button: GuiButton, onChange: (isOn: boolean) -> ())
	local isOver, isSelected, isTouched = false, false, false
	local moves: RBXScriptConnection? = nil
	local function tell()
		onChange(isOver or isSelected or isTouched)
	end
	local function leave()
		isOver = false
		if moves then
			moves:Disconnect()
			moves = nil
		end
		tell()
	end
	button.MouseEnter:Connect(function()
		if isOver or UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
			return
		end
		isOver = true
		-- A window that closes under the pointer doesn't say that the pointer left its buttons.
		moves = UserInputService.InputChanged:Connect(function(input)
			if input.UserInputType == Enum.UserInputType.MouseMovement then
				local at = Vector2.new(input.Position.X, input.Position.Y) - button.AbsolutePosition
				local size = button.AbsoluteSize
				if at.X < -1 or at.Y < -1 or at.X > size.X + 1 or at.Y > size.Y + 1 then
					leave()
				end
			end
		end)
		tell()
	end)
	button.MouseLeave:Connect(leave)
	button.SelectionGained:Connect(function()
		isSelected = true
		tell()
	end)
	button.SelectionLost:Connect(function()
		isSelected = false
		tell()
	end)
	button.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch then
			isTouched = true
			tell()
		end
	end)
	button.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch then
			isTouched = false
			tell()
		end
	end)
	button.Destroying:Connect(function()
		if moves then
			moves:Disconnect()
		end
	end)
end

-- Keeps one property dark until the returned function gives it back, with whatever the screen set meanwhile.
local function darken<T>(item: Instance, name: string, get: () -> T, set: (T) -> (), dark: (T) -> T): () -> ()
	local was: T, written: T? = get(), nil
	local function apply()
		local now = get()
		if now == written then
			return
		end
		-- The screen wrote this, also where nothing in it needs to turn dark, such as a price without a color.
		local wanted = dark(now)
		was, written = now, wanted
		if now ~= wanted then
			set(wanted)
		end
	end
	apply()
	local changes = item:GetPropertyChangedSignal(name):Connect(apply)
	return function()
		changes:Disconnect()
		set(was)
	end
end

local function ink(_: Color3): Color3
	return HoverFlip.INK
end

-- Colors inside the text, such as a crossed-out price in grey, turn dark too.
local function inkTags(text: string): string
	return (string.gsub(text, 'color="[^"]*"', INK_TAG))
end

-- Darkens everything that lies on the plate: words, and icons in the color of the words. What has a background of
-- its own, such as a tag or a picture, stays as it is.
local function darkenAll(parent: Instance, undo: { () -> () })
	for _, child in parent:GetChildren() do
		-- A card's tag lies on its picture, which doesn't flip.
		if
			not child:IsA("GuiObject")
			or child.Name == NAME
			or child.Name == "Tag"
			or child:GetAttribute(HoverFlip.STAYS)
		then
			continue
		elseif child.BackgroundTransparency < 0.5 then
			if child.BackgroundColor3 == BONE or child.Name == "Lip" then
				local color = if child.Name == "Lip" then LIP else HoverFlip.INK
				table.insert(
					undo,
					darken(child, "BackgroundColor3", function()
						return child.BackgroundColor3
					end, function(new)
						child.BackgroundColor3 = new
					end, function()
						return color
					end)
				)
				-- A key has dark letters on its white plate, so they turn white on the dark one.
				if child:IsA("TextLabel") then
					table.insert(
						undo,
						darken(child, "TextColor3", function()
							return child.TextColor3
						end, function(new)
							child.TextColor3 = new
						end, function()
							return BONE
						end)
					)
				end
			end
			continue
		elseif child:IsA("TextLabel") then
			table.insert(
				undo,
				darken(child, "TextColor3", function()
					return child.TextColor3
				end, function(new)
					child.TextColor3 = new
				end, ink)
			)
			if child.RichText then
				table.insert(
					undo,
					darken(child, "Text", function()
						return child.Text
					end, function(new)
						child.Text = new
					end, inkTags)
				)
			end
		elseif
			(child:IsA("ImageLabel") or child:IsA("ViewportFrame"))
			and (child.ImageColor3 == BONE or child.ImageColor3 == SHORT)
		then
			table.insert(
				undo,
				darken(child, "ImageColor3", function()
					return child.ImageColor3
				end, function(new)
					child.ImageColor3 = new
				end, ink)
			)
		end
		darkenAll(child, undo)
	end
end

-- Makes a button flip. `tall` is how much of it flips, in pixels from the bottom, for a card that only flips the plate
-- with its name. A button that can't be pressed stays as it is, and so does a buy button, which has a flip of its own.
function HoverFlip.add(button: TextButton, tall: number?)
	local undo: { () -> () } = {}
	local copies: { RBXScriptConnection } = {}
	local isOn, isShown, turn = false, false, 0

	local plate = Instance.new("TextLabel")
	plate.Name = NAME
	plate.BorderSizePixel = 0
	plate.BackgroundColor3 = ON
	plate.TextColor3 = HoverFlip.INK
	plate.Visible = false
	local corner = button:FindFirstChildOfClass("UICorner")
	if corner then
		corner:Clone().Parent = plate
	end
	local inner = Instance.new("UIPadding")
	inner.Parent = plate
	local edge = HoverFlip.edge(plate)
	-- Over the button's own text, and under everything on it: on the same layer, the first one in is the lowest.
	local above = button:GetChildren()
	plate.Parent = button
	for _, child in above do
		if child:IsA("GuiObject") then
			child.Parent = nil
			child.Parent = button
		end
	end

	-- The button's padding moves the plate too, so it steps back out, and its text gets the same room.
	local function fit()
		local gui = button:FindFirstAncestorWhichIsA("LayerCollector")
		local isGlobal = gui ~= nil and gui.ZIndexBehavior == Enum.ZIndexBehavior.Global
		plate.ZIndex = if isGlobal then button.ZIndex else 0
		local room = button:FindFirstChildOfClass("UIPadding")
		local left = if room then room.PaddingLeft.Offset else 0
		local right = if room then room.PaddingRight.Offset else 0
		local over = if room then room.PaddingTop.Offset else 0
		local under = if room then room.PaddingBottom.Offset else 0
		plate.AnchorPoint = Vector2.new(0, 1)
		plate.Position = UDim2.new(0, -left, 1, under)
		plate.Size = if tall then UDim2.new(1, left + right, 0, tall) else UDim2.new(1, left + right, 1, over + under)
		inner.PaddingLeft, inner.PaddingRight = UDim.new(0, left), UDim.new(0, right)
		inner.PaddingTop, inner.PaddingBottom = UDim.new(0, over), UDim.new(0, under)
	end

	local function copy()
		plate.Text = if button.RichText then inkTags(button.Text) else button.Text
		plate.RichText = button.RichText
		plate.FontFace = button.FontFace
		plate.TextSize = button.TextSize
		plate.TextScaled = button.TextScaled
		plate.TextWrapped = button.TextWrapped
		plate.TextTruncate = button.TextTruncate
		plate.TextXAlignment = button.TextXAlignment
		plate.TextYAlignment = button.TextYAlignment
	end

	local function stop()
		for _, connection in copies do
			connection:Disconnect()
		end
		table.clear(copies)
		plate.Visible = false
	end

	local function show(goal: boolean)
		if goal == isShown then
			return
		end
		isShown = goal
		turn += 1
		local this = turn
		button:SetAttribute(HoverFlip.FLIPPED, goal)
		local isStill = GuiService.ReducedMotionEnabled
		if goal then
			fit()
			copy()
			plate.BackgroundColor3 = ON
			plate.Visible = true
			if #copies == 0 then
				for _, name in { "Text", "TextSize" } do
					table.insert(copies, button:GetPropertyChangedSignal(name):Connect(copy))
				end
				local room = button:FindFirstChildOfClass("UIPadding")
				if room then
					table.insert(copies, room:GetPropertyChangedSignal("PaddingLeft"):Connect(fit))
				end
			end
		end
		HoverFlip.wipe(edge, goal)
		task.delay(if isStill then 0 else SWAP, function()
			if this ~= turn then
				return
			elseif goal then
				if #undo == 0 then
					darkenAll(button, undo)
				end
			else
				for _, giveBack in undo do
					giveBack()
				end
				table.clear(undo)
			end
		end)
		if not goal then
			task.delay(if isStill then 0 else HoverFlip.TIME, function()
				if this == turn then
					stop()
				end
			end)
		end
	end

	local function refresh()
		local look = button:GetAttribute("Look")
		show(isOn and look ~= "Off" and look ~= "Hot" and isPressable(button))
	end
	HoverFlip.watch(button, function(now)
		isOn = now
		refresh()
	end)
	button:GetAttributeChangedSignal("Look"):Connect(refresh)
	-- The plate covers the button, so it has to answer the press itself.
	button.MouseButton1Down:Connect(function()
		plate.BackgroundColor3 = DOWN
	end)
	button.MouseButton1Up:Connect(function()
		plate.BackgroundColor3 = ON
	end)
end

return HoverFlip
