--!strict
-- The moment after a purchase: the part big in the middle of the screen with light behind it, its name and grade,
-- and a way back to the shop or straight to the builder. Feedback makes buying feel like getting something, as
-- "The shop's look" in docs/DESIGN.md asks. Crates have their own opening scene instead.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local RevealScreen = {}

-- How many beams of light turn behind the part, and how fast, in degrees a second.
local BEAMS, BEAM_SPEED = 9, 25
-- How fast the part turns, in radians a second, and how long it takes to pop in, in seconds.
local TURN_SPEED, POP_TIME = 0.8, 0.45

type Screen = {
	gui: ScreenGui,
	glow: Frame,
	beams: { Frame },
	view: ViewportFrame,
	grow: UIScale,
	name: TextLabel,
	grade: TextLabel,
	build: TextButton,
}

local screen: Screen? = nil

local function make(): Screen
	local gui = Instance.new("ScreenGui")
	gui.Name = "Reveal"
	-- Above the shop window.
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local back = Instance.new("Frame")
	back.Size = UDim2.fromScale(1, 1)
	back.BackgroundColor3 = Color3.fromHex("#0a0f2e")
	back.BorderSizePixel = 0
	-- Taps must not reach the game behind it.
	back.Active = true
	back.Parent = gui
	-- A disc of the grade's color behind the part, darkening toward its edge.
	local glow = Instance.new("Frame")
	glow.AnchorPoint = Vector2.new(0.5, 0.5)
	glow.Position = UDim2.fromScale(0.5, 0.42)
	glow.Size = UDim2.fromScale(0.9, 0.9)
	glow.SizeConstraint = Enum.SizeConstraint.RelativeYY
	glow.BorderSizePixel = 0
	glow.BackgroundTransparency = 0.35
	Ui.corner(glow, 9999)
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	fade.Parent = glow
	glow.Parent = back
	local beams: { Frame } = {}
	for at = 1, BEAMS do
		local beam = Instance.new("Frame")
		beam.AnchorPoint = Vector2.new(0.5, 0.5)
		beam.Position = UDim2.fromScale(0.5, 0.42)
		beam.Size = UDim2.new(0, 46, 1.6, 0)
		beam.SizeConstraint = Enum.SizeConstraint.RelativeYY
		beam.BackgroundColor3 = Color3.new(1, 1, 1)
		beam.BackgroundTransparency = 0.88
		beam.BorderSizePixel = 0
		beam.Rotation = at * 180 / BEAMS
		-- Fades toward its ends, so the light comes from the middle.
		local ends = Instance.new("UIGradient")
		ends.Rotation = 90
		ends.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(1, 1),
		})
		ends.Parent = beam
		beam.Parent = back
		beams[at] = beam
	end
	local column = Instance.new("Frame")
	column.AnchorPoint = Vector2.new(0.5, 0.5)
	column.Position = UDim2.fromScale(0.5, 0.5)
	column.Size = UDim2.new(1, -24, 1, -24)
	column.BackgroundTransparency = 1
	column.Parent = back
	local layout = Ui.list(column, 8)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	local got = Ui.label(column, "YOU GOT", 32, Ui.fonts.title)
	got.Size = UDim2.new(1, 0, 0, 38)
	got.TextColor3 = Color3.fromHex("#ffcf2e")
	got.TextXAlignment = Enum.TextXAlignment.Center
	got.LayoutOrder = 1
	Ui.outline(got)
	local view = Ui.view(column)
	view.Size = UDim2.new(0.6, 0, 0.42, 0)
	view.LayoutOrder = 2
	local grow = Instance.new("UIScale")
	grow.Parent = view
	local name = Ui.label(column, "", 52, Ui.fonts.title)
	name.Size = UDim2.new(1, 0, 0, 56)
	name.TextScaled = true
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.LayoutOrder = 3
	Ui.outline(name)
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 56
	limit.Parent = name
	local grade = Ui.label(column, "", 18, Ui.fonts.title)
	grade.AutomaticSize = Enum.AutomaticSize.X
	grade.Size = UDim2.fromOffset(0, 26)
	grade.BackgroundTransparency = 0
	grade.TextColor3 = Ui.colors.ink
	grade.TextWrapped = false
	grade.LayoutOrder = 4
	Ui.pad(grade, 10, 0)
	Ui.corner(grade, 9)
	Ui.stroke(grade, nil, 2)
	local buttons = Instance.new("Frame")
	buttons.Size = UDim2.fromOffset(520, 64)
	buttons.BackgroundTransparency = 1
	buttons.LayoutOrder = 5
	buttons.Parent = column
	local limitWidth = Instance.new("UISizeConstraint")
	limitWidth.MaxSize = Vector2.new(520, 64)
	limitWidth.Parent = buttons
	local row = Ui.list(buttons, 14, true)
	row.HorizontalAlignment = Enum.HorizontalAlignment.Center
	row.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local done = Ui.button(buttons, "Back to shop", 1)
	done.Size = UDim2.new(0.5, -7, 0, 56)
	done.TextSize = 20
	local build = Ui.button(buttons, "Put it on my mech", 2)
	build.Size = UDim2.new(0.5, -7, 0, 56)
	build.TextSize = 20
	Ui.tint(build, "Hot")
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local made: Screen = {
		gui = gui,
		glow = glow,
		beams = beams,
		view = view,
		grow = grow,
		name = name,
		grade = grade,
		build = build,
	}
	done.Activated:Connect(function()
		gui.Enabled = false
	end)
	build.Activated:Connect(function()
		gui.Enabled = false
		HangarMenu.close()
		Builder.open()
	end)
	local turn = PartPreview.TURN
	RunService.PreRender:Connect(function(step)
		if not gui.Enabled then
			return
		end
		turn += step * TURN_SPEED
		PartPreview.aim(view, turn)
		for _, beam in beams do
			beam.Rotation = (beam.Rotation + step * BEAM_SPEED) % 360
		end
	end)
	return made
end

-- Shows the part the player just got.
function RevealScreen.show(id: string)
	local part = Parts.list[id]
	if not part then
		return
	end
	local shown = screen or make()
	screen = shown
	local color = Ui.gradeColor(part.grade)
	shown.glow.BackgroundColor3 = color
	shown.name.Text = part.name
	shown.grade.Text = Grades.names[part.grade]
	shown.grade.BackgroundColor3 = color
	PartPreview.part(shown.view, id)
	-- The builder only opens while the mech stands docked in the hangar.
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
	shown.build.Visible = mech ~= nil and mech:GetAttribute("Piloted") ~= true and mech:GetAttribute("InMatch") ~= true
	shown.gui.Enabled = true
	shown.grow.Scale = 0.4
	TweenService:Create(shown.grow, TweenInfo.new(POP_TIME, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Scale = 1,
	}):Play()
end

return RevealScreen
