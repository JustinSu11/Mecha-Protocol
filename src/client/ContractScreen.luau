--!strict
-- Today's match rewards and three contracts, how far the player is and when the next ones come.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local Contracts = require(Shared:WaitForChild("Contracts"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local ContractScreen = {}

local REFRESH_EVERY = 0.2
local ROW_HEIGHT = 84
local PER_DAY = #Contracts.tiers
-- The match rewards sit in a grid of three across, as in the design.
local TILE_HEIGHT = 72
local TILE_GAP = 6
local PER_ROW = 3

type Tile = { frame: Frame, matches: TextLabel, gives: TextLabel, check: TextLabel, stroke: UIStroke }

-- One reward: the match that earns it on top, what it gives below, and a check once it is earned.
local function tile(parent: Instance, reward: MatchRewards.Reward, order: number): Tile
	local frame = Ui.panel(parent)
	frame.BackgroundColor3 = Ui.colors.plate
	frame.LayoutOrder = order
	Ui.pad(frame, 8, 6)
	local stroke = frame:FindFirstChildOfClass("UIStroke") :: UIStroke
	local matches =
		Ui.label(frame, if reward.matches == 1 then "1 MATCH" else `{reward.matches} MATCHES`, 13, Ui.fonts.title)
	matches.Size = UDim2.new(1, -18, 0, 18)
	matches.TextColor3 = Ui.colors.dim
	local check = Ui.label(frame, "✓", 16, Ui.fonts.strong)
	check.AnchorPoint = Vector2.new(1, 0)
	check.Position = UDim2.fromScale(1, 0)
	check.Size = UDim2.fromOffset(18, 18)
	check.TextColor3 = Ui.colors.good
	check.TextXAlignment = Enum.TextXAlignment.Right
	local gives = Ui.label(frame, MatchRewards.describe(reward), 16, Ui.fonts.strong)
	gives.AnchorPoint = Vector2.new(0, 1)
	gives.Position = UDim2.fromScale(0, 1)
	gives.Size = UDim2.new(1, 0, 0, 22)
	gives.TextXAlignment = Enum.TextXAlignment.Center
	gives.TextColor3 = if reward.crate then Ui.colors.bone else Ui.colors.scrap
	if reward.crate then
		local icon = Instance.new("ViewportFrame")
		icon.Name = "RewardCrate"
		icon.BackgroundTransparency = 1
		icon.Position = UDim2.new(0, 0, 1, -26)
		icon.Size = UDim2.fromOffset(28, 26)
		icon.Parent = frame
		PartPreview.crate(icon, reward.crate)
		gives.Position = UDim2.new(0, 30, 1, 0)
		gives.Size = UDim2.new(1, -30, 0, 22)
	end
	Ui.fitText(gives)
	return { frame = frame, matches = matches, gives = gives, check = check, stroke = stroke }
end

local function grid(parent: Instance, order: number): Frame
	local lines = math.ceil(#MatchRewards.list / PER_ROW)
	local box = Instance.new("Frame")
	box.BackgroundTransparency = 1
	box.Size = UDim2.new(1, 0, 0, lines * TILE_HEIGHT + (lines - 1) * TILE_GAP)
	box.LayoutOrder = order
	local layout = Instance.new("UIGridLayout")
	layout.CellPadding = UDim2.fromOffset(TILE_GAP, TILE_GAP)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = box
	local function fit()
		layout.CellSize = UDim2.fromOffset(GridFit.cell(box.AbsoluteSize.X, PER_ROW, TILE_GAP), TILE_HEIGHT)
	end
	box:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	box.Parent = parent
	fit()
	return box
end

function ContractScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Contracts", -3)
	Ui.section(menu.panel, "Match rewards", 1)
	local today = Ui.card(menu.panel, 2)
	local progress = Ui.bar(menu.panel, Ui.colors.rust)
	progress.frame.Size = UDim2.new(1, 0, 0, 8)
	progress.frame.LayoutOrder = 3
	local box = grid(menu.panel, 4)
	local tiles: { Tile } = {}
	for order, reward in MatchRewards.list do
		tiles[order] = tile(box, reward, order)
	end
	Ui.section(menu.panel, "Daily contracts", 5)
	local summary = Ui.card(menu.panel, 6)
	local rows: { Ui.Row } = {}
	local bars: { Ui.Bar } = {}
	local pays: { TextLabel } = {}
	for order = 1, PER_DAY do
		local row = Ui.row(menu.panel, 10 + order)
		row.button.AutoButtonColor = false
		row.button.Size = UDim2.new(1, 0, 0, ROW_HEIGHT)
		local bar = Ui.bar(row.button, Ui.colors.rust)
		bar.frame.AnchorPoint = Vector2.new(0, 1)
		bar.frame.Position = UDim2.new(0, 12, 1, -8)
		bar.frame.Size = UDim2.new(1, -22, 0, 8)
		local pay = Ui.label(row.button, "", 14, Ui.fonts.strong)
		pay.Position = UDim2.fromOffset(12, 47)
		-- Stops short of the percentage at the right.
		pay.Size = UDim2.new(1, -140, 0, 18)
		pay.TextColor3 = Ui.colors.scrap
		pay.TextWrapped = false
		rows[order], bars[order], pays[order] = row, bar, pay
	end

	local function refresh()
		menu.update(true)
		if not menu.isShown() then
			return
		end
		local now = workspace:GetServerTimeNow()
		local day = now // Contracts.DAY
		-- What the server last counted belongs to this day. Anything older is gone.
		local isCurrent = player:GetAttribute("ContractDay") == day
		local value = if isCurrent then player:GetAttribute("MatchesToday") else nil
		local played = if typeof(value) == "number" then value else 0
		local last = MatchRewards.list[#MatchRewards.list].matches
		local nextOne = MatchRewards.nextOne(played)
		today.Text = `<b>{played}</b> of <b>{last}</b> matches today.`
			.. if nextOne
				then ` <b>{nextOne.matches - played} more</b> for {MatchRewards.describe(nextOne)}.`
				else " All earned. More tomorrow."
		progress.set(UiText.share(math.min(played, last), last), if nextOne then Ui.colors.rust else Ui.colors.good)
		for order, reward in MatchRewards.list do
			local item = tiles[order]
			local isEarned = played >= reward.matches
			local isNext = nextOne == reward
			item.check.Visible = isEarned
			item.stroke.Color = if isEarned then Ui.colors.good elseif isNext then Ui.colors.rust else Ui.colors.line
			item.stroke.Thickness = if isNext then 2 else 1
		end
		local done = 0
		for order, item in Contracts.on(day) do
			local saved = if isCurrent then player:GetAttribute(`Contract{item.id}`) else nil
			local count = math.min(if typeof(saved) == "number" then saved else 0, item.goal)
			local isDone = count == item.goal
			done += if isDone then 1 else 0
			local row = rows[order]
			Ui.fillRow(
				row,
				item.name,
				`{UiText.number(count)} of {UiText.number(item.goal)} {Achievements.FEATS[item.feat]}`,
				if isDone then "DONE" else `{math.floor(UiText.share(count, item.goal) * 100)}%`
			)
			pays[order].Text = `Gives: {Contracts.describe(item)}`
			row.title.TextColor3 = if isDone then Ui.colors.good else Ui.colors.bone
			row.value.TextColor3 = if isDone then Ui.colors.good else Ui.colors.dim
			row.stripe.BackgroundColor3 = if isDone then Ui.colors.good else Ui.colors.line
			bars[order].set(UiText.share(count, item.goal), if isDone then Ui.colors.good else Ui.colors.rust)
		end
		local left = UiText.clock((day + 1) * Contracts.DAY - now)
		summary.Text = `<b>{done} of {PER_DAY}</b> done. New contracts in <b>{left}</b>. Only matches count.`
	end
	menu.toggle.Activated:Connect(function()
		menu.show()
		refresh()
	end)
	menu.close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return ContractScreen
