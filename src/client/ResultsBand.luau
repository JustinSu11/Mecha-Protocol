--!strict
-- The end of a match: a dark band across the arena with the result, every fighter's score, what the player took home
-- and a strip with the time until it closes. The arena stays visible above and below it, as in Robocraft.
-- From the Results frames in docs/screens/robocraft.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudText = require(Shared:WaitForChild("HudText"))
local Scoreboard = require(Shared:WaitForChild("Scoreboard"))
local UiText = require(Shared:WaitForChild("UiText"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))

local ResultsBand = {}

export type Band = {
	frame: Frame,
	show: (
		results: HudText.Results?,
		screen: Vector2,
		board: { Scoreboard.Row },
		own: number?,
		timeLeft: number
	) -> (),
}

-- Below this many pixels of width, or this many of height, everything has a phone's sizes. A TV is higher than that in
-- its own offsets. Below the width, the halves stack.
local SMALL, SHORT = 600, 500
-- The pairs below are the big screen's size and the small one's, in pixels.
type Pair = { number }
-- How many fighters the table lists, and the heights of its heading and of a row.
local ROWS: Pair, HEADER_HEIGHT: Pair, ROW_HEIGHT: Pair = { 8, 4 }, { 29, 20 }, { 30, 20 }
-- The table's letters, the room at its sides, and the widths of the score and damage columns.
local HEADER_TEXT: Pair, ROW_TEXT: Pair, CELL_SIDE: Pair = { 14, 11 }, { 15, 12 }, { 12, 8 }
local SCORE_WIDTH: Pair, DAMAGE_WIDTH: Pair = { 80, 56 }, { 90, 62 }
-- The band's top edge on a big screen, as a share of the height below Roblox's bar.
local TOP = 0.14
-- The band's content is at most this wide. The table gets this share of it, and the rest goes to the rewards.
local WIDEST, TABLE_SHARE = 980, 1.15 / 2.15
local GAP: Pair, BOTTOM: Pair = { 24, 12 }, { 18, 8 }
-- The block with the result: its height, then the title and the line below it, by their letters and their middles.
local HEAD: Pair, TITLE: Pair, TITLE_AT: Pair = { 97, 54 }, { 52, 28 }, { 40, 20 }
local WINNER: Pair, WINNER_AT: Pair = { 15, 11 }, { 77, 42 }
-- A reward's card: the least and most height, the gap between two, its picture and its two lines of letters.
local TILE_LEAST: Pair, TILE_MOST: Pair, TILE_GAP: Pair = { 112, 70 }, { 125, 86 }, { 8, 5 }
local ICON: Pair, BIG_TEXT: Pair, SMALL_TEXT: Pair = { 42, 24 }, { 24, 15 }, { 13, 11 }
-- The level's line: its height, the room for its two texts, the bar's height and the space above the line.
local LEVEL_HEIGHT: Pair, LEVEL_WIDTH: Pair, XP_WIDTH: Pair = { 23, 17 }, { 68, 52 }, { 118, 96 }
local BAR_HEIGHT: Pair, LEVEL_GAP: Pair = { 8, 6 }, { 10, 6 }
local STRIP_HEIGHT: Pair, STRIP_TEXT: Pair = { 39, 24 }, { 18, 12 }
-- From this many letters on, the new things take the picture's room.
local LONG = 18
local XP_COLOR, NEW_COLOR = Color3.fromHex("#4fb3ff"), Color3.fromHex("#c77dff")
-- How much of its color the top of a reward's card has.
local TINT = 0.27

type Line = { frame: Frame, cells: { TextLabel } }
type Tile = { frame: Frame, icon: ImageLabel, big: TextLabel, limit: UITextSizeConstraint, small: TextLabel }

local function clear(parent: Instance, order: number): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.LayoutOrder = order
	frame.Parent = parent
	return frame
end

local function line(parent: Instance, order: number): Line
	local holder = Instance.new("Frame")
	holder.BorderSizePixel = 0
	holder.LayoutOrder = order
	holder.Parent = parent
	local cells: { TextLabel } = {}
	for at = 1, 3 do
		local cell = Ui.label(holder, "", ROW_TEXT[1], if at == 1 then Ui.fonts.body else Ui.fonts.number)
		cell.TextTruncate = Enum.TextTruncate.AtEnd
		cell.TextWrapped = false
		cells[at] = cell
	end
	return { frame = holder, cells = cells }
end

-- Puts a line's cells in their columns and gives it its height. `at` is 1 for a big screen and 2 for a small one.
local function shape(made: Line, at: number, height: number, text: number)
	local side, score, damage = CELL_SIDE[at], SCORE_WIDTH[at], DAMAGE_WIDTH[at]
	made.frame.Size = UDim2.new(1, 0, 0, height)
	local name, second, third = made.cells[1], made.cells[2], made.cells[3]
	name.Position, name.Size = UDim2.fromOffset(side, 0), UDim2.new(1, -2 * side - score - damage, 1, 0)
	second.Position, second.Size = UDim2.new(1, -side - score - damage, 0, 0), UDim2.new(0, score, 1, 0)
	third.Position, third.Size = UDim2.new(1, -side - damage, 0, 0), UDim2.new(0, damage, 1, 0)
	for _, cell in made.cells do
		cell.TextSize = Ui.text(text, text)
	end
end

-- A thing the player took home: a line in its color on top, its color fading down, a picture and two lines.
local function tile(parent: Instance, color: Color3, picture: string, tinted: boolean, order: number): Tile
	local box = Instance.new("Frame")
	box.BorderSizePixel = 0
	box.LayoutOrder = order
	box.Parent = parent
	Ui.fade(box, Ui.colors.steel:Lerp(color, TINT), Ui.colors.steel)
	local edge = Instance.new("Frame")
	edge.Size = UDim2.new(1, 0, 0, 3)
	edge.BackgroundColor3 = color
	edge.BorderSizePixel = 0
	edge.Parent = box
	local column = clear(box, 0)
	column.Size = UDim2.fromScale(1, 1)
	local list = Ui.list(column, 2)
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	local icon = Instance.new("ImageLabel")
	icon.BackgroundTransparency = 1
	icon.LayoutOrder = 1
	-- Until a picture is uploaded, the words below say what it is.
	local image = UiImages.icon(picture)
	icon.Image = image or ""
	icon.Visible = image ~= nil
	-- The gear has colors of its own.
	if tinted then
		icon.ImageColor3 = color
	end
	icon.Parent = column
	local big = Ui.label(column, "", BIG_TEXT[1], Ui.fonts.number)
	big.TextXAlignment = Enum.TextXAlignment.Center
	big.TextScaled = true
	big.LayoutOrder = 2
	local limit = Instance.new("UITextSizeConstraint")
	limit.Parent = big
	local small = Ui.label(column, "", SMALL_TEXT[1])
	small.TextXAlignment = Enum.TextXAlignment.Center
	small.TextColor3 = Ui.colors.dim
	small.TextWrapped = false
	small.LayoutOrder = 3
	return { frame = box, icon = icon, big = big, limit = limit, small = small }
end

function ResultsBand.create(parent: Instance): Band
	local band = Instance.new("Frame")
	band.Name = "Results"
	band.BackgroundColor3 = Ui.colors.steel
	band.BackgroundTransparency = 0.07
	band.BorderSizePixel = 0
	band.Size = UDim2.fromScale(1, 0)
	band.Visible = false
	band.Parent = parent
	local column = Ui.list(band, 0)
	column.HorizontalAlignment = Enum.HorizontalAlignment.Center
	Ui.hug(band, column, Enum.AutomaticSize.Y)

	local edge = Instance.new("Frame")
	edge.Size = UDim2.new(1, 0, 0, 1)
	edge.BackgroundColor3 = Ui.colors.line
	edge.BorderSizePixel = 0
	edge.LayoutOrder = 0
	edge.Parent = band

	local head = clear(band, 1)
	local function centered(holder: Instance, font: Font): TextLabel
		local label = Ui.label(holder, "", 16, font)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.AnchorPoint = Vector2.new(0, 0.5)
		label.TextWrapped = false
		return label
	end
	local title = centered(head, Ui.fonts.title)
	local winner = centered(head, Ui.fonts.body)
	winner.TextColor3 = Ui.colors.dim

	local body = clear(band, 2)
	local halves = Ui.list(body, GAP[1], true)
	local under = Instance.new("UIPadding")
	under.Parent = body
	Ui.hug(body, halves, Enum.AutomaticSize.Y)

	local scores = clear(body, 1)
	Ui.hug(scores, Ui.list(scores, 2), Enum.AutomaticSize.Y)
	local header = line(scores, 0)
	header.frame.BackgroundColor3 = Ui.colors.plate
	for at, text in { "PLAYER", "SCORE", "DAMAGE" } do
		header.cells[at].Text = text
		header.cells[at].TextColor3 = Ui.colors.head
		header.cells[at].FontFace = Ui.fonts.title
	end
	local lines: { Line } = {}

	local rewards = clear(body, 2)
	local stack = Ui.list(rewards, LEVEL_GAP[1])
	Ui.hug(rewards, stack, Enum.AutomaticSize.Y)
	local tiles = clear(rewards, 1)
	local across = Ui.list(tiles, TILE_GAP[1], true)
	local scrap = tile(tiles, Ui.colors.scrap, "Scrap", false, 1)
	local xp = tile(tiles, XP_COLOR, "DAILY", true, 2)
	local extras = tile(tiles, NEW_COLOR, "SHOP", true, 3)
	scrap.small.Text, xp.small.Text, extras.small.Text = "Scrap", "XP", "New"
	local levelRow = clear(rewards, 2)
	local level = Ui.label(levelRow, "", 15, Ui.fonts.title)
	level.TextWrapped = false
	local track = Instance.new("Frame")
	track.AnchorPoint = Vector2.new(0, 0.5)
	track.BackgroundColor3 = Color3.new()
	track.BackgroundTransparency = 0.4
	track.BorderSizePixel = 0
	track.Parent = levelRow
	local fill = Instance.new("Frame")
	fill.BackgroundColor3 = Ui.colors.meter
	fill.BorderSizePixel = 0
	fill.Parent = track
	local xpText = Ui.label(levelRow, "", 13, Ui.fonts.number)
	xpText.AnchorPoint = Vector2.new(1, 0)
	xpText.Position = UDim2.fromScale(1, 0)
	xpText.TextXAlignment = Enum.TextXAlignment.Right
	xpText.TextColor3 = Ui.colors.dim
	xpText.TextWrapped = false

	local strip = Ui.label(band, "", STRIP_TEXT[1], Ui.fonts.title)
	strip.TextXAlignment = Enum.TextXAlignment.Center
	strip.LayoutOrder = 3
	strip.BackgroundTransparency = 0
	strip.BackgroundColor3 = Ui.colors.steel
	strip.TextColor3 = Ui.colors.head

	-- Returns how high the table is.
	local function showTable(board: { Scoreboard.Row }, own: number?, at: number): number
		local rows = Scoreboard.sorted(board)
		local most = ROWS[at]
		shape(header, at, HEADER_HEIGHT[at], HEADER_TEXT[at])
		-- Someone further down than the table is long takes its last row, with their place before their name.
		for place = most + 1, #rows do
			if rows[place].id == Players.LocalPlayer.UserId then
				local mine = table.clone(rows[place])
				mine.name = `{place}. {mine.name}`
				rows[most] = mine
				break
			end
		end
		for index = 1, math.max(#lines, math.min(#rows, most)) do
			local made = lines[index] or line(scores, index)
			lines[index] = made
			local fighter = if index <= most then rows[index] else nil
			made.frame.Visible = fighter ~= nil
			shape(made, at, ROW_HEIGHT[at], ROW_TEXT[at])
			if fighter then
				local isPlayer = fighter.id == Players.LocalPlayer.UserId
				made.cells[1].Text = fighter.name
				made.cells[2].Text = UiText.number(fighter.score)
				made.cells[3].Text = UiText.number(fighter.dealt)
				made.frame.BackgroundColor3 = if isPlayer
					then Ui.colors.bone
					elseif fighter.squad == own then Ui.colors.mine
					else Ui.colors.others
				for _, cell in made.cells do
					cell.TextColor3 = if isPlayer then Ui.colors.ink else Ui.colors.bone
				end
			end
		end
		return HEADER_HEIGHT[at] + math.min(#rows, most) * (ROW_HEIGHT[at] + 2)
	end

	-- The band is see-through, and the name over the player's own head would stand right behind its title.
	local hidden: BillboardGui? = nil
	local function hideName(isHidden: boolean)
		if not isHidden then
			if hidden then
				hidden.Enabled = true
				hidden = nil
			end
			return
		end
		local character = Players.LocalPlayer.Character
		local pilotHead = character and character:FindFirstChild("Head")
		local tag = pilotHead and pilotHead:FindFirstChild("PilotTag")
		if tag and tag:IsA("BillboardGui") and tag.Enabled then
			tag.Enabled, hidden = false, tag
		end
	end

	return {
		frame = band,
		show = function(
			results: HudText.Results?,
			screen: Vector2,
			board: { Scoreboard.Row },
			own: number?,
			timeLeft: number
		)
			hideName(results ~= nil)
			band.Visible = results ~= nil
			if not results then
				return
			end
			local isNarrow = screen.X < SMALL
			local isSmall = isNarrow or screen.Y < SHORT
			local at = if isSmall then 2 else 1
			local function letters(label: TextLabel, sizes: Pair)
				label.TextSize = Ui.text(sizes[at], sizes[at])
			end
			band.Position = UDim2.fromScale(0, if isSmall then 0 else TOP)

			head.Size = UDim2.new(1, 0, 0, HEAD[at])
			title.Text = results.title
			title.TextColor3 = if results.won then Ui.colors.good else Ui.colors.bone
			winner.Text = results.winner
			letters(title, TITLE)
			letters(winner, WINNER)
			title.Position, title.Size =
				UDim2.fromOffset(0, TITLE_AT[at]), UDim2.new(1, 0, 0, Ui.text(TITLE[at], TITLE[at]))
			winner.Position, winner.Size =
				UDim2.fromOffset(0, WINNER_AT[at]), UDim2.new(1, 0, 0, Ui.text(WINNER[at], WINNER[at]))

			local hasTable = #board > 0
			scores.Visible = hasTable
			local side = if isNarrow then 12 elseif isSmall then 40 else math.max(20, (screen.X - WIDEST) / 2)
			-- How high they are follows from what is in them.
			body.Size = UDim2.new(UDim.new(1, -2 * side), body.Size.Y)
			under.PaddingBottom = UDim.new(0, BOTTOM[at])
			halves.FillDirection = if isNarrow then Enum.FillDirection.Vertical else Enum.FillDirection.Horizontal
			halves.Padding = UDim.new(0, GAP[at])
			local isSplit = hasTable and not isNarrow
			local left = if isSplit then UDim.new(TABLE_SHARE, -GAP[at] / 2) else UDim.new(1, 0)
			local right = if isSplit then UDim.new(1 - TABLE_SHARE, -GAP[at] / 2) else UDim.new(1, 0)
			scores.Size, rewards.Size = UDim2.new(left, scores.Size.Y), UDim2.new(right, rewards.Size.Y)
			local tableHeight = showTable(board, own, at)

			-- Beside the table, the cards and the level's line are as high as it is, within their limits.
			local high = if isSplit then tableHeight - LEVEL_HEIGHT[at] - LEVEL_GAP[at] else TILE_LEAST[at]
			local tileHeight = math.clamp(high, TILE_LEAST[at], TILE_MOST[at])
			stack.Padding = UDim.new(0, LEVEL_GAP[at])
			across.Padding = UDim.new(0, TILE_GAP[at])
			tiles.Size = UDim2.new(1, 0, 0, tileHeight)
			local hasExtras = results.extras ~= ""
			local count = if hasExtras then 3 else 2
			scrap.big.Text = `+{UiText.number(results.scrap)}`
			xp.big.Text = `+{UiText.number(results.xp)}`
			extras.frame.Visible = hasExtras
			extras.big.Text = results.extras
			local isLong = #results.extras > LONG
			extras.icon.Visible = not isLong and extras.icon.Image ~= ""
			for _, each in { scrap, xp, extras } do
				each.frame.Size = UDim2.new(1 / count, -TILE_GAP[at] * (count - 1) / count, 1, 0)
				each.icon.Size = UDim2.fromOffset(ICON[at], ICON[at])
				letters(each.small, SMALL_TEXT)
				each.small.Size = UDim2.new(1, -8, 0, Ui.text(SMALL_TEXT[at], SMALL_TEXT[at]))
				TvScale.limit(each.limit, Ui.text(BIG_TEXT[at], BIG_TEXT[at]))
				local rows = if each == extras and isLong then 3 else 1
				each.big.Size = UDim2.new(1, -8, 0, rows * Ui.text(BIG_TEXT[at], BIG_TEXT[at]))
			end

			levelRow.Size = UDim2.new(1, 0, 0, LEVEL_HEIGHT[at])
			level.Text = `LEVEL {results.level}`
			level.Size = UDim2.new(0, LEVEL_WIDTH[at], 1, 0)
			letters(level, { 15, 11 })
			track.Visible = results.levelShare ~= nil
			track.Position = UDim2.new(0, LEVEL_WIDTH[at], 0.5, 0)
			track.Size = UDim2.new(1, -LEVEL_WIDTH[at] - XP_WIDTH[at], 0, BAR_HEIGHT[at])
			fill.Size = UDim2.fromScale(math.clamp(results.levelShare or 1, 0, 1), 1)
			xpText.Text = results.levelText
			xpText.Size = UDim2.new(0, XP_WIDTH[at] - 8, 1, 0)
			letters(xpText, SMALL_TEXT)

			-- Not a trip to the hangar: winners are there already, and the destroyed wake up on their own time.
			strip.Text = `CLOSES IN {timeLeft}`
			letters(strip, STRIP_TEXT)
			strip.Size = UDim2.new(1, 0, 0, STRIP_HEIGHT[at])
		end,
	}
end

return ResultsBand
