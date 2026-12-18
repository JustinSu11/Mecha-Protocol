--!strict
-- A plain match HUD until the real layout is made in Studio. It only shows what the server publishes.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local AlertBanner = require(script.Parent:WaitForChild("AlertBanner"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local HudText = require(Shared:WaitForChild("HudText"))

local Hud = {}

local REFRESH_EVERY = 0.2
local ALERT_GAP = 8
-- On phones, the full text would reach the crosshair or the menu.
local SMALL = AlertLayout.SMALL
-- How long a weekly reward stays on screen, in seconds. Only time it can really be seen counts.
local NEWS_FOR = 180

local function number(source: Instance, name: string): number
	local value = source:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end

local function ownMech(player: Player): Instance?
	local mechs = workspace:FindFirstChild("Mechs")
	return mechs and mechs:FindFirstChild(tostring(player.UserId))
end

-- The player's own mech, while it is in a match.
local function readFighter(player: Player): HudText.Fighter?
	local mech = ownMech(player)
	if not mech or mech:GetAttribute("InMatch") ~= true then
		return nil
	end
	return {
		score = number(mech, "SquadScore"),
		dealt = number(mech, "Dealt"),
		powerLeft = number(mech, "PowerLeft"),
		shield = number(mech, "Shield"),
		scrap = number(mech, "Scrap"),
		repairing = mech:GetAttribute("Repairing") == true,
	}
end

local function isPracticing(player: Player): boolean
	local mech = ownMech(player)
	return mech ~= nil and mech:GetAttribute("Practice") ~= nil
end

local function readPracticeShield(player: Player): number
	local mech = ownMech(player)
	return if mech and isPracticing(player) then number(mech, "Shield") else 0
end

-- Whether the player stands in the elevator, where the choices and the countdown need the room.
local function isInElevator(player: Player): boolean
	local yard = workspace:FindFirstChild("SoloYard")
	local elevator = yard and yard:FindFirstChild("Elevator")
	local zone = elevator and elevator:FindFirstChild("BoardingZone", true)
	local character = player.Character
	if not zone or not zone:IsA("BasePart") or not character then
		return false
	end
	local at, half = zone.CFrame:PointToObjectSpace(character:GetPivot().Position), zone.Size / 2
	return math.abs(at.X) < half.X and math.abs(at.Y) < half.Y and math.abs(at.Z) < half.Z
end

function Hud.start()
	local player = Players.LocalPlayer
	-- The server only publishes this when the map can run matches.
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))

	local gui = Instance.new("ScreenGui")
	gui.Name = "MatchHud"
	gui.ResetOnSpawn = false
	local top = Instance.new("Frame")
	top.AnchorPoint = Vector2.new(0.5, 0)
	top.Position = UDim2.fromScale(0.5, 0.02)
	top.AutomaticSize = Enum.AutomaticSize.XY
	top.BackgroundTransparency = 1
	top.Parent = gui
	local label = Instance.new("TextLabel")
	label.AutomaticSize = Enum.AutomaticSize.XY
	label.BackgroundColor3 = Color3.new(0, 0, 0)
	label.BackgroundTransparency = 0.4
	label.Font = Enum.Font.GothamBold
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextSize = 20
	label.Parent = top
	-- Alerts go in front of the hangar windows, right below the match text, however many lines that has.
	local alertGui = Instance.new("ScreenGui")
	alertGui.Name = "Alerts"
	alertGui.DisplayOrder = 5
	alertGui.ResetOnSpawn = false
	local alerts = Instance.new("Frame")
	alerts.AnchorPoint = Vector2.new(0.5, 0)
	alerts.AutomaticSize = Enum.AutomaticSize.XY
	alerts.BackgroundTransparency = 1
	alerts.Parent = alertGui
	local updateAlert = AlertBanner.create(alerts)

	local function readEarned(): HudText.Earned?
		local crates = player:GetAttribute("EarnedCrates")
		if typeof(crates) ~= "string" then
			return nil
		end
		local feats = player:GetAttribute("EarnedFeats")
		return {
			scrap = number(player, "EarnedScrap"),
			xp = number(player, "EarnedXP"),
			crates = if crates == "" then {} else string.split(crates, " "),
			feats = if typeof(feats) == "string" and feats ~= "" then string.split(feats, " ") else {},
		}
	end

	local news, newsSeen = "", 0
	local function readNews(): string
		local latest = player:GetAttribute("WeekNews")
		if typeof(latest) == "string" and latest ~= news then
			news, newsSeen = latest, 0
		end
		return if newsSeen < NEWS_FOR then news else ""
	end

	local function refresh()
		local fighter = readFighter(player)
		local screen, inElevator = alertGui.AbsoluteSize, isInElevator(player)
		local isNarrow = screen.X < SMALL
		local phase, winner = state:GetAttribute("Phase"), state:GetAttribute("Winner")
		local isShort = screen.Y < SMALL
		local isTight = isShort and isPracticing(player)
		-- The match results leave no room for an alert above the crosshair.
		updateAlert(fighter ~= nil, inElevator or (isTight and phase == "End"), screen)
		local mates, shownNews = player:GetAttribute("Squadmates"), if isTight then "" else readNews()
		local winners = if typeof(winner) == "string" then winner else ""
		local shown: HudText.State = {
			phase = if typeof(phase) == "string" then phase else "",
			timeLeft = number(state, "TimeLeft"),
			ready = number(state, "Ready"),
			needed = number(state, "Needed"),
			alive = number(state, "Alive"),
			isReady = player:GetAttribute("Ready") == true,
			powerLimit = if isTight then 0 else number(player, "PowerLimit"),
			mates = if typeof(mates) == "string" then mates else "",
			winner = if isNarrow or isShort then HudText.shortWinner(winners) else winners,
			fighter = fighter,
			practiceShield = readPracticeShield(player),
			earned = readEarned(),
			bank = number(player, "Scrap"),
			xp = number(player, "XP"),
			news = shownNews,
		}
		local full = HudText.format(shown)
		local hasNews = shownNews ~= "" and string.find(full, shownNews, 1, true) ~= nil
		label.Text = if isTight or ((isNarrow or isShort) and hasNews) then HudText.compact(shown) else full
		-- The builder turns prompts off while it is open. The first line has the time. The rest would cover the mech.
		if not ProximityPromptService.Enabled or inElevator then
			label.Text = HudText.firstLine(label.Text)
		end
		label.Visible = label.Text ~= ""
		if shownNews ~= "" and string.find(label.Text, shownNews, 1, true) then
			newsSeen += REFRESH_EVERY
		end
		local below = if label.Visible then label.AbsoluteSize.Y + ALERT_GAP else 0
		-- Next to the menu on an upright phone.
		alerts.AnchorPoint = Vector2.new(if isNarrow then 1 else 0.5, 0)
		alerts.Position = if isNarrow then UDim2.new(1, -10, 0.02, below) else UDim2.new(0.5, 0, 0.02, below)
	end
	gui.Parent = player:WaitForChild("PlayerGui")
	alertGui.Parent = gui.Parent
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return Hud
