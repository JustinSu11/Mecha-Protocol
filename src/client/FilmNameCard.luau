--!strict
-- The name of the grade and the part, which slides in at the top left at the end of a crate film.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FilmNameCard = {}

local DARK_PIP = Color3.fromHex("4A4F5A")
local PIPS = 12
-- Everything on the card is in pixels of a screen that is this high, and a UIScale makes it fit the real one.
local HIGH = 720

export type NameCard = {
	-- `seconds` since the card came in, 0 or less hides it. `high` is the screen's height and `left` the bar's width, in
	-- the units that offsets use.
	draw: (seconds: number, high: number, left: number) -> (),
}

-- Places one of the two big lines.
local function lay(label: TextLabel, down: number, big: number, x: number, y: number, fade: number)
	label.TextSize = big * 1.25
	label.TextTransparency = 1 - fade
	label.Size = UDim2.fromOffset(0, big * 1.3)
	label.Position = UDim2.fromOffset(x, y + down - big * 0.65)
end

function FilmNameCard.new(stage: FilmKit.Stage): NameCard
	local kit = stage.kit

	local card = Instance.new("Frame")
	card.BackgroundTransparency = 1
	card.Size = UDim2.fromOffset(HIGH * FilmKit.SHAPE, HIGH)
	card.ZIndex = 7
	card.Visible = false
	card.Parent = kit.gui
	local scale = Instance.new("UIScale")
	scale.Parent = card
	table.insert(stage.undo, function()
		card:Destroy()
	end)
	local shade = Instance.new("Frame")
	shade.BackgroundColor3 = Color3.fromHex("04060A")
	shade.BorderSizePixel = 0
	shade.ZIndex = 7
	shade.Parent = card
	local gradient = Instance.new("UIGradient")
	gradient.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.22),
		NumberSequenceKeypoint.new(0.7, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	gradient.Parent = shade
	local stripe = Instance.new("Frame")
	stripe.BackgroundColor3 = kit.color
	stripe.BorderSizePixel = 0
	stripe.ZIndex = 8
	stripe.Parent = card

	local function text(font: Font, color: Color3, words: string): TextLabel
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.FontFace = font
		label.TextColor3 = color
		label.Text = words
		label.TextXAlignment = Enum.TextXAlignment.Left
		label.TextYAlignment = Enum.TextYAlignment.Center
		label.AutomaticSize = Enum.AutomaticSize.X
		label.ZIndex = 9
		label.Parent = card
		return label
	end
	local heavy = Font.fromEnum(Enum.Font.Oswald)
	heavy.Weight = Enum.FontWeight.SemiBold
	local plain = Font.fromEnum(Enum.Font.TitilliumWeb)
	local grade = text(heavy, kit.color, kit.label.grade:upper())
	local kind = text(plain, Color3.fromHex("C9D2DE"), kit.label.type)
	local title = text(heavy, Color3.new(1, 1, 1), kit.label.name:upper())
	local pips: { Frame } = {}
	for i = 1, PIPS do
		local pip = Instance.new("Frame")
		pip.BorderSizePixel = 0
		pip.BackgroundColor3 = DARK_PIP
		pip.ZIndex = 9
		-- Slants its left and right edge.
		local slant = Instance.new("UIGradient")
		slant.Rotation = 16.7
		slant.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.12, 1),
			NumberSequenceKeypoint.new(0.15, 0),
			NumberSequenceKeypoint.new(0.85, 0),
			NumberSequenceKeypoint.new(0.88, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		slant.Parent = pip
		pip.Parent = card
		pips[i] = pip
	end

	return {
		draw = function(seconds, high, left)
			card.Visible = seconds > 0
			if seconds <= 0 then
				return
			end
			local u = high / HIGH
			scale.Scale = u
			local edge = left / u
			local x, y = edge + 70, HIGH * 0.115
			local came = 1 - (1 - FilmKit.clamp(seconds / 0.35)) ^ 3
			local fade = FilmKit.clamp(seconds / 0.2)
			local slide = (1 - came) * -40
			shade.Position = UDim2.fromOffset(edge, y - 34)
			shade.Size = UDim2.fromOffset(HIGH * 16 / 9 * 0.46 * came, 168)
			shade.BackgroundTransparency = 1 - fade
			stripe.Position = UDim2.fromOffset(x - 24, y - 34)
			stripe.Size = UDim2.fromOffset(6, 168 * came)
			stripe.BackgroundTransparency = 1 - fade
			lay(grade, -7, 28, x + slide, y, fade)
			lay(title, 37, 70, x + slide * 1.6, y, fade)
			kind.TextSize = 29
			kind.TextTransparency = 1 - fade
			kind.Size = UDim2.fromOffset(0, 24 * 1.3)
			kind.Position =
				UDim2.fromOffset(x + slide + grade.AbsoluteSize.X / TvScale.of(grade) + 14, y - 7 - 24 * 0.65)
			for i, pip in pips do
				local on = FilmKit.clamp((seconds - 0.3 - i * 0.06) / 0.08)
				pip.Position = UDim2.fromOffset(x + (i - 1) * 31, y + 88)
				pip.Size = UDim2.fromOffset(29.5, 15)
				pip.BackgroundColor3 = DARK_PIP:Lerp(kit.color, on)
				pip.BackgroundTransparency = FilmKit.mix(1, FilmKit.mix(0.45, 0, on), fade)
			end
		end,
	}
end

return FilmNameCard
