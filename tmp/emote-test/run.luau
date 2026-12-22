-- Runs in Studio's edit session. Puts two temporary scripts in the place, starts a server with two clients, takes the
-- scripts out again, and prints the result. No script of the game changes, and nothing is saved.
local StudioTestService = game:GetService("StudioTestService")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayerScripts = game:GetService("StarterPlayer").StarterPlayerScripts
local NAME = "EmoteTest"
local CHECK_ONLY = false --CHECK_ONLY

local function clean()
	for _, place in { ServerScriptService, StarterPlayerScripts } do
		local left = place:FindFirstChild(NAME)
		if left then
			left:Destroy()
		end
	end
end
-- The newest thing this tests is the player's own sign on the screen.
local signCode = StarterPlayerScripts.Client:FindFirstChild("SquadSigns")
local finder = ServerScriptService.Server:FindFirstChild("SquadFinder")
assert(
	signCode and finder and string.find(signCode.Source, "OwnSquadSign", 1, true),
	"the place needs the newest dev first: OwnSquadSign is missing"
)
if CHECK_ONLY then
	return "ready: this place has the code to test"
end
clean()
local server = Instance.new("Script")
server.Name = NAME
server.Source = [===[
-- Plays the open steps of D155 with two simulated players and sends the results back with EndTest.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StudioTestService = game:GetService("StudioTestService")
if StudioTestService:GetTestArgs() ~= "EmoteTest" then
	return
end
local ask = Instance.new("RemoteFunction")
ask.Name = "EmoteTestStep"
ask.Parent = ReplicatedStorage

local report, passed, failed = {}, 0, 0
local function note(line)
	table.insert(report, line)
	print("EMOTETEST " .. line)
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
local function check(name, ok, detail)
	if ok then
		passed += 1
	else
		failed += 1
	end
	note(`{if ok then "PASS" else "FAIL"} {name}{if detail ~= nil then ": " .. tostring(detail) else ""}`)
end
-- Runs a step on a client. Gives up after a while, so a stuck window can't hang the test.
local function step(player, name, action, ...)
	local done, ok, answer = false, false, "no answer in 30 s"
	local args = table.pack(...)
	task.spawn(function()
		local sent, worked, value = pcall(function()
			return ask:InvokeClient(player, action, table.unpack(args, 1, args.n))
		end)
		if not done then
			done, ok, answer = true, sent and worked, if sent then value else worked
		end
	end)
	within(30, function()
		return done
	end)
	done = true
	check(name, ok, answer)
	return ok
end
-- Time to take a picture of the windows.
local function shot(name)
	print("EMOTESHOT " .. name)
	task.wait(4)
end
-- Puts the first pilot this many studs beside the second one.
local function bring(mover, still, studs)
	mover.Character:PivotTo(still.Character:GetPivot() * CFrame.new(studs, 0, 0))
	task.wait(1)
end

local function run()
	local pair = within(90, function()
		local list = Players:GetPlayers()
		return #list >= 2 and list
	end)
	check("Two players joined", pair ~= nil)
	if not pair then
		return
	end
	table.sort(pair, function(a, b)
		return a.UserId > b.UserId
	end)
	local one, two = pair[1], pair[2]
	check("Both pilots stand in the hangar", within(60, function()
		return one.Character.HumanoidRootPart and two.Character.HumanoidRootPart
	end) ~= nil)
	-- The saves and mechs load.
	task.wait(10)
	local function isLooking()
		return one:GetAttribute("LookingForGroup") == true
	end

	bring(two, one, 7)
	step(one, "G opens the emote wheel with eight moving figures", "open")
	step(one, "The wheel fits the screen", "fits", "EmoteWheel")
	step(one, "No name touches the gap to the next wedge", "names")
	step(one, "No text of the game shows through the wheel", "behind")
	shot("wheel")
	step(one, "Dance", "take", "DANCE")
	step(two, "Player 2 sees player 1 dance", "dances", one.UserId, true)
	step(one, "A jump ends it", "jump")
	step(two, "Player 2 sees it end", "dances", one.UserId, false)
	task.wait(2)

	step(one, "Squad up", "take", "SQUAD UP")
	local wasUp = within(4, isLooking) ~= nil
	check("The server put the sign up", wasUp)
	step(one, "The sign is on player 1's own screen", "sign", one.UserId, 12)
	shot("own sign, normal camera")
	step(one, "It is still on screen with the camera close", "sign", one.UserId, 6)
	shot("own sign, close camera")
	step(two, "Player 2 sees the sign and the raised arm", "sign", one.UserId, 12)
	shot("player 2 sees the sign")
	step(two, "Player 2 sees it up close", "sign", one.UserId, 5)
	shot("player 2 sees the sign, close")
	step(two, "Player 2's camera is free again", "camera")
	one.Character:PivotTo(one.Character:GetPivot() * CFrame.new(0, 0, 6))
	-- Without a sign before, its absence proves nothing.
	if wasUp then
		check("Walking away takes the sign down", within(3, function()
			return not isLooking()
		end) ~= nil)
		step(two, "Player 2 sees it go", "noSign", one.UserId)
	else
		note("SKIP walking away: there was no sign")
	end

	local function teamUp(round)
		bring(two, one, 7)
		step(one, `Squad up again, {round}`, "take", "SQUAD UP")
		local isUp = within(4, isLooking) ~= nil
		check("The sign is up", isUp)
		if not isUp then
			note("SKIP teaming up: there is no sign")
			return false
		end
		local teamed = step(two, "T, then Team up", "teamUp", one.UserId)
		step(two, "Player 2's camera is free again", "camera")
		step(one, "The ride to Duo counts down for player 1", "ride", two.DisplayName)
		step(two, "And for player 2", "ride", one.DisplayName)
		if teamed then
			check("The sign is gone once they team up", not isLooking())
		end
		return teamed
	end
	if teamUp("first time") then
		shot("ride")
		step(two, "STAY calls it off", "stay")
		step(one, "Player 1 reads that player 2 stayed", "bar", "STAYED IN SOLO", 4)
		task.wait(5)
	end
	if teamUp("second time") then
		step(one, "Nobody stays: player 1 reads that Duo can't be reached", "bar", "REACH DUO", 28)
		step(two, "And player 2", "bar", "REACH DUO", 4)
		task.wait(5)
	end

	step(one, "CHANGE EMOTES opens the screen", "change")
	step(one, "The screen fits", "fits", "ChangeEmotes")
	shot("change emotes")
	step(one, "Dance goes to the top", "swap")
	step(one, "DONE closes it", "done")
	-- The way the save goes into the store and comes back out.
	local PlayerData = require(game:GetService("ServerScriptService").Server.PlayerData)
	local SaveRecord = require(ReplicatedStorage.Shared.SaveRecord)
	local HttpService = game:GetService("HttpService")
	local wanted = "Dance Wave Point Cheer Laugh SquadUp Groove Shuffle"
	local function kept()
		local save = PlayerData.get(one)
		local text = HttpService:JSONEncode({ save = save })
		local back = SaveRecord.peek(HttpService:JSONDecode(text))
		return if back then table.concat(back.emotes, " ") else "no save"
	end
	local isKept = within(4, function()
		return kept() == wanted
	end) ~= nil
	check("The order is in the save, and reads back", isKept, kept())
	if isKept and step(one, "Player 1 sends a made-up order", "cheat") then
		task.wait(1)
		check("The server ignores it", kept() == wanted, kept())
	end
	step(one, "G shows Dance at the top", "first", "DANCE")
	shot("wheel in the new order")
	step(one, "How the input went", "input")
	step(two, "How the input went for player 2", "input")
end

local ok, problem = xpcall(run, debug.traceback)
if not ok then
	failed += 1
	note("FAIL the run stopped: " .. tostring(problem))
end
note(`DONE {passed} passed, {failed} failed`)
StudioTestService:EndTest(table.concat(report, "\n"))
]===]
server.Parent = ServerScriptService
local client = Instance.new("LocalScript")
client.Name = NAME
client.Source = [===[
-- Does one player's part of the emote test: looks at the screen and uses keys and the mouse like a player would. Where a
-- window gets no input, it calls what the button calls, and says so.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ask = ReplicatedStorage:WaitForChild("EmoteTestStep", 30)
if not ask then
	return
end
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local real, direct, why = 0, 0, ""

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
	return at ~= nil and at:IsA("LayerCollector") and at.Enabled
end
local function plain(text)
	return (string.gsub(text, "<[^>]->", ""))
end
local function find(gui, words, kind)
	local root = playerGui:FindFirstChild(gui)
	for _, item in if root then root:GetDescendants() else {} do
		if item:IsA(kind or "GuiObject") and (item:IsA("TextLabel") or item:IsA("TextButton")) and isSeen(item) then
			if string.find(string.upper(plain(item.Text)), string.upper(words), 1, true) then
				return item
			end
		end
	end
	return nil
end
local function count(worked, problem)
	if worked then
		real += 1
	else
		direct += 1
		why = problem or "it didn't arrive"
	end
end
-- Presses a key. Returns whether `check` came true.
local function key(code, check)
	local ok, problem = pcall(function()
		local input = UserInputService:CreateVirtualInput()
		input:SendKey(true, code, false)
		task.wait(0.05)
		input:SendKey(false, code, false)
	end)
	local worked = ok and within(1, check) ~= nil
	count(worked, if ok then nil else tostring(problem))
	return worked
end
local function click(button, check)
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
	local worked = ok and within(1.5, check) ~= nil
	count(worked, if ok then nil else tostring(problem))
	return worked
end
local function shown(name)
	local gui = playerGui:FindFirstChild(name)
	local cover = gui and gui:FindFirstChildOfClass("TextButton")
	return cover ~= nil and cover.Visible
end
local function emotesShown()
	return shown("EmoteWheel")
end
local function pilotShown()
	return shown("PilotWheel")
end
local Shared = ReplicatedStorage:WaitForChild("Shared")
local List = require(Shared:WaitForChild("Emotes"))
local Client = player:WaitForChild("PlayerScripts"):WaitForChild("Client")
local function promptPart()
	for _, other in Players:GetPlayers() do
		local root = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart")
		local prompt = root and root:FindFirstChild("Interact")
		if prompt then
			return prompt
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
		local words = if item:IsA("TextLabel") or item:IsA("TextButton") then plain(item.Text) else ""
		local at, big = item.AbsolutePosition - root.AbsolutePosition, item.AbsoluteSize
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
local CODES = { "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight" }
-- Closes a wheel that an earlier step left open, so one failure doesn't fail everything after it.
local function closeWheel(gui, isShown)
	local function isShut()
		return not isShown()
	end
	if isShown() and gui == "EmoteWheel" then
		key(Enum.KeyCode.G, isShut)
	end
	if isShown() then
		-- The middle of the wheel closes it.
		click(playerGui[gui]:FindFirstChildOfClass("TextButton"):FindFirstChildOfClass("Frame"), isShut)
	end
	assert(isShut(), `{gui} can't be closed`)
end
-- Takes a slice by the number in front of its name. Roblox refuses a simulated key 1, so the first slice gets a click.
local function pick(gui, words, isShown)
	local label = find(gui, words, "TextLabel")
	assert(label, `no slice {words}`)
	local number = tonumber(string.match(plain(label.Text), "^(%d)"))
	local function isShut()
		return not isShown()
	end
	-- The phone wheel has no numbers.
	return (number and number > 1 and key(Enum.KeyCode[CODES[number]], isShut)) or click(label, isShut)
end
local function characterOf(user)
	local other = Players:GetPlayerByUserId(user)
	return other and other.Character
end
local function animationOf(id)
	for _, emote in List.list do
		if emote.id == id then
			return string.match(emote.animation or "", "%d+")
		end
	end
	return nil
end
local function isPlaying(character, id)
	local animator = character:FindFirstChildOfClass("Humanoid"):FindFirstChildOfClass("Animator")
	for _, track in animator:GetPlayingAnimationTracks() do
		if string.match(track.Animation and track.Animation.AnimationId or "", "%d+") == animationOf(id) then
			return true
		end
	end
	return false
end
-- The round frame of the wheel, and its middle.
local function ringOf()
	local ring = playerGui.EmoteWheel:FindFirstChildOfClass("TextButton"):FindFirstChildOfClass("Frame")
	return ring, ring.AbsolutePosition + ring.AbsoluteSize / 2
end

local steps = {}
function steps.open()
	closeWheel("EmoteWheel", emotesShown)
	assert(within(20, function()
		return require(Client.StatsLink).canOpen
	end), "the pilot isn't free in the hangar")
	task.wait(0.3)
	assert(key(Enum.KeyCode.G, emotesShown), "it stayed shut, or this window gets no keys")
	-- The figures load once, right after joining.
	local figures = 0
	within(10, function()
		figures = 0
		for _, item in playerGui.EmoteWheel:GetDescendants() do
			if item:IsA("ViewportFrame") and item:FindFirstChildWhichIsA("Model", true) then
				figures += 1
			end
		end
		return figures == 8
	end)
	assert(figures == 8, `{figures} figures`)
end
function steps.names()
	local ring, middle = ringOf()
	local found, checked = {}, 0
	for _, item in ring:GetDescendants() do
		local place = item:IsA("TextLabel") and tonumber(string.match(item.Text, "^(%d)  "))
		if place then
			checked += 1
			local at, half = item.AbsolutePosition + item.AbsoluteSize / 2 - middle, item.TextBounds / 2
			-- How far each corner is from the two lines in the middle of the gaps.
			local center = math.rad(-90 + (place - 1) * 45)
			local least = math.huge
			for _, x in { -half.X, half.X } do
				for _, y in { -half.Y, half.Y } do
					local corner = at + Vector2.new(x, y)
					for _, side in { -1, 1 } do
						local angle = center + side * math.rad(22.5)
						local across = corner.Y * math.cos(angle) - corner.X * math.sin(angle)
						least = math.min(least, -side * across)
					end
				end
			end
			-- Half of the gap of 5 pixels.
			if least < 2.5 then
				table.insert(found, string.format("%s by %.1f px", item.Text, 2.5 - least))
			end
		end
	end
	if checked == 0 and ring.AbsoluteSize.Y < 400 then
		return "skipped, the phone wheel has no numbers"
	end
	assert(checked == 8, `found {checked} names`)
	assert(#found == 0, table.concat(found, "; "))
end
function steps.behind()
	task.wait(1)
	local ring, middle = ringOf()
	local found = {}
	for _, gui in playerGui:GetChildren() do
		if not gui:IsA("ScreenGui") or gui.Name == "EmoteWheel" then
			continue
		end
		for _, item in gui:GetDescendants() do
			if (item:IsA("TextLabel") or item:IsA("TextButton")) and item.Text ~= "" and isSeen(item) then
				local at = item.AbsolutePosition + item.AbsoluteSize / 2 - middle
				if at.Magnitude < ring.AbsoluteSize.X / 2 and item.TextTransparency < 1 then
					table.insert(found, `"{plain(item.Text)}" of {gui.Name}`)
				end
			end
		end
	end
	assert(#found == 0, table.concat(found, "; "))
end
function steps.take(words)
	if not emotesShown() then
		steps.open()
	end
	if pick("EmoteWheel", words, emotesShown) then
		return nil
	end
	closeWheel("EmoteWheel", emotesShown)
	assert(words == "SQUAD UP", "neither the key nor a click took it")
	require(Client.SquadSigns).look()
	return "called directly"
end
function steps.dances(user, wanted)
	assert(within(4, function()
		return isPlaying(characterOf(user), "Dance") == wanted
	end), if wanted then "no dance" else "still dancing")
end
function steps.jump()
	assert(isPlaying(player.Character, "Dance"), "it had ended before")
	key(Enum.KeyCode.Space, function()
		return not isPlaying(player.Character, "Dance")
	end)
	if isPlaying(player.Character, "Dance") then
		player.Character:FindFirstChildOfClass("Humanoid").Jump = true
	end
	assert(within(2, function()
		return not isPlaying(player.Character, "Dance")
	end), "it went on")
end
local function signOf(user)
	-- The player's own sign is on the screen, everyone else's over their head.
	if user == player.UserId then
		local own = playerGui:FindFirstChild("OwnSquadSign")
		return if own and own.Enabled and own:FindFirstChildOfClass("Frame") then own else nil
	end
	local character = characterOf(user)
	for _, gui in playerGui:GetChildren() do
		if gui.Name == "SquadSign" and gui.Adornee and gui.Adornee:IsDescendantOf(character) then
			return gui
		end
	end
	return nil
end
-- The corners of a sign on the screen, counted from under Roblox's bar.
local function cornersOf(sign)
	if sign:IsA("ScreenGui") then
		local frame = sign:FindFirstChildOfClass("Frame")
		return frame.AbsolutePosition, frame.AbsolutePosition + frame.AbsoluteSize
	end
	local camera = workspace.CurrentCamera
	local up, back = camera.CFrame.UpVector * sign.StudsOffset.Y, camera.CFrame.LookVector * -sign.StudsOffset.Z
	local spot = camera:WorldToViewportPoint(sign.Adornee.Position + up + back)
	assert(spot.Z > 0, "it is behind the camera")
	local size = Vector2.new(sign.Size.X.Offset, sign.Size.Y.Offset)
	local middle = Vector2.new(spot.X + sign.SizeOffset.X * size.X, spot.Y - sign.SizeOffset.Y * size.Y)
		- game:GetService("GuiService"):GetGuiInset()
	return middle - size / 2, middle + size / 2
end
function steps.sign(user, zoom)
	player.CameraMinZoomDistance = 0.5
	player.CameraMaxZoomDistance = zoom
	player.CameraMinZoomDistance = zoom
	local camera, character = workspace.CurrentCamera, characterOf(user)
	if user ~= player.UserId then
		-- Looks at the other pilot from here.
		camera.CameraType = Enum.CameraType.Scriptable
		local head = character.Head.Position
		camera.CFrame = CFrame.lookAt(head + character:GetPivot().LookVector * zoom + Vector3.yAxis * 2, head)
	end
	local sign = within(5, function()
		return signOf(user)
	end)
	task.wait(1)
	local ok, problem = pcall(function()
		assert(sign, "there is no sign")
		assert(find(sign.Name, "LOOKING FOR SQUAD"), "it has no title")
		assert(find(sign.Name, "1 OF 2"), "it doesn't say 1 of 2")
		local from, to = cornersOf(sign)
		local screen = playerGui.MatchHud.AbsoluteSize
		assert(from.X >= 0 and from.Y >= 0 and to.X <= screen.X and to.Y <= screen.Y, `it is at {from} to {to} of {screen}`)
		for _, name in { "MatchPlate", "NextMatch" } do
			local piece = playerGui.MatchHud:FindFirstChild(name, true)
			if piece and piece.Visible then
				local at, ends = piece.AbsolutePosition, piece.AbsolutePosition + piece.AbsoluteSize
				local isBeside = to.X <= at.X or from.X >= ends.X or to.Y <= at.Y or from.Y >= ends.Y
				assert(isBeside, `{name} covers it`)
			end
		end
		for _, control in game:GetService("CollectionService"):GetTagged("Control") do
			if control:IsA("GuiObject") and isSeen(control) and control:IsDescendantOf(playerGui) then
				local at, ends = control.AbsolutePosition, control.AbsolutePosition + control.AbsoluteSize
				local isBeside = to.X <= at.X or from.X >= ends.X or to.Y <= at.Y or from.Y >= ends.Y
				assert(isBeside, `the button {control:GetFullName()} covers it`)
			end
		end
		assert(user == player.UserId or sign.AlwaysOnTop, "the rig or a wall can hide it")
		assert(character.RightHand.Position.Y > character.Head.Position.Y, "the arm is down")
	end)
	-- The camera stays like this for the picture.
	assert(ok, problem)
end
function steps.camera()
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
end
function steps.noSign(user)
	assert(within(3, function()
		return not signOf(user)
	end), "it stayed")
	assert(within(2, function()
		local character = characterOf(user)
		return character.RightHand.Position.Y < character.Head.Position.Y
	end), "the arm stayed up")
end
function steps.teamUp(user)
	closeWheel("PilotWheel", pilotShown)
	-- Roblox only shows a prompt that is on the screen, so look over the own shoulder at the other pilot.
	local camera, other = workspace.CurrentCamera, characterOf(user).Head.Position
	local own = player.Character.Head.Position
	local away = ((own - other) * Vector3.new(1, 0, 1)).Unit
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(own + away * 6 + Vector3.yAxis * 3, other)
	assert(within(8, function()
		return playerGui:FindFirstChild("InteractPrompt")
	end), "no prompt to press")
	if not key(Enum.KeyCode.T, pilotShown) then
		local prompt = promptPart()
		assert(prompt, "no prompt part")
		prompt:InputHoldBegin()
		task.wait(0.1)
		prompt:InputHoldEnd()
	end
	assert(within(3, pilotShown), "the wheel stayed shut")
	assert(find("PilotWheel", "TEAM UP"), "no slice TEAM UP")
	assert(not find("PilotWheel", "INVITE TO SQUAD"), "INVITE TO SQUAD is there too")
	if not pick("PilotWheel", "TEAM UP", pilotShown) then
		closeWheel("PilotWheel", pilotShown)
		local worked, problem = ReplicatedStorage.SquadSign:InvokeServer("join", user)
		assert(worked, problem)
		return "called directly"
	end
end
function steps.ride(name)
	assert(within(4, function()
		return find("SquadRide", `GOING TO DUO WITH {name}`)
	end), "no countdown")
end
function steps.stay()
	local button = find("SquadRide", "STAY", "TextButton")
	assert(button, "no STAY button")
	if not click(button, function()
		return not find("SquadRide", "GOING TO DUO")
	end) then
		ReplicatedStorage.SquadSign:InvokeServer("stay")
		assert(within(2, function()
			return not find("SquadRide", "GOING TO DUO")
		end), "the countdown went on")
		return "called directly"
	end
end
function steps.bar(words, seconds)
	assert(within(seconds, function()
		return find("SquadRide", words)
	end), "it never showed")
end
local function changeShown()
	return find("ChangeEmotes", "DONE", "TextButton")
end
function steps.change()
	steps.open()
	local button = find("EmoteWheel", "CHANGE EMOTES", "TextButton")
	assert(button, "no button")
	if not click(button, changeShown) then
		if emotesShown() then
			key(Enum.KeyCode.G, function()
				return not emotesShown()
			end)
		end
		require(Client.EmoteScreen).open()
		assert(within(2, changeShown), "the screen stayed shut")
		return "called directly"
	end
end
function steps.swap()
	local function isDone()
		return string.match(player:GetAttribute(List.ORDER) or "", "^Dance,") ~= nil
	end
	local card = nil
	for _, item in playerGui.ChangeEmotes:GetDescendants() do
		-- The name on the card is a child of the card. The one on the wheel isn't.
		if item:IsA("TextLabel") and item.Text == "DANCE" and item.Parent:IsA("TextButton") and isSeen(item) then
			card = item.Parent
		end
	end
	assert(card, "no card for Dance")
	local isPicked = click(card, function()
		return find("ChangeEmotes", "Pick a place")
	end)
	if isPicked then
		for _, item in playerGui.ChangeEmotes:GetDescendants() do
			if item:IsA("TextLabel") and isSeen(item) and string.match(item.Text, "SQUAD UP$") then
				if not item.Parent:IsA("TextButton") and click(item, isDone) then
					return
				end
			end
		end
	end
	local ids = {}
	for index, emote in List.list do
		ids[index] = emote.id
	end
	local moved = List.moved(ids, "Dance", 1)
	player:SetAttribute(List.ORDER, table.concat(moved, ","))
	ReplicatedStorage.OrderEmotes:FireServer(moved)
	return `called directly, the card {if isPicked then "was" else "wasn't"} picked`
end
function steps.done()
	-- The screen sends the order within 0.6 seconds.
	task.wait(1)
	local button = changeShown()
	assert(button, "no DONE button")
	if not click(button, function()
		return not changeShown()
	end) then
		require(Client.HangarMenu).close()
		assert(within(2, function()
			return not changeShown()
		end), "it stayed open")
		return "called directly"
	end
end
function steps.cheat()
	task.wait(1)
	ReplicatedStorage.OrderEmotes:FireServer({ "Dance", "Dance", "Dance", "Dance", "Dance", "Dance", "Dance", "Dance" })
end
function steps.first(words)
	steps.open()
	assert(find("EmoteWheel", `1  {words}`), "another one is there")
end
function steps.fits(name)
	task.wait(0.5)
	local gui = playerGui:FindFirstChild(name)
	assert(gui, `no {name}`)
	return problemsIn(gui)
end
function steps.input()
	return `{real} times by key or mouse, {direct} times not. {why}`
end

ask.OnClientInvoke = function(step, ...)
	return pcall(steps[step], ...)
end
]===]
client.Parent = StarterPlayerScripts
task.spawn(function()
	local ok, result = pcall(function()
		return StudioTestService:ExecuteMultiplayerTestAsync(2, NAME)
	end)
	clean()
	print("EMOTETEST RESULT " .. (if ok then "" else "could not start: ") .. tostring(result))
end)
-- The test has its own copy of the place by now.
task.delay(20, clean)
return "started: look for EMOTETEST RESULT in the output"
