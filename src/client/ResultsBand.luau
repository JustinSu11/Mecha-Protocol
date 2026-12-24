--!strict
-- The end of a match: a dark band across the arena with the result, every fighter's score, what the player took home
-- and an orange strip with the time until it closes. The arena stays visible above and below it, as in Robocraft.
-- From the Results frames in docs/screens/robocraft.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudText = require(Shared:WaitForChild("HudText"))
local Scoreboard = require(Shared:WaitForChild("Scoreboard"))
local UiText = require(Shared:WaitForChild("UiText"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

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

-- Below this many pixels of width or height, everything is smaller. Below it in width, the halves stack.
local SMALL = 600
-- How many fighters the table lists, and a row's height, on a big screen and on a small one.
local ROWS, SMALL_ROWS, ROW_HEIGHT, SMALL_ROW_HEIGHT = 8, 3, 28, 20
-- The table's columns, as shares of its width: the name, the score and the damage.
local COLUMNS = { { at = 0, width = 0.56 }, { at = 0.56, width = 0.2 }, { at = 0.76, width = 0.24 } }
-- The band's content is at most this wide. The table gets this share of it, and the rest goes to the rewards.
local WIDEST, TABLE_SHARE, GAP = 980, 0.53, 20
local TILE_HEIGHT, SMALL_TILE_HEIGHT, LEVEL_WIDTH, XP_WIDTH = 110, 62, 76, 110
local MINE, OTHERS = Color3.fromHex("#17476e"), Color3.fromHex("#6b1c20")
local XP_COLOR, NEW_COLOR = Color3.fromHex("#4fb3ff"), Color3.fromHex("#c77dff")

type Line = { frame: Frame, cells: { TextLabel } }
type Tile = { frame: Frame, big: TextLabel, small: TextLabel }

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
	for at, share in COLUMNS do
		local cell = Ui.label(holder, "", 15, if at == 1 then Ui.fonts.strong else Ui.fonts.number)
		cell.Position = UDim2.new(share.at, if at == 1 then 10 else 0, 0, 0)
		cell.Size = UDim2.new(share.width, if at == 1 then -10 else 0, 1, 0)
		cell.TextTruncate = Enum.TextTruncate.AtEnd
		cell.TextWrapped = false
		cells[at] = cell
	end
	return { frame = holder, cells = cells }
end

-- A thing the player took home, with an edge in its color on top.
local function tile(parent: Instance, color: Color3, order: number): Tile
	local box = Instance.new("Frame")
	box.BackgroundColor3 = Ui.colors.plate:Lerp(color, 0.25)
	box.BorderSizePixel = 0
	box.LayoutOrder = order
	box.Parent = parent
	local edge = Instance.new("Frame")
	edge.Size = UDim2.new(1, 0, 0, 3)
	edge.BackgroundColor3 = color
	edge.BorderSizePixel = 0
	edge.Parent = box
	local big = Ui.label(box, "", 24, Ui.fonts.number)
	big.AnchorPoint = Vector2.new(0.5, 0.5)
	big.Position = UDim2.fromScale(0.5, 0.42)
	big.Size = UDim2.new(1, -12, 0.5, 0)
	big.TextXAlignment = Enum.TextXAlignment.Center
	big.TextScaled = true
	local limit = Instance.new("UITextSizeConstraint")
	TvScale.limit(limit, 26)
	limit.Parent = big
	local small = Ui.label(box, "", 13)
	small.AnchorPoint = Vector2.new(0.5, 1)
	small.Position = UDim2.new(0.5, 0, 1, -5)
	small.Size = UDim2.new(1, -8, 0, 16)
	small.TextXAlignment = Enum.TextXAlignment.Center
	small.TextColor3 = Ui.colors.dim
	return { frame = box, big = big, small = small }
end

function ResultsBand.create(parent: Instance): Band
	local band = Instance.new("Frame")
	band.Name = "Results"
	band.BackgroundColor3 = Ui.colors.steel
	band.BackgroundTransparency = Ui.PANEL_FADE
	band.BorderSizePixel = 0
	band.Size = UDim2.fromScale(1, 0)
	band.AutomaticSize = Enum.AutomaticSize.Y
	band.Visible = false
	band.Parent = parent
	Ui.list(band, 0).HorizontalAlignment = Enum.HorizontalAlignment.Center

	local function centered(font: Font, order: number): TextLabel
		local label = Ui.label(band, "", 16, font)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.LayoutOrder = order
		return label
	end
	local title = centered(Ui.fonts.title, 1)
	local winner = centered(Ui.fonts.body, 2)
	winner.TextColor3 = Ui.colors.dim

	local body = clear(band, 3)
	body.AutomaticSize = Enum.AutomaticSize.Y
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(WIDEST, math.huge)
	limit.Parent = body
	local halves = Ui.list(body, GAP, true)
	Ui.pad(body, 0, 8)

	local scores = clear(body, 1)
	scores.AutomaticSize = Enum.AutomaticSize.Y
	Ui.list(scores, 2)
	local header = line(scores, 0)
	header.frame.BackgroundColor3 = Ui.colors.rust
	for at, text in { "PLAYER", "SCORE", "DAMAGE" } do
		header.cells[at].Text = text
		header.cells[at].TextColor3 = Ui.colors.ink
		header.cells[at].FontFace = Ui.fonts.title
	end
	local lines: { Line } = {}

	local rewards = clear(body, 2)
	rewards.AutomaticSize = Enum.AutomaticSize.Y
	Ui.list(rewards, 8)
	local tiles = clear(rewards, 1)
	Ui.list(tiles, 6, true)
	local scrap, xp, extras = tile(tiles, Ui.colors.scrap, 1), tile(tiles, XP_COLOR, 2), tile(tiles, NEW_COLOR, 3)
	scrap.small.Text, xp.small.Text, extras.small.Text = "Scrap", "XP", "New"
	local levelRow = clear(rewards, 2)
	levelRow.Size = UDim2.new(1, 0, 0, 20)
	local level = Ui.label(levelRow, "", 15, Ui.fonts.title)
	level.Size = UDim2.new(0, LEVEL_WIDTH, 1, 0)
	level.TextWrapped = false
	local bar = Ui.bar(levelRow, Ui.colors.rust)
	bar.frame.AnchorPoint = Vector2.new(0, 0.5)
	bar.frame.Position = UDim2.new(0, LEVEL_WIDTH, 0.5, 0)
	bar.frame.Size = UDim2.new(1, -LEVEL_WIDTH - XP_WIDTH, 0, 8)
	local xpText = Ui.label(levelRow, "", 13, Ui.fonts.number)
	xpText.AnchorPoint = Vector2.new(1, 0)
	xpText.Position = UDim2.fromScale(1, 0)
	xpText.Size = UDim2.new(0, XP_WIDTH - 6, 1, 0)
	xpText.TextXAlignment = Enum.TextXAlignment.Right
	xpText.TextColor3 = Ui.colors.dim
	xpText.TextWrapped = false

	local strip = centered(Ui.fonts.title, 4)
	strip.BackgroundTransparency = 0
	strip.BackgroundColor3 = Ui.colors.rust
	strip.TextColor3 = Ui.colors.ink

	local function showTable(board: { Scoreboard.Row }, own: number?, isSmall: boolean)
		local rows = Scoreboard.sorted(board)
		local most = if isSmall then SMALL_ROWS else ROWS
		local height = if isSmall then SMALL_ROW_HEIGHT else ROW_HEIGHT
		header.frame.Size = UDim2.new(1, 0, 0, height)
		-- Someone further down than the table is long takes its last row, with their place before their name.
		for at = most + 1, #rows do
			if rows[at].id == Players.LocalPlayer.UserId then
				local mine = table.clone(rows[at])
				mine.name = `{at}. {mine.name}`
				rows[most] = mine
				break
			end
		end
		for at = 1, math.max(#lines, math.min(#rows, most)) do
			local made = lines[at] or line(scores, at)
			lines[at] = made
			local fighter = if at <= most then rows[at] else nil
			made.frame.Visible = fighter ~= nil
			made.frame.Size = UDim2.new(1, 0, 0, height)
			if fighter then
				local isPlayer = fighter.id == Players.LocalPlayer.UserId
				made.cells[1].Text = fighter.name
				made.cells[2].Text = UiText.number(fighter.score)
				made.cells[3].Text = UiText.number(fighter.dealt)
				made.frame.BackgroundColor3 = if isPlayer
					then Ui.colors.bone
					elseif fighter.squad == own then MINE
					else OTHERS
				for _, cell in made.cells do
					cell.TextColor3 = if isPlayer then Ui.colors.ink else Ui.colors.bone
				end
			end
		end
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
		local head = character and character:FindFirstChild("Head")
		local tag = head and head:FindFirstChild("PilotTag")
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
			local isSmall = isNarrow or screen.Y < SMALL
			band.Position = UDim2.fromScale(0, if isSmall then 0.03 else 0.2)
			title.Text = results.title
			title.TextColor3 = if results.won then Ui.colors.good else Ui.colors.bone
			title.TextSize = if isSmall then 28 else 52
			title.Size = UDim2.new(1, 0, 0, if isSmall then 34 else 66)
			winner.Text = results.winner
			winner.TextSize = if isSmall then 13 else 16
			winner.Size = UDim2.new(1, 0, 0, if isSmall then 16 else 22)

			local hasTable = #board > 0
			scores.Visible = hasTable
			body.Size = UDim2.new(1, if isSmall then -40 else -80, 0, 0)
			halves.FillDirection = if isNarrow then Enum.FillDirection.Vertical else Enum.FillDirection.Horizontal
			local isSplit = hasTable and not isNarrow
			scores.Size = if isSplit then UDim2.new(TABLE_SHARE, -GAP / 2, 0, 0) else UDim2.fromScale(1, 0)
			rewards.Size = if isSplit then UDim2.new(1 - TABLE_SHARE, -GAP / 2, 0, 0) else UDim2.fromScale(1, 0)
			showTable(board, own, isSmall)

			local hasExtras = results.extras ~= ""
			local count = if hasExtras then 3 else 2
			tiles.Size = UDim2.new(1, 0, 0, if isSmall then SMALL_TILE_HEIGHT else TILE_HEIGHT)
			for _, each in { scrap, xp, extras } do
				each.frame.Size = UDim2.new(1 / count, -6 * (count - 1) / count, 1, 0)
			end
			scrap.big.Text = `+{UiText.number(results.scrap)}`
			xp.big.Text = `+{UiText.number(results.xp)}`
			extras.frame.Visible = hasExtras
			extras.big.Text = results.extras
			level.Text = `LEVEL {results.level}`
			bar.frame.Visible = results.levelShare ~= nil
			bar.set(results.levelShare or 1, Ui.colors.rust)
			xpText.Text = results.levelText
			-- Not a trip to the hangar: winners are there already, and the destroyed wake up on their own time.
			strip.Text = `CLOSES IN {timeLeft}`
			strip.TextSize = if isSmall then 14 else 18
			strip.Size = UDim2.new(1, 0, 0, if isSmall then 22 else 34)
		end,
	}
end

return ResultsBand
