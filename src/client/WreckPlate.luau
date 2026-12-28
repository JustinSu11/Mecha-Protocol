--!strict
-- What a player sees once their mech is destroyed: who did it, on a plain plate, or on the banner that player bought.
-- Built to the "Wrecked by" frames in docs/screens.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local AfterDeath = require(script.Parent:WaitForChild("AfterDeath"))
local FightButton = require(script.Parent:WaitForChild("FightButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local HangarPrompts = require(script.Parent:WaitForChild("HangarPrompts"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local WreckPlate = {}

-- Seconds it stays. MatchClock gives the results this much longer when it was the last player's mech.
local SHOWN_FOR = 4
-- Below this many pixels of width or height, it is smaller.
local SMALL, SHORT = 600, 500
-- How far it sits from the bottom, as a share of the screen.
local HIGH = 0.24
-- To the card with the pay, the FIGHT button, and CLIMB IN above them. They come up at the same moment.
local GAP = 8
local DARK_RED, RED = Color3.fromHex("#5d0709"), Color3.fromHex("#c91c28")
local STRIPE_DARK, STRIPE_RED = Color3.fromHex("#14090a"), Color3.fromHex("#ff5a4d")
local PALE = Color3.fromHex("#ffd9d9")
-- The striped ends of the banner: how wide each is, as a share of the plate, how many pairs of stripes, and their slant.
local END_WIDTH, STRIPES, SLANT = 0.09, 3, 25

local function stripes(plate: Frame, side: number)
	local stripe = Instance.new("Frame")
	stripe.AnchorPoint = Vector2.new(side, 0)
	stripe.Position = UDim2.fromScale(side, 0)
	stripe.Size = UDim2.fromScale(END_WIDTH, 1)
	stripe.BackgroundColor3 = Color3.new(1, 1, 1)
	stripe.BorderSizePixel = 0
	stripe.Parent = plate
	local points: { ColorSequenceKeypoint } = {}
	local count = STRIPES * 2
	for index = 0, count - 1 do
		local color = if index % 2 == 0 then STRIPE_DARK else STRIPE_RED
		-- Two points almost on top of each other make a hard edge.
		table.insert(points, ColorSequenceKeypoint.new(if index == 0 then 0 else index / count + 0.001, color))
		table.insert(points, ColorSequenceKeypoint.new((index + 1) / count, color))
	end
	local gradient = Instance.new("UIGradient")
	gradient.Color = ColorSequence.new(points)
	gradient.Rotation = SLANT
	gradient.Parent = stripe
end

local function build(gui: ScreenGui, name: string, banner: string?): Frame
	local screen = TvScale.size(gui)
	local isSmall = screen.X < SMALL or screen.Y < SHORT
	local plate = Instance.new("Frame")
	plate.AnchorPoint = Vector2.new(0.5, 1)
	plate.Size = if isSmall then UDim2.fromOffset(300, 60) else UDim2.fromOffset(460, 92)
	plate.BorderSizePixel = 0
	plate.Parent = gui
	if banner then
		plate.BackgroundColor3 = Color3.new(1, 1, 1)
		local gradient = Instance.new("UIGradient")
		gradient.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, DARK_RED),
			ColorSequenceKeypoint.new(0.5, RED),
			ColorSequenceKeypoint.new(1, DARK_RED),
		})
		gradient.Parent = plate
		stripes(plate, 0)
		stripes(plate, 1)
		Ui.stroke(plate, Color3.new(1, 1, 1), 2)
	else
		plate.BackgroundColor3 = Ui.colors.steel
		plate.BackgroundTransparency = Ui.PANEL_FADE
		local edge = Instance.new("Frame")
		edge.Size = UDim2.new(0, 4, 1, 0)
		edge.BackgroundColor3 = Ui.colors.head
		edge.BorderSizePixel = 0
		edge.Parent = plate
	end
	local function line(text: string, size: number, from: number, height: number): TextLabel
		local label = Ui.label(plate, text, size, Ui.fonts.title)
		label.AnchorPoint = Vector2.new(0.5, 0)
		label.Position = UDim2.fromScale(0.5, from)
		label.Size = UDim2.fromScale(1 - 2 * END_WIDTH - 0.04, height)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.TextTruncate = Enum.TextTruncate.AtEnd
		label.TextWrapped = false
		return label
	end
	local by = line("WRECKED BY", if isSmall then 12 else 16, 0.1, 0.27)
	by.TextColor3 = if banner then PALE else Ui.colors.dim
	line(string.upper(name), if isSmall then 25 else 38, 0.37, 0.55)
	return plate
end

local current: Frame? = nil
-- Whether it is up now. The match results wait for that: in a fight alone against bots they are due at the same moment, and
-- hid it after 0.4 seconds.
function WreckPlate.isUp(): boolean
	return current ~= nil and current.Parent ~= nil
end

function WreckPlate.start()
	local wrecked = ReplicatedStorage:WaitForChild("Wrecked", math.huge)
	if not wrecked or not wrecked:IsA("RemoteEvent") then
		return
	end
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "WreckPlate"
	gui.ResetOnSpawn = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	wrecked.OnClientEvent:Connect(function(name: unknown, banner: unknown)
		if type(name) ~= "string" then
			return
		end
		-- Only the plate: the screen also holds what makes it bigger on a TV.
		if current then
			current:Destroy()
		end
		local plate = build(gui, name, if type(banner) == "string" then banner else nil)
		current = plate
		local ends = os.clock() + SHOWN_FOR
		local function place()
			local taken = math.max(AfterDeath.room(), FightButton.room(), HangarPrompts.room())
			plate.Position = UDim2.new(0.5, 0, 1, -math.max(HIGH * TvScale.size(gui).Y, taken + GAP))
			plate.Visible = not HangarMenu.isOpen()
		end
		place()
		Ui.pop(plate)
		while plate.Parent and os.clock() < ends do
			task.wait()
			place()
		end
		plate:Destroy()
	end)
end

return WreckPlate
