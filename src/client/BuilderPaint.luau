--!strict
-- The builder's paint panel: which area of a part to color, the palette, finishes, copying a part's colors, giving parts
-- their own colors back and the player's saved color schemes. The builder asks it what a click on a part should do.
-- It works like Warframe's: every part comes in its own colors, each area has a color, and all of it can be reset.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildEdit = require(Shared:WaitForChild("BuildEdit"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local ColorLocks = require(Shared:WaitForChild("ColorLocks"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Paint = require(Shared:WaitForChild("Paint"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local BuilderPaint = {}

-- `redraw` runs after the brush changed, `all` when the player asks to paint every part, `resetAll` when they want every
-- part in its own colors, and `say` shows a message.
export type Calls = {
	redraw: () -> (),
	all: () -> (),
	resetAll: () -> (),
	say: (text: string, isWarning: boolean) -> (),
}
export type Painter = {
	-- Whether the next click picks up a part's colors instead of painting.
	wantsSample: () -> boolean,
	sample: (coat: Paint.Coat?) -> (),
	apply: (build: BuildRules.Build, index: number) -> BuildRules.Build,
	applyAll: (build: BuildRules.Build) -> BuildRules.Build,
	hint: () -> string,
}

local SWATCH = 38
-- How tall the buttons are that stay below the list.
local FOOT = 38

local function colorOf(at: number): Color3?
	local entry = Paint.palette[at]
	return if entry then Color3.fromRGB(entry.rgb[1], entry.rgb[2], entry.rgb[3]) else nil
end

local function nameOf(at: number): string
	local entry = Paint.palette[at]
	return if entry then entry.name else "Default"
end

local function describeScheme(coat: Paint.Coat): string
	local names: { string } = {}
	for at, color in coat do
		names[at] = nameOf(color)
	end
	return table.concat(names, " / ")
end

-- Black or white, whichever reads better on a color.
local function inkOn(color: Color3): Color3
	local bright = color.R * 0.3 + color.G * 0.6 + color.B * 0.1
	return if bright > 0.55 then Ui.colors.ink else Ui.colors.bone
end

function BuilderPaint.new(
	parent: Instance,
	progress: ColorLocks.Progress,
	firstSchemes: { Paint.Coat },
	saveSchemes: RemoteFunction,
	calls: Calls
): Painter
	local channel, color = 1, 1
	-- Whether clicks give parts their own colors back.
	local resetting = false
	-- While copying, the first part clicked gives its colors to the brush, and later clicks paint with it.
	-- Picking a saved scheme fills the brush too.
	local copying = false
	local brush: Paint.Coat? = nil
	-- The finish that clicks give, instead of a color.
	local finishing: number? = nil
	local schemes = firstSchemes
	local pickedScheme: number? = nil
	local saving = false
	local function dropBrush()
		copying, brush, pickedScheme, finishing, resetting = false, nil, nil, nil, false
	end
	-- The builder only hears about changes the player makes, not about the panel being put together.
	local isBuilt = false

	-- Painting every part and the way back to the default colors are always in sight, also on a phone.
	local footTall = FOOT * 2 + 6
	local scroll = Ui.scroll(parent, 6, 8)
	scroll.Size = UDim2.new(1, 0, 1, -footTall - 14)
	local foot = Instance.new("Frame")
	foot.BackgroundTransparency = 1
	foot.Position = UDim2.new(0, 8, 1, -footTall - 8)
	foot.Size = UDim2.new(1, -16, 0, footTall)
	foot.Parent = parent
	local function footButton(text: string, order: number, from: number, wide: number, row: number): TextButton
		local item = Ui.button(foot, text, order)
		item.Position = UDim2.new(from, if from > 0 then 3 else 0, 0, row * (FOOT + 6))
		item.Size = UDim2.new(wide, if wide < 1 then -3 else 0, 0, FOOT)
		item.TextSize = 15
		return item
	end
	local allButton = footButton("PAINT EVERY PART", 1, 0, 1, 0)
	local resetButton = footButton("RESET A PART", 2, 0, 0.5, 1)
	local resetAllButton = footButton("RESET ALL", 3, 0.5, 0.5, 1)
	Ui.section(scroll, "Paint which area", 1)
	local channels = Ui.grid(scroll, #Paint.CHANNELS, 2, 2)
	Ui.section(scroll, "Color", 3)
	local swatches = Instance.new("Frame")
	swatches.BackgroundTransparency = 1
	swatches.Size = UDim2.new(1, 0, 0, SWATCH)
	swatches.LayoutOrder = 4
	swatches.Parent = scroll
	local swatchGrid = Instance.new("UIGridLayout")
	swatchGrid.CellSize = UDim2.fromOffset(SWATCH, SWATCH)
	swatchGrid.CellPadding = UDim2.fromOffset(5, 5)
	swatchGrid.SortOrder = Enum.SortOrder.LayoutOrder
	swatchGrid.Parent = swatches
	swatchGrid:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		swatches.Size = UDim2.new(1, 0, 0, swatchGrid.AbsoluteContentSize.Y)
	end)
	local colorName = Ui.label(scroll, "", 15, Ui.fonts.strong)
	colorName.Size = UDim2.new(1, 0, 0, 20)
	colorName.LayoutOrder = 5
	Ui.fitText(colorName, 20)
	Ui.section(scroll, "Finish", 6)
	local finishes = Ui.grid(scroll, #Paint.FINISHES + 1, 2, 7)
	local copyButton = Ui.button(scroll, "", 9)
	Ui.section(scroll, "Saved colors", 10)
	local keepButton = Ui.button(scroll, "SAVE THESE COLORS", 11)
	local dropButton = Ui.button(scroll, "DELETE THIS SCHEME", 12)

	local channelButtons: { TextButton } = {}
	local finishButtons: { [number]: TextButton } = {}
	local colorButtons: { [number]: TextButton } = {}
	local schemeButtons: { TextButton } = {}
	-- The colors of each saved scheme, one beside the other.
	local schemeChips: { { TextLabel } } = {}

	-- What a swatch shows. Effects glow, so theirs are the colors that the glow will have.
	local function shadeOf(at: number): Color3?
		local glow = if channel == EffectColor.CHANNEL then EffectColor.of(at) else nil
		return if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else colorOf(at)
	end

	local function redraw()
		local isColoring = not finishing and not copying and not resetting
		for at, item in channelButtons do
			Ui.tint(item, if at == channel and isColoring then "Picked" else "Plain")
		end
		for at, item in finishButtons do
			Ui.tint(item, if at == finishing then "Picked" else "Plain")
		end
		for at, item in colorButtons do
			local stroke = item:FindFirstChildOfClass("UIStroke")
			local isPicked = at == color and isColoring
			local shade = shadeOf(at)
			if shade then
				item.BackgroundColor3, item.TextColor3 = shade, inkOn(shade)
			end
			if stroke then
				stroke.Color = if isPicked then Ui.colors.bone else Ui.colors.line
				stroke.Thickness = if isPicked then 3 else 1
			end
		end
		colorName.Text = if isColoring then nameOf(color) else ""
		Ui.tint(resetButton, if resetting then "Picked" else "Plain")
		Ui.tint(copyButton, if copying then "Picked" else "Plain")
		copyButton.Text = if not copying
			then "COPY A PART'S COLORS"
			elseif brush then "NOW PAINT PARTS WITH THEM"
			else "CHOOSE THE PART TO COPY"
		keepButton.Visible = brush ~= nil and not pickedScheme and #schemes < Paint.MAX_SCHEMES
		dropButton.Visible = pickedScheme ~= nil
		for at, item in schemeButtons do
			local coat = schemes[at]
			item.Visible = coat ~= nil
			if coat then
				for area, chip in schemeChips[at] do
					local glow = if area == EffectColor.CHANNEL then EffectColor.of(coat[area]) else nil
					chip.BackgroundColor3 = if glow
						then Color3.fromRGB(glow[1], glow[2], glow[3])
						else colorOf(coat[area]) or Ui.colors.plate
					chip.Text = if coat[area] == 0 then "–" else ""
				end
				local stroke = item:FindFirstChildOfClass("UIStroke")
				if stroke then
					stroke.Color = if at == pickedScheme then Ui.colors.bone else Ui.colors.line
					stroke.Thickness = if at == pickedScheme then 3 else 1
				end
			end
		end
		if isBuilt then
			calls.redraw()
		end
	end

	for at, name in Paint.CHANNELS do
		local item = Ui.button(channels, string.upper(name), at)
		item.TextSize = 15
		channelButtons[at] = item
		item.Activated:Connect(function()
			channel = at
			dropBrush()
			redraw()
		end)
	end
	-- 0 gives the part its own look back.
	for at = 0, #Paint.FINISHES do
		if not ColorLocks.hasFinish(at, progress) then
			continue
		end
		local item = Ui.button(finishes, if at == 0 then "ORIGINAL" else string.upper(Paint.FINISHES[at]), at)
		item.TextSize = 15
		finishButtons[at] = item
		item.Activated:Connect(function()
			dropBrush()
			finishing = at
			redraw()
		end)
	end
	-- 0 gives the area the color back that the part came with.
	local function addColor(at: number)
		local shade = colorOf(at)
		local isOpen = ColorLocks.isOpen(at, progress)
		local item = Instance.new("TextButton")
		item.BorderSizePixel = 0
		item.BackgroundColor3 = shade or Ui.colors.plate
		item.FontFace = Ui.fonts.strong
		item.TextSize = 11
		item.TextColor3 = inkOn(shade or Ui.colors.plate)
		item.Text = if not isOpen then "LOCK" elseif shade then "" else "RESET"
		-- Colors the player hasn't earned yet are faded.
		item.BackgroundTransparency = if isOpen then 0 else 0.65
		item.LayoutOrder = at
		Ui.stroke(item)
		item.Parent = swatches
		colorButtons[at] = item
		item.Activated:Connect(function()
			if not isOpen then
				calls.say(`{nameOf(at)} unlocks with: {ColorLocks.describe(at) or "more play"}`, true)
				return
			end
			color = at
			dropBrush()
			redraw()
		end)
	end
	addColor(0)
	for at in Paint.palette do
		if ColorLocks.isListed(at, progress) then
			addColor(at)
		end
	end

	allButton.Activated:Connect(function()
		calls.all()
	end)
	resetButton.Activated:Connect(function()
		local start = not resetting
		dropBrush()
		resetting = start
		redraw()
	end)
	resetAllButton.Activated:Connect(function()
		calls.resetAll()
	end)
	copyButton.Activated:Connect(function()
		local start = not copying
		dropBrush()
		copying = start
		redraw()
	end)
	-- Stores a changed list of schemes, and picks one of them if it worked.
	local function storeSchemes(changed: { Paint.Coat }, pick: number?)
		if saving then
			return
		end
		saving = true
		local sent, worked = pcall(function()
			return saveSchemes:InvokeServer(changed)
		end)
		saving = false
		if not scroll.Parent then
			return
		end
		if sent and worked == true then
			UiSounds.play("Success")
			schemes = changed
			dropBrush()
			if pick then
				copying, brush, pickedScheme = true, changed[pick], pick
			end
		end
		redraw()
		if not (sent and worked == true) then
			calls.say("Couldn't save the colors. Try again.", true)
		end
	end
	keepButton.Activated:Connect(function()
		if brush then
			local changed = table.clone(schemes)
			table.insert(changed, table.clone(brush))
			storeSchemes(changed, #changed)
		end
	end)
	dropButton.Activated:Connect(function()
		if pickedScheme then
			local changed = table.clone(schemes)
			table.remove(changed, pickedScheme)
			storeSchemes(changed, nil)
		end
	end)
	for at = 1, Paint.MAX_SCHEMES do
		local item = Ui.button(scroll, "", 12 + at)
		schemeButtons[at] = item
		schemeChips[at] = {}
		for area = 1, #Paint.CHANNELS do
			local chip = Ui.label(item, "", 14, Ui.fonts.strong)
			chip.BackgroundTransparency = 0
			chip.BorderSizePixel = 0
			chip.TextXAlignment = Enum.TextXAlignment.Center
			chip.Position = UDim2.fromScale((area - 1) / #Paint.CHANNELS, 0)
			chip.Size = UDim2.fromScale(1 / #Paint.CHANNELS, 1)
			schemeChips[at][area] = chip
		end
		item.Activated:Connect(function()
			dropBrush()
			copying, brush, pickedScheme = true, schemes[at], at
			redraw()
		end)
	end
	redraw()
	isBuilt = true

	local painter = {} :: Painter

	function painter.wantsSample(): boolean
		return copying and brush == nil
	end

	-- Takes a part's colors as the brush. A part that was never painted gives no paint.
	function painter.sample(coat: Paint.Coat?)
		dropBrush()
		copying, brush = true, if coat then table.clone(coat) else table.create(#Paint.CHANNELS, 0)
		redraw()
	end

	-- What a click on a part does with the brush as it is now.
	function painter.apply(build: BuildRules.Build, index: number): BuildRules.Build
		if resetting then
			return BuildEdit.reset(build, index)
		elseif brush then
			return BuildEdit.coat(build, index, brush)
		elseif finishing then
			return BuildEdit.finish(build, index, finishing)
		end
		return BuildEdit.paint(build, index, channel, color)
	end

	function painter.applyAll(build: BuildRules.Build): BuildRules.Build
		if resetting then
			return BuildEdit.resetAll(build)
		elseif brush then
			return BuildEdit.coatAll(build, brush)
		elseif finishing then
			return BuildEdit.finishAll(build, finishing)
		end
		return BuildEdit.paintAll(build, channel, color)
	end

	function painter.hint(): string
		if resetting then
			return "Click a part to give it its own colors back."
		elseif copying and not brush then
			return "Click the part whose colors you want."
		elseif brush then
			return `Click parts to give them {describeScheme(brush)}.`
		elseif finishing then
			local finish = Paint.FINISHES[finishing]
			return if finish
				then `Click a part to give it the {finish} finish.`
				else "Click a part to give it its own finish back."
		end
		local area = string.lower(Paint.CHANNELS[channel])
		if color == 0 then
			return `Click a part to give its {area} the default color back.`
		elseif channel == EffectColor.CHANNEL then
			return `Click a part to color its effects: {nameOf(color)}.`
		end
		return `Click a part to paint its {area} color: {nameOf(color)}.`
	end

	return painter
end

return BuilderPaint
