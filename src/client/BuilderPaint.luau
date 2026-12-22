--!strict
-- The builder's paint panel. One tab has which piece of a part to color, the palette, finishes, copying a part's colors
-- and the player's saved color schemes. The other has the textures. The builder asks it what a click on a part should do.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildEdit = require(Shared:WaitForChild("BuildEdit"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local ColorLocks = require(Shared:WaitForChild("ColorLocks"))
local Paint = require(Shared:WaitForChild("Paint"))
local Textures = require(Shared:WaitForChild("Textures"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local BuilderPaint = {}

-- `redraw` runs after the brush changed, `all` when the player asks to paint every part, and `say` shows a message.
export type Calls = { redraw: () -> (), all: () -> (), say: (text: string, isWarning: boolean) -> () }
export type Painter = {
	-- Whether the next click picks up a part's colors instead of painting.
	wantsSample: () -> boolean,
	sample: (coat: Paint.Coat?) -> (),
	apply: (build: BuildRules.Build, index: number) -> BuildRules.Build,
	applyAll: (build: BuildRules.Build) -> BuildRules.Build,
	hint: () -> string,
}

local SWATCH = 38
-- The room around things in the panel, the height of the tabs and the button below, and of one texture's picture and name.
local GAP, BUTTON, PICTURE, NAME = 8, 38, 60, 22

type Tab = "Color" | "Texture"

local function colorOf(at: number): Color3?
	local entry = Paint.palette[at]
	return if entry then Color3.fromRGB(entry.rgb[1], entry.rgb[2], entry.rgb[3]) else nil
end

local function nameOf(at: number): string
	local entry = Paint.palette[at]
	return if entry then entry.name else "No paint"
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
	-- While copying, the first part clicked gives its three colors to the brush, and later clicks paint with it.
	-- Picking a saved scheme fills the brush too.
	local copying = false
	local brush: Paint.Coat? = nil
	-- The finish or texture that clicks give, instead of a color.
	local finishing: number? = nil
	local tab: Tab = "Color"
	-- The picked texture. 0 takes the texture off.
	local texture = Textures.FIRST + 1
	local schemes = firstSchemes
	local pickedScheme: number? = nil
	local saving = false
	local function dropBrush()
		copying, brush, pickedScheme, finishing = false, nil, nil, nil
	end
	-- The builder only hears about changes the player makes, not about the panel being put together.
	local isBuilt = false

	local tabs: { [Tab]: TextButton } = {}
	for at, name in { "Color", "Texture" } :: { Tab } do
		local item = Ui.button(parent, string.upper(name), at)
		item.Position = UDim2.new((at - 1) / 2, if at == 1 then GAP else GAP / 2, 0, GAP)
		item.Size = UDim2.new(0.5, -GAP * 1.5, 0, BUTTON)
		tabs[name] = item
	end
	local function list(gap: number): ScrollingFrame
		local made = Ui.scroll(parent, gap, GAP)
		made.Position = UDim2.fromOffset(0, GAP + BUTTON)
		made.Size = UDim2.new(1, 0, 1, -2 * (GAP + BUTTON))
		return made
	end
	local scroll, textures = list(6), list(GAP)
	local allButton = Ui.button(parent, "", 3)
	allButton.AnchorPoint = Vector2.new(0, 1)
	allButton.Position = UDim2.new(0, GAP, 1, -GAP)
	allButton.Size = UDim2.new(1, -2 * GAP, 0, BUTTON)
	Ui.section(scroll, "Paint which piece", 1)
	local channels = Ui.grid(scroll, #Paint.CHANNELS, #Paint.CHANNELS, 2)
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
	local textureButtons: { [number]: TextButton } = {}

	local function redraw()
		for name, item in tabs do
			Ui.pickTab(item, name == tab)
		end
		scroll.Visible, textures.Visible = tab == "Color", tab == "Texture"
		allButton.Text = if tab == "Color" then "PAINT EVERY PART" else "PUT IT ON EVERY PART"
		for at, item in textureButtons do
			local isPicked = at == texture
			item.BackgroundColor3 = if isPicked then Ui.colors.bone else Ui.colors.plate
			local title = item:FindFirstChild("Title")
			if title and title:IsA("TextLabel") then
				title.TextColor3 = if isPicked then Ui.colors.ink else Ui.colors.bone
			end
			local stroke = item:FindFirstChildOfClass("UIStroke")
			if stroke then
				stroke.Color = if isPicked then Ui.colors.bone else Ui.colors.line
				stroke.Thickness = if isPicked then 3 else 1
			end
		end
		for at, item in channelButtons do
			Ui.tint(item, if at == channel and not finishing and not copying then "Picked" else "Plain")
		end
		for at, item in finishButtons do
			Ui.tint(item, if at == finishing then "Picked" else "Plain")
		end
		for at, item in colorButtons do
			local stroke = item:FindFirstChildOfClass("UIStroke")
			local isPicked = at == color and not finishing and not copying
			if stroke then
				stroke.Color = if isPicked then Ui.colors.bone else Ui.colors.line
				stroke.Thickness = if isPicked then 3 else 1
			end
		end
		colorName.Text = if finishing or copying then "" else nameOf(color)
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
				local first = colorOf(coat[1]) or Ui.colors.plate
				item.Text = describeScheme(coat)
				item.BackgroundColor3 = first
				item.TextColor3 = inkOn(first)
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
	-- 0 takes the paint off.
	local function addColor(at: number)
		local shade = colorOf(at)
		local isOpen = ColorLocks.isOpen(at, progress)
		local item = Instance.new("TextButton")
		item.BorderSizePixel = 0
		item.BackgroundColor3 = shade or Ui.colors.plate
		item.FontFace = Ui.fonts.strong
		item.TextSize = 11
		item.TextColor3 = inkOn(shade or Ui.colors.plate)
		item.Text = if not isOpen then "LOCK" elseif shade then "" else "NONE"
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

	local function pickTexture(at: number)
		dropBrush()
		texture, finishing = at, at
		redraw()
	end
	local rows = math.ceil((#Textures.list + 1) / 2)
	local cards = Instance.new("Frame")
	cards.BackgroundTransparency = 1
	cards.Size = UDim2.new(1, 0, 0, rows * (PICTURE + NAME) + (rows - 1) * GAP)
	cards.Parent = textures
	local cardGrid = Instance.new("UIGridLayout")
	cardGrid.CellPadding = UDim2.fromOffset(GAP, GAP)
	cardGrid.CellSize = UDim2.new(0.5, -GAP / 2, 0, PICTURE + NAME)
	cardGrid.SortOrder = Enum.SortOrder.LayoutOrder
	cardGrid.Parent = cards
	local function addTexture(at: number, name: string, picture: string)
		local item = Instance.new("TextButton")
		item.BorderSizePixel = 0
		item.Text = ""
		item.LayoutOrder = at
		Ui.stroke(item)
		local art = Instance.new("ImageLabel")
		art.BorderSizePixel = 0
		art.BackgroundColor3 = Ui.colors.ink
		art.Size = UDim2.new(1, 0, 0, PICTURE)
		art.Image = picture
		art.ScaleType = Enum.ScaleType.Crop
		art.Parent = item
		if at == 0 then
			local off = Ui.label(art, "OFF", 15, Ui.fonts.title)
			off.Size = UDim2.fromScale(1, 1)
			off.TextXAlignment = Enum.TextXAlignment.Center
		end
		local label = Ui.label(item, string.upper(name), 13, Ui.fonts.title)
		label.Name = "Title"
		label.Position = UDim2.fromOffset(6, PICTURE)
		label.Size = UDim2.new(1, -8, 0, NAME)
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
		item.Parent = cards
		textureButtons[at] = item
		item.Activated:Connect(function()
			pickTexture(at)
		end)
	end
	addTexture(0, "No texture", "")
	for place, entry in Textures.list do
		addTexture(Textures.FIRST + place, entry.name, entry.color)
	end
	for name, item in tabs do
		item.Activated:Connect(function()
			tab = name
			if name == "Texture" then
				pickTexture(texture)
			else
				dropBrush()
				redraw()
			end
		end)
	end

	allButton.Activated:Connect(function()
		calls.all()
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
		item.FontFace = Ui.fonts.strong
		item.TextSize = 14
		schemeButtons[at] = item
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

	-- Takes a part's three colors as the brush. A part that was never painted gives no paint.
	function painter.sample(coat: Paint.Coat?)
		dropBrush()
		copying, brush = true, if coat then table.clone(coat) else { 0, 0, 0 }
		redraw()
	end

	-- What a click on a part does with the brush as it is now.
	function painter.apply(build: BuildRules.Build, index: number): BuildRules.Build
		if brush then
			return BuildEdit.coat(build, index, brush)
		elseif finishing then
			return BuildEdit.finish(build, index, finishing)
		end
		return BuildEdit.paint(build, index, channel, color)
	end

	function painter.applyAll(build: BuildRules.Build): BuildRules.Build
		if brush then
			return BuildEdit.coatAll(build, brush)
		elseif finishing then
			return BuildEdit.finishAll(build, finishing)
		end
		return BuildEdit.paintAll(build, channel, color)
	end

	function painter.hint(): string
		if copying and not brush then
			return "Click the part whose colors you want."
		elseif brush then
			return `Click parts to give them {describeScheme(brush)}.`
		elseif finishing then
			local picked, finish = Textures.get(finishing), Paint.FINISHES[finishing]
			if picked or tab == "Texture" then
				return if picked
					then `Click a part to give it {picked.name}.`
					else "Click a part to take its texture off."
			end
			return if finish
				then `Click a part to give it the {finish} finish.`
				else "Click a part to give it its own finish back."
		end
		return `Click a part to paint its {string.lower(Paint.CHANNELS[channel])} piece: {nameOf(color)}.`
	end

	return painter
end

return BuilderPaint
