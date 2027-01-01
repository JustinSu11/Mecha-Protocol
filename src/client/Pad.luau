--!strict
-- Lets a controller use every window. While one is open, a button in it is always selected, B goes back, the bumpers
-- change its tab and the right stick scrolls it, also sideways. On foot, left on the D-pad goes to the menu buttons.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local PadPick = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PadPick"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Pad = {}

-- `head` is its heading, and `close` its close button, which a page may show outside the heading. `back` is what B does,
-- and `first` finds where a controller starts. `openedAt` counts up with every window that opens, and is nil while this
-- one is closed.
type Window = {
	frame: GuiObject,
	head: GuiObject?,
	close: GuiButton?,
	isOpen: () -> boolean,
	back: () -> (),
	first: () -> GuiObject?,
	turnTab: ((step: number) -> ())?,
	stepBack: (() -> boolean)?,
	openedAt: number?,
}

local ACTION, MENU_ACTION = "PadWindow", "PadMenu"
local PRIORITY = Enum.ContextActionPriority.High.Value + 1
-- The right stick rests inside this, and scrolls this many pixels a second at the edge.
local STICK_REST, SCROLL_SPEED = 0.2, 1400

local windows: { Window } = {}
local openCount = 0
local backs: { [GuiObject]: () -> () } = {}
local menu: { GuiButton } = {}
-- The one that opens the others, and what closes them again.
local opener: GuiButton?, closeMenu: (() -> boolean)? = nil, nil
local inMenu = false
local linked = 0
local current: Window? = nil
local last: Vector2? = nil
local scrolling, sliding = 0, 0
-- The button that was selected last, to see that it went away. Roblox then selects any other one by itself.
local held: GuiObject? = nil
-- Until when a heading's button, picked for want of another, gives way to one that shows up a moment later.
local settleUntil = 0
local SETTLE = 0.5
-- What a scene without a window selected on purpose, and until when any other selection is Roblox's own.
local kept: GuiObject? = nil
local clearUntil = 0
local CLEAR_FOR = 0.25
-- What a window keeps from the game behind it, so a trigger doesn't fire the mech's weapons.
local USED = {
	Enum.KeyCode.ButtonB,
	Enum.KeyCode.ButtonL1,
	Enum.KeyCode.ButtonR1,
	Enum.KeyCode.ButtonL2,
	Enum.KeyCode.ButtonR2,
	Enum.KeyCode.ButtonX,
	Enum.KeyCode.ButtonY,
	Enum.KeyCode.ButtonL3,
	Enum.KeyCode.Thumbstick2,
}

local function isShown(item: GuiObject): boolean
	local at: Instance? = item
	while at do
		if at:IsA("GuiObject") and not at.Visible then
			return false
		elseif at:IsA("ScreenGui") then
			return at.Enabled
		end
		at = at.Parent
	end
	return false
end

local function middle(item: GuiObject): Vector2
	return item.AbsolutePosition + item.AbsoluteSize / 2
end

-- Whether no list around it has scrolled it out of sight.
local function isInView(item: GuiObject): boolean
	local at = middle(item)
	local list = item:FindFirstAncestorWhichIsA("ScrollingFrame")
	while list do
		local past = at - list.AbsolutePosition
		if past.X < 0 or past.Y < 0 or past.X > list.AbsoluteSize.X or past.Y > list.AbsoluteSize.Y then
			return false
		end
		list = list:FindFirstAncestorWhichIsA("ScrollingFrame")
	end
	return true
end

local function choose(item: GuiObject)
	GuiService.SelectedObject = item
	held, last = item, middle(item)
end

-- Selects a button of the window: near the last one if that one just went away, or its first.
local function enter(window: Window, near: Vector2?)
	local first = window.first()
	if first and not near and isShown(first) then
		choose(first)
		return
	end
	local buttons: { GuiObject }, spots: { PadPick.Spot } = {}, {}
	for _, item in window.frame:GetDescendants() do
		if item:IsA("GuiButton") and item.Selectable and isShown(item) and isInView(item) then
			-- PadPick says how close two buttons of one line are in offsets, so a TV's bigger pixels are divided out.
			local at = TvScale.at(middle(item))
			table.insert(buttons, item)
			table.insert(spots, {
				x = at.X,
				y = at.Y,
				isHead = item == window.close or (window.head ~= nil and item:IsDescendantOf(window.head)),
			})
		end
	end
	local from = near and TvScale.at(near)
	local pick = PadPick.of(spots, if from then { x = from.X, y = from.Y } else nil)
	if pick then
		if spots[pick].isHead and buttons[pick] ~= held then
			settleUntil = os.clock() + SETTLE
		elseif not spots[pick].isHead then
			settleUntil = 0
		end
		choose(buttons[pick])
	end
end

-- Makes `run` what a button does, both when it is pressed and when a controller's B asks the window to go back.
function Pad.onBack(button: GuiButton, run: () -> ())
	backs[button] = run
	button.Activated:Connect(function()
		run()
	end)
end

local function add(window: Window)
	local frame = window.frame
	table.insert(windows, window)
	-- The stick can't leave the window for something behind it.
	frame.SelectionGroup = true
	frame.SelectionBehaviorUp = Enum.SelectionBehavior.Stop
	frame.SelectionBehaviorDown = Enum.SelectionBehavior.Stop
	frame.SelectionBehaviorLeft = Enum.SelectionBehavior.Stop
	frame.SelectionBehaviorRight = Enum.SelectionBehavior.Stop
	frame.Destroying:Connect(function()
		local at = table.find(windows, window)
		if at then
			table.remove(windows, at)
		end
	end)
end

-- Watches a window: whenever it is visible, a controller is inside it. `close` is the button given to `onBack`.
function Pad.watch(frame: GuiObject, head: GuiObject?, close: GuiButton, first: GuiButton?)
	add({
		frame = frame,
		head = head,
		close = close,
		isOpen = function()
			return isShown(frame)
		end,
		back = function()
			local run = backs[close]
			if run then
				run()
			end
		end,
		first = function()
			return first
		end,
	})
	frame.Destroying:Connect(function()
		backs[close] = nil
	end)
end

-- Watches a part of the screen that is only sometimes a window, such as the builder's lists. `first` finds the button a
-- controller starts on, or nothing for the top left one.
function Pad.panel(frame: GuiObject, isOpen: () -> boolean, back: () -> (), first: () -> GuiObject?)
	add({
		frame = frame,
		isOpen = function()
			return isShown(frame) and isOpen()
		end,
		back = back,
		first = first,
	})
end

-- Moves the selection of a controller or a keyboard to the button a page starts on. A screen calls it when it changes the
-- page, or a controller gets the button nearest to the one that just went away.
function Pad.select(button: GuiObject)
	if (GuiService.SelectedObject or KeyNames.onPad()) and isShown(button) then
		settleUntil = 0
		choose(button)
	end
end

-- Selects the one button of a scene that is no window, and keeps it when a window closes behind it.
function Pad.keep(button: GuiButton)
	kept = button
	GuiService.SelectedObject = button
end

-- What the bumpers do in a watched window: `turnTab` gets -1 or 1.
function Pad.tabs(frame: GuiObject, turnTab: (step: number) -> ())
	for _, window in windows do
		if window.frame == frame then
			window.turnTab = turnTab
		end
	end
end

-- Where a controller starts in a watched window, each time it opens or changes its tab. Without it, or while `first`
-- finds nothing, that is the top left button.
function Pad.first(frame: GuiObject, first: () -> GuiObject?)
	for _, window in windows do
		if window.frame == frame then
			window.first = first
		end
	end
end

-- For a watched window with pages inside: `stepBack` leaves the page that is open and returns true, or returns false
-- on the first page, where B closes the window.
function Pad.steps(frame: GuiObject, stepBack: () -> boolean)
	for _, window in windows do
		if window.frame == frame then
			window.stepBack = stepBack
		end
	end
end

-- Adds a button to the ones that left on the D-pad reaches on foot. With `close` it is the one that opens the others, so
-- a controller starts on it. B then runs `close` first, which says whether the menu was open.
function Pad.addMenu(button: GuiButton, close: (() -> boolean)?)
	table.insert(menu, button)
	if close then
		opener, closeMenu = button, close
	end
	button.Destroying:Connect(function()
		local at = table.find(menu, button)
		if at then
			table.remove(menu, at)
		end
	end)
end

local function shownMenu(): { GuiButton }
	local shown: { GuiButton } = {}
	for _, button in menu do
		if isShown(button) and button.AbsoluteSize.X > 0 then
			table.insert(shown, button)
		end
	end
	-- The column at the left from the top down, then the ones at the right.
	table.sort(shown, function(a: GuiButton, b: GuiButton): boolean
		local from, to = a.AbsolutePosition, b.AbsolutePosition
		return if math.abs(from.X - to.X) > a.AbsoluteSize.X / 2 then from.X < to.X else from.Y < to.Y
	end)
	return shown
end

local function leaveMenu()
	inMenu = false
	ContextActionService:UnbindAction(MENU_ACTION .. "Back")
	local selected = GuiService.SelectedObject
	if selected and selected:IsA("GuiButton") and table.find(menu, selected) then
		GuiService.SelectedObject = nil
	end
end

-- The buttons are in screens of their own, so each one is told its neighbors.
local function link(shown: { GuiButton })
	linked = #shown
	local boxes: { PadPick.Box } = {}
	for _, button in shown do
		table.insert(boxes, { x = button.AbsolutePosition.X, y = middle(button).Y, width = button.AbsoluteSize.X })
	end
	for at, button in shown do
		button.NextSelectionUp = shown[PadPick.below(boxes, at, -1)]
		button.NextSelectionDown = shown[PadPick.below(boxes, at, 1)]
		-- Left doesn't go round the end: from the left edge it would jump to FIGHT, and A would queue by accident.
		local left = PadPick.beside(boxes, at, -1)
		button.NextSelectionLeft = if boxes[left].x < boxes[at].x then shown[left] else button
		button.NextSelectionRight = shown[PadPick.beside(boxes, at, 1)]
	end
end

local function enterMenu(): boolean
	local shown = shownMenu()
	if current or #shown == 0 then
		return false
	end
	link(shown)
	choose(if opener and table.find(shown, opener) then opener else shown[1])
	inMenu = true
	ContextActionService:BindActionAtPriority(MENU_ACTION .. "Back", function(_, state)
		if state == Enum.UserInputState.Begin then
			if opener and closeMenu and closeMenu() then
				choose(opener)
			else
				leaveMenu()
			end
		end
		return Enum.ContextActionResult.Sink
	end, false, PRIORITY, Enum.KeyCode.ButtonB)
	return true
end

-- Takes a controller that is on one of these buttons to another one, such as the first of a menu that just opened.
function Pad.toMenu(button: GuiButton)
	if inMenu then
		choose(button)
	end
end

local function onPad(_: string, state: Enum.UserInputState, input: InputObject): Enum.ContextActionResult
	local window, key = current, input.KeyCode
	if key == Enum.KeyCode.Thumbstick2 then
		local function push(axis: number): number
			return if state ~= Enum.UserInputState.End and math.abs(axis) > STICK_REST then axis else 0
		end
		scrolling, sliding = -push(input.Position.Y), push(input.Position.X)
	elseif window and state == Enum.UserInputState.Begin then
		local turnTab = window.turnTab
		if key == Enum.KeyCode.ButtonB then
			local stepBack = window.stepBack
			if not (stepBack and stepBack()) then
				window.back()
			end
		elseif turnTab and key == Enum.KeyCode.ButtonL1 then
			turnTab(-1)
			-- The new tab starts on its own first button.
			last, held, GuiService.SelectedObject = nil, nil, nil
		elseif turnTab and key == Enum.KeyCode.ButtonR1 then
			turnTab(1)
			last, held, GuiService.SelectedObject = nil, nil, nil
		end
	end
	return Enum.ContextActionResult.Sink
end

-- The list the right stick moves up and down, or sideways: the one around the selected button, or the biggest one in the
-- window. The heading's row of tabs never slides, because the bumpers turn those.
local function listOf(window: Window, isSideways: boolean): ScrollingFrame?
	local function fits(list: ScrollingFrame): boolean
		if (list.ScrollingDirection == Enum.ScrollingDirection.X) ~= isSideways then
			return false
		end
		return not (isSideways and window.head ~= nil and list:IsDescendantOf(window.head))
	end
	local selected = GuiService.SelectedObject
	local around = if selected then selected:FindFirstAncestorOfClass("ScrollingFrame") else nil
	if around and fits(around) and around:IsDescendantOf(window.frame) then
		return around
	end
	local biggest: ScrollingFrame? = nil
	for _, item in window.frame:GetDescendants() do
		if item:IsA("ScrollingFrame") and fits(item) and isShown(item) then
			if not biggest or item.AbsoluteSize.Y > biggest.AbsoluteSize.Y then
				biggest = item
			end
		end
	end
	return biggest
end

local function step(seconds: number)
	-- The window opened last is in front.
	local open: Window?, latest = nil, 0
	for _, window in windows do
		local at: number? = nil
		if window.isOpen() then
			at = window.openedAt
			if not at then
				openCount += 1
				at = openCount
			end
		end
		window.openedAt = at
		if at and at > latest and KeyNames.onPad() then
			open, latest = window, at
		end
	end
	if open ~= current then
		local before = current
		current, last, held, scrolling, sliding = open, nil, nil, 0, 0
		if inMenu then
			leaveMenu()
		end
		if open and not before then
			ContextActionService:BindActionAtPriority(ACTION, onPad, false, PRIORITY, table.unpack(USED))
		elseif not open then
			ContextActionService:UnbindAction(ACTION)
			clearUntil = os.clock() + CLEAR_FOR
		end
	end
	-- With a button selected, the stick would move from button to button instead of walking.
	if not open and not inMenu and os.clock() < clearUntil and GuiService.SelectedObject ~= kept then
		GuiService.SelectedObject = nil
	end
	if inMenu then
		local selected = GuiService.SelectedObject
		if not KeyNames.onPad() or not selected or not isShown(selected) then
			leaveMenu()
		end
	end
	-- View selects one of them too, also in a mech, which has other ones. More of them show once a folded menu opens.
	local picked = GuiService.SelectedObject
	if picked and picked:IsA("GuiButton") and table.find(menu, picked) then
		local shown = shownMenu()
		if #shown ~= linked then
			link(shown)
		end
	else
		linked = 0
	end
	if not open or GuiService.MenuIsOpen or UserInputService:GetFocusedTextBox() then
		return
	end
	local selected = GuiService.SelectedObject
	local isGone = held ~= nil and not isShown(held)
	local isSettling = selected == held and os.clock() < settleUntil
	if selected and not isGone and not isSettling and selected:IsDescendantOf(open.frame) and isShown(selected) then
		held, last = selected, middle(selected)
	else
		enter(open, last)
	end
	-- A list scrolls in real pixels, so a TV needs more of them for the same speed.
	local far = SCROLL_SPEED * TvScale.now() * seconds
	if scrolling ~= 0 then
		local list = listOf(open, false)
		if list then
			list.CanvasPosition += Vector2.new(0, scrolling * far)
		end
	end
	if sliding ~= 0 then
		local list = listOf(open, true)
		if list then
			list.CanvasPosition += Vector2.new(sliding * far, 0)
		end
	end
end

function Pad.start()
	RunService.Heartbeat:Connect(step)
	-- In a mech the D-pad switches weapons, so this passes the button on when no menu button shows.
	ContextActionService:BindAction(MENU_ACTION, function(_, state)
		if state == Enum.UserInputState.Begin and not inMenu and enterMenu() then
			return Enum.ContextActionResult.Sink
		end
		return Enum.ContextActionResult.Pass
	end, false, Enum.KeyCode.DPadLeft)
end

return Pad
