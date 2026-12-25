--!strict
-- What a fight feels like on the screen: marks around the crosshair and a count of the damage when the player's hits
-- land, what their repair beam does, that they are repairing or why that stopped, that an EMP jammed their weapons, that
-- a press on Spot found nobody, a red flash at the edges when their mech is hit, and a slow red pulse while it is close to
-- exploding.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ability = require(Shared:WaitForChild("Ability"))
local FightFeel = require(Shared:WaitForChild("FightFeel"))
local FirstFight = require(Shared:WaitForChild("FirstFight"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Menders = require(script.Parent:WaitForChild("Menders"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Carried = require(script.Parent:WaitForChild("Carried"))
local WeaponPick = require(Shared:WaitForChild("WeaponPick"))

local FightFeedback = {}

-- Seconds the marks stay after a hit, and the damage count after the last one.
local MARK_FOR, COUNT_FOR = 0.2, 0.9
-- How far the marks sit from the aim spot, and how long they are, in pixels.
local MARK_AT, MARK_LENGTH = 11, 10
-- Seconds the line about a lost gun stays, and longer when it was the last one. Then how far its bottom sits above the
-- aim spot, in pixels: over the marks and the damage count, so it never covers the line below. And the gap to that line.
local LOST_FOR, LAST_LOST_FOR = 3, 6
local LOST_ABOVE, LOST_GAP = 36, 2
-- The damage count: how far beside and above the aim spot it is, and its size, in pixels.
local COUNT_BESIDE, COUNT_ABOVE, COUNT_WIDE, COUNT_TALL = 52, 30, 90, 22

local function number(source: Instance?, name: string, otherwise: number): number
	local value = source and source:GetAttribute(name)
	return if typeof(value) == "number" then value else otherwise
end

-- One red edge of the screen, fading toward the middle. `turn` points the fade away from the edge, in degrees.
local function addEdge(parent: Instance, size: UDim2, anchor: Vector2, turn: number): Frame
	local made = Instance.new("Frame")
	made.AnchorPoint = anchor
	made.Position = UDim2.fromScale(anchor.X, anchor.Y)
	made.Size = size
	made.BackgroundColor3 = Ui.colors.bad
	made.BackgroundTransparency = 1
	made.BorderSizePixel = 0
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new(0, 1)
	fade.Rotation = turn
	fade.Parent = made
	made.Parent = parent
	return made
end

-- One of the four slanted marks around the aim spot.
local function addMark(parent: Instance, x: number, y: number)
	local made = Instance.new("Frame")
	made.AnchorPoint = Vector2.new(0.5, 0.5)
	made.Position = UDim2.new(0.5, x * MARK_AT, 0.5, y * MARK_AT)
	made.Size = UDim2.fromOffset(2, MARK_LENGTH)
	made.Rotation = if x == y then -45 else 45
	made.BackgroundColor3 = Ui.colors.head
	made.BorderSizePixel = 0
	Ui.stroke(made, Ui.colors.ink)
	made.Parent = parent
end

function FightFeedback.start()
	local name = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "FightFeedback"
	-- Behind every other screen, and counted from the very top like the crosshair.
	gui.DisplayOrder = -1
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	-- The red reaches the real edges of the glass, also beside a phone's notch, where nothing else may go.
	local glass = Instance.new("ScreenGui")
	TvScale.fit(glass)
	glass.Name = "DamageEdges"
	glass.DisplayOrder = -1
	glass.ScreenInsets = Enum.ScreenInsets.None
	glass.ResetOnSpawn = false
	local edges = {
		addEdge(glass, UDim2.fromScale(1, 0.2), Vector2.new(0, 0), 90),
		addEdge(glass, UDim2.fromScale(1, 0.2), Vector2.new(0, 1), 270),
		addEdge(glass, UDim2.fromScale(0.14, 1), Vector2.new(0, 0), 0),
		addEdge(glass, UDim2.fromScale(0.14, 1), Vector2.new(1, 0), 180),
	}
	local marks = Instance.new("Frame")
	marks.AnchorPoint = Vector2.new(0.5, 0.5)
	marks.Size = UDim2.fromOffset(40, 40)
	marks.BackgroundTransparency = 1
	marks.Visible = false
	marks.Parent = gui
	for _, corner in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
		addMark(marks, corner[1], corner[2])
	end
	local count = Ui.label(gui, "", 16, Ui.fonts.title)
	count.Size = UDim2.fromOffset(COUNT_WIDE, COUNT_TALL)
	count.TextColor3 = Ui.colors.head
	Ui.outline(count)
	count.TextWrapped = false
	count.Visible = false
	local status = Ui.label(gui, "", 16, Ui.fonts.title)
	status.AnchorPoint = Vector2.new(0.5, 0)
	status.Size = UDim2.fromOffset(0, FightFeel.STATUS.height)
	status.TextXAlignment = Enum.TextXAlignment.Center
	Ui.plate(status, true)
	status.Visible = false
	local notice = Ui.label(gui, "", 16, Ui.fonts.title)
	notice.AnchorPoint = Vector2.new(0.5, 1)
	notice.TextColor3 = Ui.colors.short
	notice.TextXAlignment = Enum.TextXAlignment.Center
	-- On the arena's orange sand the light red can't be read without a plate.
	Ui.plate(notice, true)
	notice.Size = UDim2.new()
	notice.AutomaticSize = Enum.AutomaticSize.XY
	notice.Visible = false
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	gui.Parent, glass.Parent = playerGui, playerGui

	-- Where the buttons that pick a weapon are now.
	local function kindsBox(): FirstFight.Box?
		local bar = playerGui:FindFirstChild("WeaponBar")
		local kinds = bar and bar:FindFirstChild("Kinds", true)
		if not kinds or not kinds:IsA("GuiObject") or not kinds.Visible or kinds.AbsoluteSize.Y <= 0 then
			return nil
		end
		local at, size = TvScale.at(kinds.AbsolutePosition - gui.AbsolutePosition), TvScale.size(kinds)
		return { left = at.X, right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y }
	end

	-- The armed mech's guns a moment ago, and those that broke off while the line about them shows.
	local gunsOf: Instance? = nil
	local guns: { string } = {}
	local lost: { string } = {}
	local lostAt, lostUntil = 0, 0

	local watched: Instance? = nil
	local dealt, power, taken, kills = 0, 1, 0, 0
	local beat: number? = nil
	local counted, markUntil, countUntil = 0, 0, 0
	local flash, hitAt = 0, 0
	RunService.PreRender:Connect(function(step)
		local now = os.clock()
		local mech = mechs:FindFirstChild(name)
		-- What practice targets took counts for nothing else, but the player wants to see it.
		local nowDealt = number(mech, "Dealt", 0) + math.floor(number(mech, "Practiced", 0))
		local nowPower = number(mech, "PowerLeft", 1)
		local nowTaken, nowKills = number(mech, "Taken", 0), number(mech, "Kills", 0)
		-- A new mech starts from its own numbers, so nothing flashes when one is swapped for another.
		if mech ~= watched then
			watched, dealt, power, taken, kills = mech, nowDealt, nowPower, nowTaken, nowKills
		end
		if nowDealt > dealt then
			counted += nowDealt - dealt
			markUntil, countUntil = now + MARK_FOR, now + COUNT_FOR
			GameSounds.play("HitMark")
		end
		-- Power only goes down when a part breaks off, and most hits break nothing. The closing circle also breaks parts
		-- off, but it isn't a hit: the edges already glow for as long as a mech is outside.
		if nowTaken > taken then
			flash = math.max(flash, PlayerSettings.flash(FightFeel.flash(math.max(power - nowPower, nowTaken - taken))))
			hitAt = now
		end
		if nowKills > kills then
			GameSounds.play("Kill")
		end
		dealt, power, taken, kills = nowDealt, nowPower, nowTaken, nowKills

		local armed = if mech and mech:GetAttribute("Armed") == true then mech else nil
		local nowGuns = WeaponPick.guns(if armed then Carried.of(armed).guns else {})
		if armed ~= gunsOf or now >= lostUntil then
			table.clear(lost)
		end
		if armed == gunsOf then
			local gone = WeaponPick.lost(guns, nowGuns)
			-- A repair brought a gun back, so the line is out of date.
			if #WeaponPick.lost(nowGuns, guns) > 0 then
				table.clear(lost)
			end
			if #gone > 0 then
				lostAt = if #lost == 0 then now else lostAt
				table.move(gone, 1, #gone, #lost + 1, lost)
				lostUntil = now + if #nowGuns == 0 then LAST_LOST_FOR else LOST_FOR
			end
		end
		gunsOf, guns = armed, nowGuns
		local nowBeat = if mech then FightFeel.beat(nowPower, now) else nil
		if nowBeat and nowBeat ~= beat then
			GameSounds.play("LowPower")
		end
		beat = nowBeat

		flash = FightFeel.fade(flash, step, now - hitAt)
		local strength = math.max(flash, if mech then FightFeel.pulse(nowPower, now) else 0)
		for _, edge in edges do
			edge.Visible = strength > 0
			edge.BackgroundTransparency = 1 - strength
		end

		local aim = Trigger.aimSpot()
		local spot = aim and TvScale.at(aim)
		if now >= countUntil then
			counted = 0
		end
		marks.Visible = spot ~= nil and now < markUntil
		count.Visible = spot ~= nil and counted > 0
		local squadmate = mech and Menders.target(mech)
		-- Guns that don't fire matter more than what the beam did a moment ago.
		local serverNow = workspace:GetServerTimeNow()
		local jammed = Ability.left(number(mech, "JammedUntil", 0), serverNow)
		local missed = Ability.left(number(mech, "SpotReadyAt", 0), serverNow)
		local healed = FightFeel.healed(number(mech, "KillHealed", 0), serverNow - number(mech, "KillHealedAt", 0))
		status.Visible = spot ~= nil and (jammed > 0 or healed ~= nil or squadmate ~= nil or missed > 0)
		status.TextColor3 = if jammed > 0
			then Ui.colors.short
			elseif healed or squadmate then Ui.colors.good
			else Ui.colors.bone
		if spot then
			marks.Position = UDim2.fromOffset(spot.X, spot.Y)
			local countTop = spot.Y - COUNT_ABOVE
			local countSide = FightFeel.side(
				spot.X,
				COUNT_BESIDE,
				COUNT_WIDE,
				countTop,
				countTop + COUNT_TALL,
				TouchButtons.boxes(gui.AbsolutePosition)
			)
			count.AnchorPoint = Vector2.new(if countSide > 0 then 0 else 1, 0)
			count.TextXAlignment = if countSide > 0 then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
			count.Position = UDim2.fromOffset(spot.X + countSide * COUNT_BESIDE, countTop)
			count.Text = `+{counted}`
			local rebuilding = squadmate and squadmate:GetAttribute("Rebuilding")
			status.Text = if jammed > 0
				then `Weapons jammed, {jammed} s`
				elseif healed then healed
				elseif typeof(rebuilding) == "number" then `Rebuilding {math.round(rebuilding * 100)}%`
				elseif squadmate then "Repairing"
				else `Nobody spotted, {missed} s`
		end
		local isInMatch = mech ~= nil and mech:GetAttribute("InMatch") == true
		local words = FightFeel.lostGuns(lost, #guns, isInMatch, now - lostAt)
		notice.Visible = spot ~= nil and words ~= nil
		if spot then
			local above = spot.Y - LOST_ABOVE
			if status.Visible then
				local screen = TvScale.size(gui)
				local buttons = TouchButtons.boxes(gui.AbsolutePosition)
				local x, y = FightFeel.statusSpot(spot.X, spot.Y, screen.X, screen.Y, buttons)
				status.Position = UDim2.fromOffset(x, y)
				-- On an upright phone a button can push that line up here.
				above = if y < spot.Y then math.min(above, y - LOST_GAP) else above
			end
			notice.Text = words or ""
			local size = TvScale.size(notice)
			notice.Position = UDim2.fromOffset(FightFeel.lostSpot(spot.X, above, size.X, size.Y, kindsBox()), above)
		end
	end)
end

return FightFeedback
