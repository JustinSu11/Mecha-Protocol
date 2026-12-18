--!strict
-- The shop's Crates tab, for opening and buying crates. The server decides what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local CrateScreen = {}

local REFRESH_EVERY = 0.2
-- Cheapest first.
local FREE = { "Rustbox", "Lockbox", "Warden", "Doomsday" }

local function describe(id: string): string
	local part = Parts.list[id]
	return `{part.name} ({Grades.names[part.grade]}-Grade)`
end

-- One line for each kind of part, the best grade first.
local function listParts(parts: { string }): string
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
	local lines: { string } = {}
	for _, id in kinds do
		table.insert(lines, if counts[id] > 1 then `{counts[id]} x {describe(id)}` else describe(id))
	end
	return table.concat(lines, "\n")
end

-- Whole numbers stay short, and small chances keep every digit.
local function percent(value: number): string
	return (string.gsub(string.gsub(string.format("%.4f", value), "0+$", ""), "%.$", "")) .. "%"
end

-- Every part a crate can hold for a choice, with its exact odds, one line each.
local function describeOdds(id: string, choice: string): { string }
	local main, extra = Crates.chances(Crates.list[id], choice)
	local lines = { `{Crates.list[id].name} odds`, `One {string.lower(choice)} part:` }
	for _, chance in main do
		table.insert(lines, `{percent(chance.percent)} {describe(chance.id)}`)
	end
	table.insert(lines, "And three structure parts, each one:")
	for _, chance in extra do
		table.insert(lines, `{percent(chance.percent)} {describe(chance.id)}`)
	end
	return lines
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
	local message = "Pick a type, then open a crate."
	local busy = false
	-- The crate whose odds are on the screen. Players can only buy from there, so they always see the odds first.
	local viewing: string? = nil
	local choices: { [string]: TextButton } = {}
	local openers: { [string]: TextButton } = {}
	local manyOpeners: { [string]: TextButton } = {}
	local sellers: { [string]: TextButton } = {}

	local function count(id: string): number
		local value = player:GetAttribute(`{id}Crates`)
		return if typeof(value) == "number" then value else 0
	end
	local close = HangarMenu.button(panel, "Close", 1)
	local info = HangarMenu.button(panel, "", 15)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y

	-- The last thing on the odds screen, so players scroll past every chance before they can buy.
	local buyButton = HangarMenu.button(panel, "", 1000)
	local oddsRows: { TextButton } = {}
	local oddsShown = ""
	-- Each chance gets its own row, because one long text gets cut off on phones.
	local function showOdds(id: string?)
		local wanted = if id then `{id} {choice}` else ""
		if wanted == oddsShown then
			return
		end
		oddsShown = wanted
		for _, row in oddsRows do
			row:Destroy()
		end
		table.clear(oddsRows)
		for order, line in if id then describeOdds(id, choice) else {} do
			local row = HangarMenu.button(panel, line, 100 + order)
			row.AutoButtonColor = false
			row.TextSize = 14
			row.Size = UDim2.new(1, 0, 0, 36)
			table.insert(oddsRows, row)
		end
	end

	local function refresh()
		local canBuy = player:GetAttribute("CanBuyCrates") == true
		for id, seller in sellers do
			seller.Visible = canBuy and not viewing
			seller.Text = `{Crates.list[id].name}: odds and price ({Crates.list[id].price} Scrap)`
		end
		close.Text = if viewing then "Back" else "Close"
		buyButton.Visible = viewing ~= nil
		for id, opener in openers do
			local have = count(id)
			opener.Visible = have > 0 and not viewing
			opener.Text = `Open {Crates.list[id].name} ({have})`
			manyOpeners[id].Visible = have > 1 and not viewing
			manyOpeners[id].Text = `Open {math.min(have, Crates.MOST_AT_ONCE)} at once: {Crates.list[id].name}`
		end
		for name, item in choices do
			item.BackgroundColor3 = if name == choice then HangarMenu.PICKED else HangarMenu.DARK
		end
		local within = player:GetAttribute("DoomsdayWithin")
		showOdds(viewing)
		if viewing then
			buyButton.Text = `Buy for {Crates.list[viewing].price} Scrap`
			info.Text = "Scroll down past the odds to buy."
		else
			info.Text = `{message}\nDoomsday Crate guaranteed within {within or "?"} crates from fights`
		end
		menu.update(true, true)
	end

	for order, name in Crates.CHOICES do
		local item = HangarMenu.button(panel, name, 10 + order)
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
			message = "You got:\n" .. listParts(parts)
		else
			message = "That didn't open. Try again."
		end
		busy = false
		refresh()
	end
	for order, id in FREE do
		local opener = HangarMenu.button(panel, "", 20 + order * 2)
		openers[id] = opener
		opener.Activated:Connect(function()
			openCrates(id, false)
		end)
		local manyOpener = HangarMenu.button(panel, "", 21 + order * 2)
		manyOpeners[id] = manyOpener
		manyOpener.Activated:Connect(function()
			openCrates(id, true)
		end)
	end
	for order, id in FREE do
		if not Crates.list[id].price then
			continue
		end
		local seller = HangarMenu.button(panel, "", 30 + order)
		sellers[id] = seller
		seller.Activated:Connect(function()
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
		refresh()
	end)
	HangarMenu.addTab(menu, "Crates", function()
		menu.show()
		refresh()
	end)
	close.Activated:Connect(function()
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
