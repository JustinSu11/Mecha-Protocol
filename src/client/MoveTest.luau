--!strict
-- The admins' test of how long a move to a new server and back takes, started with TEST MOVING in the admin panel.
-- Every move ends this script and starts it again in the new server, so the device keeps the test's state in a teleport
-- setting, and the times come from the device's own clock. MoveStats has the rules. Built from
-- docs/screens/admin/AdminMoveTest.jpg.

-- When this device's scripts started, which is when a move got them into the new server.
local STARTED = DateTime.now().UnixTimestampMillis

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MoveStats = require(Shared:WaitForChild("MoveStats"))
local ScreenFit = require(Shared:WaitForChild("ScreenFit"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local MoveTest = {}

local KEY = "MoveTest"
-- Seconds a move may take, and each part of an arrival, before the test goes on without it.
local GIVE_UP = 60
-- Seconds between an arrival and the next move, and before another try, longer after Roblox said there were too many.
local REST, RETRY, FLOODED = 2, 1, 15
-- Under this screen height the screens draw smaller, so the card fits a phone held sideways.
local COMPACT_BELOW, COMPACT_SCALE = 560, 0.75

local admin: RemoteFunction? = nil
local running = false

local function now(): number
	return DateTime.now().UnixTimestampMillis
end

-- Roblox takes no nil here, so an empty text stands for no test.
local function store(state: MoveStats.State?)
	local saved, problem = pcall(function()
		TeleportService:SetTeleportSetting(KEY, if state then HttpService:JSONEncode(state) else "")
	end)
	if not saved then
		warn(`Could not keep the move test: {problem}`)
	end
end

local function stored(): MoveStats.State?
	local found, state = pcall(function(): MoveStats.State?
		local text: unknown = TeleportService:GetTeleportSetting(KEY)
		return if type(text) == "string" then MoveStats.read(HttpService:JSONDecode(text)) else nil
	end)
	return if found then state else nil
end

-- Asks the server for one step. Returns whether it worked, what it said and whether Roblox had too many moves.
local function ask(step: "out" | "back" | "arena"): (boolean, string, boolean)
	local done, answer = pcall(function(): unknown
		return if admin then admin:InvokeServer({ action = "move", step = step }) else nil
	end)
	if not done or type(answer) ~= "table" then
		return false, "The server didn't answer", false
	end
	local reply = answer :: { [string]: unknown }
	local data, message = reply.data, reply.message
	local flooded = type(data) == "table" and (data :: { [string]: unknown }).flooded == true
	return reply.ok == true, if type(message) == "string" then message else "", flooded
end

-- A screen of our own, drawn smaller on a small phone. Returns it and the frame that things go into.
local function screen(name: string): (ScreenGui, Frame)
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = name
	gui.DisplayOrder = 6
	gui.ResetOnSpawn = false
	local stage = Instance.new("Frame")
	stage.BackgroundTransparency = 1
	stage.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Parent = stage
	local function fit()
		local shrink = if TvScale.size(gui).Y < COMPACT_BELOW then COMPACT_SCALE else 1
		scale.Scale = shrink
		stage.Size = UDim2.fromScale(1 / shrink, 1 / shrink)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	fit()
	return gui, stage
end

local barText: TextLabel? = nil

-- The bar at the top while the test runs, with STOP. It stays below the match's plates.
local function showBar(state: MoveStats.State)
	local text = `Server test: move {#state.moves} of {2 * MoveStats.ROUNDS}. Keep the game open.`
	if barText then
		barText.Text = text
		return
	end
	local gui, stage = screen("MoveTestBar")
	local bar = Ui.panel(stage)
	bar.Name = "Bar"
	bar.AnchorPoint = Vector2.new(0.5, 0)
	Ui.pad(bar, 8, 6)
	local layout = Ui.list(bar, 14, true)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	Ui.hug(bar, layout, Enum.AutomaticSize.XY)
	local label = Ui.label(bar, text, 16, Ui.fonts.strong)
	label.LayoutOrder = 1
	barText = label
	local stop = Ui.button(bar, if state.stop then "STOPPING" else "STOP", 2)
	stop.Size = UDim2.fromOffset(110, 36)
	Ui.tint(stop, "Danger")
	-- A controller reaches it with left on the D-pad.
	Pad.addMenu(stop)
	stop.Activated:Connect(function()
		state.stop = true
		stop.Text = "STOPPING"
		store(state)
	end)
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local watch = RunService.PreRender:Connect(function()
		local blockers: { ScreenFit.Box } = {}
		local hud = playerGui:FindFirstChild("MatchHud")
		for _, name in { "MatchPlate", "SquadScores", "NextMatch", "Skip" } do
			local piece = hud and hud:FindFirstChild(name, true)
			if piece and piece:IsA("GuiObject") and piece.Visible then
				local at = TvScale.at(piece.AbsolutePosition - gui.AbsolutePosition)
				local size = TvScale.size(piece)
				table.insert(blockers, { x = at.X, y = at.Y, width = size.X, height = size.Y })
			end
		end
		local room, shrink = TvScale.size(gui), stage.Size.X.Scale
		-- The words take two lines on a phone held upright.
		label.Size = UDim2.fromOffset(math.min(380, room.X * shrink - 170), 40)
		local size = TvScale.size(bar)
		local home = { x = (room.X - size.X) / 2, y = 12, width = size.X, height = size.Y }
		local x, y = ScreenFit.free(home, blockers, room.X, room.Y, 8)
		bar.Position = UDim2.fromOffset((x + size.X / 2) * shrink, y * shrink)
	end)
	gui.Destroying:Connect(function()
		watch:Disconnect()
		barText = nil
	end)
	-- The admin button keeps clear of it.
	CollectionService:AddTag(bar, Ui.CONTROL)
end

local function device(): string
	if GuiService.ViewportDisplaySize == Enum.DisplaySize.Large then
		return "Console"
	end
	return if UserInputService.PreferredInput == Enum.PreferredInput.Touch then "Phone" else "PC"
end

-- One line of the card's table: what the line is, then three columns.
local function row(parent: Instance, order: number, cells: { string }, color: Color3)
	local line = Instance.new("Frame")
	line.BackgroundTransparency = 1
	line.Size = UDim2.new(1, 0, 0, 22)
	line.LayoutOrder = order
	line.Parent = parent
	Ui.list(line, 0, true)
	for index, text in cells do
		local cell = Ui.label(line, text, 15, Ui.fonts.strong)
		cell.Size = UDim2.fromScale(if index == 1 then 0.4 else 0.2, 1)
		cell.TextXAlignment = if index == 1 then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
		cell.TextColor3 = color
		cell.LayoutOrder = index
	end
end

-- Ends the test and shows the result, for one screenshot. `problem` says why a move failed, if one did.
local function finish(state: MoveStats.State, problem: string?)
	running = false
	store(nil)
	local bar = Players.LocalPlayer:WaitForChild("PlayerGui"):FindFirstChild("MoveTestBar")
	if bar then
		bar:Destroy()
	end
	local summary = MoveStats.summary(state)
	task.spawn(function()
		local keep = ReplicatedStorage:WaitForChild("TestGame", 60)
		if keep and keep:IsA("RemoteFunction") then
			local result = { state = state, summary = summary, problem = problem, version = game.PlaceVersion }
			local text = HttpService:JSONEncode(result)
			-- The print is for the log file of a PC.
			print(`TESTGAME RESULT {device()} {text}`)
			keep:InvokeServer(device(), text)
		end
	end)
	local gui, stage = screen("MoveTestResult")
	local card = Ui.panel(stage)
	card.BackgroundTransparency = 0
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.Position = UDim2.fromScale(0.5, 0.5)
	card.Size = UDim2.new(1, -24, 0, 0)
	card.Active = true
	Ui.pad(card, 18, 14)
	Ui.hug(card, Ui.list(card, 6), Enum.AutomaticSize.Y)
	local most = Instance.new("UISizeConstraint")
	most.MaxSize = Vector2.new(460, math.huge)
	most.Parent = card

	local order = 0
	local function say(text: string, size: number, color: Color3, font: Font?)
		order += 1
		local label = Ui.label(card, text, size, font or Ui.fonts.strong)
		label.TextColor3 = color
		label.Size = UDim2.fromScale(1, 0)
		label.LayoutOrder = order
		Ui.fitText(label)
	end
	say("SERVER TEST", 22, Ui.colors.head, Ui.fonts.title)
	say(summary.verdict, 20, Ui.colors.head, Ui.fonts.title)
	order += 1
	row(card, order, { "Seconds", "Typical", "9 of 10", "Slowest" }, Ui.colors.dim)
	local lines: { { name: string, times: MoveStats.Times? } } =
		{ { name = "To a new server", times = summary.out }, { name = "Back", times = summary.back } }
	for _, entry in lines do
		local times = entry.times
		order += 1
		row(card, order, {
			entry.name,
			if times then string.format("%.1f", times.typical) else "-",
			if times then string.format("%.1f", times.nine) else "-",
			if times then string.format("%.1f", times.slowest) else "-",
		}, Ui.colors.bone)
	end
	if summary.inArena then
		local within = string.format("%.1f", summary.inArena)
		say(`With the {MoveStats.LIFT} s lift ride, 9 of 10 are in the arena within {within} s.`, 15, Ui.colors.bone)
	end
	say(`Arrived {summary.arrived} of {summary.begun}. Needed another try: {summary.again}.`, 14, Ui.colors.dim)
	if problem then
		local last = state.moves[#state.moves]
		local stranded = if last and last.kind == "back"
			then " You are still on a test server: leave and join again."
			else ""
		say(`A move failed: {problem}.{stranded}`, 14, Ui.colors.warn)
	end
	say(`{device()} · place version {game.PlaceVersion}`, 14, Ui.colors.dim)

	local close = Ui.button(card, "CLOSE", order + 1)
	Ui.tint(close, "Main")
	Pad.onBack(close, function()
		gui:Destroy()
	end)
	Pad.watch(card, nil, close)
end

-- Makes moves until one takes this server's place, or the test is over.
local function go(state: MoveStats.State)
	local kind = MoveStats.next(state)
	if not kind then
		finish(state)
		return
	end
	local move: MoveStats.Move = { kind = kind, asked = now(), tries = 1 }
	table.insert(state.moves, move)
	local problem = ""
	for try = 1, MoveStats.MOST_TRIES do
		move.tries = try
		store(state)
		showBar(state)
		local asked = now()
		local failed = false
		-- A move can also fail late, after the server's call went well.
		local listening: RBXScriptConnection? = nil
		local flooded = false
		local connected, why = pcall(function()
			listening = TeleportService.TeleportInitFailed:Connect(
				function(player: Player, result: Enum.TeleportResult, message: string)
					if player == Players.LocalPlayer then
						failed, problem = true, message
						flooded = result == Enum.TeleportResult.Flooded
					end
				end
			)
		end)
		if not connected then
			warn(`Could not listen for a failed move: {why}`)
		end
		local ok, message, tooMany = ask(kind)
		if ok then
			-- This script ends here when the move works.
			while not failed and now() - asked < GIVE_UP * 1000 do
				task.wait(0.1)
			end
			if not failed then
				problem = `No move after {GIVE_UP} seconds`
			end
		else
			problem, flooded = message, flooded or tooMany
		end
		if listening then
			listening:Disconnect()
		end
		if try < MoveStats.MOST_TRIES then
			task.wait(if flooded then FLOODED else RETRY)
		end
	end
	finish(state, problem)
end

-- Waits for the rest of an arrival: the save, the player's mech and, on the way out, the arena. Each gets its own time.
local function land(state: MoveStats.State)
	local move = state.moves[#state.moves]
	local player = Players.LocalPlayer
	local deadline = STARTED + GIVE_UP * 1000
	local waiting = 0
	-- One that isn't there by the deadline gets the time it was given up on, so it counts as slow.
	local function await(isThere: () -> boolean, record: (took: number) -> ())
		waiting += 1
		task.spawn(function()
			while not isThere() and now() < deadline do
				task.wait(0.1)
			end
			record((now() - move.asked) / 1000)
			waiting -= 1
		end)
	end
	showBar(state)
	await(function()
		-- The server shows this once the save is loaded.
		return player:GetAttribute("Clone") ~= nil
	end, function(took)
		move.save = took
	end)
	await(function()
		local mechs = workspace:FindFirstChild("Mechs")
		return mechs ~= nil and mechs:FindFirstChild(tostring(player.UserId)) ~= nil
	end, function(took)
		move.mech = took
	end)
	if move.kind == "out" then
		await(function()
			local ok = ask("arena")
			if not ok then
				task.wait(0.5)
			end
			return ok
		end, function(took)
			move.arena = took
		end)
	end
	while waiting > 0 do
		task.wait(0.1)
	end
	store(state)
	task.wait(REST)
	go(state)
end

-- For admins, once the server's remote is there. Goes on with a test that moved the player here.
function MoveTest.start(remote: RemoteFunction)
	admin = remote
	local state = stored()
	if state and MoveStats.arrive(state, STARTED) then
		running = true
		store(state)
		land(state)
	else
		store(nil)
		task.spawn(function()
			local due = ReplicatedStorage:WaitForChild("TestGame", 60)
			local player = Players.LocalPlayer
			if due and due:IsA("RemoteFunction") and due:InvokeServer(device()) == true then
				while player:GetAttribute("Clone") == nil do
					task.wait(0.5)
				end
				task.wait(8)
				MoveTest.begin()
			end
		end)
	end
end

function MoveTest.begin()
	if running or not admin then
		return
	end
	running = true
	go({ moves = {}, stop = false })
end

return MoveTest
