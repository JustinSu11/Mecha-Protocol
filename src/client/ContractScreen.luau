--!strict
-- Today's three contracts, how far the player is and when the next ones come.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local Contracts = require(Shared:WaitForChild("Contracts"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local ContractScreen = {}

local REFRESH_EVERY = 0.2
local ROW_HEIGHT = 84
local PER_DAY = #Contracts.tiers

function ContractScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Contracts", -3)
	local summary = Ui.card(menu.panel, 1)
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
		local done = 0
		for order, item in Contracts.on(day) do
			local value = if isCurrent then player:GetAttribute(`Contract{item.id}`) else nil
			local count = math.min(if typeof(value) == "number" then value else 0, item.goal)
			local isDone = count == item.goal
			done += if isDone then 1 else 0
			local row = rows[order]
			Ui.fillRow(
				row,
				item.name,
				`{UiText.number(count)} of {UiText.number(item.goal)} {Achievements.FEATS[item.feat]}`,
				if isDone then "PAID" else `{math.floor(UiText.share(count, item.goal) * 100)}%`
			)
			pays[order].Text = `Pays: {UiText.number(item.scrap)} Scrap`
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
