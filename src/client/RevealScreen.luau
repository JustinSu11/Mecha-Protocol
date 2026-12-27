--!strict
-- The moment after getting something: the parts rise on lit hexagon pads in front of the hangar, which stays visible,
-- with their names, a list at the right and the buttons at the bottom. After Robocraft's crate opening, as Justin
-- asked on 2026-12-21. A bought part shows alone. A crate shows its three best parts and lists the rest.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local FirstBuild = require(Shared:WaitForChild("FirstBuild"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local PartCount = require(Shared:WaitForChild("PartCount"))
local RevealLayout = require(Shared:WaitForChild("RevealLayout"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local RevealScreen = {}

local PADS = 3
-- How fast the parts turn, in radians a second. Each pad rises this long, this much after the one before, in seconds,
-- and from this far below, as a share of the screen.
local TURN_SPEED, RISE_TIME, RISE_AFTER, RISE_FROM = 0.8, 0.45, 0.12, 0.06
local LIST_ROW = RevealLayout.ROW

type Pad = { frame: Frame, view: ViewportFrame, name: TextLabel, limit: UITextSizeConstraint, edge: Frame }
type Screen = {
	gui: ScreenGui,
	banner: TextLabel,
	-- Puts everything in its place for the size of the screen and `rows` lines in the list.
	place: (rows: number) -> RevealLayout.Layout,
	pads: { Pad },
	list: Frame,
	heading: TextLabel,
	rows: ScrollingFrame,
	again: TextButton,
	build: TextButton,
	done: TextButton,
}

local screen: Screen? = nil
-- Brings the window back that was open before, and what "Open another" does.
local restore: (() -> ())? = nil
local another: (() -> ())? = nil
-- The best part of what it shows, which the builder starts with.
local newest: string? = nil
-- Whether it turned the prompts off, which also puts the hangar's buttons and markers away. It leaves them on in front
-- of an open window, because that would close the window.
local hasTurnedOff = false

-- Whether it is up now.
function RevealScreen.isOpen(): boolean
	return screen ~= nil and screen.gui.Enabled
end

local function ownMech(): Instance?
	local mechs = workspace:FindFirstChild("Mechs")
	return mechs and mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
end

local function isFighting(): boolean
	local mech = ownMech()
	return mech ~= nil and mech:GetAttribute("InMatch") == true
end

-- The player's own pilot stands in the middle of the view, right behind the parts, and a dark part was hard to see in front
-- of it. So it's out of sight meanwhile, only for this player. What each piece of it was before:
local pilot: { [BasePart | Decal]: number } = {}
local function showPilot()
	for piece, was in pilot do
		piece.LocalTransparencyModifier = was
	end
	table.clear(pilot)
end
local function hidePilot()
	showPilot()
	local character = Players.LocalPlayer.Character
	for _, piece in if character then character:GetDescendants() else {} do
		if piece:IsA("BasePart") or piece:IsA("Decal") then
			pilot[piece] = piece.LocalTransparencyModifier
			piece.LocalTransparencyModifier = 1
		end
	end
end

local function close()
	showPilot()
	if screen then
		screen.gui.Enabled = false
		if hasTurnedOff then
			hasTurnedOff = false
			ProximityPromptService.Enabled = true
			GuiService.TouchControlsEnabled = true
		end
	end
	local back = restore
	restore = nil
	if back then
		back()
	end
end

-- Whether the next thing for this player is putting their first new part on, which the tips in the builder explain.
local function isFirst(build: TextButton): boolean
	return build.Visible and Players.LocalPlayer:GetAttribute(FirstBuild.DONE) == nil
end

local function make(): Screen
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "Reveal"
	-- Above the shop window.
	gui.DisplayOrder = 10
	gui.ResetOnSpawn = false
	gui.Enabled = false
	-- Taps must not reach the game behind it. The hangar stays visible.
	local back = Instance.new("Frame")
	back.Size = UDim2.fromScale(1, 1)
	back.BackgroundTransparency = 1
	back.Active = true
	back.Parent = gui

	local banner = Ui.label(back, "", 22, Ui.fonts.title)
	banner.AnchorPoint = Vector2.new(0.5, 0)
	banner.AutomaticSize = Enum.AutomaticSize.X
	banner.BackgroundTransparency = 0
	banner.TextColor3 = Ui.colors.ink
	banner.TextWrapped = false
	Ui.pad(banner, 18, 0)
	Ui.corner(banner, 2)

	local pads: { Pad } = {}
	for at = 1, PADS do
		local frame = Instance.new("Frame")
		frame.BackgroundTransparency = 1
		frame.Parent = back
		local view = Ui.view(frame)
		view.Size = UDim2.new(1, 0, 1, -28)
		local name = Ui.label(frame, "", if at == 1 then 22 else 17, Ui.fonts.title)
		name.AnchorPoint = Vector2.new(0.5, 1)
		name.Position = UDim2.fromScale(0.5, 1)
		name.Size = UDim2.new(1, 0, 0, 28)
		name.TextXAlignment = Enum.TextXAlignment.Center
		-- On a phone a long name shrinks instead of being cut off.
		name.TextScaled = true
		local limit = Instance.new("UITextSizeConstraint")
		limit.Parent = name
		-- The hangar behind it is bright, so the name gets a plate, with a line in the grade's color on top.
		name.BackgroundColor3 = Ui.colors.steel
		name.BackgroundTransparency = Ui.PANEL_FADE
		local edge = Instance.new("Frame")
		edge.Size = UDim2.new(1, 0, 0, 3)
		edge.BorderSizePixel = 0
		edge.Parent = name
		pads[at] = { frame = frame, view = view, name = name, limit = limit, edge = edge }
	end

	local list = Ui.panel(back)
	local heading = Ui.label(list, "", 16, Ui.fonts.title)
	heading.Size = UDim2.new(1, 0, 0, LIST_ROW)
	heading.BackgroundTransparency = 0
	heading.BackgroundColor3 = Ui.colors.base
	heading.TextColor3 = Ui.colors.head
	heading.TextWrapped = false
	heading.TextTruncate = Enum.TextTruncate.AtEnd
	Ui.pad(heading, 8, 0)
	local rows = Ui.scroll(list, 0, 0)
	rows.Position = UDim2.fromOffset(0, LIST_ROW)
	rows.Size = UDim2.new(1, 0, 1, -LIST_ROW)

	local buttons = Instance.new("Frame")
	buttons.AnchorPoint = Vector2.new(0.5, 1)
	buttons.BackgroundTransparency = 1
	buttons.Parent = back
	local line = Ui.list(buttons, 8, true)
	line.HorizontalAlignment = Enum.HorizontalAlignment.Center
	local function button(text: string, order: number): TextButton
		return Ui.button(buttons, text, order)
	end
	local again = button("Open another", 1)
	local build = button("Put it on my mech", 2)
	local done = button("Collect", 3)
	Ui.tint(done, "Main")

	local lines = 0
	local function place(rowCount: number): RevealLayout.Layout
		lines = rowCount
		local layout = RevealLayout.of(TvScale.size(gui).X, TvScale.size(gui).Y, rowCount)
		banner.Position = UDim2.fromOffset(layout.banner.x, layout.banner.y)
		banner.Size = UDim2.fromOffset(0, layout.banner.h)
		banner.TextSize = Ui.text(if layout.isCompact then 18 else 24, if layout.isCompact then 16 else nil)
		for at, pad in pads do
			local spot = layout.pads[at]
			pad.frame.Position = UDim2.fromOffset(spot.x, spot.y)
			pad.frame.Size = UDim2.fromOffset(spot.w, spot.h)
			TvScale.limit(pad.limit, Ui.text(if layout.isCompact then 14 elseif at == 1 then 22 else 17), 9)
		end
		list.Position = UDim2.fromOffset(layout.list.x, layout.list.y)
		list.Size = UDim2.fromOffset(layout.list.w, layout.list.h)
		buttons.Position = UDim2.new(0.5, 0, 1, -layout.buttonBottom)
		buttons.Size = UDim2.new(1, 0, 0, layout.button.h)
		line.Padding = UDim.new(0, layout.buttonGap)
		for _, each in { again, build, done } do
			each.Size = UDim2.fromOffset(layout.button.w, layout.button.h)
			each.TextSize = Ui.text(15)
		end
		return layout
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		place(lines)
	end)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	Pad.onBack(done, close)
	-- A controller starts on Collect, never on the button that opens more. A new player starts on putting it on.
	Pad.panel(
		back,
		function()
			return true
		end,
		close,
		function()
			return if isFirst(build) then build else done
		end
	)
	build.Activated:Connect(function()
		close()
		HangarMenu.close()
		Builder.open(newest)
	end)
	again.Activated:Connect(function()
		local open = another
		close()
		if open then
			open()
		end
	end)
	local turn = PartPreview.TURN
	RunService.PreRender:Connect(function(step)
		if gui.Enabled and isFighting() then
			-- A fight takes the whole screen. The parts are theirs already, and no window comes back behind them.
			HangarMenu.close()
			close()
		elseif gui.Enabled then
			turn += step * TURN_SPEED
			for _, pad in pads do
				if pad.frame.Visible then
					PartPreview.aim(pad.view, turn)
				end
			end
		end
	end)
	return {
		gui = gui,
		banner = banner,
		place = place,
		pads = pads,
		list = list,
		heading = heading,
		rows = rows,
		again = again,
		build = build,
		done = done,
	}
end

-- Shows the parts the player just got. `from` names the crate they came out of, and `openAnother` runs when the player
-- wants the next one, on a button that says `anotherText`. Without it there is no button for that.
function RevealScreen.show(ids: { string }, from: string?, openAnother: (() -> ())?, anotherText: string?)
	local kinds, counts = PartCount.kinds(ids)
	-- Nothing covers a fight. What arrived is in the inventory.
	if #kinds == 0 or isFighting() then
		return
	end
	local shown = screen or make()
	screen = shown
	local best = Parts.list[kinds[1]]
	local color = Ui.gradeColor(best.grade)
	shown.banner.Text = string.upper(`{Grades.shown[best.grade]} {if from then "drop" else "part"}!`)
	shown.banner.BackgroundColor3 = color
	if ProximityPromptService.Enabled and not HangarMenu.isOpen() then
		hasTurnedOff = true
		ProximityPromptService.Enabled = false
		-- The thumb stick and the jump button would show through the buttons.
		GuiService.TouchControlsEnabled = false
	end
	hidePilot()
	-- Its size is only known while it shows.
	shown.gui.Enabled = true
	local layout = shown.place(if from then #kinds else 0)
	for at, pad in shown.pads do
		local id = kinds[at]
		pad.frame.Visible = id ~= nil
		if id then
			local part = Parts.list[id]
			local tint = Ui.gradeColor(part.grade)
			PartPreview.part(pad.view, id)
			PartPreview.pad(pad.view, tint)
			pad.name.Text = string.upper(part.name)
			pad.name.TextColor3 = Ui.gradeText(part.grade)
			pad.edge.BackgroundColor3 = tint
			local spot = layout.pads[at]
			pad.frame.Position = UDim2.new(0, spot.x, RISE_FROM, spot.y)
			local rise = TweenInfo.new(
				RISE_TIME,
				Enum.EasingStyle.Back,
				Enum.EasingDirection.Out,
				0,
				false,
				(at - 1) * RISE_AFTER
			)
			TweenService:Create(pad.frame, rise, { Position = UDim2.fromOffset(spot.x, spot.y) }):Play()
			task.delay((at - 1) * RISE_AFTER, function()
				GameSounds.play("Reveal", nil, nil, GameSound.REVEAL_STEPS[at])
			end)
		end
	end
	shown.list.Visible = from ~= nil
	if from then
		shown.heading.Text = string.upper(from)
		for _, row in shown.rows:GetChildren() do
			if row:IsA("TextLabel") then
				row:Destroy()
			end
		end
		for order, id in kinds do
			local part = Parts.list[id]
			local row = Ui.label(shown.rows, `{part.name} x{counts[id]}`, 14, Ui.fonts.body)
			row.Size = UDim2.new(1, 0, 0, LIST_ROW)
			row.TextColor3 = Ui.gradeText(part.grade)
			row.TextWrapped = false
			row.TextTruncate = Enum.TextTruncate.AtEnd
			row.LayoutOrder = order
			Ui.pad(row, 8, 0)
		end
	end
	another = openAnother
	shown.again.Visible = openAnother ~= nil
	shown.again.Text = anotherText or "Open another"
	-- The builder only opens while the mech stands docked in the hangar.
	local mech = ownMech()
	shown.build.Visible = openAnother == nil
		and mech ~= nil
		and mech:GetAttribute("Piloted") ~= true
		and mech:GetAttribute("InMatch") ~= true
	newest = Crates.best(ids)
	Ui.tint(shown.build, if isFirst(shown.build) then "Main" else "Plain")
	Ui.tint(shown.done, if isFirst(shown.build) then "Plain" else "Main")
	shown.done.Text = if #ids > 1 then "Collect items" else "Collect"
	if not restore then
		restore = HangarMenu.tuck()
	end
end

return RevealScreen
