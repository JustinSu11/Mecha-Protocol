-- Runs in Studio's edit session. Puts two temporary scripts in the place, starts a server with two clients, takes the
-- scripts out again, and prints the result. No script of the game changes, and nothing is saved.
local StudioTestService = game:GetService("StudioTestService")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayerScripts = game:GetService("StarterPlayer").StarterPlayerScripts
local NAME = "WheelTest"
local CHECK_ONLY = false --CHECK_ONLY

local function clean()
	for _, place in { ServerScriptService, StarterPlayerScripts } do
		local left = place:FindFirstChild(NAME)
		if left then
			left:Destroy()
		end
	end
end
-- The newest thing this tests is the ride after an invite in Solo.
local finder = ServerScriptService.Server:FindFirstChild("SquadFinder")
assert(
	finder and string.find(finder.Source, "function SquadFinder.team", 1, true),
	"the place needs the newest dev first: SquadFinder.team is missing"
)
if CHECK_ONLY then
	return "ready: this place has the code to test"
end
clean()
local server = Instance.new("Script")
server.Name = NAME
server.Source = [===[
-- Plays the steps of D154 and D146 with two simulated players and sends the results back with EndTest.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StudioTestService = game:GetService("StudioTestService")
if StudioTestService:GetTestArgs() ~= "WheelTest" then
	return
end
local ask = Instance.new("RemoteFunction")
ask.Name = "WheelTestStep"
ask.Parent = ReplicatedStorage

local report, passed, failed = {}, 0, 0
local function note(line)
	table.insert(report, line)
	print("WHEELTEST " .. line)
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
	print("WHEELSHOT " .. name)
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
	for _, player in pair do
		step(player, `{player.Name}: STATS stays off the clock and the leaderboard button`, "top")
	end

	bring(two, one, 40)
	step(one, "No prompt from 40 studs away", "noPrompt")
	bring(two, one, 7)
	step(one, "INTERACT stands beside player 2", "prompt")
	shot("prompt")
	step(one, "T opens the wheel with its slices", "open")
	step(one, "The wheel fits the screen", "fits", "PilotWheel")
	shot("wheel")
	step(one, "T closes it", "shut")
	step(one, "It opens again", "open")
	bring(two, one, 40)
	step(one, "Walking away closes it", "closed")
	bring(two, one, 7)

	step(one, "Invite to squad, first time", "take", "INVITE TO SQUAD", two.UserId)
	step(two, "Player 2 gets the alert", "alert", one.DisplayName)
	step(two, "The alert fits the screen", "fits", "SquadAlert")
	shot("alert")
	step(two, "NO closes the alert", "answer", "NO", one.UserId)
	-- The server takes one invite in 3 seconds.
	task.wait(4)
	step(one, "Invite again after a no", "take", "INVITE TO SQUAD", two.UserId)
	step(two, "No second alert after a no", "noAlert")

	step(two, "Player 2 invites player 1", "take", "INVITE TO SQUAD", one.UserId)
	step(one, "Player 1 gets the alert", "alert", two.DisplayName)
	step(one, "JOIN SQUAD is pressed", "answer", "JOIN SQUAD", two.UserId)
	step(one, "The ride to Duo counts down for player 1", "ride", two.DisplayName)
	step(two, "And for player 2", "ride", one.DisplayName)
	step(one, "See stats during the countdown", "take", "SEE STATS", two.UserId)
	step(one, "The Stats window ends above the countdown", "clear")
	step(two, "STAY calls it off", "stay")
	step(one, "Player 2's page shows with the mech", "page", two.DisplayName)
	step(one, "The page fits the screen", "fits", "Stats")
	shot("page")
	step(one, "Players here lists both", "here", two.DisplayName, one.DisplayName)
	shot("list")
	local rig = nil
	for _, item in workspace:GetDescendants() do
		if item:IsA("ProximityPrompt") and item.Name == "PilotPrompt" and item:GetAttribute("Owner") == two.UserId then
			rig = item.Parent
		end
	end
	check("Player 2 has a rig", rig ~= nil)
	if rig then
		-- Beside each other in front of the rig.
		two.Character:PivotTo(rig.CFrame * CFrame.new(-2, 3, 5))
		one.Character:PivotTo(rig.CFrame * CFrame.new(2, 3, 5))
		step(two, "The owner sees the rig's Pilot prompt", "rig", true)
		step(two, "It hides behind the Stats window", "behind")
		-- The open list on player 1's screen would hide the prompt anyway.
		step(one, "Close Stats", "close")
		step(one, "Player 1 doesn't see player 2's Pilot prompt", "rig", false)
		shot("rig")
	end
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
-- Does one player's part of the wheel test: looks at the screen and uses keys and the mouse like a player would. Where a
-- window gets no input, it calls what the button calls, and says so.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ask = ReplicatedStorage:WaitForChild("WheelTestStep", 30)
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
local function wheelShown()
	local gui = playerGui:FindFirstChild("PilotWheel")
	local cover = gui and gui:FindFirstChildOfClass("TextButton")
	return cover ~= nil and cover.Visible
end
-- Every number key this window gets, and whether something took it first.
local seenKeys = {}
UserInputService.InputBegan:Connect(function(input, taken)
	if input.UserInputType == Enum.UserInputType.Keyboard then
		table.insert(seenKeys, `{input.KeyCode.Name}{if taken then " (taken)" else ""}`)
	end
end)
-- Why a number key may have done nothing: what arrived, what is bound to it, and how the slice looks.
local function whyNot(code, label)
	local bound = {}
	for name, info in game:GetService("ContextActionService"):GetAllBoundActionInfo() do
		if table.find(info.inputTypes, code) then
			table.insert(bound, `{name} at {info.priorityLevel}`)
		end
	end
	local color = label.TextColor3
	return `keys seen: {table.concat(seenKeys, " ")}; {code.Name} bound to: {table.concat(bound, ", ")}; `
		.. `SquadUpOpen {ReplicatedStorage:GetAttribute("SquadUpOpen")}; slice text color {color:ToHex()}; `
		.. `focus {UserInputService:GetFocusedTextBox()}; wheel shown {wheelShown()}`
end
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
		if words ~= "" and item.TextXAlignment == Enum.TextXAlignment.Center then
			-- Only the words count, not the empty room beside them.
			at += Vector2.new((big.X - item.TextBounds.X) / 2, 0)
			big = Vector2.new(item.TextBounds.X, big.Y)
		end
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
local function touch(a, b)
	local p, q, s, t = a.AbsolutePosition, b.AbsolutePosition, a.AbsoluteSize, b.AbsoluteSize
	return p.X < q.X + t.X and q.X < p.X + s.X and p.Y < q.Y + t.Y and q.Y < p.Y + s.Y
end

local steps = {}
function steps.top()
	local stats = within(20, function()
		return find("Stats", "STATS", "TextButton")
	end)
	assert(stats, "no STATS button")
	local clock = playerGui:FindFirstChild("NextMatch", true)
	assert(clock, "no clock")
	assert(not (clock.Visible and touch(stats, clock)), "STATS covers the clock")
	for _, gui in playerGui:GetChildren() do
		for _, item in gui:GetDescendants() do
			if item:IsA("TextButton") and item ~= stats and isSeen(item) and string.find(item.Text, "LEADERBOARD") then
				assert(not touch(stats, item), "STATS covers LEADERBOARD")
			end
		end
	end
	return `clock {if clock.Visible then "shown" else "hidden"}`
end
function steps.noPrompt()
	assert(not playerGui:FindFirstChild("InteractPrompt"), "the prompt shows")
end
function steps.prompt()
	assert(within(8, function()
		return find("InteractPrompt", "INTERACT")
	end), "it never showed")
end
function steps.open()
	assert(not wheelShown(), "it was open already")
	assert(within(8, function()
		return playerGui:FindFirstChild("InteractPrompt")
	end), "no prompt to press")
	if not key(Enum.KeyCode.T, wheelShown) then
		local prompt = promptPart()
		assert(prompt, "no prompt part")
		prompt:InputHoldBegin()
		task.wait(0.1)
		prompt:InputHoldEnd()
	end
	assert(within(3, wheelShown), "the wheel stayed shut")
	local names = {}
	for _, words in { "INVITE TO SQUAD", "SEE STATS", "ADD FRIEND", "BLOCK" } do
		assert(find("PilotWheel", words), `no slice {words}`)
		table.insert(names, words)
	end
	assert(not find("PilotWheel", "REPORT"), "REPORT is there")
	return table.concat(names, ", ")
end
function steps.closed()
	assert(within(3, function()
		return not wheelShown()
	end), "it stayed open")
end
function steps.shut()
	-- The press that opened it doesn't count for a moment.
	task.wait(0.4)
	assert(key(Enum.KeyCode.T, function()
		return not wheelShown()
	end), "it stayed open, or this window gets no keys")
end
function steps.take(words, user)
	if not wheelShown() then
		steps.open()
	end
	local label = find("PilotWheel", words)
	assert(label, `no slice {words}`)
	local number = string.match(plain(label.Text), "^(%d)")
	local codes = { "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight" }
	local isTaken = number ~= nil
		and key(Enum.KeyCode[codes[tonumber(number)]], function()
			return not wheelShown()
		end)
	if isTaken then
		-- The answer stands at the pilot for 3 seconds.
		local said = within(2, function()
			local label2 = playerGui:FindFirstChild("InteractPrompt")
			label2 = label2 and label2:FindFirstChild("Words", true)
			return label2 and label2.Text ~= "INTERACT" and label2.Text
		end)
		return said or "taken"
	end
	assert(words == "INVITE TO SQUAD", "this window gets no keys")
	print("WHEELTEST KEY " .. whyNot(Enum.KeyCode[codes[tonumber(number)]], label))
	-- The same slice by mouse, which goes another way than the key.
	if click(label, function()
		return not wheelShown()
	end) then
		return "by mouse, after the key did nothing"
	end
	local worked, problem = ReplicatedStorage.SquadInvite:InvokeServer("invite", user)
	return `called directly: {worked}, {problem}`
end
local function alertUp()
	return find("SquadAlert", "JOIN SQUAD", "TextButton")
end
function steps.alert(name)
	assert(within(8, function()
		return alertUp() and find("SquadAlert", name)
	end), "it never showed")
end
function steps.noAlert()
	task.wait(3)
	assert(not alertUp(), "a second alert showed")
end
function steps.answer(words, host)
	local button = nil
	for _, item in playerGui.SquadAlert:GetDescendants() do
		if item:IsA("TextButton") and string.upper(plain(item.Text)) == words then
			button = item
		end
	end
	assert(button, `no button {words}`)
	if not click(button, function()
		return not alertUp()
	end) then
		local worked, problem = ReplicatedStorage.SquadInvite:InvokeServer("answer", host, words ~= "NO")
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
	assert(click(button, function()
		return not find("SquadRide", "GOING TO DUO")
	end), "the countdown went on, or this window gets no clicks")
end
function steps.page(name)
	assert(within(12, function()
		return find("Stats", name) and find("Stats", "CURRENT MECH")
	end), "the page never showed")
	local view = nil
	assert(within(10, function()
		for _, item in playerGui.Stats:GetDescendants() do
			if item:IsA("ViewportFrame") and isSeen(item) and item:FindFirstChildOfClass("Model") then
				view = item
				return true
			end
		end
		return false
	end), "no mech")
	-- No corner of the mech is outside its picture, for 3 seconds of turning.
	local model, most = view:FindFirstChildOfClass("Model"), 0
	for _ = 1, 30 do
		local camera, frame, size = view.CurrentCamera, model:GetBoundingBox()
		local slope = math.tan(math.rad(camera.FieldOfView / 2))
		local aspect = view.AbsoluteSize.X / view.AbsoluteSize.Y
		for corner = 0, 7 do
			local spot = frame
				* Vector3.new(
					(if corner % 2 == 0 then 0.5 else -0.5) * size.X,
					(if corner // 2 % 2 == 0 then 0.5 else -0.5) * size.Y,
					(if corner // 4 == 0 then 0.5 else -0.5) * size.Z
				)
			local at = camera.CFrame:PointToObjectSpace(spot)
			most = math.max(most, math.abs(at.X) / (-at.Z * slope * aspect), math.abs(at.Y) / (-at.Z * slope))
		end
		task.wait(0.1)
	end
	assert(most <= 1, string.format("the mech is cut off: %.2f of its room", most))
	return string.format("the mech fills %.2f of its room", most)
end
function steps.here(...)
	local names = { ... }
	assert(key(Enum.KeyCode.Two, function()
		return find("Stats", "PILOT")
	end), "the list stayed shut, or this window gets no keys")
	for _, name in names do
		assert(within(8, function()
			return find("Stats", name)
		end), `{name} isn't listed`)
	end
end
-- The countdown stays clear of the open Stats window.
function steps.clear()
	local bar = find("SquadRide", "GOING TO DUO")
	assert(bar, "no countdown on the screen")
	local top = bar.Parent.AbsolutePosition.Y
	for _, item in playerGui.Stats:GetDescendants() do
		if item:IsA("GuiObject") and isSeen(item) and not item:FindFirstAncestorOfClass("ScrollingFrame") then
			local ends = item.AbsolutePosition.Y + item.AbsoluteSize.Y
			assert(ends <= top + 1, `{item:GetFullName()} reaches {ends}, the countdown starts at {top}`)
		end
	end
end
-- Roblox draws its own prompts in a gui of this name.
local function drawnPrompts()
	local root, names = playerGui:FindFirstChild("ProximityPrompts"), {}
	for _, item in if root then root:GetDescendants() else {} do
		if item:IsA("TextLabel") and item.Text ~= "" and item.TextTransparency < 1 then
			table.insert(names, item.Text)
		end
	end
	return table.concat(names, " | ")
end
-- In front of a rig: its owner sees Pilot, and nobody else does.
function steps.rig(isOwner)
	task.wait(1.5)
	local names = drawnPrompts()
	assert((string.find(names, "Pilot", 1, true) ~= nil) == isOwner, `prompts drawn: {names}`)
	return `prompts drawn: {names}`
end
function steps.close()
	local close = find("Stats", "X", "TextButton")
	assert(close and click(close, function()
		return not find("Stats", "PILOT")
	end), "the Stats window didn't close")
end
-- The owner's own prompt goes behind the open Stats window and comes back.
function steps.behind()
	local button = find("Stats", "STATS", "TextButton")
	assert(button and click(button, function()
		return find("Stats", "CURRENT MECH")
	end), "the Stats window didn't open")
	task.wait(1)
	local names = drawnPrompts()
	assert(not string.find(names, "Pilot", 1, true), `still drawn: {names}`)
	local close = find("Stats", "X", "TextButton")
	assert(close and click(close, function()
		return not find("Stats", "CURRENT MECH")
	end), "the Stats window didn't close")
	task.wait(1)
	assert(string.find(drawnPrompts(), "Pilot", 1, true), "the prompt didn't come back")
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
	print("WHEELTEST RESULT " .. (if ok then "" else "could not start: ") .. tostring(result))
end)
-- The test has its own copy of the place by now.
task.delay(20, clean)
return "started: look for WHEELTEST RESULT in the output"
