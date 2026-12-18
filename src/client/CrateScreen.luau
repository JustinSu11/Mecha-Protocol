--!strict
-- The shop's Crates tab, for opening and buying crates. The server decides what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local CrateScreen = {}

local REFRESH_EVERY = 0.2
-- Cheapest first.
local FREE = { "Rustbox", "Lockbox", "Warden", "Doomsday" }
local SMALL_ROW = 32

-- One line for each kind of part, the best grade first.
local function countParts(parts: { string }): ({ string }, { [string]: number })
	local counts: { [string]: number } = {}
	local kinds: { string } = {}
	for _, id in parts do
		if not counts[id] then
			table.insert(kinds, id)
		end
		counts[id] = (counts[id] or 0) + 1
	end
	table.sort(kinds, function(a: string, b: string)
		local gradeA, gradeB = Parts.list[a].grade, Parts.list[b].grade
		return if gradeA == gradeB then a < b else gradeA > gradeB
	end)
	return kinds, counts
end

-- Whole numbers stay short, and small chances keep every digit.
local function percent(value: number): string
	return (string.gsub(string.gsub(string.format("%.4f", value), "0+$", ""), "%.$", "")) .. "%"
end

function CrateScreen.start()
	local player = Players.LocalPlayer
	local open = assert(ReplicatedStorage:WaitForChild("OpenCrate", math.huge))
	local buy = assert(ReplicatedStorage:WaitForChild("BuyCrate", math.huge))
	if not open:IsA("RemoteFunction") or not buy:IsA("RemoteFunction") then
		return
	end

	local menu = HangarMenu.create("Crates", 0)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()
	local panel = menu.panel

	local choice = Crates.CHOICES[1]
	local message = "Pick a kind of part, then open a crate."
	local busy = false
	-- The crate whose odds are on the screen. Players can only buy from there, so they always see the odds first.
	local viewing: string? = nil
	local choices: { [string]: TextButton } = {}
	local openers: { [string]: Ui.Row } = {}
	local manyOpeners: { [string]: TextButton } = {}
	local sellers: { [string]: Ui.Row } = {}

	local function count(id: string): number
		local value = player:GetAttribute(`{id}Crates`)
		return if typeof(value) == "number" then value else 0
	end
	local info = Ui.card(panel, 1)
	local kindTitle = Ui.section(panel, "Kind of part", 300)
	local kindGrid = Ui.grid(panel, #Crates.CHOICES, #Crates.CHOICES, 301)
	local ownTitle = Ui.section(panel, "Your crates", 310)
	local buyTitle = Ui.section(panel, "Buy a crate", 340)

	-- What the last crates held, one row for each kind of part, right under the message. They stay until the next
	-- opening.
	local lootRows: { Ui.Row } = {}
	local function showLoot(parts: { string })
		for _, row in lootRows do
			row.button:Destroy()
		end
		table.clear(lootRows)
		local kinds, counts = countParts(parts)
		for order, id in kinds do
			local part = Parts.list[id]
			local row = Ui.row(panel, 1 + order)
			row.button.AutoButtonColor = false
			row.stripe.BackgroundColor3 = Ui.gradeColor(part.grade)
			row.title.TextColor3 = Ui.gradeColor(part.grade)
			row.value.TextColor3 = Ui.colors.bone
			Ui.fillRow(row, part.name, `{Grades.names[part.grade]}-Grade`, `x{counts[id]}`)
			table.insert(lootRows, row)
		end
	end

	-- The last thing on the odds screen, so players scroll past every chance before they can buy.
	local buyButton = Ui.button(panel, "", 1000)
	Ui.tint(buyButton, "Hot")
	local oddsItems: { Instance } = {}
	local oddsShown = ""
	-- Each chance gets its own row, because one long text gets cut off on phones.
	local function showOdds(id: string?)
		local wanted = if id then `{id} {choice}` else ""
		if wanted == oddsShown then
			return
		end
		oddsShown = wanted
		for _, item in oddsItems do
			item:Destroy()
		end
		table.clear(oddsItems)
		if not id then
			return
		end
		local order = 400
		local function addChances(heading: string, chances: { Crates.Chance })
			order += 1
			table.insert(oddsItems, Ui.section(panel, heading, order))
			for _, chance in chances do
				local part = Parts.list[chance.id]
				order += 1
				local row = Ui.row(panel, order)
				row.button.AutoButtonColor = false
				row.button.Size = UDim2.new(1, 0, 0, SMALL_ROW)
				row.title.TextSize = 15
				row.stripe.BackgroundColor3 = Ui.gradeColor(part.grade)
				row.value.TextColor3 = Ui.colors.bone
				Ui.fillRow(row, `{part.name} ({Grades.names[part.grade]})`, "", percent(chance.percent))
				table.insert(oddsItems, row.button)
			end
		end
		local main, extra = Crates.chances(Crates.list[id], choice)
		addChances(`One {string.lower(choice)} part`, main)
		addChances("And three structure parts, each one", extra)
	end

	local function refresh()
		local canBuy = player:GetAttribute("CanBuyCrates") == true
		local isHome = viewing == nil
		local hasSeller = false
		for id, seller in sellers do
			seller.button.Visible = canBuy and isHome
			hasSeller = hasSeller or seller.button.Visible
			Ui.fillRow(
				seller,
				Crates.list[id].name,
				"See the odds, then buy",
				UiText.number(Crates.list[id].price or 0)
			)
		end
		buyTitle.Visible = hasSeller
		menu.close.Text = if isHome then "CLOSE" else "BACK"
		buyButton.Visible = not isHome
		local total = 0
		for id, opener in openers do
			local have = count(id)
			total += have
			opener.button.Visible = have > 0 and isHome
			Ui.fillRow(opener, Crates.list[id].name, `{have} waiting`, "OPEN")
			manyOpeners[id].Visible = have > 1 and isHome
			manyOpeners[id].Text = `OPEN {math.min(have, Crates.MOST_AT_ONCE)} AT ONCE`
		end
		ownTitle.Visible = isHome
		ownTitle.Text = if total > 0 then "YOUR CRATES" else "YOUR CRATES: NONE YET. WIN THEM IN FIGHTS."
		kindTitle.Visible = isHome
		kindGrid.Visible = isHome
		for name, item in choices do
			Ui.tint(item, if name == choice then "Hot" else "Plain")
		end
		for _, row in lootRows do
			row.button.Visible = isHome
		end
		local within = player:GetAttribute("DoomsdayWithin")
		showOdds(viewing)
		if viewing then
			buyButton.Text = `BUY FOR {UiText.number(Crates.list[viewing].price or 0)} SCRAP`
			info.Text = `<b>{Crates.list[viewing].name} odds.</b> Scroll down past the odds to buy.`
		else
			info.Text = `<b>{message}</b>\n`
				.. UiText.colored(
					`A Doomsday Crate is guaranteed within {within or "?"} crates from fights.`,
					Ui.colors.dim:ToHex()
				)
		end
		menu.update(true, true)
	end

	for order, name in Crates.CHOICES do
		local item = Ui.button(kindGrid, string.upper(name), order)
		item.TextSize = 14
		choices[name] = item
		item.Activated:Connect(function()
			choice = name
			refresh()
		end)
	end
	local function openCrates(id: string, many: boolean)
		if busy then
			return
		end
		busy = true
		local sent, parts = pcall(function()
			return open:InvokeServer(id, choice, many)
		end)
		if sent and type(parts) == "table" then
			menu.hide()
			CrateScene.play(id, Parts.list[Crates.best(parts)].grade)
			menu.show()
			message = "You got:"
			showLoot(parts)
			panel.CanvasPosition = Vector2.zero
		else
			message = "That didn't open. Try again."
		end
		busy = false
		refresh()
	end
	for order, id in FREE do
		local opener = Ui.row(panel, 310 + order * 2)
		opener.stripe.BackgroundColor3 = Ui.colors.rust
		opener.value.TextColor3 = Ui.colors.rust
		openers[id] = opener
		opener.button.Activated:Connect(function()
			openCrates(id, false)
		end)
		local manyOpener = Ui.button(panel, "", 311 + order * 2)
		manyOpener.Size = UDim2.new(1, 0, 0, SMALL_ROW)
		manyOpener.TextSize = 15
		manyOpeners[id] = manyOpener
		manyOpener.Activated:Connect(function()
			openCrates(id, true)
		end)
	end
	for order, id in FREE do
		if not Crates.list[id].price then
			continue
		end
		local seller = Ui.row(panel, 340 + order)
		sellers[id] = seller
		seller.button.Activated:Connect(function()
			viewing = id
			panel.CanvasPosition = Vector2.zero
			refresh()
		end)
	end
	buyButton.Activated:Connect(function()
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		local sent, bought = pcall(function()
			return buy:InvokeServer(id)
		end)
		busy = false
		local name = Crates.list[id].name
		message = if sent and bought == true then `You bought a {name}.` else `You can't buy a {name} right now.`
		viewing = nil
		showLoot({})
		refresh()
	end)
	HangarMenu.addTab(menu, "Crates", function()
		menu.show()
		refresh()
	end)
	menu.close.Activated:Connect(function()
		if viewing then
			viewing = nil
		else
			menu.hide()
		end
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return CrateScreen
