--!strict
-- The second tab under Awards: the twelve borders with their level and title, the player's own lit, the ones they lack
-- dimmed, and the stars after the last. Built to frame 17. AchievementScreen opens it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local LevelShow = require(Shared:WaitForChild("LevelShow"))
local Levels = require(Shared:WaitForChild("Levels"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LevelBadge = require(script.Parent:WaitForChild("LevelBadge"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local BordersPage = {}

local TABS = { "Achievements", "Borders" }
-- The room between the window's name and its tabs, and what the close button takes at the right.
local TITLE_GAP, CLOSE_WIDTH = Ui.pick(16, 10), 60
local pick = Ui.pick
local SIDE, TOP, ROOM, GAP = pick(16, 8), pick(70, 8), pick(20, 8), pick(22, 6)
local BADGE, STAR_BADGE = pick(98, 50), pick(98, 42)
local NAME, TEXT, FOOT = pick(14, 11), pick(16, 11), pick(18, 12)
-- A title gets two lines below its badge.
local NAME_TALL = 2 * Ui.text(NAME, NAME)
-- The levels past the last border that the page shows with their stars.
local STAR_EXAMPLES =
	{ { level = 130, words = "Level 130, one star" }, { level = 160, words = "Level 160, four stars" } }

-- The tabs in the heading of a window under Awards, after its name. `go` opens the other one. They shrink until both
-- show, and on a window too narrow for that the name makes room.
function BordersPage.tabs(menu: HangarMenu.Menu, picked: string, go: () -> ())
	local window = menu.window
	local title = window.title
	title.Text = "Awards"
	local tabs = Ui.tabs(window.header, TABS)
	local row = window.header:FindFirstChild("Tabs")
	for name, tab in tabs do
		Ui.pickTab(tab, name == picked)
		if name ~= picked then
			tab.Activated:Connect(function()
				go()
			end)
		end
	end
	local named = Ui.textWidth(string.upper(title.Text), title.FontFace, title.TextSize) or title.TextSize * 4
	local function place()
		if not row or not row:IsA("ScrollingFrame") then
			return
		end
		local left = title.Position.X.Offset
		local beside = TvScale.size(window.frame).X - left - CLOSE_WIDTH
		local isNamed = beside - named - TITLE_GAP >= Ui.leastTabs(TABS)
		title.Visible = isNamed
		if isNamed then
			left += named + TITLE_GAP
			beside -= named + TITLE_GAP
		end
		row.Position = UDim2.fromOffset(left, 0)
		row.Size = UDim2.fromOffset(beside, Ui.HEADER_HEIGHT - 2)
		Ui.fitTabs(tabs, beside)
	end
	title:GetPropertyChangedSignal("Position"):Connect(place)
	window.frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
	-- The bumpers turn them. There are two, so either way leads to the other.
	Pad.tabs(window.frame, function(step)
		if TABS[PadPick.step(table.find(TABS, picked) or 1, step, #TABS)] ~= picked then
			go()
		end
	end)
end

local function words(parent: Instance, text: string, size: number, font: Font, color: Color3): TextLabel
	local label = Ui.label(parent, text, size, font)
	label.TextSize = Ui.text(size, size)
	label.TextColor3 = color
	return label
end

export type Page = { open: () -> (), update: () -> () }

-- `back` opens the achievements again.
function BordersPage.create(back: () -> ()): Page
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Borders", 0, true, true)
	-- The Awards button opens the achievements, and their tab leads here.
	menu.toggle:Destroy()
	menu.panel.Visible = false
	BordersPage.tabs(menu, "Borders", function()
		menu.hide()
		back()
	end)
	local body = menu.window.body

	local scroll = Instance.new("ScrollingFrame")
	scroll.Selectable = false
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Size = UDim2.fromScale(1, 1)
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.ScrollBarThickness = 6
	scroll.ScrollBarImageColor3 = Ui.colors.dim
	scroll.Parent = body
	local panel = Ui.panel(scroll)

	local intro = words(
		panel,
		"A new border and title every 10 levels. Every level brings a crate.",
		TEXT,
		Ui.fonts.body,
		Ui.colors.dim
	)
	type Cell = { frame: Frame, name: TextLabel, badge: LevelBadge.Badge, edge: UIStroke }
	local cells: { Cell } = {}
	for _, entry in LevelShow.borders(1) do
		local frame = Instance.new("Frame")
		frame.BackgroundColor3 = Ui.colors.on
		frame.BackgroundTransparency = 1
		frame.BorderSizePixel = 0
		frame.Parent = panel
		local edge = Ui.stroke(frame, Ui.colors.bone, 2)
		local badge = LevelBadge.create(frame, BADGE)
		badge.frame.AnchorPoint = Vector2.new(0.5, 0)
		local name = words(frame, string.upper(entry.title), NAME, Ui.fonts.title, Ui.colors.bone)
		name.AnchorPoint = Vector2.new(0, 1)
		name.Position = UDim2.fromScale(0, 1)
		name.Size = UDim2.new(1, 0, 0, NAME_TALL)
		name.TextXAlignment = Enum.TextXAlignment.Center
		name.TextYAlignment = Enum.TextYAlignment.Top
		table.insert(cells, { frame = frame, name = name, badge = badge, edge = edge })
	end
	local rule = Instance.new("Frame")
	rule.BorderSizePixel = 0
	rule.BackgroundColor3 = Ui.colors.line
	rule.Parent = panel
	local after = words(panel, "AFTER LEVEL 120, A STAR EVERY 10 LEVELS", FOOT, Ui.fonts.title, Ui.colors.bone)
	local examples: { { badge: LevelBadge.Badge, words: TextLabel, level: number } } = {}
	for _, example in STAR_EXAMPLES do
		table.insert(examples, {
			badge = LevelBadge.create(panel, STAR_BADGE),
			words = words(panel, example.words, TEXT, Ui.fonts.body, Ui.colors.dim),
			level = example.level,
		})
	end

	local level = 1
	-- Puts everything where it fits the window.
	local function layOut()
		local size = TvScale.size(body)
		local wide = size.X - 2 * SIDE
		local inner = wide - 2 * ROOM
		-- Two rows show the borders bigger than one, where the window is tall enough for them.
		local reach = LevelBadge.PICTURE
		local twoRows = 2 * (BADGE * reach + NAME_TALL + GAP) + STAR_BADGE * reach + 2 * ROOM + 80
		local columns = if inner >= 12 * BADGE and size.Y < twoRows
			then 12
			elseif inner >= 6 * BADGE * reach then 6
			else 4
		local cellWide = inner / columns
		local badge = math.min(BADGE, (cellWide - 4) / reach)
		local cellTall = badge * reach + NAME_TALL + 4
		local introTall = if inner < 500 then 2 * Ui.text(TEXT, TEXT) else Ui.text(TEXT, TEXT)
		intro.Position, intro.Size = UDim2.fromOffset(ROOM, ROOM), UDim2.fromOffset(inner, introTall)
		local top = ROOM + introTall + GAP
		for at, cell in cells do
			local x, y = (at - 1) % columns, (at - 1) // columns
			cell.frame.Position = UDim2.fromOffset(ROOM + x * cellWide, top + y * (cellTall + GAP))
			cell.frame.Size = UDim2.fromOffset(cellWide - 2, cellTall)
			cell.badge.frame.Position = UDim2.new(0.5, 0, 0, 2 + badge * (reach - 1) / 2)
			cell.badge.frame.Size = UDim2.fromOffset(badge, badge)
		end
		top += math.ceil(#cells / columns) * (cellTall + GAP)
		rule.Position, rule.Size = UDim2.fromOffset(ROOM, top), UDim2.fromOffset(inner, 1)
		top += 1 + pick(16, 4)
		-- The heading stands left of the two examples where there is room, and above them where not.
		-- `star` is the badge with its picture, which reaches past it on every side.
		local star = math.min(STAR_BADGE * reach, inner / 3)
		local captionWide = math.min(pick(170, 118), inner / 2 - star - 8)
		local exampleWide = star + 8 + captionWide
		local isBeside = inner >= 2 * exampleWide + pick(360, 250)
		local headTall = if isBeside then star else 2 * Ui.text(FOOT, FOOT)
		after.Position = UDim2.fromOffset(ROOM, top)
		after.Size = UDim2.fromOffset(if isBeside then inner - 2 * exampleWide else inner, headTall)
		if not isBeside then
			top += headTall
		end
		for at, example in examples do
			local x = if isBeside then ROOM + inner - (3 - at) * exampleWide else ROOM + (at - 1) * inner / 2
			example.badge.frame.AnchorPoint = Vector2.new(0.5, 0.5)
			example.badge.frame.Position = UDim2.fromOffset(x + star / 2, top + star / 2)
			example.badge.frame.Size = UDim2.fromOffset(star / reach, star / reach)
			example.words.Position = UDim2.fromOffset(x + star + 8, top)
			example.words.Size = UDim2.fromOffset(captionWide - 4, star)
		end
		top += star + ROOM
		local margin = if size.Y >= top + TOP + SIDE then TOP else SIDE
		panel.Position, panel.Size = UDim2.fromOffset(SIDE, margin), UDim2.fromOffset(wide, top)
		scroll.CanvasSize = UDim2.fromOffset(0, margin + top + SIDE)
	end
	local function refresh()
		local xp = player:GetAttribute("XP")
		level = Levels.at(if type(xp) == "number" then xp else 0)
		for at, entry in LevelShow.borders(level) do
			local cell = cells[at]
			cell.badge.show(entry.level, not entry.isOwned, entry.stars)
			cell.name.TextColor3 = if entry.isOwned then Ui.colors.bone else Ui.colors.dim
			cell.frame.BackgroundTransparency = if entry.isMine then 0.86 else 1
			cell.edge.Enabled = entry.isMine
		end
		for _, example in examples do
			example.badge.show(example.level)
		end
	end
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(layOut)
	player:GetAttributeChangedSignal("XP"):Connect(refresh)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)

	return {
		open = function()
			menu.show()
			refresh()
			layOut()
		end,
		update = function()
			menu.update(true)
		end,
	}
end

return BordersPage
