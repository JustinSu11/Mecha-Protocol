--!strict
-- Who destroyed whom, at the top right during a fight and while watching one, as in Robocraft. Each line has a dark plate,
-- because red and blue names can't be read on orange sand, and fades after a moment.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Feed = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("KillFeed"))

local KillFeed = {}

-- The plate's room at each side of a line, and what shows between two plates.
local SIDES, BETWEEN = 6, 1

-- The names of the player's squad and of the others, as in the design.
local FRIEND, ENEMY = "4fb3ff", "ff7a7d"

type Entry = { line: Feed.Line, at: number }

-- What other screens keep at the top, which the list stays clear of. "" means everything in that screen.
local IN_THE_WAY = {
	{ screen = "MatchHud", pieces = { "MatchPlate", "SquadScores", "NextMatch" } },
	{ screen = "CloseWarning", pieces = { "Banner" } },
	{ screen = "WeaponBar", pieces = { "Kinds" } },
	{ screen = "Alerts", pieces = { "Alerts" } },
	{ screen = "Spectator", pieces = { "" } },
	{ screen = "ClanAlert", pieces = { "" } },
	{ screen = "SquadAlert", pieces = { "" } },
}

local function side(value: unknown): Feed.Side?
	return if value == "You" then "You" elseif value == "Ours" then "Ours" elseif value == "Theirs" then "Theirs" else nil
end

function KillFeed.start()
	local player = Players.LocalPlayer
	local remote = ReplicatedStorage:WaitForChild("KillFeed", math.huge)
	if not remote or not remote:IsA("RemoteEvent") then
		return
	end
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))
	local playerGui = player:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "KillFeed"
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local labels: { TextLabel } = {}
	for at = 1, Feed.MOST do
		local label = Ui.label(gui, "", 15, Ui.fonts.strong)
		label.AnchorPoint = Vector2.new(1, 0)
		label.AutomaticSize = Enum.AutomaticSize.X
		label.TextWrapped = false
		label.RichText = true
		label.BackgroundColor3 = Ui.colors.steel
		Ui.pad(label, SIDES, 0)
		labels[at] = label
	end
	gui.Parent = playerGui

	-- The oldest first, so the newest is at the bottom.
	local entries: { Entry } = {}
	remote.OnClientEvent:Connect(function(victim: unknown, victimSide: unknown, killer: unknown, killerSide: unknown)
		local whose = side(victimSide)
		if type(victim) ~= "string" or not whose then
			return
		end
		local line: Feed.Line = {
			victim = victim,
			victimSide = whose,
			killer = if type(killer) == "string" then killer else nil,
			killerSide = side(killerSide),
		}
		table.insert(entries, { line = line, at = os.clock() })
		if #entries > Feed.MOST then
			table.remove(entries, 1)
		end
	end)

	-- Whether the player fights in the match or watches it, with nothing in front of it.
	local function isShown(): boolean
		local mechs = workspace:FindFirstChild("Mechs")
		local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
		local watching = player:GetAttribute("Watching")
		local isIn = (mech ~= nil and mech:GetAttribute("InMatch") == true)
			or (type(watching) == "string" and watching ~= "")
		return isIn and not HangarMenu.isOpen() and not Tablet.isOpen()
	end

	local function boxes(): ({ Feed.Box }, Feed.Box?)
		local found: { Feed.Box } = {}
		local scores: Feed.Box? = nil
		for _, each in IN_THE_WAY do
			local screen = playerGui:FindFirstChild(each.screen)
			if not screen or not screen:IsA("ScreenGui") or not screen.Enabled then
				continue
			end
			for _, name in each.pieces do
				local piece = if name == "" then screen else screen:FindFirstChild(name, true)
				if not piece or (piece:IsA("GuiObject") and not piece.Visible) then
					continue
				end
				-- The alerts stack up below their corner, which has no height of its own.
				local items = if name == "" or name == "Alerts" then piece:GetChildren() else { piece }
				for _, item in items do
					if item:IsA("GuiObject") and item.Visible and item.AbsoluteSize.Y > 0 then
						local at, size = TvScale.at(item.AbsolutePosition - gui.AbsolutePosition), TvScale.size(item)
						local box = { left = at.X, right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y }
						table.insert(found, box)
						if name == "SquadScores" then
							scores = box
						end
					end
				end
			end
		end
		for _, box in TouchButtons.boxes(gui.AbsolutePosition) do
			table.insert(found, box)
		end
		return found, scores
	end

	RunService.PreRender:Connect(function()
		-- The next match starts with an empty list, and the results need the screen.
		if state:GetAttribute("Phase") ~= "Fight" then
			table.clear(entries)
		end
		local now = os.clock()
		while entries[1] and not Feed.fade(now - entries[1].at) do
			table.remove(entries, 1)
		end
		gui.Enabled = #entries > 0 and isShown()
		if not gui.Enabled then
			return
		end
		local screen = TvScale.size(gui)
		local place = Feed.place(screen.X, screen.Y)
		local blockers, scores = boxes()
		-- Beside the squads' scores, or the whole width where an upright phone puts the list below them.
		local room = screen.X - 2 * place.right
		if scores and screen.X >= screen.Y then
			room = screen.X - scores.right - 2 * place.right
		end
		local both, most = Feed.letters(screen.X, screen.Y, room - 2 * SIDES)
		local colors = {
			plain = Ui.colors.bone:ToHex(),
			friend = FRIEND,
			enemy = ENEMY,
		}
		local wide = 0
		for at, label in labels do
			local entry = entries[at]
			label.Visible = entry ~= nil
			if entry then
				local faded = Feed.fade(now - entry.at) or 1
				label.Text = Feed.text(entry.line, both, most, colors)
				label.TextSize = Ui.text(place.text, place.text)
				label.Size = UDim2.fromOffset(0, place.tall - BETWEEN)
				label.TextTransparency = faded
				label.BackgroundTransparency = 1 - (1 - Ui.PANEL_FADE) * (1 - faded)
				wide = math.max(wide, TvScale.size(label).X)
			end
		end
		local right = screen.X - place.right
		-- As high as the strip with Roblox's buttons, where the list is clear of them.
		local _, taken = TopStrip.taken(gui)
		local first = if right - wide >= taken and screen.X - right >= taken
			then place.top - TopStrip.height()
			else place.top
		local top = Feed.below(first, right - wide, right, Feed.MOST * place.tall, blockers)
		for at, label in labels do
			label.Position = UDim2.new(1, -place.right, 0, top + (at - 1) * place.tall)
		end
	end)
end

return KillFeed
