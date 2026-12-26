--!strict
-- A wheel of two to eight options, for the emotes and for what you can do with a pilot you meet. From the frames in
-- docs/screens/emotes: dark wedges, the picked one white, and the world visible between them. Point with the mouse, a
-- finger or the left stick; click, let go of the finger, press A or press the option's number to take it.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local WheelShape = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WheelShape"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Wheel = {}

export type Look = "Main" | "Second" | "Leave"
-- `pad` is the controller button that does the same. Without one, the hint doesn't show on a controller.
export type Hint = { key: string, pad: Enum.KeyCode?, text: string }
export type Option = {
	label: string,
	-- A name from UiImages. Until that image is uploaded, the wedge shows only its label.
	icon: string?,
	-- Main is lit until the player points at something. Leave turns red instead of white.
	look: Look?,
	-- A few words under the name in the middle of the wheel.
	note: string?,
	-- Grey, and does nothing.
	isOff: boolean?,
	-- Fills the place of the icon with something else, such as a 3D figure.
	draw: ((slot: Frame) -> ())?,
	act: () -> (),
}

export type Wheel = {
	-- Opens the wheel, or shows new options while it is open. With an anchor, such as a pilot's head, it sits around
	-- that pilot and closes when they leave or get too far away.
	show: (options: { Option }, anchor: BasePart?) -> (),
	hide: () -> (),
	isShown: () -> boolean,
	-- Takes the option the player points at and returns true, for a key that is held and let go.
	take: () -> boolean,
}

local KEYS = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
	Enum.KeyCode.Seven,
	Enum.KeyCode.Eight,
}
-- A figure and its name sit this share of the wheel's radius higher than the middle of their wedge, because the name
-- is at the bottom, where it would touch the gap to the next wedge.
local RAISED = 0.05
-- Below this screen height the phone layout is used.
local PHONE_HEIGHT = 500
-- In pixels: the gap between wedges, the line at the outer edge, and how far the wheel stays from the screen's edge.
local GAP, EDGE_LINE, SCREEN_GAP = 5, 2, 8
-- The line with the keys at the bottom.
local HINT_BOTTOM, HINT_HEIGHT, HINT_KEY = 20, 34, 22
-- A path can be at most 100 pixels thick, so a wedge is a few arcs, one outside the other, and a straight strip along
-- each side. The strips are this thick, or this share of the wedge's depth on a big screen.
local ARC_POINTS, OVERLAP = 5, 6
local STRIP, STRIP_SHARE = 16, 0.1
-- How far below the head the middle of a pilot is, and how far away the pilot can be, in studs.
local CHEST, REACH = 2, 24
-- The buttons in the corners, in pixels.
local CORNER_GAP, CORNER_HEIGHT, MORE_WIDTH = 16, 44, 146
-- How far the stick has to be pushed to point.
local STICK_PUSH = 0.5
-- Above the weapon bar and the other things that use the number keys.
local PRIORITY = Enum.ContextActionPriority.High.Value + 1

export type Wedge = {
	paint: (fill: Color3, line: Color3) -> (),
	label: TextLabel,
	picture: ImageLabel?,
	figure: Frame?,
	option: Option,
}

-- How many wheels are open.
local openCount = 0

-- Whether a wheel is open. The world shows between its wedges, so texts behind it should hide.
function Wheel.isOpen(): boolean
	return openCount > 0
end

-- An arc around the middle of `parent`, which is `outer` away from its corner. All in real pixels: Roblox draws a Path2D
-- without the UIScale of a big screen. In Studio the wedges were two thirds of the wheel there and lay beside the figures
-- (2026-12-25).
local function arc(parent: Instance, outer: number, radius: number, from: number, to: number, thickness: number): Path2D
	local points: { Path2DControlPoint } = {}
	local step = (to - from) / (ARC_POINTS - 1)
	-- The length of the handles that makes a curve between two points follow the circle.
	local handle = 4 / 3 * math.tan(step / 4) * radius
	for index = 0, ARC_POINTS - 1 do
		local angle = from + index * step
		local along = UDim2.fromOffset(-math.sin(angle) * handle, math.cos(angle) * handle)
		local at = UDim2.fromOffset(outer + math.cos(angle) * radius, outer + math.sin(angle) * radius)
		table.insert(points, Path2DControlPoint.new(at, UDim2.new() - along, along))
	end
	local path = Instance.new("Path2D")
	path.Thickness = thickness
	path:SetControlPoints(points)
	path.Parent = parent
	return path
end

-- Draws one option in `ring`, a frame of twice the outer radius. Another screen may draw a wheel of its own with it.
function Wheel.wedge(
	ring: GuiObject,
	outer: number,
	inner: number,
	index: number,
	count: number,
	option: Option,
	isPhone: boolean
): Wedge
	local fills: { Path2D } = {}
	-- The paths are in real pixels, see `arc`.
	local scale = TvScale.now()
	local far, near, gap = outer * scale, inner * scale, GAP * scale
	local strip = math.max(STRIP * scale, (far - near) * STRIP_SHARE)
	for _, layer in WheelShape.rings(near, far, OVERLAP) do
		-- Ends under the middle of the strips, which hide its slanted ends.
		local from, to = WheelShape.span(index, count, layer.radius, gap + strip)
		table.insert(fills, arc(ring, far, layer.radius, from, to, layer.thickness))
	end
	for _, side in WheelShape.sides(index, count, near, far, gap, strip) do
		local path = Instance.new("Path2D")
		path.Thickness = strip
		path:SetControlPoints({
			Path2DControlPoint.new(UDim2.fromOffset(far + side.fromX, far + side.fromY)),
			Path2DControlPoint.new(UDim2.fromOffset(far + side.toX, far + side.toY)),
		})
		path.Parent = ring
		table.insert(fills, path)
	end
	local from, to = WheelShape.span(index, count, far, gap)
	local edge = arc(ring, far, far, from, to, EDGE_LINE * scale)
	edge.ZIndex = 2

	local x, y = WheelShape.middle(index, count, (outer + inner) / 2)
	local box = Instance.new("Frame")
	box.BackgroundTransparency = 1
	box.AnchorPoint = Vector2.new(0.5, 0.5)
	box.Position = UDim2.fromOffset(outer + x, outer + y - if option.draw then outer * RAISED else 0)
	-- As wide as the wedge is there, and a little shorter than it is deep.
	local width = math.min(2 * math.pi / count, 1.2) * (outer + inner) / 2 - GAP
	box.Size = UDim2.fromOffset(width, (outer - inner) * 0.86)
	box.ZIndex = 3
	box.Parent = ring
	local layout = Ui.list(box, if isPhone then 1 else 3)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center

	local textSize = if isPhone then 12 else 15
	local picture: ImageLabel?, figure: Frame? = nil, nil
	local image = option.icon and UiImages.icon(option.icon)
	if option.draw then
		local slot = Instance.new("Frame")
		slot.BackgroundTransparency = 1
		slot.Size = UDim2.new(1, 0, 1, -(textSize + 6))
		slot.Parent = box
		option.draw(slot)
		figure = slot
	elseif image then
		local made = Instance.new("ImageLabel")
		made.BackgroundTransparency = 1
		made.Image = image
		made.ScaleType = Enum.ScaleType.Fit
		made.Size = UDim2.fromOffset(if isPhone then 24 else 36, if isPhone then 24 else 36)
		made.Parent = box
		picture = made
	end
	local name = string.upper(option.label)
	local label = Ui.label(box, name, textSize, Ui.fonts.title)
	if not isPhone then
		KeyNames.follow(label, function()
			label.Text = if KeyNames.onKeys() then `{index}  {name}` else name
		end)
	end
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.Size = UDim2.fromScale(1, 0)
	Ui.fitText(label)
	label.LayoutOrder = 2
	return {
		label = label,
		picture = picture,
		figure = figure,
		option = option,
		paint = function(fill, line)
			for _, path in fills do
				path.Color3 = fill
			end
			edge.Color3 = line
		end,
	}
end

-- Colors a wedge: white, or red for leaving, while it is lit.
function Wheel.light(wedge: Wedge, isLit: boolean)
	local option = wedge.option
	if not isLit or option.isOff then
		wedge.paint(Ui.colors.steel, Ui.colors.line)
		wedge.label.TextColor3 = if option.isOff then Ui.colors.line else Ui.colors.bone
	elseif option.look == "Leave" then
		wedge.paint(Ui.colors.bad, Ui.colors.bad)
		wedge.label.TextColor3 = Color3.new(1, 1, 1)
	else
		wedge.paint(Ui.colors.on, Ui.colors.on)
		wedge.label.TextColor3 = Ui.colors.ink
	end
	if wedge.picture then
		wedge.picture.ImageColor3 = wedge.label.TextColor3
	end
	-- A pale figure would disappear on a white wedge.
	local view = wedge.figure and wedge.figure:FindFirstChildOfClass("ViewportFrame")
	if view then
		view.ImageColor3 = if isLit and not option.isOff then Ui.colors.raised else Color3.new(1, 1, 1)
	end
end

-- The two lines in the middle of the ring: a name, and a few words below it.
function Wheel.middle(ring: GuiObject, inner: number, isPhone: boolean): (TextLabel, TextLabel)
	local face = Instance.new("Frame")
	face.BackgroundTransparency = 1
	face.AnchorPoint = Vector2.new(0.5, 0.5)
	face.Position = UDim2.fromScale(0.5, 0.5)
	face.Size = UDim2.fromOffset(inner * 1.7, inner)
	face.ZIndex = 3
	face.Parent = ring
	Ui.list(face, 0).VerticalAlignment = Enum.VerticalAlignment.Center
	local function line(size: number, font: Font, order: number): TextLabel
		local label = Ui.label(face, "", size, font)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.Size = UDim2.fromScale(1, 0)
		Ui.fitText(label)
		label.LayoutOrder = order
		Ui.outline(label)
		return label
	end
	return line(if isPhone then 16 else 26, Ui.fonts.title, 1), line(if isPhone then 12 else 14, Ui.fonts.body, 2)
end

-- `hidden` runs each time the wheel closes, for whatever reason. The hints are a line at the bottom of the screen for
-- players with a keyboard. `more` is a button at the bottom right that closes the wheel and does something else.
function Wheel.create(setup: {
	name: string,
	hidden: (() -> ())?,
	hints: { Hint }?,
	more: { text: string, act: () -> () }?,
}): Wheel
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = setup.name
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 5
	-- Covers the screen, frees the mouse and catches every click, so one aimed at the wheel never hits something else.
	local catcher = Instance.new("TextButton")
	catcher.Text = ""
	catcher.AutoButtonColor = false
	catcher.BackgroundTransparency = 1
	catcher.Size = UDim2.fromScale(1, 1)
	catcher.Modal = true
	catcher.Visible = false
	catcher.Selectable = false
	catcher.Parent = gui
	local ring = Instance.new("Frame")
	ring.BackgroundTransparency = 1
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Parent = catcher
	local hints = Instance.new("Frame")
	hints.BorderSizePixel = 0
	hints.BackgroundColor3 = Ui.colors.steel
	hints.BackgroundTransparency = Ui.PANEL_FADE
	hints.AnchorPoint = Vector2.new(0.5, 1)
	hints.Position = UDim2.new(0.5, 0, 1, -HINT_BOTTOM)
	hints.Size = UDim2.fromOffset(0, HINT_HEIGHT)
	Ui.pad(hints, 10, 0)
	hints.Parent = catcher
	local row = Ui.list(hints, 8, true)
	row.HorizontalAlignment = Enum.HorizontalAlignment.Center
	row.VerticalAlignment = Enum.VerticalAlignment.Center
	Ui.hug(hints, row, Enum.AutomaticSize.X)
	for index, hint in setup.hints or {} do
		local key = Ui.key(hints, hint.key, HINT_KEY)
		key.LayoutOrder = index * 2 - 1
		local text = Ui.label(hints, hint.text, 16)
		text.AutomaticSize = Enum.AutomaticSize.XY
		text.Size = UDim2.new()
		text.TextWrapped = false
		text.LayoutOrder = index * 2
		KeyNames.follow(key, function()
			local pad = hint.pad
			key.Text = if pad and KeyNames.onPad() then KeyNames.pad(pad) else hint.key
			key.Visible = pad ~= nil or not KeyNames.onPad()
			text.Visible = key.Visible
		end)
	end
	local function showHints()
		hints.Visible = TvScale.size(catcher).Y >= PHONE_HEIGHT and (KeyNames.onKeys() or KeyNames.onPad())
	end
	KeyNames.follow(hints, showHints)
	local corners: { TextButton } = {}
	local function cornerButton(text: string, isTop: boolean, width: number): TextButton
		local button = Ui.button(catcher, text)
		button.AnchorPoint = Vector2.new(1, if isTop then 0 else 1)
		button.Position = UDim2.new(1, -CORNER_GAP, if isTop then 0 else 1, if isTop then CORNER_GAP else -CORNER_GAP)
		button.Size = UDim2.fromOffset(width, CORNER_HEIGHT)
		button.TextSize = Ui.text(16)
		-- The controller points with the stick instead.
		button.Selectable = false
		table.insert(corners, button)
		return button
	end
	local close = cornerButton("X", true, CORNER_HEIGHT)
	local more = setup.more and cornerButton(setup.more.text, false, MORE_WIDTH)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	local wedges: { Wedge } = {}
	local outer, inner = 0, 0
	local pointed: number? = nil
	-- Whether the click or tap that ends also started here, and not on whatever opened the wheel.
	local pressed = false
	local anchor: BasePart? = nil
	local following: RBXScriptConnection? = nil
	local faceName: TextLabel? = nil
	local faceNote: TextLabel? = nil
	local keyAction, padAction = `{setup.name}Keys`, `{setup.name}Pad`

	local function paint()
		local lit = pointed
		for index, wedge in wedges do
			if not lit and wedge.option.look == "Main" and not wedge.option.isOff then
				lit = index
			end
		end
		for index, wedge in wedges do
			Wheel.light(wedge, index == lit)
		end
		local shown = lit and wedges[lit]
		if faceName and faceNote then
			faceName.Text = if shown then string.upper(shown.option.label) else ""
			faceNote.Text = if shown then shown.option.note or "" else ""
		end
	end

	local function point(index: number?)
		if index ~= pointed then
			pointed = index
			paint()
		end
	end

	local function hide()
		if not catcher.Visible then
			return
		end
		catcher.Visible = false
		openCount -= 1
		ContextActionService:UnbindAction(keyAction)
		ContextActionService:UnbindAction(padAction)
		if following then
			following:Disconnect()
			following = nil
		end
		anchor, pointed, pressed = nil, nil, false
		-- Frees what the options drew, such as moving figures.
		wedges, faceName, faceNote = {}, nil, nil
		ring:ClearAllChildren()
		if setup.hidden then
			setup.hidden()
		end
	end

	local function doMore()
		if setup.more then
			hide()
			setup.more.act()
		end
	end

	close.Activated:Connect(hide)
	if more then
		more.Activated:Connect(doMore)
	end

	-- Whether a click or tap is meant for a button in a corner.
	local function isCorner(position: Vector3): boolean
		for _, button in corners do
			local at, size = button.AbsolutePosition, button.AbsoluteSize
			local x, y = position.X - at.X, position.Y - at.Y
			if button.Visible and x >= 0 and y >= 0 and x <= size.X and y <= size.Y then
				return true
			end
		end
		return false
	end

	-- Closes first, so an option can open something else.
	local function choose(index: number?): boolean
		local wedge = index and wedges[index]
		if not wedge or wedge.option.isOff then
			return false
		end
		hide()
		wedge.option.act()
		return true
	end

	-- The place on the screen, measured from the middle of the wheel.
	local function fromMiddle(position: Vector3): (number, number)
		local middle = ring.AbsolutePosition + ring.AbsoluteSize / 2
		local scale = TvScale.now()
		return (position.X - middle.X) / scale, (position.Y - middle.Y) / scale
	end

	local function wedgeAt(position: Vector3): number?
		local x, y = fromMiddle(position)
		return WheelShape.at(x, y, #wedges, inner)
	end

	-- Puts the wheel around its pilot, or in the middle of the screen. Returns false once the pilot is gone.
	local function place(): boolean
		local size = TvScale.size(catcher)
		local at = size / 2
		if anchor then
			local camera = workspace.CurrentCamera
			local character = Players.LocalPlayer.Character
			local root = character and character.PrimaryPart
			if not anchor:IsDescendantOf(workspace) or not camera or not root then
				return false
			elseif (root.Position - anchor.Position).Magnitude > REACH then
				return false
			end
			local spot = camera:WorldToScreenPoint(anchor.Position - Vector3.yAxis * CHEST)
			if spot.Z > 0 then
				local room = Vector2.one * (outer + SCREEN_GAP)
				at = TvScale.at(Vector2.new(spot.X, spot.Y) - catcher.AbsolutePosition):Max(room):Min(size - room)
			end
		end
		ring.Position = UDim2.fromOffset(at.X, at.Y)
		return true
	end

	local function build(options: { Option })
		ring:ClearAllChildren()
		wedges, faceName, faceNote = {}, nil, nil
		-- The short side, so the wheel fits an upright phone too.
		local short = math.min(TvScale.size(catcher).X, TvScale.size(catcher).Y)
		local isPhone = short < PHONE_HEIGHT
		showHints()
		-- Everyone else has a key to close it.
		close.Visible = isPhone and anchor == nil
		outer, inner = WheelShape.radii(short, isPhone, anchor ~= nil)
		ring.Size = UDim2.fromOffset(outer * 2, outer * 2)
		for index, option in options do
			table.insert(wedges, Wheel.wedge(ring, outer, inner, index, #options, option, isPhone))
		end
		if not anchor then
			faceName, faceNote = Wheel.middle(ring, inner, isPhone)
		end
		if pointed and pointed > #wedges then
			pointed = nil
		end
		paint()
	end

	local function onKey(_: string, state: Enum.UserInputState, input: InputObject): Enum.ContextActionResult
		local index = table.find(KEYS, input.KeyCode)
		if state == Enum.UserInputState.Begin and index then
			choose(index)
		end
		return Enum.ContextActionResult.Sink
	end

	local function onPad(_: string, state: Enum.UserInputState, input: InputObject): Enum.ContextActionResult
		if input.KeyCode == Enum.KeyCode.Thumbstick1 then
			local push = input.Position
			if push.Magnitude > STICK_PUSH then
				-- The stick's y points up, the screen's down.
				point(WheelShape.at(push.X, -push.Y, #wedges, 0))
			end
		elseif state == Enum.UserInputState.Begin then
			if input.KeyCode == Enum.KeyCode.ButtonB then
				hide()
			elseif input.KeyCode == Enum.KeyCode.ButtonY then
				doMore()
			else
				choose(pointed)
			end
		end
		return Enum.ContextActionResult.Sink
	end

	catcher.InputChanged:Connect(function(input)
		if
			input.UserInputType == Enum.UserInputType.MouseMovement
			or input.UserInputType == Enum.UserInputType.Touch
		then
			point(wedgeAt(input.Position))
		end
	end)
	catcher.InputBegan:Connect(function(input)
		if isCorner(input.Position) then
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			pressed = true
		elseif input.UserInputType == Enum.UserInputType.Touch then
			pressed = true
			point(wedgeAt(input.Position))
		end
	end)
	catcher.InputEnded:Connect(function(input)
		local kind = input.UserInputType
		if not pressed or (kind ~= Enum.UserInputType.MouseButton1 and kind ~= Enum.UserInputType.Touch) then
			return
		end
		pressed = false
		-- A click or tap next to the wheel or in its middle closes it.
		local x, y = fromMiddle(input.Position)
		if math.sqrt(x * x + y * y) > outer or not wedgeAt(input.Position) then
			hide()
		else
			choose(wedgeAt(input.Position))
		end
	end)
	catcher:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if catcher.Visible then
			local options: { Option } = {}
			for _, made in wedges do
				table.insert(options, made.option)
			end
			build(options)
		end
	end)

	return {
		show = function(options, around)
			if HangarMenu.isOpen() or Tablet.isOpen() then
				return
			end
			anchor = around
			build(options)
			if not place() then
				hide()
				ring:ClearAllChildren()
				return
			end
			if catcher.Visible then
				return
			end
			catcher.Visible = true
			openCount += 1
			ContextActionService:BindActionAtPriority(keyAction, onKey, false, PRIORITY, table.unpack(KEYS))
			ContextActionService:BindActionAtPriority(
				padAction,
				onPad,
				false,
				PRIORITY,
				Enum.KeyCode.Thumbstick1,
				Enum.KeyCode.ButtonA,
				Enum.KeyCode.ButtonB,
				Enum.KeyCode.ButtonY
			)
			following = RunService.RenderStepped:Connect(function()
				if HangarMenu.isOpen() or Tablet.isOpen() or not place() then
					hide()
				end
			end)
		end,
		hide = hide,
		isShown = function()
			return catcher.Visible
		end,
		take = function()
			return choose(pointed)
		end,
	}
end

return Wheel
