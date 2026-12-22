-- Runs in Studio's edit session. Puts two temporary folders in the place, starts a server with two clients, takes the
-- folders out again at once, and prints the result. No script of the game changes, and nothing reaches real data.
local StudioTestService = game:GetService("StudioTestService")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayerScripts = game:GetService("StarterPlayer").StarterPlayerScripts
local NAME = "ClanTest"
local CHECK_ONLY = false --CHECK_ONLY

local function clean()
	for _, place in { ServerScriptService, StarterPlayerScripts } do
		local left = place:FindFirstChild(NAME)
		if left then
			left:Destroy()
		end
	end
end
local function patch(module, pairsOf)
	local source = module.Source
	for _, change in pairsOf do
		local start, stop = string.find(source, change[1], 1, true)
		assert(start, `{module.Name} has no "{change[1]}": the place needs the newest dev first`)
		source = string.sub(source, 1, start - 1) .. change[2] .. string.sub(source, stop + 1)
	end
	module.Source = source
end
-- Gives each button a second way to be pressed, for a window that gets no input.
local HOOK = [[local function TestPress(button, run)
	local event = button:FindFirstChild("TestPress") or Instance.new("BindableEvent")
	event.Name = "TestPress"
	event.Event:Connect(run)
	event.Parent = button
	return button.Activated:Connect(run)
end
]]
local function hook(module)
	local source, count = string.gsub(module.Source, "([%w%.]+)%.Activated:Connect%(", "TestPress(%1, ")
	assert(count > 0, `{module.Name} has no buttons`)
	module.Source = HOOK .. string.gsub(source, "^%-%-!strict", "")
end

local function build()
	local server = Instance.new("Folder")
	server.Name = NAME
	local hall = ServerScriptService.Server.ClanHall:Clone()
	patch(hall, {
		{ 'game:GetService("DataStoreService")', "require(script.Parent.FakeStores)" },
		{ 'game:GetService("MessagingService")', "require(script.Parent.FakeStores)" },
		{ 'inviteEvent.Name = "ClanInvite"', 'inviteEvent.Name = "TestClanInvite"' },
		{ "local KEEP_FOR = 300", "local KEEP_FOR = 1" },
		-- Simulated players have IDs below zero.
		{ "player.UserId <= 0 or ", "" },
	})
	hall.Parent = server
	local remotes = Instance.new("Folder")
	remotes.Name = "Remotes"
	remotes.Parent = server
	local remote = ServerScriptService.Server.Remotes.Clan:Clone()
	patch(remote, {
		{ 'ask.Name = "Clan"', 'ask.Name = "TestClan"' },
		{ "value > 0", "value ~= 0" },
	})
	remote.Parent = remotes
	local stores = Instance.new("ModuleScript")
	stores.Name = "FakeStores"
	stores.Source = [===[
-- Data stores in memory, so the test never touches the game's real ones.
local HttpService = game:GetService("HttpService")
local Fake = {}
local all = {}
local function copy(value)
	return if type(value) == "table" then HttpService:JSONDecode(HttpService:JSONEncode(value)) else value
end
local function store(name)
	local found = all[name]
	if found then
		return found
	end
	local data, made = {}, {}
	function made:GetAsync(key)
		task.wait(0.05)
		return copy(data[key])
	end
	function made:SetAsync(key, value)
		task.wait(0.05)
		data[key] = copy(value)
	end
	function made:RemoveAsync(key)
		task.wait(0.05)
		data[key] = nil
	end
	function made:UpdateAsync(key, change)
		task.wait(0.05)
		local result = change(copy(data[key]))
		if result ~= nil then
			data[key] = copy(result)
		end
		return copy(data[key])
	end
	function made:IncrementAsync(key, by)
		task.wait(0.05)
		data[key] = (data[key] or 0) + by
	end
	function made:GetSortedAsync(_, size)
		task.wait(0.05)
		local rows = {}
		for key, value in data do
			table.insert(rows, { key = key, value = value })
		end
		table.sort(rows, function(a, b)
			return a.value > b.value
		end)
		return {
			GetCurrentPage = function()
				return table.move(rows, 1, math.min(#rows, size), 1, {})
			end,
		}
	end
	all[name] = made
	return made
end
function Fake:GetDataStore(name)
	return store(name)
end
function Fake:GetOrderedDataStore(name)
	return store(name)
end
-- Stands in for MessagingService too: one server has nobody to tell.
function Fake:PublishAsync() end
function Fake:SubscribeAsync() end
return Fake
]===]
	stores.Parent = server
	local driver = Instance.new("Script")
	driver.Name = "Driver"
	driver.Source = [===[
-- Plays the clan steps of D143 with two simulated players and sends the results back with EndTest.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StudioTestService = game:GetService("StudioTestService")
if StudioTestService:GetTestArgs() ~= "ClanTest" then
	return
end
local Archive = require(ReplicatedStorage.Shared.Archive)
local Clans = require(ReplicatedStorage.Shared.Clans)
local Fake = require(script.Parent.FakeStores)
local ClanHall = require(script.Parent.ClanHall)

local ask = Instance.new("RemoteFunction")
ask.Name = "ClanTestStep"
ask.Parent = ReplicatedStorage

local report = {}
local function note(line)
	table.insert(report, line)
	print("CLANTEST " .. line)
end
local function within(seconds, check)
	local ends = os.clock() + seconds
	repeat
		local ok, value = pcall(check)
		if ok and value then
			return value
		end
		task.wait(0.1)
	until os.clock() > ends
	return nil
end
-- Runs a step on a client. Gives up after a while, so a stuck window can't hang the test.
local function on(player, step, ...)
	local done, ok, answer = false, false, "no answer in 25 s"
	local args = table.pack(...)
	task.spawn(function()
		local sent, worked, value = pcall(function()
			return ask:InvokeClient(player, step, table.unpack(args, 1, args.n))
		end)
		if not done then
			done, ok, answer = true, sent and worked, if sent then value else worked
		end
	end)
	within(25, function()
		return done
	end)
	done = true
	return ok, answer
end
local passed, failed = 0, 0
local function check(name, ok, detail)
	if ok then
		passed += 1
	else
		failed += 1
	end
	note(`{if ok then "PASS" else "FAIL"} {name}{if detail ~= nil then ": " .. tostring(detail) else ""}`)
	return ok
end
local function step(player, name, action, ...)
	local ok, answer = on(player, action, ...)
	return check(name, ok, answer)
end
-- Time to take a picture of the windows.
local function shot(name)
	print("CLANSHOT " .. name)
	task.wait(4)
end
local function tagOver(player)
	local head = player.Character and player.Character:FindFirstChild("Head")
	local tag = head and head:FindFirstChild("PilotTag")
	return if tag then tag.Label.Text else ""
end
local function role(player)
	return player:GetAttribute("ClanRole")
end

local function run()
	local pair = within(90, function()
		local list = Players:GetPlayers()
		return #list >= 2 and list
	end)
	if not check("Two players joined", pair ~= nil) then
		return
	end
	table.sort(pair, function(a, b)
		return a.UserId > b.UserId
	end)
	local one, two = pair[1], pair[2]
	check("Both pilots stand in the hangar", within(60, function()
		return tagOver(one) ~= "" and tagOver(two) ~= ""
	end) ~= nil)
	-- The game's own clan code asks the real stores first. Its answer must not come in the middle.
	task.wait(10)
	require(script.Parent.Remotes.Clan).start()
	ClanHall.start()
	-- A clan of a real Roblox account, because simulated players have no avatar for the podium.
	local week = Archive.week(os.time())
	local old = Clans.new("seed", "Old Timers", "OLD1", 1, os.time())
	Fake:GetDataStore("Clans"):SetAsync("seed", old)
	Fake:GetOrderedDataStore(`ClanBoard_{week}`):IncrementAsync("seed", 5000)
	for _, player in pair do
		step(player, `Client of {player.Name} is ready`, "ready")
	end

	local stored, isNew = ClanHall.credit(one.UserId, "studio-test-1")
	check("Paid clan arrives once", stored and isNew and one:GetAttribute("ClanCredits") == 1)
	step(one, "CLAN button opens the window", "open")
	local openedAt = os.clock()
	step(one, "Name and tag can be typed, \"g-rim!\" becomes GRIM", "type", "Grim Reapers", "g-rim!")
	step(one, "The tag shows over the own pilot while typing, with the name", "over", "[GRIM]")
	check("Others don't see it yet", not string.find(tagOver(one), "GRIM"))
	step(one, "Start page fits the screen", "fits")
	shot("start")
	step(one, "START CLAN pressed", "press", "START CLAN")
	check("Clan exists, player 1 leads it", within(10, function()
		return role(one) == "Leader" and one:GetAttribute("ClanTag") == "GRIM"
	end) ~= nil, role(one))
	step(two, "Player 2 sees [GRIM] and the name over player 1", "sees", one.UserId, "GRIM")

	step(one, "INVITE opens the list", "press", "INVITE")
	step(one, "Player 2 is invited", "row", two.DisplayName, "INVITE")
	local invitedAt = os.clock()
	step(two, "The alert shows with the clan", "alert", "GRIM REAPERS")
	step(two, "The alert fits the screen", "alertFits")
	shot("alert")
	step(two, "JOIN pressed", "pressAlert", "JOIN")
	check("Player 2 is a member", within(10, function()
		return role(two) == "Member"
	end) ~= nil, role(two))
	step(two, "Joining opens the clan window for player 2", "text", "GRIM REAPERS")
	step(one, "Player 1 sees [GRIM] over player 2", "sees", two.UserId, "GRIM")

	step(one, "BACK to the roster", "press", "BACK")
	step(one, "The roster lists player 2", "text", two.DisplayName)
	step(one, "Player 2's buttons open", "row", two.DisplayName, "")
	step(one, "The roster fits the screen", "fits")
	shot("roster")
	step(one, "MAKE OFFICER pressed", "press", "MAKE OFFICER")
	check("Player 2 is an officer", within(10, function()
		return role(two) == "Officer"
	end) ~= nil, role(two))
	step(one, "Buttons open again", "row", two.DisplayName, "")
	step(one, "HAND OVER CLAN pressed twice", "pressTwice", "HAND OVER CLAN")
	check("Player 2 leads, player 1 is an officer", within(10, function()
		return role(two) == "Leader" and role(one) == "Officer"
	end) ~= nil, `{role(one)}, {role(two)}`)
	step(two, "Player 1's buttons open", "row", one.DisplayName, "")
	step(two, "Handed back", "pressTwice", "HAND OVER CLAN")
	check("Player 1 leads again", within(10, function()
		return role(one) == "Leader" and role(two) == "Officer"
	end) ~= nil, `{role(one)}, {role(two)}`)

	ClanHall.addScore(one, 1234)
	ClanHall.addScore(two, 766)
	-- The window reads the board again after a minute.
	task.wait(math.max(0, openedAt + 65 - os.clock()))
	step(one, "TOP CLANS opens", "press", "TOP CLANS")
	step(one, "The clan is on the board with both scores", "text", "2,000")
	step(one, "The podium shows the first clan's tag", "text", "[OLD1]")
	step(one, "The podium shows an avatar", "avatar")
	step(one, "Top clans fits the screen", "fits")
	shot("podium")
	step(one, "MY CLAN opens", "press", "MY CLAN")
	step(one, "The roster shows player 1's score", "text", "1,234")

	step(one, "Player 2's buttons open for removing", "row", two.DisplayName, "")
	local before = os.clock()
	step(one, "REMOVE pressed twice", "pressTwice", "REMOVE")
	local gone = within(10, function()
		return two:GetAttribute("ClanTag") == nil and not string.find(tagOver(two), "GRIM")
	end)
	check("Player 2's tag goes", gone ~= nil, string.format("%.1f s after the taps began", os.clock() - before))
	step(two, "Player 2's window offers to start a clan", "text", "START A CLAN")

	-- A no, and the way back in through the Invites tab.
	-- The first invite's two minutes keep the button away.
	task.wait(math.max(0, invitedAt + Clans.INVITE_SECONDS + 3 - os.clock()))
	step(one, "INVITE opens the list again", "press", "INVITE")
	step(one, "Invited again", "row", two.DisplayName, "INVITE")
	step(two, "INVITES tab opens", "press", "INVITES")
	step(two, "NO pressed", "press", "NO")
	step(two, "The invite is gone", "text", "No invites right now")
	check("Player 2 stays out", role(two) == nil)

	step(one, "Window closes", "close")
	step(two, "Window closes for player 2", "close")
	step(one, "The view goes back behind the pilot", "view")
	check("Player 1 leaves as the last pilot", ClanHall.leave(one) == nil and role(one) == nil)
	step(one, "How the clicks went", "clicks")
	step(two, "How the clicks went for player 2", "clicks")
end

local ok, problem = xpcall(run, debug.traceback)
if not ok then
	failed += 1
	note("FAIL the run stopped: " .. tostring(problem))
end
note(`DONE {passed} passed, {failed} failed`)
StudioTestService:EndTest(table.concat(report, "\n"))
]===]
	driver.Parent = server

	local client = StarterPlayerScripts.Client:Clone()
	client.Name = NAME
	for _, item in client:GetDescendants() do
		if item:IsA("BaseScript") then
			item:Destroy()
		end
	end
	patch(client.HangarMenu, {
		{ 'gui.Name = "FoldedMenu"', 'gui.Name = "TestFoldedMenu"' },
		{ "gui.Name = name", 'gui.Name = "Test" .. name' },
	})
	hook(client.HangarMenu)
	patch(client.ClanAlert, { { 'InviteAlert.create("ClanAlert"', 'InviteAlert.create("TestClanAlert"' } })
	patch(client.ClanLink, {
		{ 'WaitForChild("Clan", 30)', 'WaitForChild("TestClan", 30)' },
		{ 'WaitForChild("ClanInvite"', 'WaitForChild("TestClanInvite"' },
	})
	hook(client.ClanScreen)
	hook(client.ClanAlert)
	local steps = Instance.new("LocalScript")
	steps.Name = "Driver"
	steps.Source = [===[
-- Does one player's part of the clan test: finds what is on the screen and clicks it like a mouse would.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ask = ReplicatedStorage:WaitForChild("ClanTestStep", 30)
if not ask then
	return
end
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local real, direct, why = 0, 0, ""

-- The game's own clan screens would cover the ones under test.
task.spawn(function()
	while true do
		for _, name in { "Clan", "ClanAlert", "FoldedMenu" } do
			local gui = playerGui:FindFirstChild(name)
			if gui then
				gui.Enabled = false
			end
		end
		task.wait(0.5)
	end
end)
task.spawn(require(script.Parent:WaitForChild("ClanScreen")).start)

local function within(seconds, check)
	local ends = os.clock() + seconds
	repeat
		local ok, value = pcall(check)
		if ok and value then
			return value
		end
		task.wait(0.1)
	until os.clock() > ends
	return nil
end
local function isSeen(item)
	local at = item
	while at and at:IsA("GuiObject") do
		if not at.Visible then
			return false
		end
		at = at.Parent
	end
	return at ~= nil and at:IsA("ScreenGui") and at.Enabled
end
local function plain(text)
	return (string.gsub(text, "<[^>]->", ""))
end
local function window()
	return playerGui:WaitForChild("TestClan", 20)
end
local function alertGui()
	return playerGui:WaitForChild("TestClanAlert", 20)
end
local function buttonIn(root, words)
	for _, item in root:GetDescendants() do
		if item:IsA("TextButton") and isSeen(item) and item:FindFirstChild("TestPress") then
			local text = string.upper(plain(item.Text))
			local start = string.sub(text, 1, #words)
			-- INVITE must not find INVITES [3].
			if (words == "" and text == "") or (words ~= "" and start == words and not string.match(text, "^%u", #words + 1)) then
				return item
			end
		end
	end
	return nil
end
local function click(button)
	local pressed = false
	local listening = button.Activated:Connect(function()
		pressed = true
	end)
	local list = button:FindFirstAncestorOfClass("ScrollingFrame")
	if list then
		local low = button.AbsolutePosition.Y + button.AbsoluteSize.Y - list.AbsolutePosition.Y - list.AbsoluteSize.Y
		if low > 0 then
			list.CanvasPosition += Vector2.new(0, low)
			task.wait(0.1)
		end
	end
	local ok, problem = pcall(function()
		local mouse = UserInputService:CreateVirtualInput()
		mouse.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
		local at = button.AbsolutePosition + button.AbsoluteSize / 2
		mouse:SendMousePosition(at)
		task.wait(0.05)
		mouse:SendMouseButton(at, Enum.UserInputType.MouseButton1, true)
		task.wait(0.05)
		mouse:SendMouseButton(at, Enum.UserInputType.MouseButton1, false)
	end)
	within(0.4, function()
		return pressed
	end)
	listening:Disconnect()
	if pressed then
		real += 1
	else
		-- The window may have drawn the button again: then the new one got the click.
		assert(button.Parent, `the button "{plain(button.Text)}" was replaced during the click`)
		direct += 1
		why = if ok then "the click didn't arrive" else tostring(problem)
		button.TestPress:Fire()
	end
end
local function press(root, words, seconds)
	local button = within(seconds or 8, function()
		return buttonIn(root, words)
	end)
	assert(button, `no button {words}`)
	click(button)
end
-- The line of a list that names a pilot.
local function rowOf(name)
	for _, item in window():GetDescendants() do
		if item:IsA("TextLabel") and isSeen(item) and plain(item.Text) == name then
			return item.Parent
		end
	end
	return nil
end
local function hasText(root, words)
	for _, item in root:GetDescendants() do
		if (item:IsA("TextLabel") or item:IsA("TextButton")) and isSeen(item) then
			if string.find(string.upper(plain(item.Text)), string.upper(words), 1, true) then
				return true
			end
		end
	end
	return false
end
-- The CLAN button at the edge of the hangar. It shows an icon, so it is found by where it is.
local function toggle()
	for _, item in window():GetChildren() do
		if item:IsA("TextButton") and item.Visible and item:FindFirstChild("TestPress") then
			return item
		end
	end
	return nil
end
-- What is cut off or outside the screen. Text in a list may be scrolled away.
local function problemsIn(root)
	local size, found = root.AbsoluteSize, {}
	for _, item in root:GetDescendants() do
		if not item:IsA("GuiObject") or not isSeen(item) or item:FindFirstAncestorOfClass("ScrollingFrame") then
			continue
		end
		local at, big = item.AbsolutePosition - root.AbsolutePosition, item.AbsoluteSize
		local words = if item:IsA("TextLabel") or item:IsA("TextButton") then plain(item.Text) else ""
		if words ~= "" then
			if at.X < -1 or at.Y < -1 or at.X + big.X > size.X + 1 or at.Y + big.Y > size.Y + 1 then
				table.insert(found, `"{words}" is off the screen`)
			elseif not item.TextFits and item.TextTransparency < 1 then
				table.insert(found, `"{words}" is cut off`)
			end
		end
	end
	assert(#found == 0, table.concat(found, "; "))
	return `{size.X} x {size.Y}`
end
local function over(user)
	local other = Players:GetPlayerByUserId(user)
	return plain(other.Character.Head.PilotTag.Label.Text), other.DisplayName
end

local steps = {}
-- On a small window the buttons fold into one, which has to be pressed first.
local function edge(seconds)
	local fold = playerGui:FindFirstChild("TestFoldedMenu")
	local found = within(seconds, function()
		return toggle() or (fold and isSeen(fold.Menu) and fold.Menu)
	end)
	if found and fold and found == fold.Menu then
		click(found)
		return within(3, toggle)
	end
	return found
end
function steps.ready()
	local gui = window()
	assert(gui, "the clan window was never made")
	assert(edge(20), "the CLAN button never showed in the hangar")
	return `{gui.AbsoluteSize.X} x {gui.AbsoluteSize.Y}`
end
function steps.open()
	local button = edge(8)
	assert(button, "no CLAN button")
	click(button)
	assert(within(5, function()
		return buttonIn(window(), "TOP CLANS")
	end), "the window stayed shut")
end
function steps.type(name, tag)
	local boxes = within(8, function()
		local list = {}
		for _, item in window():GetDescendants() do
			if item:IsA("TextBox") and isSeen(item) then
				table.insert(list, item)
			end
		end
		return #list == 2 and list
	end)
	assert(boxes, "no boxes for a name and a tag")
	table.sort(boxes, function(a, b)
		return a.AbsolutePosition.X < b.AbsolutePosition.X
	end)
	boxes[1].Text = name
	boxes[2].Text = tag
	task.wait(0.3)
	assert(boxes[1].Text == name and boxes[2].Text == "GRIM", `they say {boxes[1].Text} and {boxes[2].Text}`)
end
function steps.over(words)
	local said = ""
	assert(within(3, function()
		local text, name = over(player.UserId)
		said = text
		return string.find(text, words, 1, true) and string.find(text, name, 1, true)
	end), `it says {said}`)
	return said
end
function steps.sees(user, tag)
	local said = ""
	assert(within(8, function()
		local text, name = over(user)
		said = text
		return string.find(text, `[{tag}]`, 1, true) and string.find(text, name, 1, true)
	end), `it says {said}`)
	return said
end
function steps.press(words)
	press(window(), words)
end
function steps.pressTwice(words)
	press(window(), words)
	press(window(), "TAP AGAIN", 2)
end
function steps.row(name, words)
	local button = within(12, function()
		local row = rowOf(name)
		return row and buttonIn(row, words)
	end)
	assert(button, `no button {words} for {name}`)
	click(button)
end
function steps.text(words)
	assert(within(23, function()
		return hasText(window(), words)
	end), `"{words}" never showed`)
end
function steps.fits()
	task.wait(0.5)
	return problemsIn(window())
end
function steps.alert(words)
	assert(within(8, function()
		return hasText(alertGui(), words) and hasText(alertGui(), "[GRIM]")
	end), "it never showed")
end
function steps.alertFits()
	task.wait(0.5)
	return problemsIn(alertGui())
end
function steps.pressAlert(words)
	press(alertGui(), words)
end
function steps.avatar()
	assert(within(15, function()
		for _, item in window():GetDescendants() do
			if item:IsA("ViewportFrame") and isSeen(item) and item:FindFirstChildWhichIsA("Model", true) then
				return true
			end
		end
		return false
	end), "the first stand stays empty")
end
function steps.close()
	press(window(), "X")
	assert(within(3, function()
		return not buttonIn(window(), "TOP CLANS")
	end), "the window stayed open")
end
-- With the window shut, the pilot is in the middle of the screen again.
function steps.view()
	task.wait(1.5)
	local camera = workspace.CurrentCamera
	local at = camera:WorldToViewportPoint(player.Character.Head.Position)
	local share = at.X / camera.ViewportSize.X
	assert(math.abs(share - 0.5) < 0.05, string.format("the pilot is at %.2f of the width", share))
	return string.format("%.1f studs away", (camera.CFrame.Position - player.Character.Head.Position).Magnitude)
end
function steps.clicks()
	return `{real} real clicks, {direct} direct calls. {why}`
end

ask.OnClientInvoke = function(step, ...)
	return pcall(steps[step], ...)
end
]===]
	steps.Parent = client
	return server, client
end

clean()
local server, client = build()
if CHECK_ONLY then
	server:Destroy()
	client:Destroy()
	return "ready: every patch fits this place"
end
server.Parent = ServerScriptService
client.Parent = StarterPlayerScripts
task.spawn(function()
	local ok, result = pcall(function()
		return StudioTestService:ExecuteMultiplayerTestAsync(2, NAME)
	end)
	clean()
	print("CLANTEST RESULT " .. (if ok then "" else "could not start: ") .. tostring(result))
end)
-- The test has its own copy of the place by now.
task.delay(20, clean)
return "started: look for CLANTEST RESULT in the output"
