--!strict
-- The shop's Crates tab: a card for every crate, and a page for each with its odds, where it is opened and bought.
-- The server decides what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local CrateScreen = {}

local REFRESH_EVERY = 0.2
-- Cheapest first. The last two are the Robux crates, which can't be bought yet and only hold their place.
local ORDER = { "Rustbox", "Lockbox", "Warden", "Doomsday", "Contraband", "Kingpin" }
local SMALL_ROW = 32
-- How tall the picked crate's 3D window is, and how fast it turns, in radians a second.
local VIEW_HEIGHT, TURN_SPEED = 170, 0.6

-- The best grade a crate can hold.
local function bestGrade(crate: Crates.Crate): number
	local best = 1
	for grade in crate.odds do
		best = math.max(best, grade)
	end
	return best
end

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

	local menu = HangarMenu.create("Crates", 0, true)
	-- The Shop button opens this window instead.
	menu.toggle:Destroy()
	local panel = menu.panel

	local choice = Crates.CHOICES[1]
	local message = "Pick a crate to see what is inside."
	local busy = false
	-- The crate whose page is on the screen. Players can only buy from there, so they always see the odds first.
	local viewing: string? = nil
	local choices: { [string]: TextButton } = {}
	local cards: { [string]: Ui.Item } = {}

	local function count(id: string): number
		local value = player:GetAttribute(`{id}Crates`)
		return if typeof(value) == "number" then value else 0
	end
	local info = Ui.card(panel, 1)
	local lootTitle = Ui.section(panel, "You got", 2)
	local lootGrid = Ui.cards(panel, 3)
	-- The picked crate's page.
	local view = Ui.view(panel)
	view.Size = UDim2.new(1, 0, 0, VIEW_HEIGHT)
	view.LayoutOrder = 5
	Ui.stroke(view)
	local kindTitle = Ui.section(panel, "Kind of part you want", 6)
	local kindGrid = Ui.grid(panel, #Crates.CHOICES, #Crates.CHOICES, 7)
	local openButton = Ui.button(panel, "", 8)
	openButton.Size = UDim2.new(1, 0, 0, 48)
	Ui.tint(openButton, "Hot")
	local openManyButton = Ui.button(panel, "", 9)
	local crateTitle = Ui.section(panel, "Crates", 310)
	local crateGrid = Ui.cards(panel, 311)

	-- What the last crates held, one card for each kind of part, right under the message. They stay until the next
	-- opening.
	local lootCards: { Ui.Item } = {}
	local function showLoot(parts: { string })
		for _, card in lootCards do
			card.button:Destroy()
		end
		table.clear(lootCards)
		local kinds, counts = countParts(parts)
		for order, id in kinds do
			local part = Parts.list[id]
			local color = Ui.gradeColor(part.grade)
			local card = Ui.item(lootGrid, order)
			card.button.AutoButtonColor = false
			card.stripe.BackgroundColor3 = color
			card.name.Text = string.upper(part.name)
			card.name.TextColor3 = color
			card.detail.Text = part.kind
			card.price.Text = UiText.colored(string.upper(`{Grades.names[part.grade]}-Grade`), color:ToHex())
			card.tag.Visible = true
			card.tag.Text = `x{counts[id]}`
			card.tag.BackgroundColor3 = Ui.colors.rust
			PartPreview.part(card.view, id)
			table.insert(lootCards, card)
		end
	end

	-- The last thing on a crate's page, so players scroll past every chance before they can buy.
	local buyButton = Ui.button(panel, "", 1000)
	buyButton.Size = UDim2.new(1, 0, 0, 48)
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
		local crate = Crates.list[id]
		local order = 400
		-- First the chance of each grade as bars, measured against the likeliest one.
		local likeliest = 0
		for _, chance in crate.odds do
			likeliest = math.max(likeliest, chance)
		end
		order += 1
		table.insert(oddsItems, Ui.section(panel, `Chance of each grade for the {string.lower(choice)} part`, order))
		for grade = #Grades.names, 1, -1 do
			local chance = crate.odds[grade]
			if chance then
				order += 1
				local stat = Ui.stat(panel, order)
				stat.name.Text = string.upper(Grades.names[grade])
				stat.name.TextColor3 = Ui.gradeColor(grade)
				stat.value.Text = percent(chance)
				stat.bar.set(chance / likeliest, Ui.gradeColor(grade))
				table.insert(oddsItems, stat.frame)
			end
		end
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
		local main, extra = Crates.chances(crate, choice)
		addChances(`The exact chance of every {string.lower(choice)} part`, main)
		addChances("And three structure parts, each one", extra)
	end

	local function refresh()
		local canBuy = player:GetAttribute("CanBuyCrates") == true
		local id = viewing
		local isHome = id == nil
		local total = 0
		for crateId, card in cards do
			local crate = Crates.list[crateId]
			local have = count(crateId)
			local color = Ui.gradeColor(bestGrade(crate))
			total += have
			-- The Robux crates only show where paid random items are allowed.
			card.button.Visible = isHome and (canBuy or not crate.paid)
			if card.button.Visible and menu.isShown() then
				PartPreview.crate(card.view, crateId)
			end
			card.stripe.BackgroundColor3 = color
			card.name.Text = string.upper(crate.name)
			card.name.TextColor3 = if crate.paid then Ui.colors.dim else color
			card.detail.Text = `Up to {Grades.names[bestGrade(crate)]}-Grade`
			card.tag.Visible = have > 0
			card.tag.Text = `x{have}`
			card.tag.BackgroundColor3 = Ui.colors.rust
			card.price.Text = if crate.paid
				then UiText.colored("COMING SOON", Ui.colors.dim:ToHex())
				elseif crate.price and canBuy then `{UiText.number(crate.price)} SCRAP`
				else UiText.colored("FROM FIGHTS", Ui.colors.dim:ToHex())
		end
		menu.close.Text = if isHome then "CLOSE" else "BACK"
		crateTitle.Visible = isHome
		crateTitle.Text = if total > 0 then "CRATES" else "CRATES: NONE TO OPEN YET. WIN THEM IN FIGHTS."
		crateGrid.Visible = isHome
		lootTitle.Visible = isHome and #lootCards > 0
		lootGrid.Visible = isHome and #lootCards > 0
		for name, item in choices do
			Ui.tint(item, if name == choice then "Hot" else "Plain")
		end
		local within = player:GetAttribute("DoomsdayWithin")
		showOdds(id)
		view.Visible = not isHome
		kindTitle.Visible = not isHome
		kindGrid.Visible = not isHome
		if id then
			local crate = Crates.list[id]
			local have = count(id)
			local hex = Ui.gradeColor(bestGrade(crate)):ToHex()
			PartPreview.crate(view, id)
			openButton.Visible = have > 0
			openButton.Text = string.upper(`Open 1 for a {choice} part`)
			openManyButton.Visible = have > 1
			openManyButton.Text = `OPEN {math.min(have, Crates.MOST_AT_ONCE)} AT ONCE`
			buyButton.Visible = canBuy and crate.price ~= nil
			buyButton.Text = `BUY FOR {UiText.number(crate.price or 0)} SCRAP`
			info.Text = `<font size="24"><b>{UiText.colored(string.upper(crate.name), hex)}</b></font>\n`
				.. `<b>You have {have} to open.</b> Each one holds 1 {string.lower(choice)} part and 3 structure parts.\n`
				.. (
					if buyButton.Visible
						then "Scroll down past the odds to buy one."
						elseif crate.price then "This crate comes from fights."
						else "This crate only comes from fights."
				)
		else
			openButton.Visible, openManyButton.Visible, buyButton.Visible = false, false, false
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
	local function openCrates(many: boolean)
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		local sent, parts = pcall(function()
			return open:InvokeServer(id, choice, many)
		end)
		if sent and type(parts) == "table" then
			menu.hide()
			CrateScene.play(id, Crates.best(parts))
			menu.show()
			message = "You got:"
			viewing = nil
			showLoot(parts)
			panel.CanvasPosition = Vector2.zero
		else
			message = "That didn't open. Try again."
			viewing = nil
		end
		busy = false
		refresh()
	end
	openButton.Activated:Connect(function()
		openCrates(false)
	end)
	openManyButton.Activated:Connect(function()
		openCrates(true)
	end)
	for order, id in ORDER do
		local crate = Crates.list[id]
		if not crate then
			continue
		end
		local card = Ui.item(crateGrid, order)
		cards[id] = card
		-- A Robux crate has no page until it can be bought.
		card.button.AutoButtonColor = not crate.paid
		card.button.Activated:Connect(function()
			if not crate.paid then
				viewing = id
				panel.CanvasPosition = Vector2.zero
				refresh()
			end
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
		panel.CanvasPosition = Vector2.zero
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
	-- The picked crate turns slowly so every side can be seen.
	local turn = PartPreview.TURN
	RunService.PreRender:Connect(function(step)
		if viewing and menu.isShown() then
			turn += step * TURN_SPEED
			PartPreview.aim(view, turn)
		end
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return CrateScreen
