--!strict
-- A plain match HUD until the real layout is made in Studio. It only shows what the server publishes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HudText = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("HudText"))

local Hud = {}

local REFRESH_EVERY = 0.2

local function number(source: Instance, name: string): number
	local value = source:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end

-- The player's own mech, while it is in a match.
local function readFighter(player: Player): HudText.Fighter?
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	if not mech or mech:GetAttribute("InMatch") ~= true then
		return nil
	end
	return {
		score = number(mech, "Score"),
		dealt = number(mech, "Dealt"),
		powerLeft = number(mech, "PowerLeft"),
		scrap = number(mech, "Scrap"),
		repairing = mech:GetAttribute("Repairing") == true,
	}
end

function Hud.start()
	local player = Players.LocalPlayer
	-- The server only publishes this when the map can run matches.
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))

	local gui = Instance.new("ScreenGui")
	gui.Name = "MatchHud"
	gui.ResetOnSpawn = false
	local label = Instance.new("TextLabel")
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Position = UDim2.fromScale(0.5, 0.02)
	label.AutomaticSize = Enum.AutomaticSize.XY
	label.BackgroundColor3 = Color3.new(0, 0, 0)
	label.BackgroundTransparency = 0.4
	label.Font = Enum.Font.GothamBold
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextSize = 20
	label.Parent = gui

	local function readEarned(): HudText.Earned?
		local crates = player:GetAttribute("EarnedCrates")
		if typeof(crates) ~= "string" then
			return nil
		end
		return {
			scrap = number(player, "EarnedScrap"),
			xp = number(player, "EarnedXP"),
			crates = if crates == "" then {} else string.split(crates, " "),
		}
	end

	local function refresh()
		local phase, winner = state:GetAttribute("Phase"), state:GetAttribute("Winner")
		label.Text = HudText.format({
			phase = if typeof(phase) == "string" then phase else "",
			timeLeft = number(state, "TimeLeft"),
			ready = number(state, "Ready"),
			needed = number(state, "Needed"),
			alive = number(state, "Alive"),
			isReady = player:GetAttribute("Ready") == true,
			winner = if typeof(winner) == "string" then winner else "",
			fighter = readFighter(player),
			earned = readEarned(),
			bank = number(player, "Scrap"),
			xp = number(player, "XP"),
		})
		label.Visible = label.Text ~= ""
	end
	gui.Parent = player:WaitForChild("PlayerGui")
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return Hud
