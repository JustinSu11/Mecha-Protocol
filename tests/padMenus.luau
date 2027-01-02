-- A player with only a controller can use every window: opening one lands on a button in it, B goes back, the bumpers
-- change the tab, a list that is drawn again keeps their place, and closing it gives the controller back to the game.
-- The real Pad module runs here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local task = require("@lune/task")
local roblox = require("@lune/roblox")
local PadPick = require("../src/shared/PadPick")

local Enum, Vector2 = roblox.Enum, roblox.Vector2

-- Which button: the top left one, never the X in the heading, and the nearest when the picked one went away.
local spots = {
	{ x = 700, y = 20, isHead = true },
	{ x = 300, y = 104, isHead = false },
	{ x = 100, y = 100, isHead = false },
	{ x = 100, y = 300, isHead = false },
}
assert(PadPick.of(spots) == 3, "a window doesn't start on its first button")
assert(PadPick.of(spots, { x = 110, y = 290 }) == 4, "a list that is drawn again loses the player's place")
assert(PadPick.of({ spots[1] }) == 1, "a window with only an X can't be closed")
assert(PadPick.of({}) == nil, "an empty window has a button")
assert(PadPick.step(1, -1, 6) == 6 and PadPick.step(6, 1, 6) == 1, "the bumpers stop at the ends")
-- SOLO and TEAMS stand side by side over FIGHT, which is as wide as both. Down goes from either one to FIGHT. In Studio on
-- 2027-01-02 it did nothing on TEAMS.
local modes =
	{ { x = 735, y = 828, width = 220 }, { x = 964, y = 828, width = 220 }, { x = 735, y = 923, width = 450 } }
assert(PadPick.below(modes, 1, 1) == 3, "down from SOLO isn't FIGHT")
assert(PadPick.below(modes, 2, 1) == 3, "down from TEAMS isn't FIGHT")
assert(PadPick.below(modes, 3, -1) == 1, "up from FIGHT isn't the mode")

-- A stand-in for what Pad reads of an instance.
local KINDS = {
	Button = { GuiObject = true, GuiButton = true },
	Frame = { GuiObject = true },
	Gui = { ScreenGui = true },
	List = { GuiObject = true, ScrollingFrame = true },
}
local function make(kind: string, parent: any, x: number?, y: number?): any
	local item: any = {
		Visible = true,
		Enabled = true,
		Selectable = true,
		Parent = parent,
		AbsolutePosition = Vector2.new(x or 0, y or 0),
		AbsoluteSize = Vector2.new(100, 40),
		children = {},
		presses = {},
		Destroying = { Connect = function() end },
	}
	item.Activated = {
		Connect = function(_, run)
			table.insert(item.presses, run)
		end,
	}
	function item.IsA(_, name: string)
		return KINDS[kind][name] == true
	end
	function item.GetDescendants()
		local all = {}
		for _, child in item.children do
			table.insert(all, child)
			for _, below in child:GetDescendants() do
				table.insert(all, below)
			end
		end
		return all
	end
	function item.IsDescendantOf(_, other)
		local at = item.Parent
		while at do
			if at == other then
				return true
			end
			at = at.Parent
		end
		return false
	end
	function item.FindFirstAncestorWhichIsA()
		return nil
	end
	function item.FindFirstAncestorOfClass(_, name: string): any
		local at = item.Parent
		while at do
			if at:IsA(name) then
				return at
			end
			at = at.Parent
		end
		return nil
	end
	if parent then
		table.insert(parent.children, item)
	end
	return item
end

local GuiService: any = { MenuIsOpen = false }
local bound: { [string]: { run: any, keys: { any } } } = {}
local beat: (number) -> ()
local onPad = true
-- How much bigger the screens are drawn, as on a TV.
local tvScale = 1
local services: { [string]: any } = {
	GuiService = GuiService,
	ContextActionService = {
		BindAction = function(_, name, run, _, ...)
			bound[name] = { run = run, keys = { ... } }
		end,
		BindActionAtPriority = function(_, name, run, _, _, ...)
			bound[name] = { run = run, keys = { ... } }
		end,
		UnbindAction = function(_, name)
			bound[name] = nil
		end,
	},
	RunService = {
		Heartbeat = {
			Connect = function(_, run)
				beat = run
			end,
		},
	},
	UserInputService = {
		GetFocusedTextBox = function()
			return nil
		end,
	},
	ReplicatedStorage = {
		WaitForChild = function(self, name)
			return if name == "Shared" then self else name
		end,
	},
}
local Pad = luau.load(luau.compile(fs.readFile("src/client/Pad.luau")), {
	debugName = "Pad",
	environment = {
		Enum = Enum,
		Vector2 = Vector2,
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			return if name == "PadPick"
				then PadPick
				elseif name == "TvScale" then {
					at = function(point)
						return point / tvScale
					end,
					now = function()
						return tvScale
					end,
				}
				else {
					onPad = function()
						return onPad
					end,
				}
		end,
	},
})()
Pad.start()

local function press(key: any)
	-- The newest action that has the button gets it, as in Roblox.
	for _, name in { "PadWindow", "PadMenuBack", "PadMenu" } do
		local action = bound[name]
		if action and table.find(action.keys, key) then
			action.run(name, Enum.UserInputState.Begin, { KeyCode = key })
			return
		end
	end
end

local function window(): any
	local gui = make("Gui")
	local frame = make("Frame", gui)
	frame.Visible = false
	local head = make("Frame", frame)
	local close = make("Button", head, 700, 0)
	Pad.onBack(close, function()
		frame.Visible = false
	end)
	Pad.watch(frame, head, close)
	return { frame = frame, close = close, first = make("Button", frame, 0, 100), low = make("Button", frame, 0, 300) }
end
local shop, reveal = window(), window()

beat(0.02)
assert(GuiService.SelectedObject == nil, "a button is selected with no window open")
shop.frame.Visible = true
beat(0.02)
assert(GuiService.SelectedObject == shop.first, "opening a window doesn't select its first button")
assert(table.find(bound.PadWindow.keys, Enum.KeyCode.ButtonR2), "the trigger fires the mech through a window")
assert(not table.find(bound.PadWindow.keys, Enum.KeyCode.ButtonA), "A no longer presses the selected button")

-- The list is drawn again: the picked button goes, and another one takes its place.
GuiService.SelectedObject = shop.low
beat(0.02)
shop.low.Visible = false
local again = make("Button", shop.frame, 0, 300)
GuiService.SelectedObject = nil
beat(0.02)
assert(GuiService.SelectedObject == again, "a list that is drawn again jumps back to its top")

-- The bumpers.
local turned = 0
Pad.tabs(shop.frame, function(step)
	turned += step
end)
press(Enum.KeyCode.ButtonR1)
assert(turned == 1, "the right bumper doesn't go to the next tab")
press(Enum.KeyCode.ButtonL1)
assert(turned == 0, "the left bumper doesn't go to the tab before")

-- A window can say where each of its tabs starts, and it starts at the top left again once it says nothing.
local start: any = shop.low
shop.low.Visible = true
Pad.first(shop.frame, function()
	return start
end)
press(Enum.KeyCode.ButtonR1)
beat(0.02)
assert(GuiService.SelectedObject == shop.low, "a tab doesn't start on the button the window named")
start = nil
press(Enum.KeyCode.ButtonL1)
beat(0.02)
assert(GuiService.SelectedObject == shop.first, "a tab without a named button doesn't start at the top left")

-- On a page inside a window B goes back to the page before, and from there it closes the window.
local isDeeper = true
Pad.steps(shop.frame, function()
	local went = isDeeper
	isDeeper = false
	return went
end)
press(Enum.KeyCode.ButtonB)
beat(0.02)
assert(shop.frame.Visible and not isDeeper, "B on a page inside a window closes the whole window")
press(Enum.KeyCode.ButtonB)
beat(0.02)
assert(not shop.frame.Visible, "B on a window's first page doesn't close it")
shop.frame.Visible = true
beat(0.02)

-- A window in front of another gets the controller, although it was made before or after.
reveal.frame.Visible = true
beat(0.02)
assert(GuiService.SelectedObject == reveal.first, "the window opened last doesn't get the controller")
press(Enum.KeyCode.ButtonB)
assert(not reveal.frame.Visible and shop.frame.Visible, "B doesn't close the window in front")
beat(0.02)
assert(GuiService.SelectedObject:IsDescendantOf(shop.frame), "the window behind doesn't get the controller back")
press(Enum.KeyCode.ButtonB)
beat(0.02)
assert(not shop.frame.Visible, "B doesn't close the window")
assert(GuiService.SelectedObject == nil and bound.PadWindow == nil, "a closed window keeps the controller")

-- Roblox selects another button by itself when the selected one goes away, here one of the menu's. After closing a
-- window that has to end, or the stick moves the selection and the player can't walk.
local edge = make("Button", make("Gui"), 10, 400)
shop.frame.Visible = true
beat(0.02)
press(Enum.KeyCode.ButtonB)
GuiService.SelectedObject = edge
beat(0.02)
assert(GuiService.SelectedObject == nil, "after B closes a window the player can't walk")
GuiService.SelectedObject = edge
beat(0.02)
assert(GuiService.SelectedObject == nil, "a selection that Roblox makes a moment later stays")
-- A crate that opens then keeps the button that skips it.
Pad.keep(edge)
beat(0.02)
assert(GuiService.SelectedObject == edge, "a crate can't be skipped after the shop closes")
GuiService.SelectedObject = nil

-- The same inside a window: another tab starts on its first button, not on whatever Roblox picked.
Pad.tabs(shop.frame, function()
	shop.first.Visible = false
end)
local card = make("Button", shop.frame, 0, 50)
shop.frame.Visible = true
beat(0.02)
GuiService.SelectedObject = shop.first
beat(0.02)
press(Enum.KeyCode.ButtonR1)
beat(0.02)
assert(GuiService.SelectedObject == card, "another tab doesn't start on its first button")
shop.frame.Visible = false
beat(0.02)

-- A crate's page shows its OPEN button a moment after the card that led there is gone. BACK doesn't keep the selection.
local page = window()
page.close.Parent = page.frame -- a page shows BACK below, outside the heading
page.first.Visible, page.low.Visible = false, false
page.frame.Visible = true
beat(0.02)
assert(GuiService.SelectedObject == page.close, "a window with only its close button selects nothing")
page.first.Visible = true
beat(0.02)
assert(GuiService.SelectedObject == page.first, "a page that fills a moment later stays on BACK")
page.frame.Visible = false
beat(0.02)

-- A crate's card goes away for its page, and the page starts on OPEN. The kinds of part are nearer to where the card was.
local crates = window()
local crateCard, kindButton, openButton =
	make("Button", crates.frame, 0, 500), make("Button", crates.frame, 0, 480), make("Button", crates.frame, 900, 700)
kindButton.Visible, openButton.Visible = false, false
crates.frame.Visible = true
beat(0.02)
GuiService.SelectedObject = crateCard
beat(0.02)
crateCard.Visible, kindButton.Visible, openButton.Visible = false, true, true
Pad.select(openButton)
beat(0.02)
assert(GuiService.SelectedObject == openButton, "a crate's page doesn't start on OPEN")
-- Roblox can have dropped the selection by then, and a button that isn't there can't get it.
openButton.Visible = false
GuiService.SelectedObject = nil
Pad.select(openButton)
beat(0.02)
assert(GuiService.SelectedObject == kindButton, "a hidden button gets the controller")
openButton.Visible = true
GuiService.SelectedObject = nil
Pad.select(openButton)
assert(GuiService.SelectedObject == openButton, "a controller whose button went away doesn't get the page's first one")
crates.frame.Visible = false
beat(0.02)
-- With a mouse nothing gets selected.
onPad = false
crates.frame.Visible = true
GuiService.SelectedObject = nil
Pad.select(openButton)
assert(GuiService.SelectedObject == nil, "a mouse player gets a selected button")
crates.frame.Visible = false
onPad = true
beat(0.02)

-- The menu buttons at the edge: left on the D-pad goes there, B goes back to walking.
local edgeGui, otherGui = make("Gui"), make("Gui")
local lower, upper = make("Button", edgeGui, 10, 200), make("Button", otherGui, 10, 150)
Pad.addMenu(lower)
Pad.addMenu(upper)
press(Enum.KeyCode.DPadLeft)
assert(GuiService.SelectedObject == upper, "left on the D-pad doesn't go to the first menu button")
assert(upper.NextSelectionDown == lower and lower.NextSelectionUp == upper, "the menu buttons aren't joined")
press(Enum.KeyCode.ButtonB)
assert(GuiService.SelectedObject == nil, "B doesn't leave the menu buttons")
lower.Visible, upper.Visible = false, false

-- The three buttons at the left edge and the menu's grid beside them, as on a PC. The controller starts on the menu's
-- button, goes up to the shop and down to the settings, and from the open menu B goes back to that button first.
local function edgeButton(x: number, y: number, wide: number): any
	local button = make("Button", make("Gui"), x, y)
	button.AbsoluteSize = Vector2.new(wide, 40)
	return button
end
local shopEdge, menuEdge, settingsEdge = edgeButton(16, 296, 168), edgeButton(16, 340, 168), edgeButton(16, 384, 168)
local grid = {
	edgeButton(198, 296, 168),
	edgeButton(371, 296, 168),
	edgeButton(198, 340, 168),
	edgeButton(371, 340, 168),
	edgeButton(198, 384, 168),
}
local isUnfolded = false
local function unfold(isOpen: boolean)
	isUnfolded = isOpen
	for _, button in grid do
		button.Visible = isOpen
	end
end
unfold(false)
for _, button in { settingsEdge, shopEdge, table.unpack(grid) } :: { any } do
	Pad.addMenu(button)
end
Pad.addMenu(menuEdge, function()
	local was = isUnfolded
	unfold(false)
	return was
end)
-- FIGHT stands at the bottom middle. From the left edge there is nothing further left, so the pick stays: it jumped to
-- FIGHT, and the next A queued a match.
local fight = edgeButton(560, 640, 260)
Pad.addMenu(fight)
press(Enum.KeyCode.DPadLeft)
assert(GuiService.SelectedObject == menuEdge, "left on the D-pad doesn't go to the menu's button")
for _, button in { shopEdge, menuEdge, settingsEdge } do
	assert(button.NextSelectionLeft == button, "left from the left edge goes somewhere else")
end
assert(fight.NextSelectionLeft == settingsEdge, "left from FIGHT doesn't go to the left edge")
assert(menuEdge.NextSelectionUp == shopEdge, "up from the menu isn't the shop")
assert(menuEdge.NextSelectionDown == settingsEdge, "down from the menu isn't the settings")
unfold(true)
Pad.toMenu(grid[1])
beat(0.02)
assert(GuiService.SelectedObject == grid[1], "the open menu doesn't take the controller")
assert(grid[1].NextSelectionRight == grid[2] and grid[1].NextSelectionDown == grid[3], "the grid isn't joined")
assert(
	grid[4].NextSelectionLeft == grid[3] and grid[3].NextSelectionLeft == menuEdge,
	"left doesn't lead out of the grid"
)
assert(menuEdge.NextSelectionRight == grid[3], "right from the menu's button isn't the grid")
press(Enum.KeyCode.ButtonB)
assert(not isUnfolded and GuiService.SelectedObject == menuEdge, "B doesn't close the open menu first")
press(Enum.KeyCode.ButtonB)
assert(GuiService.SelectedObject == nil, "B doesn't leave the menu's button")
Pad.toMenu(grid[1])
assert(GuiService.SelectedObject == nil, "a finger on the menu gives a controller's selection")
beat(0.02)
-- In a mech MENU and SETTINGS are gone and leaving is above the shop. There View selects the shop, and the D-pad goes on
-- from it.
local leaveEdge, inviteEdge = edgeButton(16, 252, 168), edgeButton(16, 340, 168)
for _, button in { leaveEdge, inviteEdge } do
	Pad.addMenu(button)
end
menuEdge.Visible, settingsEdge.Visible = false, false
-- For a moment after a window closes nothing can be selected.
task.wait(0.3)
GuiService.SelectedObject = shopEdge
beat(0.02)
assert(shopEdge.NextSelectionDown == inviteEdge, "down from the shop goes to a menu that a mech doesn't have")
assert(shopEdge.NextSelectionUp == leaveEdge, "up from the shop isn't leaving")
GuiService.SelectedObject = nil
beat(0.02)
leaveEdge.Visible, inviteEdge.Visible = false, false
for _, button in { settingsEdge, shopEdge, menuEdge, fight } do
	button.Visible = false
end

-- The builder's screen is only a window while its lists are out. B puts them away, and the triggers build again.
local builderGui = make("Gui")
local builder = make("Frame", builderGui)
local bar, card = make("Button", builder, 0, 0), make("Button", builder, 200, 200)
local isOut = false
Pad.panel(builder, function()
	return isOut
end, function()
	isOut = false
end, function()
	return card
end)
beat(0.02)
assert(bound.PadWindow == nil and GuiService.SelectedObject == nil, "the lists keep the controller while they are away")
isOut = true
beat(0.02)
assert(GuiService.SelectedObject == card and bar.Visible, "the part list doesn't start on a part")
press(Enum.KeyCode.ButtonB)
beat(0.02)
assert(not isOut and bound.PadWindow == nil, "B doesn't put the lists away")

-- A TV draws everything bigger, so two buttons on one line are further apart in pixels there.
tvScale = 3
local bigGui = make("Gui")
local big = make("Frame", bigGui)
Pad.watch(big, nil, make("Button", big, 700, 0))
big.GetDescendants()[1].Visible = false
make("Button", big, 300, 100)
local leftmost = make("Button", big, 0, 130)
beat(0.02)
assert(GuiService.SelectedObject == leftmost, "on a TV a window doesn't start at the left of its first line")
big.Visible = false
beat(0.02)
tvScale = 1

-- With a mouse nothing gets selected.
onPad = false
shop.frame.Visible = true
beat(0.02)
assert(GuiService.SelectedObject == nil, "a mouse player gets a selected button")

-- The right stick scrolls: up and down the list, and sideways a row such as the season's levels. The heading's row of
-- tabs stays, because the bumpers turn those.
onPad = true
for _, open in { shop, page } do
	open.frame.Visible = false
end
beat(0.02)
local function list(parent: any, direction: any, height: number): any
	local made = make("List", parent)
	made.ScrollingDirection, made.CanvasPosition = direction, Vector2.zero
	made.AbsoluteSize = Vector2.new(800, height)
	return made
end
local season = window()
local heading = season.close.Parent
local tabs = list(heading, Enum.ScrollingDirection.X, 50)
local tab = make("Button", tabs, 10, 0)
local rows = list(season.frame, Enum.ScrollingDirection.Y, 500)
local levels = list(rows, Enum.ScrollingDirection.X, 300)
season.frame.Visible = true
beat(0.02)
local function push(x: number, y: number)
	bound.PadWindow.run("PadWindow", Enum.UserInputState.Change, {
		KeyCode = Enum.KeyCode.Thumbstick2,
		Position = Vector2.new(x, y),
	})
	beat(0.1)
end
for _, selected in { season.first, tab } do
	GuiService.SelectedObject = selected
	levels.CanvasPosition, rows.CanvasPosition = Vector2.zero, Vector2.zero
	push(1, 0)
	assert(levels.CanvasPosition.X > 0, "the right stick doesn't scroll the season's levels sideways")
	assert(rows.CanvasPosition == Vector2.zero and tabs.CanvasPosition == Vector2.zero, "sideways moved another list")
	push(-1, 0)
	assert(levels.CanvasPosition.X == 0, "the right stick doesn't scroll back")
	push(0, -1)
	assert(rows.CanvasPosition.Y > 0 and rows.CanvasPosition.X == 0, "down doesn't scroll the list")
	assert(levels.CanvasPosition == Vector2.zero and tabs.CanvasPosition == Vector2.zero, "down moved a sideways list")
	-- A list scrolls in real pixels, and a TV draws everything bigger.
	local before, normal = rows.CanvasPosition.Y, tvScale
	tvScale = 2 * normal
	rows.CanvasPosition = Vector2.zero
	push(0, -1)
	assert(math.abs(rows.CanvasPosition.Y - 2 * before) < 1, "a list scrolls slower on a TV")
	tvScale = normal
end
-- A resting stick that sits a little off moves nothing.
levels.CanvasPosition, rows.CanvasPosition = Vector2.zero, Vector2.zero
push(0.1, 0.1)
assert(levels.CanvasPosition == Vector2.zero and rows.CanvasPosition == Vector2.zero, "a resting stick scrolls")
season.frame.Visible = false
beat(0.02)

-- Every window answers B: its close button goes through Pad.
for _, name in fs.readDir("src/client") do
	local source = fs.readFile(`src/client/{name}`)
	if string.find(source, "HangarMenu.create(", 1, true) and name ~= "HangarMenu.luau" then
		local answers = string.find(source, "Pad.onBack(menu.close", 1, true)
		-- Invite has no window of its own: its button opens Roblox's.
		assert(answers or name == "InviteButton.luau", `B does nothing in {name}`)
	end
	for list in string.gmatch(source, 'local (%w+) = Instance%.new%("ScrollingFrame"%)') do
		assert(
			string.find(source, `{list}.Selectable = `, 1, true),
			`a controller stops on the list "{list}" of {name} instead of its buttons`
		)
	end
end

print("ok: a controller can use the windows")
